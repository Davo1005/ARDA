"""Exercise the real local browser input path against a disposable 8 vs 8 room."""
import argparse
from pathlib import Path
import json
from urllib.parse import urlencode

from playwright.sync_api import expect, sync_playwright

import frontline_load_check as load

OBSERVE = """async () => {
    const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
    const proto=LongEmitterFeedback.prototype;
    const draw=proto.drawHit;
    const canvas=document.createElement('canvas');
    canvas.width=canvas.height=80;
    const probe=canvas.getContext('2d',{willReadFrequently:true});
    const rows=window.trial={shots:[],frames:0,errors:[],confirmed:0};
    let last=null,previous=null;
    const update=proto.update;
    proto.update=function(s,id,audio,t) {
        update.call(this,s,id,audio,t);
        const p=s.players.find(x=>x.id===id);
        if(s.phase!=='playing'||!p||s.players.length!==16){last=null;previous=null;return;}
        const use=p.lastLongUse;
        if(previous && p.spawnSequence===previous.spawnSequence && p.activeSlot===previous.activeSlot &&
           p.pulseSequence>previous.pulseSequence && use?.pulseSequence===p.pulseSequence && use.slot===p.activeSlot){
            last={pulse:p.pulseSequence,weapon:use.weaponId,outcome:use.outcome,seen:0,lit:0};
            rows.shots.push(last);
            if(use.outcome==='hit') rows.confirmed++;
        } else if(previous && (p.pulseSequence!==previous.pulseSequence ||
                  p.spawnSequence!==previous.spawnSequence || p.activeSlot!==previous.activeSlot)) last=null;
        previous=p;
    };
    proto.drawHit=function(ctx,t,p){
        draw.call(this,ctx,t,p);
        if(!previous)return;
        rows.frames++;
        probe.clearRect(0,0,80,80);
        draw.call(this,probe,t,p);
        const lit=probe.getImageData(0,0,80,80).data.some((a,i)=>i%4===3&&a>0);
        if(lit && (!last||last.outcome!=='hit'||last.pulse!==p.pulseSequence))rows.errors.push('unexpected mark');
        if(last){last.seen++;if(lit)last.lit++;}
    };
}"""


def play(browser, origin, world):
    page = browser.new_page(viewport={"width": 1200, "height": 840})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    try:
        load.register(page, origin)
        page.goto(f"{origin}/?{urlencode({'world': world})}", wait_until="domcontentloaded")
        pick = page.locator
        if pick("#arda-intro-skip").is_visible():
            pick("#arda-intro-skip").click()
        expect(pick("#world")).to_have_value(world)
        pick("#player-name").fill("Lantern")
        page.evaluate(OBSERVE)
        pick("#new-code").click()
        pick("#panorama-mode-menu summary").click()
        pick('[name="gameMode"][value="gun-game"]').check()
        pick("#team-size").select_option("8")
        pick("#join").click()
        expect(pick("#inspect-waiting")).to_be_visible()
        pick("#match-help").click()
        pick("#room-command").fill("bot add 15")
        pick("#run-command").click()
        expect(pick("#manual-return")).to_be_visible()
        pick("#manual-return").click()
        pick("#arena-view").focus()
        expect(pick("#bot-count")).to_have_text("15")
        page.wait_for_function("trial.frames > 1", timeout=16000)
        page.keyboard.down("w")
        for i in range(36):
            if i == 15:
                page.keyboard.up("w")
            page.keyboard.press("Space")
            page.wait_for_timeout(195)
        page.wait_for_timeout(250)
        report = page.evaluate("trial")
        print(world, report["frames"], len(report["shots"]), report["confirmed"], report["errors"], flush=True)
        assert not report["errors"] and not errors and report["shots"], (errors,report)
        assert all(s["outcome"]=="hit" or not s["lit"] for s in report["shots"])
        return report
    finally:
        page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    with load.local_build(args.package) as origin, sync_playwright() as pw:
        with pw.chromium.launch(channel="chrome",args=["--mute-audio"]) as browser:
            result = {world:play(browser,origin,world) for world in ("salt-archive","yerevan")}
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_bytes((json.dumps(result,indent=2)+"\n").encode())
