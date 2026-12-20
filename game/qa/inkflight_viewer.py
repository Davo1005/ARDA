"""Offline hashes, controls, crop positions and narrow-screen checks for the printer's gallery."""
import argparse
from pathlib import Path
import json

from playwright.sync_api import sync_playwright

from inkflight_views import cameras, sha, STOPS

ROOT=Path(__file__).resolve().parents[1]/"verification/arda-worlds/inkflight"


def check_photos():
    plates=json.loads((ROOT/"plates/plates.json").read_bytes())
    views=json.loads((ROOT/"views/comparison.json").read_bytes())
    photos=set()

    def check(path,digest):
        assert sha(path.read_bytes())==digest,path
        photos.add(path)

    for side,data in views["editions"].items():
        assert plates[side]["revision"]==data["mapRevision"]
        for key,picture in plates[side]["shots"].items():
            check(ROOT/f"plates/{side}/{key}.webp",picture["sha256"])
        assert data["shots"].keys()==cameras().keys()
        for key,frame in data["shots"].items():
            for mode in ("webgl","canvas"):
                check(ROOT/f"views/{side}/{mode}/{key}.webp",frame[mode])
    assert len(photos)==256 and photos==set(ROOT.rglob("*.webp"))


def inspect(browser,width,output):
    errors=[]
    page=browser.new_page(viewport={"width":width,"height":850},has_touch=width==320)
    page.on("pageerror",lambda error:errors.append(str(error)))
    page.on("requestfailed",lambda request:errors.append(request.url))
    page.goto((ROOT/"index.html").as_uri())
    page.evaluate("Promise.all([...document.images].map(img=>img.decode()))")
    if output:
        output.mkdir(exist_ok=True,parents=True)
        page.screenshot(path=output/f"{width}.png",full_page=True)
    assert page.locator("#number").inner_text()=="ԹԵՐԹ 03 / 05"
    assert page.locator("#view").get_attribute("src").endswith("/after/webgl/table.webp")
    page.locator("#old").click()
    assert page.locator("#reveal").input_value()=="0"
    page.locator("#reveal").press("ArrowRight")
    assert page.locator("#rule").is_visible()
    page.locator("#new").click()
    assert not page.locator("#rule").is_visible()
    titles=set()
    for n in range(5):
        target=page.locator("#proofs button").nth(n)
        target.tap() if width==320 else target.click()
        titles.add(page.locator("#storyName").inner_text())
        assert page.locator("#number").inner_text()==f"ԹԵՐԹ {n+1:02} / 05"
        assert target.get_attribute("aria-pressed")=="true"
    assert len(titles)==5
    total=page.evaluate("""async keys=>{
      const image=document.getElementById("view");
      let frames=0;
      for(const [i,k] of keys.entries()){
        document.querySelectorAll("nav button")[i].click();
        for(let mask=0;mask<16;mask++){
          for(const [j,id] of ["posture","zoom","renderer","edition"].entries()){
            document.getElementById(id).children[(mask>>j)&1].click();
          }
          await image.decode();
          const expected=["views",mask&8?"after":"before",mask&4?"canvas":"webgl",
            k+["","-low","-close","-near"][mask&3]+".webp"].join("/");
          if(image.getAttribute("src")!==expected||image.naturalWidth!==640||image.naturalHeight!==360)
            throw Error(expected);
          if(document.documentElement.scrollWidth>innerWidth)throw Error("overflow");
          frames++;
        }
      }
      return frames;
    }""",list(STOPS))
    assert total==128 and not errors,errors
    page.close()
    print(width,"px, 5 chapters and",total,"frames checked")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screens",type=Path)
    args=parser.parse_args()
    check_photos()
    with sync_playwright() as pw,pw.chromium.launch(channel="chrome") as browser:
        for width in (1220,320):
            inspect(browser,width,args.screens)
