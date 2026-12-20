"""Offline checks for both the eight gallery stops and the full photo archive."""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from brassline_views import DETAIL as STOPS

ROOT = Path(__file__).resolve().parents[1] / "verification/arda-worlds/brassline"



def verify(pw, screens):
    data = json.loads((ROOT / "views/comparison.json").read_bytes())
    fallback = json.loads((ROOT / "views/fallback/comparison.json").read_bytes())
    photos = set()
    for side, release in data["editions"].items():
        for key, files in release["shots"].items():
            for mode in ("webgl", "canvas"):
                path = ROOT / f"views/{side}/{mode}/{key}.webp"
                assert hashlib.sha256(path.read_bytes()).hexdigest() == files[mode]
                photos.add(path)
    for side, release in fallback["editions"].items():
        for key, files in release["shots"].items():
            path = ROOT / f"views/fallback/{side}/webgl/{key}.webp"
            assert hashlib.sha256(path.read_bytes()).hexdigest() == files["webgl"]
            photos.add(path)
    assert len(photos) == 228 and photos == set((ROOT / "views").rglob("*.webp"))
    with pw.chromium.launch(channel="chrome") as browser:
        for width in (1220, 320):
            errors = []
            page = browser.new_page(viewport={"width": width, "height": 860})
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("requestfailed", lambda r: errors.append(r.url))
            page.goto((ROOT / "index.html").as_uri())
            page.locator("#after").evaluate("img => img.decode()")
            assert page.locator("#after").get_attribute("src").endswith("start.webp")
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
            for i, x in enumerate([-2440, -2000, -1975, -1974]):
                page.locator("#steps button").nth(i).click()
                assert page.locator("#lane").input_value() == str(x)
                assert page.locator("#distance").text_content().startswith(str(-1975 - x) if i < 3 else "Բախում")
            page.locator("#lane").press("ArrowLeft")
            assert page.locator("#distance").text_content().startswith("0 ")
            assert page.evaluate("""() => {
                const slider=document.getElementById('lane');
                for(let x=-2905; x<=-1890; x++){
                  slider.value=x;
                  slider.dispatchEvent(new Event('input'));
                  const pos=document.getElementById('person').transform.baseVal.getItem(0).matrix.e;
                  if(Math.abs(221.5-pos-45-(-1975-x)/10)>.001)return false;
                  if(document.getElementById('distance').textContent.includes('Բախում')!==(x>-1975))return false;
                }
                return true;
            }""")
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            assert count == 128 and not errors, errors
            print(width, count, "WebGL and Canvas views, stance, zoom and reveal OK")
            page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screens", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw:
        verify(pw, args.screens)
