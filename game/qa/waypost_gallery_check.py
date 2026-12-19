"""Exercise the offline Waypost photographs and native timing tables in Chrome."""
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
          const [code, seat, mode, t] = option.value.split("-");
          if(t){
            const clear = ["42","43","105","112","389"].includes(t);
            await $("preview").decode();
            assert($("preview").src===$("new").src,'pair');
            assert($("state").dataset.open===String(clear) &&
              $("tick").querySelector('[aria-pressed="true"]').textContent.startsWith(t), 'contact');
            assert($("route").value===code && $("seat").value===(seat.startsWith("c")?"cyan":"amber") && mode==="aim" && $("caption").textContent.includes("mm."), 'selectors');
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
      assert(files.size===122,'missing photograph');
      set('run','c8a3');set('seat','amber');set('route','ab');$("tick").children[0].click();
      assert($("pose").value==='ab-a3-aim-104','photo sync');
      $("next").click();assert($("pose").value==='ab-a3-aim-105','next');
      $("prev").click();assert($("pose").value==='ab-a3-aim-104','previous');
      set("run","c8a8");set("seat","cyan");$("tick").children[1].click();
      assert($("pose").value==="ab-c8-aim-43" && $("state").dataset.open==="true","near miss");
      set("run","c6a7");set("route","ba");
      $("tick").children[1].click();
      assert($("pose").value==="ba-c6-aim-389" && $("state").dataset.open==="true","second gap");
      for(const width of [320,1120]){
        set("size",width);
        const choose=async(index,step)=>{
          $("answers").children[index].click();
          await $("trial").decode();
          assert($("trial").src.endsWith(step+"-"+width+".jpg") && $("trial").naturalWidth===width,step);
          fits();
        };
        for (const [i,s] of [[0,"chart"],[1,"van"],[1,"gate"],[0,"eye"],[1,"chart"],
                              [0,"gate"],[0,"eye"],[0,"gate"],[1,"ticket"],[0,"outer"],
                              [1,"gate"],[1,"ticket"],[0,"outer"],[0,"ticket"],[1,"pair"],
                              [1,"scan"],[1,"pair"],[0,"path"],[1,"pair"],[1,"scan"],
                              [0,"path"],[0,"car"],[1,"path"],[0,"car"],[0,"van"]] ) await choose(i,s);
        $("restart").click();
        assert($("answers").children[0].textContent==="Map","restart");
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
          if(option.value==="opal-viaduct")
            assert(buttons[58].textContent==="105","C8/A3");
          if(option.value==="stockholm"){
            assert(buttons[55].textContent==="321" && buttons[55].getAttribute("aria-label").includes("187"),"C7/A8");
          }
          $("reverse").click();fits();
        }
      }
      assert(timed===96 && starts===3072 && late===186 && shots===48,"incomplete gallery");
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
