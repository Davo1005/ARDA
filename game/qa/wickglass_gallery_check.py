"""Check the offline comparison, the playable route and every lamp link."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright


def check(browser,root,width):
    page=browser.new_page(viewport=dict(width=width,height=856),has_touch=width==320,
                          reduced_motion="reduce")
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto((root/"index.html").resolve().as_uri())
    result=page.evaluate("""async ()=>{
      const verify=async id=>{await $(id).decode();if(!$(id).naturalWidth)throw Error(id)};
      const choose=(id,item)=>{$(id).value=item;$(id).dispatchEvent(new Event("change"))};
      const size=()=>{if(document.documentElement.scrollWidth>innerWidth)throw Error("Overflow")};
      let choices=0,images=0,crops=0,signals=0,links=0;
      for(const [i,p] of story.entries()){
        turn(i);await verify("frame");size();
        for(const id of ["desktop","mobile"]){
          const img=new Image();
          img.src=$(id).href;
          await img.decode();
        }
        for(const [k,button] of ["left","right"].entries()){
          turn(i);
          if($(button).textContent!==p.choices[k].label)throw Error(button);
          $(button).click();
          if($("clue").textContent!==story[p.choices[k].step].text)throw Error("story destination");
          choices++;
        }
      }
      $("reset").click();
      if($("name").textContent!==story[0].name)throw Error("reset");
      for(const mode of ["WebGL","Canvas"]){
        choose("engine",mode);
        $("short").click();
        if(+$("slider").value!==0)throw Error("rewind");
        $("full").click();
        if(+$("slider").value!==32)throw Error("point");
        for(let v=0;v<33;v++){
          $("slider").value=v;
          $("slider").dispatchEvent(new Event("input"));
          await verify("lamp");
          signals++;
        }
        choose("mode",mode);
        for(const b of document.querySelectorAll("[data-view]")){
          b.click();await verify("picture");
          if(!$("picture").src.endsWith(b.dataset.view+".jpg"))throw Error(b.dataset.view);
        }
        for(const k of names){
          choose("views",k);
          await verify("picture");size();
          images++;
          if($("reading").textContent.match(/undefined|NaN/))throw Error(k);
          if(k.endsWith("c8a6-c8-aim-28-parked")&&!$("reading").textContent.startsWith("Open"))throw Error(k);
          if(!$("zoom").hidden){
            $("zoom").click();await verify("picture");
            if(!$("picture").src.includes("crop-"))throw Error(k);
            $("zoom").click();crops++;
          }
        }
      }
      if($("experiments").children.length!==5)throw Error("controls");
      for(const button of $("experiments").children){
        button.click();await verify("testShot");size();
        if(button.getAttribute("aria-pressed")!=="true")throw Error("selection");
      }
      for(const [i,b] of Array.from($("stops").children).entries()){
        b.click();
        const w=worlds[i];
        if($("town").textContent!==w.name||new URL($("play").href).searchParams.get("world")!==w.key)
          throw Error(w.name);
        for(const item of w.ways){
          await verify("bridge");size();
          if(!$("bridge").src.endsWith(item.photo))throw Error(w.name);
          links++;$("reverse").click();
        }
      }
      return {choices,images,crops,signals,links};
    }""")
    assert result==dict(choices=22,images=220,crops=100,signals=66,links=48) and not errors,(result,errors)
    for url in page.locator("a[href]").evaluate_all("a=>a.map(x=>x.getAttribute('href'))"):
        if url.startswith(("http:","#")):
            continue
        assert (root/url).is_file(),url
    page.close()
    return dict(width=width,**result)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    with sync_playwright() as pw,pw.chromium.launch(channel="chrome") as browser:
        reports=[check(browser,args.archive,width) for width in (320,1120)]
    args.output.write_bytes((json.dumps(reports,indent=2)+"\n").encode())
    print(reports)
