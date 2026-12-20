"""Check the offline comparison, both ends of each sightline and every world link."""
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
      let cardsChecked=0,images=0,crops=0,opposites=0,links=0;
      const readPair=async ()=>{
        await verify("picture");size();
        const k=key();
        if(!$("picture").src.endsWith(k+".jpg"))throw Error(k);
        if(/undefined|NaN/.test($("reading").textContent))throw Error("metric");
      };
      for(const [i,b] of [...$("locators").children].entries()){
        b.click();
        for(const side of [2,3]){
          await verify("old");await verify("new");size();
          if(!$("new").src.endsWith(cards[i][side]+".jpg"))throw Error("turn");
          if($("original").href!==$("new").src)throw Error("source");
          for(const v of [0,26,100]){
            $("split").value=v;$("split").dispatchEvent(new Event("input"));
            if($("cut").style.getPropertyValue("--stop")!==v+"%")throw Error("slider");
          }
          cardsChecked++;$("flip").click();
        }
      }
      for(const mode of ["WebGL","Canvas"]){
        choose("mode",mode);
        for(const b of document.querySelectorAll("[data-key]")){
          b.click();await readPair();
          if(key()!==b.dataset.key)throw Error("shortcut");
        }
        for(const b of document.querySelectorAll("[data-t]")){
          b.click();await readPair();
          if(pairs[key()].tick!==+b.dataset.t||pairs[key()].pulse!==(b.dataset.t==="389"))throw Error("opening");
        }
        for(const k of names){
          choose("views",k);await readPair();images++;
          if(!$("swap").hidden){
            $("swap").click();await readPair();const other=key();
            if(k===other||pairs[k].tick!==pairs[other].tick)throw Error("other end");
            $("swap").click();if(key()!==k)throw Error("return");
            opposites++;
          }
          if(!$("zoom").hidden){
            $("zoom").click();await readPair();
            if(!$("picture").src.includes("crop-"))throw Error(k);
            $("zoom").click();crops++;
          }
        }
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
      return {cardsChecked,images,crops,opposites,links};
    }""")
    assert result==dict(cardsChecked=12,images=124,crops=80,opposites=80,links=48) and not errors,(result,errors)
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
