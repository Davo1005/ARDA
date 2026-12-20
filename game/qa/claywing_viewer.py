"""Offline checks for both the eight gallery stops and the full photo archive."""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from claywing_guide import data as route, source

ROOT = Path(__file__).resolve().parents[1] / "verification/arda-worlds/claywing"
STOPS = ("threshold", "north", "arch", "beyond", "path", "yard", "shield", "key")


def verify(pw, screens):
    data = json.loads((ROOT / "views/comparison.json").read_bytes())
    assert (ROOT / "guide.js").read_bytes() == source().encode()
    walk = route()
    photos = set()
    for side, release in data["editions"].items():
        for key, files in release["shots"].items():
            for mode in ("webgl", "canvas"):
                path = ROOT / f"views/{side}/{mode}/{key}.webp"
                assert hashlib.sha256(path.read_bytes()).hexdigest() == files[mode]
                photos.add(path)
    fallback = json.loads((ROOT / "views/fallback/comparison.json").read_bytes())
    for side, release in fallback["editions"].items():
        assert release["mapRevision"] == data["editions"][side]["mapRevision"]
        for key, files in release["shots"].items():
            path = ROOT / f"views/fallback/{side}/webgl/{key}.webp"
            assert hashlib.sha256(path.read_bytes()).hexdigest() == files["webgl"]
            photos.add(path)
    assert len(photos) == 242 and photos == set((ROOT / "views").rglob("*.webp"))
    with pw.chromium.launch(channel="chrome") as browser:
        for width in (1220, 320):
            errors = []
            page = browser.new_page(viewport={"width": width, "height": 860})
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("requestfailed", lambda r: errors.append(r.url))
            page.goto((ROOT / "index.html").as_uri())
            page.locator("#after").evaluate("img => img.decode()")
            assert page.locator("#after").get_attribute("src").endswith("shield-near.webp")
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
            checks = page.evaluate("""() => {
              const slider=document.querySelector('#seek');
              return trace.map((_,i)=>{
                slider.value=i;
                slider.dispatchEvent(new Event('input'));
                const marker=document.querySelector('#pos');
                return [Number(marker.getAttribute('cx')), -Number(marker.getAttribute('cy'))];
              });
            }""")
            assert checks == [[f["x"], f["z"]] for f in walk["trace"]]
            for j, k in enumerate((0, 1, 5, 7, 9, 14, 17, 19)):
                page.locator("#steps button").nth(j).click()
                assert int(page.locator("#seek").input_value()) == walk["stops"][k]
            page.locator("#seek").press("End")
            page.locator("#play").click()
            page.wait_for_function("() => +document.querySelector('#seek').value < 1155")
            page.locator("#play").click()
            assert page.locator("#play").text_content() == "Դիտել"
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            sites = list(fallback["editions"]["after"]["shots"])
            assert len(sites) == 21
            summary = page.evaluate("""async keys=>{
              const get=k=>document.getElementById(k);
              let n=0;
              for(const choice of ['ridge','backup']){
                get(choice).click();
                get('spot').selectedIndex=20;
                for(const k of keys){
                  get('next').click();
                  if(get('spot').value!==k)throw Error(k);
                  for(const [side,id] of [['before','first'],['after','last']]){
                    const img=get(id);
                    await img.decode();
                    const prefix=choice==='ridge'?'views/':'views/fallback/';
                    if(!img.src.endsWith(prefix+side+'/webgl/'+k+'.webp'))throw Error(img.src);
                    if(document.documentElement.scrollWidth>innerWidth)throw Error('overflow');
                    n++;
                  }
                }
              }
              get('prev').click();
              return [n,get('spot').value];
            }""", sites)
            assert summary == [84, sites[-2]]
            assert count == 128 and not errors, errors
            print(width, count, "WebGL and Canvas views, stance, zoom and reveal OK")
            page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screens", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw:
        verify(pw, args.screens)
