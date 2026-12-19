"""Exercise the offline Brinefold photographs and native timing tables in Chrome."""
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
            const clear = ["236","263","376","413","517","555","314"].includes(t) ||
              (mode==="aim" && ["268","313"].includes(t));
            await $("preview").decode();
            assert($("preview").src===$("new").src,'pair');
            assert($("state").dataset.open===String(clear) &&
              $("tick").querySelector('[aria-pressed="true"]').textContent.startsWith(t), 'contact');
            assert($("route").value===code && $("seat").value===(seat==="c5"?"cyan":"amber") && (mode==="held")===($("run").value==="held") && $("caption").textContent.includes("mm."), 'selectors');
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
      assert(files.size===104,'missing photograph');
      set('run','a3');set('seat','amber');set('route','ab');$("tick").children[0].click();
      assert($("pose").value==='ab-a3-aim-235','photo sync');
      $("next").click();assert($("pose").value==='ab-a3-aim-236','next');
      $("prev").click();assert($("pose").value==='ab-a3-aim-235','previous');
      set("run","a2");set("seat","cyan");$("tick").children[1].click();
      assert($("route").disabled && $("pose").value==="ba-c5-aim-268" && $("state").dataset.open==="true","runner");
      set("run","held");
      assert($("pose").value==="ba-c5-held-268" && $("state").dataset.open==="false","hold at the same tick");
      $("tick").children[3].click();
      assert($("pose").value==="ba-c5-held-314" && $("state").dataset.open==="true","reopening");
      for(const width of [320,1120]){
        set("size",width);
        const choose=async(index,step)=>{
          $("answers").children[index].click();
          await $("trial").decode();
          assert($("trial").src.endsWith(step+"-"+width+".jpg") && $("trial").naturalWidth===width,step);
          fits();
        };
        for (const [i,s] of [[0,"salt"],[1,"dish"],[1,"wall"],[0,"eye"],[1,"salt"],
                              [0,"wall"],[0,"eye"],[0,"wall"],[1,"fox"],[1,"wall"],
                              [1,"fox"],[0,"case"],[0,"error"],[1,"fox"],[0,"case"],
                              [0,"error"],[0,"case"],[1,"band"],[1,"cold"],[1,"case"],
                              [1,"band"],[1,"cold"],[0,"band"],[0,"core"],[1,"band"],
                              [0,"core"],[0,"dish"]]) await choose(i,s);
        $("restart").click();
        assert($("answers").children[0].textContent==="Salt","restart");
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
          if(option.value==="salt-archive")
            assert(buttons[34].textContent===(mark==="A"?"236":"413"),"C5/A3");
          if(option.value==="stockholm"){
            assert(buttons[55].textContent==="321" && buttons[55].getAttribute("aria-label").includes("187"),"C7/A8");
          }
          $("reverse").click();fits();
        }
      }
      assert(timed===80 && starts===3072 && late===186 && shots===48,"incomplete gallery");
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
