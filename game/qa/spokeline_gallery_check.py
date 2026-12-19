"""Exercise the offline Spokeline photographs and native timing tables in Chrome."""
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
            const clear = [511,535,605,342,381,436,513,514,494,495].includes(+t);
            await $("preview").decode();
            assert($("preview").src===$("new").src,'pair');
            assert($("state").dataset.open===String(clear) &&
              $("tick").querySelector('[aria-pressed="true"]').textContent.startsWith(t), 'contact');
            assert($("route").value===code && $("seat").value===(seat.startsWith("c")?"cyan":"amber") && $("run").value===run && $("route").disabled===(run!=="c7a2") && /[-0-9]+[.][0-9]{4} mm/.test($("caption").textContent), "selectors "+option.value);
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
      assert(files.size===96,'missing photograph');
      set("run","c7a2");set("seat","amber");set("route","ab");$("tick").children[0].click();
      assert($("pose").value==="ab-c7a2-a2-aim-510","photo sync");
      $("tick").children[1].click();assert($("pose").value==="ab-c7a2-a2-aim-511","next tick");
      $("next").click();$("prev").click();assert($("pose").value==="ab-c7a2-a2-aim-511","previous");
      set("route","ba");$("tick").children[1].click();
      assert($("pose").value==="ba-c7a2-a2-aim-342" && $("state").dataset.open==="true","swap");
      set("run","c5a5");$("tick").children[1].click();
      assert($("state").dataset.open==="true" && $("route").disabled,"over deck");
      set("run","c8a2");$("tick").children[1].click();
      assert($("pose").value==="ba-c8a2-a2-aim-494","two walls");
      for(const engine of ["WebGL","Canvas"]){
        set("engine",engine);
        for(const group of ["511-342","536-382","605-436"]){
          set("moment",group);
          for(const [i,code] of ["ab","ba"].entries()){
            await $(code).decode();
            const tick=group.split("-")[i];
            assert($(code).src.endsWith(engine.toLowerCase()+"-"+code+"-c7a2-a2-aim-"+tick+".jpg") &&
              $(code+"Full").href===$(code).src && $(code+"Label").textContent.includes(tick),"offset");
          }
        }
      }
      for(const width of [320,1120]){
        set("size",width);
        const choose=async(index,step)=>{
          $("answers").children[index].click();
          await $("trial").decode();
          assert($("trial").src.endsWith(step+"-"+width+".jpg") && $("trial").naturalWidth===width,step);
          fits();
        };
        for(const path of [[[0,"die"],[0,"double"],[0,"die"],[1,"steps"],[0,"crewLast"],[0,"wrongRear"],[0,"crewLast"],[1,"join"],[1,"stairs"],[0,"signs"],[1,"arrows"],[0,"signs"],[0,"chest"],[0,"shift"]],[[1,"carry"],[0,"rear"],[0,"carry"],[1,"bundle"],[0,"dieLast"],[0,"wrongSlots"],[0,"dieLast"],[1,"join"],[0,"signs"],[0,"chest"],[0,"shift"]],[[0,"die"],[0,"double"],[1,"shift"],[0,"die"],[1,"steps"],[1,"die"],[1,"steps"],[0,"crewLast"],[0,"wrongRear"],[1,"steps"],[0,"crewLast"],[1,"join"],[1,"stairs"],[1,"join"],[0,"signs"],[0,"chest"],[1,"signs"],[1,"arrows"],[1,"join"],[0,"signs"],[0,"chest"],[0,"shift"],[1,"carry"],[0,"rear"],[1,"shift"],[1,"carry"],[1,"bundle"],[1,"carry"],[1,"bundle"],[0,"dieLast"],[0,"wrongSlots"],[1,"bundle"]]]){
          $("restart").click();
          for(const [i,s] of path) await choose(i,s);
        }
        $("restart").click();
        assert($("answers").children[0].textContent==="Die","restart");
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
          if(option.value==="montreal"){
            assert(buttons[49].textContent===(mark==="A"?"511":"342") &&
              buttons[49].getAttribute("aria-label").includes(mark==="A"?"624":"455"),"C7/A2");
          }
          if(option.value==="rain-gardens")
            assert(buttons[62].textContent===(mark==="A"?"424":"270"),"C8/A7");
          if(option.value==="stockholm"){
            assert(buttons[55].textContent==="321" && buttons[55].getAttribute("aria-label").includes("187"),"C7/A8");
          }
          $("reverse").click();fits();
        }
      }
      assert(timed===72 && starts===3072 && late===186 && shots===48,"incomplete gallery");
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
