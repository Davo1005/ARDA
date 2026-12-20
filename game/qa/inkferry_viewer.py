"""Offline checks for both the eight gallery stops, recorded bot detours and the full photo archive."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1] / "verification/arda-worlds/inkferry"
STOPS = ("exit", "quay-sign", "turn", "bank", "door", "master", "cargo", "high")


def data_from_archive(root):
    source = json.loads(gzip.decompress((root / "routes/printer.json.gz").read_bytes()))
    result = {}
    for entry in source["detours"]:
        if entry["slot"] != 1:
            continue
        runs = result.setdefault(entry["team"], {})
        runs[str(entry["rate"])] = [
            [[round(p[k], 6) for k in ("x", "z", "yaw")] for p in leg["turn"]]
            for leg in entry["legs"][1:3]
        ]
    assert len(result) == 2
    return "const tracks = " + json.dumps(result, separators=(",", ":")) + ";\n"


def verify(pw, screens):
    data = json.loads((ROOT / "views/comparison.json").read_bytes())
    photos = set()
    for side, release in data["editions"].items():
        for key, files in release["shots"].items():
            for mode in ("webgl", "canvas"):
                path = ROOT / f"views/{side}/{mode}/{key}.webp"
                assert hashlib.sha256(path.read_bytes()).hexdigest() == files[mode]
                photos.add(path)
        for key, digest in release["relit"].items():
            path = ROOT / f"views/{side}/relit/{key}.webp"
            assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
            photos.add(path)
    assert (ROOT / "traces.js").read_text() == data_from_archive(ROOT)
    assert len(photos) == 188 and photos == set((ROOT / "views").rglob("*.webp"))
    with pw.chromium.launch(channel="chrome") as browser:
        for width in (1220, 320):
            errors = []
            page = browser.new_page(viewport={"width": width, "height": 860})
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("requestfailed", lambda r: errors.append(r.url))
            page.goto((ROOT / "index.html").as_uri())
            page.locator("#after").evaluate("img => img.decode()")
            assert page.locator("#after").get_attribute("src").endswith("door.webp")
            if screens:
                screens.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=screens / f"{width}.png", full_page=True)
            page.locator("#old").click()
            assert page.locator("#compare").input_value() == "0"
            page.locator("#compare").press("ArrowRight")
            assert page.locator("#edge").is_visible()
            page.locator("#new").click()
            assert not page.locator("#edge").is_visible()
            count = page.evaluate("""async stops=>{
              const boxes=[...document.querySelectorAll('.box')];
              let total=0;
              for(const [i,name] of stops.entries()){
                document.querySelectorAll('nav button')[i].click();
                for(let mask=0;mask<8;mask++){
                  boxes.forEach((b,k)=>b.children[(mask>>k)&1].click());
                  const mode=mask&4?'canvas':'webgl',suffix=['','-low','-close','-near'][mask&3];
                  for(const side of ['before','after']){
                    const image=document.getElementById(side);
                    await image.decode();
                    if(!image.src.endsWith('/'+side+'/'+mode+'/'+name+suffix+'.webp')||
                       image.naturalWidth!==640||image.naturalHeight!==360)throw Error(image.src);
                    total++;
                  }
                  if(document.documentElement.scrollWidth>innerWidth)throw Error('overflow');
                }
              }
              return total;
            }""", list(STOPS))
            assert count == 128 and not errors, errors
            print(width, count, "WebGL and Canvas views, stance, zoom and reveal OK")
            positions = page.evaluate("""() => {
              let seen=0;
              for (const team of ['cyan','amber']) for (const hz of ['60','20']) {
                side.value=team;
                rate.value=hz;
                for (const [k,id] of ['forward','back'].entries()) {
                  byId(id).click();
                  const steps=tracks[team][hz][k];
                  if (Number(frame.max)!==steps.length-1) throw Error('wrong length');
                  steps.forEach(([x,z],i)=>{
                    frame.value=i;
                    frame.dispatchEvent(new Event('input'));
                    const pos=byId('runner').transform.baseVal.consolidate().matrix;
                    if(Math.abs(pos.e-1105-z*100)>.001||Math.abs(pos.f-1115-x*100)>.001)
                      throw Error('wrong player position');
                    seen++;
                  });
                }
              }
              return seen;
            }""")
            assert positions == 842
            page.locator("#play").click()
            page.wait_for_function("Number(document.querySelector('#frames').value)>1")
            page.wait_for_function("document.querySelector('#play').textContent==='Դիտել'")
            assert page.locator("#frames").input_value() == page.locator("#frames").get_attribute("max")
            assert not errors, errors
            print(width, positions, "bot samples and replay verified")
            page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screens", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw:
        verify(pw, args.screens)
