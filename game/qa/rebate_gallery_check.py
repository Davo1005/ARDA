"""Verify the offline Spindle Quay shutter comparator at keyboard and touch widths."""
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
    assert page.locator("#state").inner_text() == "Tick 97 · Clear centre shot"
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
        for(const run of ["ab-c5a5","ba-c5a5","ab-c1a6","ba-c1a6","ab-c6a3","ba-c6a3"]){
          select("run",run);
          for(const side of ["amber","cyan"]){
            select("seat",side);
            const seat=side==="amber"?run.slice(5,7):run.slice(3,5);
            const buttons=[...document.querySelectorAll("#ticks button, #later button")];
            demand(buttons.length===({c5a5:5,c1a6:7,c6a3:3})[run.slice(3)],"trial count");
            for(const button of buttons){
              button.click();
              const tick=Number(button.value),key=run+"-"+seat+"-aim-"+tick,file=base+key+".jpg";
              const visible=![95,96,548,561,562,563,564,565].includes(tick);
              demand(button.getAttribute("aria-pressed")==="true","unselected "+file);
              demand($("state").textContent==="Tick "+tick+" · "+(visible?"Clear centre shot":"Centre shot blocked"),"pulse "+file);
              const stats=data.pixels[renderer][key], counts=[...$("shot").querySelectorAll("strong")];
              demand(counts[0].textContent===stats.before+" px" && counts[1].textContent===stats.after+" px","count");
              if(tick===97) demand(stats.after===stats.withoutShutter && stats.after>0,"first clear");
              if(tick===97 && seat==="a5") demand(stats.before===0,"old shutter");
              $("full").click();
              await checkPair("shot",file);
              $("crop").click();
              await checkPair("shot",file,run.endsWith("c5a5")?"crop-"+file:file);
            }
          }
        }
        select("render",renderer);
        for(const opt of $("site").options){
          select("site",opt.value);
          await checkPair("walls",base+opt.value+".jpg");
        }
        $("next").click();
        demand($("site").value==="street","wrap");
        $("prev").click();
        demand($("site").value==="quay-hall","reverse");
      }
      demand(photos.size===144 && crops.size===40,"coverage");
      for(const mode of ["640-off","360-off","360-on"]){
        select("sampling",mode);
        for(const mark of ["ab","ba"]){
          select("marks",mark);
          for(const seat of ["a5","c5"]){
            $(seat).click();
            const table=data.body[mode]["c5-a5-"+mark+"/"+seat+"/aim"];
            for(let i=0;i<11;i++){
              $("scrub").value=92+i;
              $("scrub").dispatchEvent(new Event("input"));
              demand($("bars").children[i].classList.contains("active"),"tick");
              demand($("read").textContent==="Tick "+(92+i)+" · Before "+table.before[i]+" px · After "+table.after[i]+" px","body chart");
              if(i===5 && seat==="a5") demand(table.before[i]===0&&table.after[i]>0,"first edge")
            }
          }
        }
      }
      return {width:innerWidth, pairs:photos.size, crops:crops.size, chartTicks:132}
    }""")
    cells = page.evaluate("""() => [...document.querySelectorAll('#body-cells rect')].map(cell => [
      (cell.x.baseVal.value - 0.5) / 16 + 306,
      (cell.y.baseVal.value - 0.5) / 16 + 176,
      Math.round(Number(cell.getAttribute('opacity')) * 255)
    ])""")
    episode = json.loads((folder / "motion/episode.json").read_bytes())
    assert len(cells) == 12 and cells == episode["c5-a5-ab/a5/aim/97"]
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
