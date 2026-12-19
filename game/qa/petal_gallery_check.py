"""Exercise the offline Petal photographs and native timing tables in Chrome."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


def validate(browser, folder, width):
    page = browser.new_page(viewport={"width": width, "height": 830})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.context.set_offline(True)
    page.goto((folder / "index.html").resolve().as_uri())
    result = page.evaluate("""async () => {
      const set = (id, val) => {
        const el = document.getElementById(id);
        el.value=val;
        el.dispatchEvent(new Event("change"));
      };
      const assert = (ok, why) => { if(!ok) throw Error(why); };
      const fits = () => assert(document.documentElement.scrollWidth<=innerWidth, 'horizontal overflow');
      let pairs=0, starts=0, late=0, timed=0, shots=0;
      const files=new Set();
      for(const engine of ["WebGL","Canvas"]){
        set("engine",engine);
        for(const option of [...$("pose").options]){
          set("pose",option.value);
          await Promise.all([$("prior").decode(),$("new").decode()]);
          assert($("new").naturalWidth===1282 && $("new").naturalHeight===400, 'pair dimensions');
          assert($("new").src=== $("prior").src && $("new").src.endsWith(engine.toLowerCase()+'-'+option.value+'.jpg'), 'photo');
          files.add($("new").src);
          const [code, run, seat, mode, t] = option.value.split("-");
          if(t){
            const clear = run==="c6a7" ? (+t>=280 && +t<=285) || +t===1006 :
              +t >= (mode==="held"?954:run==="c6a4"?953:code==="ab"?950:941);
            await $("preview").decode();
            assert($("preview").src===$("new").src,'pair');
            assert($("state").dataset.open===String(clear) &&
              $("tick").querySelector('[aria-pressed="true"]').textContent.startsWith(t), 'contact');
            assert($("route").value===code && $("seat").value===(seat.startsWith("c")?"cyan":"amber") && $("run").value===run && $("motion").value===mode && $("caption").textContent.includes("mm."), 'selectors');
            timed++;
          }
          pairs++;
          fits();
        }
      }
      $("was").click();
      assert($("split").value==="100" && $("right").hidden,'before');
      $("now").click();
      assert($("split").value==="0" && $("left").hidden,'after');
      assert(files.size===184,'missing photograph');
      set("run","c6a6");set("seat","amber");set("route","ab");set("motion","aim");$("tick").children[0].click();
      assert($("pose").value==="ab-c6a6-a6-aim-949","photo sync");
      $("tick").children[1].click();assert($("pose").value==="ab-c6a6-a6-aim-950","next tick");
      $("next").click();$("prev").click();assert($("pose").value==="ab-c6a6-a6-aim-950","previous");
      set("route","ba");$("tick").children[1].click();
      assert($("pose").value==="ba-c6a6-a6-aim-941" && $("state").dataset.open==="true","swap");
      set("motion","held");$("tick").children[1].click();
      assert($("pose").value==="ba-c6a6-a6-held-954" && $("state").dataset.open==="true","held");
      set("run","c6a4");$("tick").children[1].click();
      assert($("state").dataset.open==="false","held at 953");
      set("motion","aim");assert($("state").dataset.open==="true","moving at 953");
      set("run","c6a7");$("tick").children[1].click();
      assert($("pose").value==="ba-c6a7-a7-aim-280" && $("motion").disabled,"sliver");
      for(const [key,t] of [["a6-ab",950],["a6-ba",941],["a4-ab",953],["a4-ba",953]]){
        set("arrival",key);
        for(const [id,mode] of [["moving","aim"],["frozen","parked"]]){
          await $(id).decode();
          assert($(id).naturalWidth===640 && $(id).src.endsWith("after-c6-"+key+"-c6-"+mode+"-"+t+".png"),id);
        }
        assert($("holdTime").textContent.startsWith("Tick "+t),"same tick");
        fits();
      }
      for(const width of [320,1120]){
        set("size",width);
        const choose=async(index,step)=>{
          $("answers").children[index].click();
          await $("trial").decode();
          assert($("trial").src.endsWith(step+"-"+width+".jpg") && $("trial").naturalWidth===width,step);
          fits();
        };
        for (const [i,s] of [[0,"trace"],[1,"spike"],[1,"portal"],[0,"one"],[1,"trace"],
                              [0,"portal"],[1,"gauges"],[0,"panel"],[1,"red"],[0,"panel"],
                              [0,"hand"],[0,"wheel"],[0,"pair"],[0,"wheel"],[1,"stay"],
                              [0,"wing"],[1,"stay"],[0,"wing"],[0,"spike"]]) await choose(i,s);
        $("restart").click();
        assert($("answers").children[0].textContent==="Wall","restart");
      }
      for(const option of [...$("world").options]){
        set("world",option.value);
        for(const mark of ["A","B"]){
          set("marks",mark);
          await $("pair").decode();
          assert($("pair").naturalWidth>0,'crossing image');
          shots++;
          const buttons=[...$("grid").querySelectorAll("button")];
          assert(buttons.length===64,'assignment count');
          starts+=buttons.length;
          late+=buttons.filter(e=>e.classList.contains("late")).length;
          for(const index of [0,55,63]){
            buttons[index].click();
            assert($("race").textContent===buttons[index].getAttribute("aria-label"),"times");
          }
          if(option.value==="cloudbell-conservatory"){
            assert(buttons[45].textContent===(mark==="A"?"950":"941") && buttons[45].getAttribute("aria-label").includes("885"),"C6/A6");
            assert(buttons[43].textContent==="953" && buttons[46].textContent==="280","C6/A4 and C6/A7");
          }
          if(option.value==="rain-gardens")
            assert(buttons[62].textContent===(mark==="A"?"424":"270"),"C8/A7");
          if(option.value==="stockholm"){
            assert(buttons[55].textContent==="321" && buttons[55].getAttribute("aria-label").includes("187"),"C7/A8");
          }
          $("reverse").click();fits();
        }
      }
      assert(timed===160 && starts===3072 && late===186 && shots===48,"incomplete gallery");
      return {width:innerWidth,pairs,timed,starts,late,shots};
    }""")
    assert not errors, errors
    page.close()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        results = [validate(browser, args.folder, width) for width in (320, 1120)]
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes((json.dumps(results, indent=2) + "\n").encode())
    print(results)


if __name__ == "__main__":
    main()
