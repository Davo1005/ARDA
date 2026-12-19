"""Exercise the offline Vellum photographs and native timing tables in Chrome."""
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
            const clear = ["202","220","245","281","298","320"].includes(t);
            await $("preview").decode();
            assert($("preview").src===$("new").src,'pair');
            assert($("state").dataset.open===String(clear) &&
              $("tick").querySelector('[aria-pressed="true"]').textContent.startsWith(t), 'contact');
            assert($("route").value===code && $("seat").value===(seat==="a8"?"amber":"cyan") && mode==="aim" && $("caption").textContent.includes("mm."), 'selectors');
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
      assert(files.size===72,'missing photograph');
      set('seat','amber');set('route','ab');$("tick").children[0].click();
      assert($("pose").value==='ab-a8-aim-201','photo sync');
      $("next").click();assert($("pose").value==='ab-a8-aim-202','next');
      $("prev").click();assert($("pose").value==='ab-a8-aim-201','previous');
      for(const width of [320,1120]){
        set("size",width);
        const choose=async(index,step)=>{
          $("answers").children[index].click();
          await $("trial").decode();
          assert($("trial").src.endsWith(step+"-"+width+".jpg") && $("trial").naturalWidth===width,step);
          fits();
        };
        for (const [i,s] of [[1,"gap"],[1,"index"],[0,"shelf"],[1,"gap"],[0,"shelf"],
                              [0,"bird"],[1,"trap"],[1,"shelf"],[0,"bird"],[1,"trap"],
                              [0,"bird"],[0,"key"],[1,"bird"],[0,"key"],[0,"moth"],
                              [1,"key"],[0,"moth"],[0,"page"],[1,"moth"],[0,"page"],
                              [0,"safe"],[1,"page"],[0,"safe"],[0,"index"]]) await choose(i,s);
        $("restart").click();
        assert($("answers").children[0].textContent==="Shelf","restart");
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
          if(option.value==="cinder-library")
            assert(buttons[47].textContent===(mark==="A"?"202":"281"),"C6/A8");
          if(option.value==="stockholm"){
            assert(buttons[55].textContent==="321" && buttons[55].getAttribute("aria-label").includes("187"),"C7/A8");
          }
          $("reverse").click();fits();
        }
      }
      assert(timed===48 && starts===3072 && late===186 && shots===48,"incomplete gallery");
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
