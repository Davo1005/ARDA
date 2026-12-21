"""Record a real moving 8v8 practice client and replay the same input on all three graphics settings."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import math
import os
from pathlib import Path
import secrets
import socket
import subprocess
import tempfile
import time
from urllib.request import urlopen
from urllib.parse import urlencode

from playwright.sync_api import expect, sync_playwright


WORLDS = ["yerevan", "harbor", "stockholm"]
SIZE = [800, 450]
ROUTE = [(("w",), 2.2), (("w", "ArrowRight"), .8), (("w",), 1.8), (("d",), 1.8),
         (("s",), 2.0), (("s", "ArrowLeft"), .9), (("a",), 1.5), (("w",), 1.5)]


@contextmanager
def local_build(package):
    executable = (package / "PrismYard.Server.exe").resolve(strict=True)
    with socket.socket() as reserved:
        reserved.bind(("127.0.0.1", 0))
        port = reserved.getsockname()[1]
    origin = f"http://127.0.0.1:{port}"
    with tempfile.TemporaryDirectory(prefix="arda-load-") as directory:
        sandbox = Path(directory)
        env = dict(os.environ, ECONOMY_DB_PATH=str(sandbox / "economy.sqlite3"),
                   SOCIAL_DB_PATH=str(sandbox / "social.json"), Identity__Mail__Mode="Loopback",
                   Logging__LogLevel__Default="Warning")
        with (sandbox / "server.log").open("w") as log:
            server = subprocess.Popen([executable, "--urls", origin], cwd=executable.parent, env=env,
                                      stdout=log, stderr=log, creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            try:
                for _ in range(80):
                    if server.poll() is not None:
                        raise RuntimeError("Private test server exited during startup")
                    try:
                        with urlopen(origin + "/health",timeout=1) as response:
                            if response.status == 200:
                                break
                    except OSError:
                        time.sleep(.15)
                else:
                    raise RuntimeError("Private test server did not become healthy")
                yield origin
            finally:
                if server.poll() is None:
                    server.terminate()
                    server.wait(timeout=10)


def register(page, origin):
    page.goto(origin, wait_until="domcontentloaded")
    pick = page.locator
    skip = pick("#arda-intro-skip")
    if skip.count():
        skip.click()
    assert page.evaluate("""async () => {
        await fetch('/api/profile',{method:'POST'});
        return (await fetch('/api/identity/local-mail')).ok;
    }""")
    pick("#player-name").fill("RenderWalker")
    pick("#lobby-register").click()
    pick("#account-email").fill("arda.local.load." + secrets.token_hex(8) + "@gmail.com")
    pick("#account-password").fill(secrets.token_urlsafe(24))
    pick("#access-submit").click()
    pick("#local-mail").click()
    pick("#mail-link").click()
    pick("#confirm-proof button").click()
    expect(pick("#join")).to_be_visible()


RECORD = """async ([width,height]) => {
    const {ArenaView}=await import('/arena.js');
    const render=ArenaView.prototype.render;
    const arena=document.querySelector('#arena-view');
    Object.assign(arena.style,{width:width+'px',height:height+'px',maxWidth:'none',maxHeight:'none'});
    window.take={refs:[],frames:[],intervals:[],cpu:[],recording:false};
    const ids=new WeakMap();
    function store(value){
        if(value===undefined)return -1;
        if(value==null || typeof value!=='object'){take.refs.push(value);return take.refs.length-1;}
        if(!ids.has(value)){ids.set(value,take.refs.length);take.refs.push(structuredClone(value));}
        return ids.get(value);
    }
    let previous=null, sampled=-Infinity;
    ArenaView.prototype.render=function(...args){
        const [self,players,yaw,now,active]=args;
        if(this.canvas!==arena || !active || !take.recording || players.length!==16)
            return render.apply(this,args);
        const start=performance.now();
        const result=render.apply(this,args);
        take.cpu.push(performance.now()-start);
        if(previous!==null)take.intervals.push(now-previous);
        previous=now;
        if(now-sampled>=75){
            sampled=now;
            take.frames.push({args:args.map(store),x:self.x,z:self.z,spawn:self.spawnSequence,
                count:players.length,bots:players.filter(p=>p.isBot).length,now});
            take.size=[arena.width,arena.height];
            take.revision=this.layout.mapRevision;
            take.world=this.layout.world;
            take.detail=this.environmentDetail;
        }
        return result;
    };
}"""


def record_round(page, origin, world):
    page.goto(f"{origin}/?{urlencode({'world':world})}", wait_until="domcontentloaded")
    pick = page.locator
    if pick("#arda-intro-skip").is_visible():
        pick("#arda-intro-skip").click()
    expect(pick("#world")).to_have_value(world)
    pick("#player-name").fill("RenderWalker")
    page.evaluate(RECORD, SIZE)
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
    page.evaluate("take.recording=true")
    for keys, seconds in ROUTE:
        for key in keys:
            page.keyboard.down(key)
        page.wait_for_timeout(round(1000*seconds))
        for key in keys:
            page.keyboard.up(key)
    take = page.evaluate("() => {take.recording=false;return take;}")
    pick("#leave").click()
    return take


def record(page, origin, world):
    # A bot can win before the prescribed camera movement finishes.
    for _ in range(3):
        take=record_round(page,origin,world)
        frames=take["frames"]
        if len(frames)>=45 and frames[-1]["now"]-frames[0]["now"]>=8000:
            break
        print(f"{world}: round finished early; collecting a fresh route",flush=True)
    else:
        raise RuntimeError(f"{world}: three attempts yielded fewer than eight active seconds or 45 samples")
    frames = take["frames"]
    assert all(f["bots"]==15 and f["count"]==16 for f in frames), (world,len(frames))
    assert take["size"] == SIZE, take["size"]
    assert take["detail"] == 1, take["detail"]
    distance = sum(math.hypot(b["x"]-a["x"],b["z"]-a["z"]) for a,b in zip(frames,frames[1:])
                   if a["spawn"]==b["spawn"])
    assert distance>=4, (world,distance)
    return take, distance


REPLAY = """async ({take, world, tier, width, height}) => {
    const {ArenaView}=await import('/arena.js');
    const {MechanicRenderer}=await import('/world-renderer.js');
    const canvas=document.createElement('canvas');
    canvas.style.cssText='width:'+width+'px;height:'+height+'px';
    document.body.replaceChildren(canvas);
    const view=new ArenaView(canvas), layout=await(await fetch('/api/arena?world='+world)).json();
    await view.setArena(layout);
    if(layout.mapRevision!==take.revision || !view.depot)throw Error('Expected captured map and WebGL '+world);
    view.environmentDetail=tier;
    const renderer=view.depot, gl=renderer.gl;
    const device=gl.getExtension('WEBGL_debug_renderer_info');
    const driver=device?gl.getParameter(device.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER);
    let current=null, inRig=false, bound=null, positions=null, omitRig=false, lastArgs;
    const worldDraw=renderer.draw.bind(renderer);
    renderer.draw=(...args)=>{lastArgs=args;return worldDraw(...args);};
    const draw=gl.drawArrays.bind(gl), bind=gl.bindBuffer.bind(gl), pointer=gl.vertexAttribPointer.bind(gl);
    gl.bindBuffer=(target,buffer)=>{if(target===gl.ARRAY_BUFFER)bound=buffer;return bind(target,buffer);};
    gl.vertexAttribPointer=(index,...rest)=>{if(index===renderer.attributes[0])positions=bound;return pointer(index,...rest);};
    function countSubmission(type,count){
        if(omitRig && inRig)return;
        if(current && type===gl.TRIANGLES){
            if(inRig){current.actorDraws++;current.actorVertices+=count;}
            else if(positions===renderer.staticBuffer){current.worldDraws++;current.worldVertices+=count;}
        }
        return true;
    }
    gl.drawArrays=(type,first,count)=>{if(countSubmission(type,count))return draw(type,first,count);};
    const multiple=renderer.multiDraw;
    if(multiple){
        const multiDraw=multiple.multiDrawArraysWEBGL.bind(multiple);
        multiple.multiDrawArraysWEBGL=(type,firsts,firstOffset,counts,countOffset,ranges)=>{
            let vertices=0;
            for(let i=0;i<ranges;i++)vertices+=counts[countOffset+i];
            if(countSubmission(type,vertices))return multiDraw(type,firsts,firstOffset,counts,countOffset,ranges);
        };
    }
    const mechanics=MechanicRenderer.prototype.draw;
    MechanicRenderer.prototype.draw=function(player,actors,...rest){
        if(current)current.actors=actors.filter(p=>p.id!==player.id).map(p=>p.id).sort();
        inRig=true;
        try{return mechanics.call(this,player,actors,...rest);}finally{inRig=false;}
    };
    const auditCanvas=document.createElement('canvas');
    auditCanvas.width=width;
    auditCanvas.height=height;
    const auditContext=auditCanvas.getContext('2d',{willReadFrequently:true});
    function audit(frameIndex, originals){
        const savedView=renderer.lastView, savedReady=renderer.stillReady;
        function pixels(args){
            renderer.lastView=null;
            renderer.stillReady=false;
            auditContext.clearRect(0,0,width,height);
            worldDraw(auditContext,...args.slice(1));
            return auditContext.getImageData(0,0,width,height).data;
        }
        const full=pixels(originals);
        omitRig=true;
        const hidden=pixels(originals);
        omitRig=false;
        const staticArgs=originals.slice();
        staticArgs[2]=[];
        staticArgs[7]=[];
        const geometry=pixels(staticArgs);
        let actorPixels=0,staticPixels=0,maskHash=2166136261;
        for(let n=0;n<full.length;n+=4){
            if(Math.max(Math.abs(full[n]-hidden[n]),Math.abs(full[n+1]-hidden[n+1]),
                Math.abs(full[n+2]-hidden[n+2]),Math.abs(full[n+3]-hidden[n+3]))>=2)actorPixels++;
            const covered=geometry[n+3]>0?1:0;
            staticPixels+=covered;
            maskHash=Math.imul(maskHash^covered,16777619);
        }
        renderer.lastView=savedView;
        renderer.stillReady=savedReady;
        return {frameIndex,actorPixels,staticPixels,staticMaskHash:(maskHash>>>0).toString(16)};
    }
    const audits=[], rows=[];
    const auditAt=new Set([.22,.4,.58,.76,.92].map(f=>Math.floor(take.frames.length*f)));
    for(const [index,frame] of take.frames.entries()){
        const args=frame.args.map(id=>id===-1?undefined:take.refs[id]);
        current={worldDraws:0,worldVertices:0,actorDraws:0,actorVertices:0,actors:[]};
        const start=performance.now();
        view.render(...args);
        gl.finish();
        current.ms=performance.now()-start;
        rows.push(current);
        current=null;
        if(auditAt.has(index))audits.push(audit(index,lastArgs));
    }
    if(gl.getError()!==gl.NO_ERROR)throw Error('WebGL error at '+world);
    if(canvas.width!==width||canvas.height!==height)throw Error('Replay resolution drift');
    MechanicRenderer.prototype.draw=mechanics;
    return {rows,audits,driver,name:view.scene.atmosphere.name};
}"""


def percentile(values, quantile):
    ordered=sorted(values)
    position=(len(ordered)-1)*quantile
    below=math.floor(position)
    return round(ordered[below]+(ordered[math.ceil(position)]-ordered[below])*(position-below),2)


def summarize(values):
    return {"p50":percentile(values,.5), "p95":percentile(values,.95)}


def measure(origin, worlds, channel, save):
    with sync_playwright() as pw, pw.chromium.launch(channel=channel, args=["--enable-unsafe-swiftshader"]) as browser:
        context=browser.new_context(viewport={"width":1040,"height":760})
        host=context.new_page()
        register(host,origin)
        records={}
        for position,world in enumerate(worlds):
            index=WORLDS.index(world) if world in WORLDS else position
            take,distance=record(host,origin,world)
            print(f"{world}: recorded {len(take['frames'])} full-room samples, walked {distance:.1f} m",flush=True)
            frames=take["frames"]
            signatures=None
            masks=None
            tiers={}
            # Rotate order to reduce warm-cache bias between worlds. Every renderer
            # gets its own page and its own first second of unmeasured frames.
            settings=[("high",1),("balanced",.5),("low",0)]
            for label,tier in settings[index%3:]+settings[:index%3]:
                page=context.new_page()
                page.goto(origin+"/health")
                try:
                    replay=page.evaluate(REPLAY,{"world":world,"tier":tier,"take":take,"width":SIZE[0],"height":SIZE[1]})
                finally:
                    page.close()
                rows=[row for row,frame in zip(replay["rows"],frames) if frame["now"]>=frames[0]["now"]+1000]
                visible=[(r["actors"],r["worldDraws"],r["worldVertices"],r["actorDraws"],r["actorVertices"]) for r in rows]
                if signatures is None:
                    signatures=visible
                else:
                    assert visible==signatures, f"{world} culled different actors or geometry at {label}"
                grid=[(item["frameIndex"],item["staticMaskHash"]) for item in replay["audits"]]
                if masks is None:
                    masks=grid
                else:
                    assert masks==grid, f"{world} changed rendered geometry coverage at {label}"
                assert any(r["actors"] for r in rows), f"{world} had no remote actor in the camera frustum"
                assert any(r["worldDraws"] for r in rows), f"{world} submitted no static geometry"
                tiers[label]={"frames":len(rows),"renderMs":summarize([r["ms"] for r in rows]),
                             "depthTestedPixelSamples":replay["audits"],
                             "actorDraws":summarize([r["actorDraws"] for r in rows]),
                             "actorVertices":summarize([r["actorVertices"] for r in rows]),
                             "staticDraws":summarize([r["worldDraws"] for r in rows]),
                             "staticVertices":summarize([r["worldVertices"] for r in rows])}
            admitted=[len(frame[0]) for frame in signatures]
            records[world]={"name":replay["name"],"mapRevision":take["revision"],"driver":replay["driver"],
                "hostSeats":1,"botSeats":15,"sampledSeconds":round((frames[-1]["now"]-frames[0]["now"])/1000,2),
                "distanceExcludingRespawnsM":round(distance,2),"liveFrames":len(take["cpu"]),
                "liveFrameIntervalMs":summarize(take["intervals"]),"liveRenderSubmissionMs":summarize(take["cpu"]),
                "visibleActorRange":[min(admitted),max(admitted)],"tiersShareActorIdsAndGeometryCountsEveryFrame":True,
                "tiers":tiers}
            save(browser.version,world,records[world])
            print(world, {name:data['renderMs'] for name,data in tiers.items()},flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package",type=Path,help="A local, self-contained Windows player package")
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--edition",required=True)
    parser.add_argument("--world",action="append",help="Sector key; defaults to yerevan, harbor and stockholm")
    parser.add_argument("--channel",default="chrome")
    opts=parser.parse_args()
    report=json.loads(opts.output.read_bytes()) if opts.output.exists() else {
        "method":"One verified host adds 15 real server bots to an eight-a-side Gun Game. A prescribed keyboard route records the full ArenaView input, native high-tier frame intervals and submission times. Three new page renderers replay each edition's same timestamped inputs at 800 × 450, omit the first second for warm-up and synchronize with WebGL finish. Render time includes CPU and GPU synchronization, excluding presentation and network delivery. Actor ranges count frustum admissions before depth occlusion. Five untimed probes compare the world layer with and without actor mesh draws. Actor pixels count pixels changed by at least two channel levels. Static mask hashes cover the alpha footprint with actors and dynamic effects omitted. Tier order rotates between maps. Separate live matches can differ between editions.",
        "editions":{}}
    with local_build(opts.package) as origin:
        package_hash=hashlib.sha256((opts.package/"PrismYard.Server.dll").read_bytes()).hexdigest()
        overlay_hash=hashlib.sha256((opts.package/"wwwroot/assets/frontlines.json").read_bytes()).hexdigest()
        edition=report["editions"].setdefault(opts.edition,{"worlds":{}})
        if edition.get("serverSha256",package_hash)!=package_hash or edition.get("frontlinesSha256",overlay_hash)!=overlay_hash:
            raise ValueError("This edition already identifies a different player package")
        def save(browser,world,record):
            edition.update(browser=browser,size=SIZE,serverSha256=package_hash,frontlinesSha256=overlay_hash)
            edition["worlds"][world]=record
            opts.output.parent.mkdir(parents=True,exist_ok=True)
            opts.output.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf8",newline="\n")
        measure(origin,opts.world or WORLDS,opts.channel,save)


if __name__=="__main__":
    main()
