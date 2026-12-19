"""Exercise the offline comparison and all Spindle Quay story decisions."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


def check(browser, folder, width):
    errors = []
    page = browser.new_page(viewport={"width": width, "height": 780}, has_touch=width == 320)
    page.context.set_offline(True)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto((folder / "index.html").resolve().as_uri())
    control = page.locator("#canvas")
    control.tap() if width == 320 else control.press("Enter")
    assert control.get_attribute("aria-pressed") == "true"
    page.locator("#answers button").first.click()
    assert page.locator("#route").get_attribute("data-step") == "label"
    page.locator("#reset").click()
    checks = page.evaluate("""async () => {
      const pictures=new Set(), stories=new Set(), edges=new Set();
      function require(ok,note){if(!ok)throw Error(note)}
      function choose(id,key){
        const control=document.getElementById(id);
        control.value=key;
        require(control.value===key,id+" missing "+key);
        control.dispatchEvent(new Event("change"))
      }
      function fit(){
        require(document.documentElement.scrollWidth<=innerWidth,"Horizontal overflow")
      }
      async function picture(id,key){
        const imgs=Array.from(document.querySelectorAll("#"+id+" img"));
        require(imgs.length===2,"Two comparison panes");
        await Promise.all(imgs.map(pic=>pic.decode()));
        for(const img of imgs){
          require(img.naturalWidth===1282 && img.naturalHeight===400,"Comparison size");
          require(img.src.endsWith("/art/"+key)&&img.src===img.parentElement.href,key)
        }
        pictures.add(key);fit()
      }
      for(const mode of ["webgl","canvas"]){
        document.getElementById(mode).click();
        for(const opt of document.querySelectorAll("#site option")){
          choose("site",opt.value);
          await picture("walls",mode+"-"+opt.value+".jpg")
        }
        for(const group of document.querySelectorAll("#pair option")){
          const pair=group.value;
          choose("pair",pair);
          for(const marks of ["ab","ba"])for(const team of ["cyan","amber"]){
            choose("marks",marks);
            document.getElementById(team).click();
            const who=team==="cyan"?pair.slice(0,2):pair.slice(2);
            const count=document.querySelectorAll("#ticks button").length;
            for(let i=0;i<count;i++){
              const button=document.querySelectorAll("#ticks button")[i],t=button.firstChild.textContent;
              button.click();
              const key=[marks,pair,who,"aim",t].join("-");
              const label=document.getElementById("state").textContent;
              require(label.includes("Tick "+t)&&label.includes(data.shots[key].pulse?"Clear":"Block"),label);
              await picture("shot",mode+"-"+key+".jpg")
            }
          }
        }
      }
      document.getElementById("detail").click();
      require(document.querySelector("#shot.zoom"),"Centre zoom");
      const steps=new Map(data.steps.map(row=>[row[0],row]));
      for(const size of ["320","1120"]){
        choose("size",size);
        const queue=[["load",[]]],seen=new Set();
        for(const [id,path] of queue){
          if(seen.has(id))continue;
          seen.add(id);
          for(const index of [0,1]){
            document.getElementById("reset").click();
            const select=i=>document.querySelectorAll("#answers button")[i];
            for(const i of path)select(i).click();
            const [label,next]=steps.get(id)[3+index];
            require(select(index).textContent===label,label);
            select(index).click();
            const shot=document.getElementById("still"),file=next+"-"+size+".jpg";
            await shot.decode();
            require(shot.src.endsWith("/story/"+file)&&shot.naturalWidth===Number(size),file);
            require(document.getElementById("route").dataset.step===next,next);
            fit();stories.add(file);edges.add(id+"-"+index);queue.push([next,[...path,index]])
          }
        }
      }
      return {pictures:[...pictures],screenshots:stories.size,choices:edges.size}
    }""")
    assert set(checks["pictures"]) == set(json.loads((folder/"art/tidemark.json").read_bytes())["photos"])
    assert len(checks["pictures"]) == 146 and checks["screenshots"] == checks["choices"] == 32
    assert not errors, errors
    page.close()
    return dict(width=width, comparisons=len(checks["pictures"]), screenshots=checks["screenshots"],
                choices=checks["choices"], errors=errors)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        results = [check(browser, args.folder, w) for w in (320, 1120)]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(results, indent=2)+"\n").encode())
    print(results)
