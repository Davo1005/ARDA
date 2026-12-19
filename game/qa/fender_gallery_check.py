"""Verify the offline Spindle Quay guard and shot profiles at keyboard and touch widths."""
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
    assert page.locator("#state").inner_text() == "Tick 563 · Centre shot blocked"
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
              demand(stats.before===stats.withoutFender && (tick>=560 || stats.before===stats.after),"rival control");
              if(tick===97 && seat==="a5") demand(stats.after>0,"shutter restored");
              $("full").click();
              await checkPair("shot",file);
              $("crop").click();
              await checkPair("shot",file,run.endsWith("c1a6")?"crop-"+file:file);
            }
          }
        }
        select("render",renderer);
        for(const opt of $("site").options){
          select("site",opt.value);
          await checkPair("walls",base+opt.value+".jpg");
        }
        $("next").click();
        demand($("site").value==="corner","wrap");
        $("prev").click();
        demand($("site").value==="carrier","reverse");
      }
      demand(photos.size===144 && crops.size===56,"coverage");
      for(const side of ["amber","cyan"]){
        select("seat",side);
        for(const ray of data.rays){
          const tick=ray.tick;
          $("scrub").value=tick;
          $("scrub").dispatchEvent(new Event("input"));
          demand($("clearance").textContent===(ray.gap<0?"−":"+")+Math.abs(ray.gap).toFixed(2)+" mm","gap");
          demand($("depth").textContent===ray.chord.toFixed(2)+" mm","chord");
          $("photo").click();
          demand($("run").value.endsWith("c1a6") && $("state").textContent.startsWith("Tick "+tick),"jump");
          const k=$("run").value+"-"+(side==="amber"?"a6":"c1")+"-aim-"+tick;
          const hit=data.shots[k].guardHit;
          demand(!!hit===(ray.chord>0),"impact");
          demand(($("hit").getAttribute("visibility")==="visible")===!!hit,"marker");
          if(hit){
            demand(Math.abs(+$("hit").getAttribute("cx")-(170+3000*(hit[0]-10.8)))<.001,"x");
            demand(Math.abs(+$("hit").getAttribute("cy")-(188-3000*(hit[2]+2.05)))<.001,"z")
          }
        }
        $("earlier").click();demand($("scrub").value==="565","previous");
        $("laterTick").click();demand($("scrub").value==="566","next")
      }
      const poses=[...document.querySelectorAll("#poses button[value]")];
      demand(poses.length===4,"cover samples");
      for(const b of poses){
        b.click();
        $("closeup").click();
        const row=data.side[b.value];
        for(const [i,pic] of [...$("cover").querySelectorAll("img")].entries()){
          await pic.decode();
          demand(pic.naturalWidth===640&&pic.naturalHeight===360,"motion size");
          demand(pic.src.endsWith("/motion/"+row.files[i?"after":"before"]),"motion picture")
        }
        demand(document.documentElement.scrollWidth<=innerWidth,"cover overflow")
      }
      return {width:innerWidth,pairs:photos.size,crops:crops.size,shotPaths:14,coverPairs:poses.length}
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
