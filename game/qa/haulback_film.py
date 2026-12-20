"""Capture the Haulback exhibit from the shipped lookout and verify its return trip."""
import argparse
import base64
import hashlib
import io
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from prismline_art import LOAD

WORLD = 'kestrel-cableway'
STILLS = [('before', 0), ('ready', 1500), ('alarm', 480), ('clear', 1040),
          ('travel', 3480), ('home', 0)]
SIZES = ('webgl', 'canvas')
# One scene copy, used only by the local route. Hold the simulation clock
# fixed for comparisons so the normal yard atmosphere has the same phase.
SETUP = """async ({key,exhibit})=>{
  const api=await import('/frontline-tour.js');
  const parked=view.scene, gpu=view.depot;
  const route=api.fieldStory(key,api.crewView(key,parked),api.coverView(key,parked),api.machineLog(key,parked));
  const stops=route.views.filter(stop=>stop.haulback);
  const changed=exhibit?parked.haulbackView():null;
  const relay=parked.meshes.find(m=>m.id==='frontline-relay');
  if(!relay||!parked.frontline)throw Error('Missing ordinary cable');
  const source=JSON.stringify([relay.vertices,relay.faces]);
  const hash=async text=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',
    new TextEncoder().encode(text))),n=>n.toString(16).padStart(2,'0')).join('');
  let current;
  window.drawStation=({camera,renderer,zoom,stage,elapsed,still=false,watch=false})=>{
    const next=stage==='before'?parked:changed;
    if(!next)throw Error('No exhibit');
    if(next!==current||renderer!==view.rendererName){
      current=view.scene=next;
      view.software=null;
      view.rendererName=renderer;
      view.depot=renderer==='canvas'?null:gpu;
      if(view.depot)gpu.setScene(next,key);
    }
    const p={id:'field-camera',...camera};
    if(stage!=='before'){
      const stop=stops.find(s=>s.haulback===stage&&(!watch||s.reply==='sls'));
      p.haulback={stage,code:stop.reply,elapsed,still};
    }
    view.movement.reset();view.exploreMagnified=zoom===2;
    gpu.lastView=null;
    view.render(p,[],p.yaw,4500,false,[],[],[],null);
    if(gpu.gl.getError()||view.canvas.width!==960||view.canvas.height!==540||
       Boolean(view.software)!==(renderer==='canvas'))throw Error('Frame path mismatch');
    return view.canvas.toDataURL('image/png').split(',')[1];
  };
  window.ordinaryIntact=()=>source===JSON.stringify([relay.vertices,relay.faces]);
  const result={relaySha256:await hash(source),faces:relay.faces.length};
  if(!exhibit)return result;
  if(!stops.length||changed.haulbackDuration!==6100)throw Error('Missing lookout');
  const poses=stops.map(({x,y,z,yaw,detailHeight})=>JSON.stringify({x,y:y+detailHeight,z,yaw}));
  if(new Set(poses).size!==1)throw Error('Different camera positions');
  result.camera=JSON.parse(poses[0]);
  const detached=changed.meshes.find(m=>m.id===relay.id);
  if(!(0<relay.carStart&&relay.carStart<relay.faces.length)||
     JSON.stringify(relay.faces.slice(0,relay.carStart))!==JSON.stringify(detached.faces))
    throw Error('Incorrect parked frame cut');
  result.carFaces=relay.faces.length-relay.carStart;
  result.names=stops.map(s=>[s.name,s.haulback,s.reply]);
  window.trip={parked,changed,relay};
  return result;
}"""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(page, camera, renderer, zoom, stage, elapsed, still=False, watch=False):
    payload = dict(camera=camera, renderer=renderer, zoom=zoom, stage=stage, elapsed=elapsed, still=still, watch=watch)
    encoded = page.evaluate('params=>drawStation(params)', payload)
    return Image.open(io.BytesIO(base64.b64decode(encoded))).convert('RGB')


def boot(browser, url, exhibit):
    page = browser.new_page(viewport=dict(width=960, height=540))
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    rev = page.evaluate(LOAD.replace('640px;height:360px', '960px;height:540px'), WORLD)
    setup = page.evaluate(SETUP, dict(key=WORLD, exhibit=exhibit))
    return page, dict(revision=rev, **setup)

def photographs(before, live, camera, output):
    saved, frames = {}, {}
    for renderer in SIZES:
        for zoom in (1, 2):
            prefix = f'{renderer}-{zoom}x-'
            prior = read(before, camera, renderer, zoom, 'before', 0)
            for stage, elapsed in STILLS:
                frame = read(live, camera, renderer, zoom, stage, elapsed)
                if stage=='before':
                    assert frame.tobytes()==prior.tobytes()
                    frame = prior
                if stage=='home':
                    for t,reduced in ((6100,False),(0,True)):
                        last = read(live,camera,renderer,zoom,'travel',t,reduced)
                        assert frame.tobytes()==last.tobytes(), (prefix,t)
                name = prefix+stage
                path = output/(name+'.webp')
                frame.save(path, quality=94, method=4)
                saved[name] = dict(stage=stage, elapsed=elapsed, rgb=digest(frame.tobytes()),
                                   sha256=digest(path.read_bytes()))
                if prefix=='webgl-2x-':
                    frames[stage] = frame
            assert len({saved[prefix+k]['rgb'] for k,_ in STILLS})==len(STILLS)
            restored = read(live,camera,renderer,zoom,'before',0)
            assert restored.tobytes()==prior.tobytes()
            assert live.evaluate('()=>ordinaryIntact()')
            print(prefix,'parked, reduced motion, final time and restoration match',flush=True)
    comparison = Image.new('RGB',(1920,540))
    comparison.paste(frames['before'])
    comparison.paste(frames['home'],(960,0))
    comparison.save(output/'comparison.webp',lossless=True,method=2)
    return saved


def record(page, camera):
    samples, times, starts = [], [], {}
    for stage, duration in [('ready',3000),('clear',1000),('travel',6100),('home',1900)]:
        starts[stage] = len(samples)
        print('Capturing', stage, starts[stage],flush=True)
        for t in range(0,duration,50 if stage!='home' else duration):
            samples.append(read(page,camera,'webgl',2,stage,t,watch=stage=='ready'))
            times.append(50 if stage!='home' else duration)
    assert (len(samples),sum(times))==(203,12000)
    return samples,times,starts


def encode(output, samples, times, starts):
    # libwebp can merge consecutive repeats. Accumulate their durations
    # before comparing decoded frames against the raw samples.
    def runs(hashes,durations):
        result=[]
        for h,t in zip(hashes,durations,strict=True):
            if result and h==result[-1][0]:
                result[-1][1]+=t
            else:
                result.append([h,t])
        return result

    rgb = [digest(image.tobytes()) for image in samples]
    assert len(set(rgb))>128
    path = output/'haulback.webp'
    samples[0].save(path,save_all=True,append_images=samples[1:],duration=times,
                    lossless=True,method=2,loop=0)
    recovered, delays = [], []
    with Image.open(path) as movie:
        assert movie.size==(960,540)
        for n in range(movie.n_frames):
            movie.seek(n)
            recovered.append(digest(movie.convert('RGB').tobytes()))
            delays.append(movie.info['duration'])
    assert runs(rgb,times)==runs(recovered,delays)
    return dict(stageStarts=starts, fps=20, durationMs=sum(times), sampledRgb=rgb,
                frameMs=times, uniqueFrames=len(set(rgb)), decodedFrames=len(recovered),
                sha256=digest(path.read_bytes()), losslessVerified=True)


MOTION = """async ()=>{
 const {carriageState}=await import('/assets/worlds/kestrel-cableway/haulback.js');
 const {stationFaces}=await import('/assets/worlds/kestrel-cableway/haul-station.js');
 const {parked,changed,relay}=trip;
 const hall=changed.meshes.find(m=>m.id==='kestrel-winch-hall');
 const roof=hall.faces.filter(f=>f.material==='zinc').flatMap(({indices})=>{
   const [a,b,c,d]=indices.map(i=>hall.vertices[i]);
   return [[a,b,c],[a,c,d]];
 }).filter(ps=>ps.some(([x,y,z])=>x>=5&&y>4.5&&z< -6));
 if(!roof.length)throw Error('No zinc planes');
 const origin=carriageState({stage:'travel',elapsed:0}).position;
 const floorId=relay.faces.slice(relay.carStart).findIndex(f=>f.indices.length===4&&
   f.indices.every(i=>Math.abs(relay.vertices[i][1]-origin[1])<.00001));
 if(floorId<0)throw Error('No physical underside');
 const ordinary={stage:'ready',elapsed:0,still:false,code:'sls'};
 const player={haulback:ordinary};
 const sample=active=>changed.viewFaces(player,7.29,{active,player});
 if(sample(true)?.length || parked.viewFaces(player,7.29,{active:false,player})?.length)
   throw Error('Motion outside the exhibit');
 const fixed=stationFaces(carriageState(ordinary));
 const lip=Math.max(...fixed.flatMap(f=>f.points.filter(([x,y,z])=>
   x>3&&x<13&&z< -10.8&&y<=origin[1]-1).map(p=>p[1])));
 if(lip<4.85||lip>4.88)throw Error('Platform edge');
 const cut=(ps,j,b,s)=>{
   const out=[];
   for(let i=0;i<ps.length;i++){
     const a=ps[i],c=ps[(i+1)%ps.length],keep=s*(a[j]-b)>=0;
     if(keep)out.push(a);
     if(keep!==(s*(c[j]-b)>=0)){
       const t=(b-a[j])/(c[j]-a[j]);
       out.push(a.map((v,k)=>v+t*(c[k]-v)));
     }
   }
   return out;
 };
 let prev=-1,peakTilt=0,rolling=0,firstContact=null,roofGap=1,minimum=1,steps=0;
 let tightest,under,arrival,peakFaces=0;
 for(let elapsed=0;elapsed<=6100;elapsed+=5){
   player.haulback={...ordinary,stage:'travel',elapsed};
   const state=carriageState(player.haulback);
   const {progress,position,tilt,t}=state;
   if(progress<prev||progress>1||!position.every(Number.isFinite))throw Error('Clock error');
   if(elapsed<=850&&progress!==0)throw Error('Car moved before take-up');
   if(!rolling&&progress>0)rolling=elapsed;
   prev=progress;steps++;
   peakTilt=Math.max(peakTilt,Math.abs(tilt));
   const faces=sample(false);
   peakFaces=Math.max(peakFaces,faces.length);
   if(elapsed%50===0 && faces.some(f=>f.points.some(p=>!p.every(Number.isFinite))))throw Error('Invalid frame');
   const points=faces[stationFaces(state).length+16+floorId].points;
   const xs=points.map(p=>p[0]),zs=points.map(p=>p[2]),ys=points.map(p=>p[1]);
   const x0=Math.min(...xs),x1=Math.max(...xs),z0=Math.min(...zs),z1=Math.max(...zs);
   if(x1-x0<3.68||Math.abs(z1-z0-2.17)>1e-6)throw Error('Incorrect underside');
   const lower=Math.min(...ys)-lip;
   if(lower<minimum){minimum=lower;tightest=elapsed;}
   // Clip each roof triangle against the footprint in plan. Roof and
   // underside are planar within each clipped polygon, so test its corners.
   for(const triangle of roof){
     if(triangle.every(p=>p[0]<x0)||triangle.every(p=>p[2]>z1))continue;
     const poly=cut(cut(cut(cut(triangle,0,x0,1),0,x1,-1),2,z0,1),2,z1,-1);
     for(const [x,y,z] of poly){
       const bottom=ys[0]+Math.tan(tilt)*(x-xs[0]),gap=bottom-y;
       if(gap<0 && firstContact===null)firstContact=elapsed;
       if(gap<roofGap){roofGap=gap;under={elapsed,x,y,z,bottom};}
     }
   }
   arrival={progress,t,position};
 }
 if(minimum<=0||firstContact!==null||roofGap<=0||prev!==1||rolling!==855||arrival.t!==.125)throw Error('Dock approach');
 return {steps,stepMs:5,origin,arrival,peakTilt,peakFaces,lip,minimum,tightest,
         firstContact,roofGap,under,activeClean:true};
}"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original')
    parser.add_argument('release')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        before, source = boot(browser, args.original, False)
        live, updated = boot(browser, args.release, True)
        assert source['faces']==updated['faces']
        assert source['relaySha256']==updated['relaySha256']
        camera = updated['camera']
        geometry = live.evaluate(MOTION)
        shots = photographs(before, live, camera, args.output)
        samples = record(live, camera)
        version = browser.version
    movie = encode(args.output,*samples)
    write(args.output/'replay.json',dict(before=source,candidate=updated,chrome=version,
          stills=shots,motion=movie,geometry=geometry))
    print(movie['uniqueFrames'],'unique frames from',len(samples[0]),'samples')


if __name__=='__main__':
    main()
