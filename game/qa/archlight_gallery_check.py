"""Verify the offline Frostwheel doorway comparator at keyboard and touch widths."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


def check(browser, folder, width):
    errors = []
    context = browser.new_context(viewport={"width": width, "height": 810}, has_touch=width == 320)
    context.set_offline(True)
    page = context.new_page()
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto((folder / "index.html").resolve().as_uri())
    assert page.locator("#state").inner_text() == "Tick 342 · Clear centre shot"
    if width == 320:
        page.locator("#full").tap()
        page.locator("#crop").tap()
    else:
        page.locator("#full").press("Enter")
        page.locator("#crop").press("Enter")
    evidence = page.evaluate("""async () => {
      const demand=(ok,label)=>{if(!ok)throw Error(label)};
      const select=(id,value)=>{
        $(id).value=value;
        $(id).dispatchEvent(new Event("change"));
      };
      const photos=new Set(), crops=new Set();
      const checkPair=async (id,file,source=file)=>{
        const imgs=[...$(id).querySelectorAll("img")];
        demand(imgs.length===2,"pair count");
        for(const img of imgs){
          await img.decode();
          demand(img.naturalWidth===1282 && img.naturalHeight===400,"size "+file);
          demand(img.src.endsWith("/art/"+source),"image "+source);
          demand(img.parentNode.href.endsWith("/art/"+file),"link "+file);
        }
        demand(document.documentElement.scrollWidth<=innerWidth,"overflow "+source);
        photos.add(file);
        if(file!==source)crops.add(source);
      };
      for(const renderer of ["WebGL","Canvas"]){
        const base=renderer.toLowerCase()+"-";
        select("engine",renderer);
        for(const run of ["ba-c7a2","ab-c7a2","ba-c8a2"]){
          select("run",run);
          for(const side of ["amber","cyan"]){
            select("seat",side);
            const seat=side==="amber"?"a2":run.slice(3,5);
            const buttons=[...document.querySelectorAll("#ticks button, #later button")];
            demand(buttons.length===({"ba-c7a2":14,"ab-c7a2":6,"ba-c8a2":3})[run],"trial count");
            for(const button of buttons){
              button.click();
              const tick=Number(button.value),key=run+"-"+seat+"-aim-"+tick,file=base+key+".jpg";
              const visible=![341,382,435,493,510,536,604].includes(tick);
              demand(button.getAttribute("aria-pressed")==="true","unselected "+file);
              demand($("state").textContent==="Tick "+tick+" · "+(visible?"Clear centre shot":"Centre shot blocked"),"pulse "+file);
              const stats=data.pixels[renderer][key], counts=[...$("shot").querySelectorAll("strong")];
              demand(counts[0].textContent===stats.before+" px" && counts[1].textContent===stats.after+" px","count");
              if(tick===342) demand(stats.after===stats.withoutJambs && stats.after>0,"first clear");
              $("full").click();
              await checkPair("shot",file);
              $("crop").click();
              await checkPair("shot",file,[341,342,349,350].includes(tick)?"crop-"+file:file);
            }
          }
        }
        select("render",renderer);
        for(const opt of $("site").options){
          select("site",opt.value);
          await checkPair("walls",base+opt.value+".jpg");
        }
        $("next").click();
        demand($("site").value==="court","wrap");
        $("prev").click();
        demand($("site").value==="street-hall","reverse");
      }
      for(const [seat,expected] of [["a2",[0,78]],["c7",[18,109]]]){
        $(seat).click();
        for(let tick=339;tick<=354;tick++){
          $("scrub").value=tick;
          $("scrub").dispatchEvent(new Event("input"));
          demand($("bars").children[tick-339].classList.contains("active"),"time");
          if(tick===342)demand($("read").textContent.endsWith(
              "Before "+expected[0]+" px · After "+expected[1]+" px"),"body");
          demand(document.documentElement.scrollWidth<=innerWidth,"trace");
        }
      }
      demand(photos.size===116 && crops.size===16,"coverage");
      return {width:innerWidth, pairs:photos.size, crops:crops.size}
    }""")
    assert not errors, errors
    context.close()
    return evidence


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        receipts = [check(browser, args.folder, width) for width in (320, 1120)]
    if args.output:
        args.output.write_bytes((json.dumps(receipts, indent=2) + "\n").encode())
    print(receipts)
