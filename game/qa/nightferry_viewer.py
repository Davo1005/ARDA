"""Offline checks for both the eight gallery stops and the full photo archive."""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from nightferry_views import DETAIL as STOPS

ROOT = Path(__file__).resolve().parents[1] / "verification/arda-worlds/nightferry"


def verify(pw, screens):
    data = json.loads((ROOT / "views/comparison.json").read_bytes())
    evidence = json.loads((ROOT / "look/manifest.json").read_bytes())
    photos = set()
    for side, release in data["editions"].items():
        for key, files in release["shots"].items():
            for mode in ("webgl", "canvas"):
                path = ROOT / f"views/{side}/{mode}/{key}.webp"
                assert hashlib.sha256(path.read_bytes()).hexdigest() == files[mode]
                photos.add(path)
    assert len(photos) == 244 and photos == set((ROOT / "views").rglob("*.webp"))
    assert len(evidence)==4
    for name, digest in evidence.items():
        assert hashlib.sha256((ROOT/"look"/name).read_bytes()).hexdigest()==digest
    with pw.chromium.launch(channel="chrome") as browser:
        for width in (1220, 320):
            errors = []
            page = browser.new_page(viewport={"width": width, "height": 860})
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("requestfailed", lambda r: errors.append(r.url))
            page.goto((ROOT / "index.html").as_uri())
            page.locator("#after").evaluate("img => img.decode()")
            assert page.locator("#after").get_attribute("src").endswith("harbour.webp")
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
            for i, side in enumerate(("crew","machine")):
                fig = page.locator(".pair figure").nth(i)
                picture = fig.locator("img")
                rect = fig.locator("i")
                original = rect.get_attribute("style")
                picture.evaluate("img=>img.decode()")
                # Offline file URLs have opaque origins. Inspect the visible crop.
                crop = fig.locator("canvas")
                initial = crop.screenshot()
                picture.click(position={"x": 1, "y": 1})
                assert original != rect.get_attribute("style")
                assert crop.screenshot() != initial
                moved = rect.get_attribute("style")
                picture.press("ArrowRight")
                assert moved != rect.get_attribute("style")
                for j, stage in enumerate(("before","after")):
                    fig.locator(".bar button").nth(j).click()
                    picture.evaluate("img=>img.decode()")
                    assert picture.get_attribute("src")==f"look/{side}-{stage}.webp"
                    assert picture.evaluate("img=>img.naturalWidth===960&&img.naturalHeight===540")
                fig.locator(".locate").click()
                assert rect.get_attribute("style")==original
                assert crop.screenshot() == initial
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            assert count == 128 and not errors, errors
            print(width, count, "WebGL and Canvas views, stance, zoom, reveal and both movable atlas crops OK")
            page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screens", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw:
        verify(pw, args.screens)
