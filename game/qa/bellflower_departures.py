"""Check all 24 Explore story entry buttons and restore each origin on one live client."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import expect,sync_playwright


def inspect(browser,url,archive):
    page=browser.new_page(viewport=dict(width=1120,height=790),reduced_motion="reduce")
    names={w["key"]:w["name"] for w in page.request.get(url.rstrip("/")+"/api/worlds").json()["worlds"]}
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto(url.rstrip("/")+"/?world=depot",wait_until="domcontentloaded")
    page.locator("#arda-intro-skip").press("Enter")
    page.evaluate("""async()=>{
      const {ArenaView}=await import('/arena.js');
      const render=ArenaView.prototype.render;
      ArenaView.prototype.render=function(p,...args){
        const result=render.call(this,p,...args);
        if(this.canvas.id==="inspect-view")
          window.livePose={world:this.world,x:p.x,y:p.y,z:p.z,yaw:p.yaw,zoom:this.exploreMagnified};
        return result;
      };
    }""")
    starts={r["key"]:r["start"] for r in json.loads((archive/"tours.json").read_bytes())["results"]}
    stops=json.loads((archive/"crossings.json").read_bytes())["sectors"]
    rows=[]
    assert len(starts)==len(stops)==24
    for row in stops:
        key=row["key"]
        page.locator("#world").select_option(key)
        page.locator("#inspect-lobby").press("Enter")
        page.wait_for_function("key=>window.livePose?.world===key && !document.querySelector('#inspect-postcard').disabled",arg=key)
        expect(page.locator("#inspect-title")).to_have_text("Explore "+names[key])
        pose=page.evaluate("livePose")
        start=page.locator("#inspect-story")
        expect(start).to_have_text(starts[key])
        expect(start).to_be_in_viewport()
        start.press("Enter")
        expect(page.locator("#inspect-title")).to_have_text("Explore "+row["name"])
        back=page.locator("#inspect-frontline")
        expect(back).to_have_text("Return to start")
        clue=page.locator("#inspect-arrival-text")
        expect(clue).to_be_visible()
        text=clue.inner_text()
        assert text.strip()
        back.press("Enter")
        expect(page.locator("#inspect-title")).to_have_text("Explore "+names[key])
        expect(start).to_have_text(starts[key])
        page.wait_for_function("o=>Object.keys(o).every(k=>o[k]===livePose[k])",arg=pose)
        rows.append(dict(key=key,name=row["name"],action=starts[key],clue=text,restored=pose))
        page.locator("#inspect-close").press("Enter")
    assert not errors,errors
    page.close()
    return rows


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("archive",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    with sync_playwright() as pw,pw.chromium.launch(channel="chrome")as browser:
        rows=inspect(browser,args.url,args.archive)
    args.output.write_bytes((json.dumps(rows,ensure_ascii=False,indent=2)+"\n").encode())
    print(len(rows),"live stories entered and returned to the original view")
