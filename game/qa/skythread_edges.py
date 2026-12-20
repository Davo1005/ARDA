"""Measure coverage around the blended panorama's wrap on the served game."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

from playwright.sync_api import sync_playwright
from leafpress_ring import LOAD, OPEN, WORLD, cameras

BASE = "/assets/worlds/yerevan/"
PROBE = r"""async ({path,loader,room,pose})=>{
  const base="/assets/worlds/yerevan/";
  const {loadStationPanorama:load}=await import(base+"station-panorama.js");
  const canvas=room?view.canvas:document.createElement("canvas");
  const ctx=room?view.ctx:canvas.getContext("2d",path==="cpu"?{willReadFrequently:true}:{});
  const attr=ctx.getContextAttributes();
  if((path==="cpu")!==attr.willReadFrequently)throw Error("2D settings");
  const copy=document.createElement("canvas");
  const reader=copy.getContext("2d",{willReadFrequently:true});
  const bitmap=window.createImageBitmap;
  if(loader==="canvas")window.createImageBitmap=undefined;
  if(loader==="reject")window.createImageBitmap=()=>Promise.reject(new Error("test"));
  const draw=room?view.scene.drawBackground:await load(base+"yerevan-foothills.webp");
  window.createImageBitmap=bitmap;
  if(!!draw===(loader==="decode"))throw Error("unexpected panorama");
  const rows=[];
  let first=null;
  const seam=-1086/1911*2*Math.PI;
  const sizes=loader!=="bitmap"?[[641,361]]:room?[[641,361],[801,451]]:[[320,568],[361,205],[639,359],[640,360],[641,361],[801,451]];
  for(const [w,h] of sizes){
    copy.width=canvas.width=w;
    copy.height=canvas.height=h;
    canvas.style.cssText="display:block;width:"+w+"px;height:"+h+"px";
    if(path==="direct")for(let i=0;i<105;i++) {
      ctx.fillRect(0,0,w,h);
      ctx.getImageData(0,0,1,1);
    }
    for(const zoom of (room?[1,2]:[1,2,3])){
      const focal=Math.min(.77*w,h*1.25)*(zoom===3?3:1);
      const seq=loader!=="bitmap"?[0]:room?[-.01,-.001,0,.001,.01]:[-.01,-.004,-.002,-.001,-.0005,-.0001,0,.0001,.0005,.001,.002,.004,.01];
      for(const d of seq) {
        const angle=seam+d;
        const hh=Math.floor(h/2);
        const x0=Math.floor(w/2-Math.tan(d)*focal*(zoom===2?2:1));
        function render(base) {
          if(room){
            if(draw)view.scene.drawBackground = (c,...rest)=>{
              if(base){
                c.save();
                c.fillStyle=base;
                c.fillRect(0,0,w,h/2);
                c.restore();
              }
              draw(c,...rest);
            };
            view.exploreMagnified=zoom===2;
            view.render({id:'observer',x:pose.x,y:0,z:pose.z,crouching:false},[],angle,4500+rows.length*16.67,false);
            if(canvas.width!==w||canvas.height!==h||!!view.software!==(room==="canvas"))
              throw Error("unexpected room");
          }else {
            ctx.clearRect(0,0,w,h);
            ctx.save();
            if(zoom===2){ctx.translate(-w/2,-h/2);ctx.scale(2,2)}
            draw(ctx,w,h/2,focal,angle);
            ctx.restore();
          }
          if(path!=="direct"){
            reader.clearRect(0,0,w,h);
            reader.drawImage(canvas,0,0);
          }
          return (path==="direct"?ctx:reader).getImageData(0,0,w,room?h:hh).data;
        }
        const rgba=render();
        let leak=0,leakPeak=0,away=0;
        if(room&&draw){
          const black=render("black"),white=render("white");
          for(let y=0;y<hh;y++)for(let x=0;x<w;x++){
            const i=(y*w+x)*4;
            const step=Math.max(...[0,1,2].map(j=>Math.abs(white[i+j]-black[i+j])));
            if(step>0){
              if(Math.abs(x-x0)<=1){leak++;leakPeak=Math.max(leakPeak,step)}
              else away++;
            }
          }
        }
        let partial=0,min=255,missing=0,near=0,peak=0,strong=0;
        const xs={};
        for(let y=0;y<hh;y++)for(let x=0;x<w;x++){
          const i=(w*y+x)*4,a=rgba[i+3];
          if(a!==255){
            min=Math.min(a,min);
            partial++;
            if(!a)missing++;
            if(Math.abs(x-x0)<=1)near++;
            xs[x]=(xs[x]||0)+1;
            if(!first)first=[w,h,zoom,d,x,y,a];
          }
          if(Math.abs(x-x0)<=1){
            let delta=0;
            for(let j=i;j<i+3;j++)delta=Math.max(delta,Math.abs(rgba[j]-(rgba[j-4]+rgba[j+4])/2));
            peak=Math.max(peak,delta);
            if(delta>16)strong++;
          }
        }
        const digest=await crypto.subtle.digest("SHA-256",rgba);
        const sha=Array.from(new Uint8Array(digest),b=>b.toString(16).padStart(2,"0")).join("");
        rows.push({w,h,zoom,d,x0,partial,min,missing,near,peak,strong,leak,leakPeak,away,xs,sha});
      }
    }
  }
  return {attr,first,rows, instances:room?view.scene.instances.length:undefined};
}"""


def capture(browser, url, path, loader="bitmap", room=""):
    page = browser.new_page()
    page.goto(url + "/health")
    plain = loader == "unpainted"
    if plain:
        # Blank only the new vector overlay in this private browser tab.
        page.route("**/valley-signals.js*", lambda r:r.fulfill(content_type="text/javascript",
                    body="export function paintValley(){globalThis.omitted=true}"))
        loader = "bitmap"
    result = {}
    if room:
        if loader == "decode":
            page.route("**/yerevan-foothills.webp*", lambda r: r.fulfill(content_type="image/webp", body=b"bad"))
        source = OPEN
        if path == "cpu":
            source = source.replace("window.view=", 'canvas.getContext("2d",{alpha:false,willReadFrequently:true});window.view=')
        page.evaluate(source)
        result["revision"] = page.evaluate(LOAD.replace("view.art.skyline", "view.art?.skyline"), WORLD)
        result["device"] = page.evaluate("""()=>{
          const gl=view.depot.gl, e=gl.getExtension('WEBGL_debug_renderer_info');
          return e?gl.getParameter(e.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER);
        }""")
        if room == "canvas":
            page.evaluate("()=>{view.depot=null;view.software=null}")
    if not room:
        assert page.evaluate('async ()=> (await (await import("/assets/worlds/yerevan/station-panorama.js")).loadStationPanorama("data:image/png;base64,AA=="))===null')
    result.update(page.evaluate(PROBE, dict(path=path, loader=loader, room=room, pose=cameras()["clock"])))
    if plain:
        assert page.evaluate("globalThis.omitted===true")
    page.close()
    totals = {name:sum(row[name] for row in result["rows"]) for name in ("partial","near","missing","strong","leak","away")}
    print(room or "bare", path, loader, totals, result["first"], flush=True)
    return result


def run(url, out, high, plain):
    flags=["--mute-audio"]+(["--force_high_performance_gpu"] if high else [])
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=flags) as browser:
        gpu=browser.new_browser_cdp_session().send("SystemInfo.getInfo")["gpu"]
        info={k:gpu["featureStatus"].get(k) for k in ("2d_canvas","webgl","gpu_compositing")}
        print(info,flush=True)
        data={"plainSky":plain,"flags":flags,"chrome":browser.version, "features":info, "devices":[dev["deviceString"] for dev in gpu["devices"]],
              "source":sha256(urlopen(url+BASE+"station-panorama.js").read()).hexdigest(),"checks":{}}
        for room in ([""] if plain else ["","webgl","canvas"]):
            for path in ("normal","direct","cpu"):
                key=(room or "sky")+"-"+path
                data["checks"][key]=capture(browser,url,path,"unpainted" if plain else "bitmap",room)
                out.parent.mkdir(exist_ok=True,parents=True)
                out.write_text(json.dumps(data,separators=(",",":"))+"\n",encoding="utf-8")
        if plain:
            return data
        for room, variant in [("webgl","decode"),("canvas","decode"),("","canvas"),("","reject")]:
            key=(room or "sky")+"-"+variant
            data["checks"][key]=capture(browser,url,"normal",variant,room)
            out.write_text(json.dumps(data,separators=(",",":"))+"\n",encoding="utf-8")
        return data


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("url")
    p.add_argument("out",type=Path)
    p.add_argument("--high",action="store_true",help="Request the discrete GPU from Chrome")
    p.add_argument("--plain",action="store_true",help="Draw only the bare candidate without the new artwork")
    args=p.parse_args()
    run(args.url.rstrip("/"),args.out,args.high,args.plain)
