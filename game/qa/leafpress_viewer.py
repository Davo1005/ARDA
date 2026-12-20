"""Check the interactive turn, paired walk plates and journal links without a server."""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1] / "verification/arda-worlds/leafpress"


def verify_photos():
    ring = json.loads((ROOT / "turn/ring.json").read_bytes())
    views = json.loads((ROOT / "views/comparison.json").read_bytes())
    assert ring["before"]["views"] == ring["after"]["views"]
    assert views["editions"]["before"]["geometry"] == views["editions"]["after"]["geometry"]
    photos = set()

    def check(name, expected):
        path = ROOT / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, name
        photos.add(path)

    for side in ("before", "after"):
        assert ring[side]["version"] == views["editions"][side]["mapRevision"]
        for key, item in ring[side]["views"].items():
            check(f"turn/{side}/{key}.webp", item["sha256"])
        for key, item in views["editions"][side]["shots"].items():
            for mode in ("webgl", "canvas"):
                check(f"views/{side}/{mode}/{key}.webp", item[mode])
                assert views["changes"][mode][key]["pixels"] == 0
    assert len(photos) == 304 and photos == set(ROOT.rglob("*.webp"))


def check(browser, width, output):
    errors = []
    page = browser.new_page(viewport={"width":width,"height":820}, has_touch=width==320)
    page.on("pageerror",lambda err: errors.append(str(err)))
    page.on("requestfailed",lambda request: errors.append(request.url))
    page.goto((ROOT / "index.html").as_uri())
    page.evaluate("Promise.all([...document.images].map(x=>x.decode()))")
    if output:
        output.mkdir(exist_ok=True,parents=True)
        page.screenshot(path=output / f"{width}.png",full_page=True)
    assert page.locator("#angle").inner_text() == "0°"
    page.locator("#prev").click()
    assert page.locator("#angle").inner_text() == "345°"
    page.locator("#next").click()
    page.locator("input").press("ArrowRight")
    assert page.locator("#angle").inner_text() == "15°"
    for index in range(4):
        target = page.locator("#pins button").nth(index)
        target.tap() if width==320 else target.click()
        assert page.locator("#angle").inner_text() == str(90*index)+"°"
    scene = page.locator("#scene")
    scene.scroll_into_view_if_needed()
    box = scene.bounding_box()
    y = box["y"]+box["height"]/2
    page.mouse.move(box["x"]+box["width"]*.7,y)
    page.mouse.down()
    page.mouse.move(box["x"]+box["width"]*.48,y,steps=4)
    page.mouse.up()
    assert page.locator("#angle").inner_text() == "300°"
    count = page.evaluate("""async ()=>{
      const el=id=>document.getElementById(id), slider=document.querySelector('input');
      let n=0;
      async function verify(id,path){
        const img=el(id);
        await img.decode();
        if(img.getAttribute("src")!==path||img.naturalWidth!==640||img.naturalHeight!==360)throw Error(path);
        if(document.documentElement.scrollWidth>innerWidth)throw Error("overflow");
        n++;
      }
      for(const [i,side] of ['before','after'].entries()){
        el('edition').children[i].click();
        for(let j=0;j<24;j++){
          slider.value=j;
          slider.dispatchEvent(new Event('input'));
          await verify('scene','turn/'+side+'/'+String(j).padStart(2,'0')+'.webp');
        }
        for(const [m,mode] of ['webgl','canvas'].entries()){
          el('mode').children[m].click();
          for(const [k,key] of ['bench','entry','north','pots'].entries()){
            el('places').children[k].click();
            await verify('stop','views/'+side+'/'+mode+'/'+key+'.webp');
          }
        }
      }
      return n;
    }""")
    assert count == 64 and not errors,errors
    page.close()
    print(width,count,"views, two directions, drag, presets, keyboard and route controls OK")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screens",type=Path)
    args=parser.parse_args()
    verify_photos()
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        for width in (1220,320):
            check(browser,width,args.screens)
