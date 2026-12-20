"""Offline checks for both the eight gallery stops and the full photo archive."""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from larkstamp_views import DETAIL as STOPS

ROOT = Path(__file__).resolve().parents[1] / "verification/arda-worlds/larkstamp"


def verify(pw, screens):
    data = json.loads((ROOT / "views/comparison.json").read_bytes())
    evidence = json.loads((ROOT / "edges/receipt.json").read_bytes())
    photos = set()
    for side, release in data["editions"].items():
        for key, files in release["shots"].items():
            for mode in ("webgl", "canvas"):
                path = ROOT / f"views/{side}/{mode}/{key}.webp"
                assert hashlib.sha256(path.read_bytes()).hexdigest() == files[mode]
                photos.add(path)
    assert len(photos) == 244 and photos == set((ROOT / "views").rglob("*.webp"))
    more = set()
    for stage, items in evidence["photos"].items():
        for name, item in items.items():
            path = ROOT / "edges/photos" / stage / name
            assert hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"]
            more.add(path)
    assert len(more) == 64 and more == set((ROOT / "edges/photos").rglob("*.webp"))
    js = (ROOT / "review.js").read_text(encoding="utf-8")
    entries = json.loads(js.split("const observations = ")[1].split(";")[0])
    for name, detail in entries.items():
        assert detail["centreVictim"] == evidence["photos"]["after"][name]["centreVictim"]
        for k, photos in evidence["photos"].items():
            p = photos[name]["actors"][photos[name]["aim"]]
            assert detail["counts"][k] == {"մարմին": p["body"], "ձեռք": p["armRgb"], "իրան": p["torsoRgb"]}
            assert detail["centreVictim"] == photos[name]["centreVictim"]
            assert detail["victim"] == photos[name]["victim"]
    assert len(entries) == 32
    with pw.chromium.launch(channel="chrome") as browser:
        for width in (1220, 320):
            errors = []
            page = browser.new_page(viewport={"width": width, "height": 860})
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("requestfailed", lambda r: errors.append(r.url))
            page.goto((ROOT / "index.html").as_uri())
            page.locator("#after").evaluate("img => img.decode()")
            assert page.locator("#after").get_attribute("src").endswith("entry.webp")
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
            pairs = page.evaluate("""async () => {
              const fields = [...document.querySelectorAll("select")];
              let n = 0;
              for (const a of fields[0].options)
                for (const b of document.querySelectorAll(".ticks button"))
                  for (const c of fields[1].options){
                    const values = [a.value,c.value];
                    b.click();
                    if(b.getAttribute("aria-pressed")!=="true")throw Error("step");
                    fields.forEach((el,i)=>{el.value=values[i];el.dispatchEvent(new Event('change'))});
                    for (const side of ['before','after']){
                      const img = document.getElementById("test-"+side);
                      await img.decode();
                      if(!img.src.endsWith("/"+side+"/"+a.value+"-"+b.textContent+"-"+c.value+".webp")||
                          img.naturalWidth!==640||img.naturalHeight!==360)throw Error(img.src);
                    }
                    if(document.documentElement.scrollWidth>innerWidth)throw Error('study overflow');
                    if(!document.getElementById('distance').textContent.includes(b.textContent))throw Error('no range');
                    n++;
                  }
              return n;
            }""")
            assert pairs == 32
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            assert count == 128 and not errors, errors
            print(width, count, "WebGL and Canvas views, stance, zoom, reveal and 32 comparison pairs OK")
            page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screens", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw:
        verify(pw, args.screens)
