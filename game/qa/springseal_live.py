"""Record every delivered full-room frame and audit first equipment exposures offline in the same tab."""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

import frontline_load_check as load

# The server, combat logic and package are untouched. Only this tab reports cache misses.
def instrument(route):
    response = route.fetch()
    source = response.text()
    start = "if (!rigs.has(key)) {"
    end = "rigs.set(key,rig);"
    assert source.count(start) == source.count(end) == 1
    source = source.replace(start, start + " const tRig=performance.now();")
    source = source.replace(end, end + " window.noteBuild?.(rival,key,performance.now()-tRig);")
    route.fulfill(response=response, body=source)


RECORD = load.RECORD.split("    const ids=new WeakMap();")[0] + """
    const {MechanicRenderer}=await import('/world-renderer.js');
    const original=MechanicRenderer.prototype.draw;
    let omit=null, frame=null, renderer, draw, inputs;
    const ids=new Map(), saved=[], changes=[], slots=new Map();
    const seat=p=>{if(!ids.has(p.id))ids.set(p.id,ids.size);return ids.get(p.id)};
    const between=[];
    window.noteBuild=(p,key,ms)=>{
        if(frame)frame.builds.push([seat(p),key,+ms.toFixed(3)]);
        else between.push({next:take.frames.length,key,ms:+ms.toFixed(3)});
    };
    MechanicRenderer.prototype.draw=function(self,players,...rest){
        if(frame)frame.drawn=players.filter(p=>p.id!==self.id).map(seat);
        if(omit!==null)players=players.filter(p=>seat(p)!==omit);
        return original.call(this,self,players,...rest);
    };
    ArenaView.prototype.render=function(...args){
        const [self,players,yaw,now,active]=args;
        if(this.canvas!==arena||!active||players.length!==16||!this.depot)
            return render.apply(this,args);
        if(!renderer){
            renderer=this.depot;
            draw=renderer.draw.bind(renderer);
            renderer.draw=(...a)=>{inputs=a;return draw(...a)};
            take.revision=this.layout.mapRevision;
        }
        const i=take.frames.length;
        for(const p of players){
            if(p.id===self.id)continue;
            const id=seat(p), slot=p.activeSlot??0;
            const prev=slots.get(id);
            if(prev!==undefined&&prev!==slot)changes.push({id,at:i,prev,slot});
            slots.set(id,slot);
        }
        frame={now:+now.toFixed(3),drawn:[],builds:[]};
        inputs=null;
        const t=performance.now();
        const result=render.apply(this,args);
        frame.submit=+(performance.now()-t).toFixed(3);
        take.frames.push(frame);
        frame=null;
        // Copy mutable render inputs outside the timed interval. Keep the terrain function by reference.
        saved.push(inputs ? [...structuredClone(inputs.slice(1,8)),inputs[8]] : null);
        take.size=[arena.width,arena.height];
        return result;
    };
    window.auditCold=()=>{
        window.noteBuild=null;
        const canvas=document.createElement("canvas");
        canvas.width=width;canvas.height=height;
        const ctx=canvas.getContext("2d",{willReadFrequently:true});
        function pixels(i,skip){
            renderer.lastView=null;renderer.stillReady=false;
            ctx.clearRect(0,0,width,height);
            omit=skip;
            draw(ctx,...saved[i]);
            omit=null;
            return ctx.getImageData(0,0,width,height).data;
        }
        function different(a,b){
            let n=0;
            for(let i=0;i<a.length;i+=4)
                if(Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),
                    Math.abs(a[i+2]-b[i+2]),Math.abs(a[i+3]-b[i+3]))>=2)n++;
            return n;
        }
        const results=[];
        for(const change of changes){
            const {id,at}=change;
            const end=changes.find(x=>x.id===id&&x.at>at)?.at??saved.length;
            const item={...change,end,firstDraw:null,visible:null,pixels:0};
            for(let i=at;i<end;i++){
                if(!take.frames[i].drawn.includes(id))continue;
                if(item.firstDraw===null)item.firstDraw=i;
                const full=pixels(i,null),hidden=pixels(i,id);
                const n=different(full,hidden);
                if(n>0){
                    if(different(full,pixels(i,null)))throw Error("Unstable replay");
                    item.visible=i;item.pixels=n;
                    break;
                }
            }
            results.push(item);
        }
        if(renderer.gl.getError()!==renderer.gl.NO_ERROR)throw Error("WebGL error");
        return {changes:results,frames:take.frames,between};
    };
}"""


def run(browser, origin):
    page = browser.new_page(viewport={"width": 1040, "height": 760})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    load.register(page, origin)
    page.route("**/world-renderer.js*", instrument)
    take = load.record_round(page, origin, "salt-archive")
    # The leave button can take another few animation frames. Seal both arrays at the same boundary.
    result = page.evaluate("auditCold()")
    frames = result["frames"]
    assert len(frames) >= 45 and take["size"] == load.SIZE, (len(frames), take.get("size"))
    assert any(row["builds"] for row in frames)
    changes = result["changes"]
    for c in changes:
        assert 0 <= c["at"] < c["end"] <= len(frames)
        if c["visible"] is not None:
            assert c["at"] <= c["firstDraw"] <= c["visible"] < c["end"]
    assert changes and not errors, errors
    page.close()
    t = frames[0]["now"]
    for frame in frames:
        frame["now"] = round(frame["now"] - t, 3)
    print(len(frames), len(changes), sum(x["visible"] is not None for x in changes), flush=True)
    return dict(revision=take["revision"], size=take["size"], changes=changes, between=result["between"], frames=frames)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    load.RECORD = RECORD
    with load.local_build(args.package) as origin, sync_playwright() as pw:
        with pw.chromium.launch(channel="chrome", args=["--enable-unsafe-swiftshader"]) as browser:
            report = dict(browser=browser.version, runs=[run(browser, origin) for _ in range(2)])
    report["serverSha256"] = hashlib.sha256((args.package / "PrismYard.Server.dll").read_bytes()).hexdigest()
    args.output.write_text(json.dumps(report, separators=(",", ":")) + "\n", encoding="utf8", newline="\n")
