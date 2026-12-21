"""Measure the real AWP projection, sight mask and weapon return on both renderers."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from itertools import product
import json
from math import dist
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))

SIZES = ((960, 540), (321, 507), (567, 219))
MODES = ('no-preference', 'reduce')
BACKENDS = ('webgl', 'software')
TEAMS = ('cyan', 'amber')
STAGES = ('initial', 'aim', 'reload', 'away', 'returned', 'reaim', 'released')
MODULES = ('arena.js', 'world-renderer.js', 'depot-renderer.js', 'loadout-view.js',
           'long-emitter-feedback.js', 'movement-stance.js')


PROBE = """async ({mode,sizes,backends,teams})=>{
  const {drawScopeGlass}=await import('/long-emitter-feedback.js');
  const {scopeSlot,knifeSlot,playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {MovementView}=await import('/movement-view.js');
  const {canvas,ctx}=view, native=view.depot,rows=[],images={};
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  check(view.reducedMotion.matches===(mode==='reduce')&&scopeSlot===27,'mode and scope');
  const round=n=>+n.toFixed(5);
  const device=slot=>playableTiles.find(t=>t.slot===slot).key;
  const ammo={capacity:5,loaded:4,reserve:10,reloading:false,reloadDurationMs:1780,
    reloadRemainingMs:0,reloadStartedSequence:0,reloadCompletedSequence:0,emptySequence:0};
  // Observe the actual crosshair strokes and optical rings in final canvas coordinates.
  let worldPixels=null, path=[],cross=[],rings=[],held=[],projection,targets=[];
  const point=(x,y)=>{
    const pos=ctx.getTransform().transformPoint({x,y});
    return [round(pos.x),round(pos.y)];
  };
  for(const key of ['beginPath','moveTo','lineTo','arc','stroke']){
    const draw=ctx[key].bind(ctx);
    ctx[key]=(...args)=>{
      if(key==='beginPath')path=[];
      if(key==='moveTo'||key==='lineTo')path.push(point(...args));
      if(key==='stroke'&&ctx.strokeStyle==='#16181a'&&ctx.lineWidth===1.25)cross.push(...path);
      if(key==='arc'&&args[2]>.46*Math.min(canvas.width,canvas.height))
        rings.push([...point(...args),round(args[2])]);
      return draw(...args);
    };
  }
  const drawHand=HeldDeviceView.prototype.draw;
  HeldDeviceView.prototype.draw=function(c,p,...args){
    if(c===ctx){
      held.push(p.activeSlot);
      // Read the projected scene before the weapon can cover a calibration face.
      if(targets.length)worldPixels=c.getImageData(0,0,canvas.width,canvas.height).data;
    }
    return drawHand.call(this,c,p,...args);
  };
  const faces=view.longEmitterFeedback.faces.bind(view.longEmitterFeedback);
  view.longEmitterFeedback.faces=(time,origin,camera)=>{
    projection=[round(camera.focal),round(camera.eye)];
    return faces(time,origin,camera);
  };
  // Pass four small calibration faces through the packaged depth and projection pipeline.
  // The published frames are rendered separately with these faces disabled.
  const zones=view.zoneRenderer.facesFor.bind(view.zoneRenderer);
  view.zoneRenderer.facesFor=(...args)=>zones(...args).concat(targets);
  let tick=500;
  for(const backend of backends){
    view.depot=backend==='webgl'?native:null;
    for(const [w,h] of sizes)for(const team of teams){
      canvas.style.cssText='display:block;width:'+w+'px;height:'+h+'px';
      view.smoothSmallScreens=true;
      view.movement=new MovementView();
      view.heldDevice=new HeldDeviceView();
      const sign=team==='cyan'?1:-1, yaw=sign>0?0:Math.PI;
      const crouching=team==='amber',eye=crouching ? .95 : 1.33;
      const base={id:'test',team,modelId:'fitter',spawnSequence:1,grounded:true,x:2.15,y:0,z:-8*sign,
        crouching,sprinting:!crouching,yaw,pulseSequence:0,landingSequence:0,lastLongUse:null,
        activeSlot:scopeSlot,deviceKey:device(scopeSlot),longAmmo:ammo};
      const reload={...base,longAmmo:{...ammo,reloading:true,reloadStartedSequence:1,reloadRemainingMs:971}};
      const knife={...base,activeSlot:knifeSlot,deviceKey:device(knifeSlot),longAmmo:null};
      const back={...base,longAmmo:{...ammo,reloadStartedSequence:1}};
      const f=Math.min(w*.77,h*1.25),cx=w/2,cy=h/2,r=.47*Math.min(w,h),depth=.7;
      const marker=(x,y)=>[base.x+sign*x*depth/f,eye-y*depth/f,base.z+sign*depth];
      const samples=[];
      const offsets=[[-1,-1],[1,-1],[-1,1],[1,1]];
      // Keep faces clear of the reticle markings at 3x.
      const marks=offsets.map(([sx,sy])=>({color:[255,0,255],points:
        [[-1,-1],[1,-1],[1,1],[-1,1]].map(([dx,dy])=>marker(.12*r*sx+dx*3,.12*r*sy+dy*3))}));
      const draw=(p,scope)=>{
        cross=[];rings=[];held=[];projection=null;worldPixels=null;
        view.scoped=scope;
        view.render(p,[],yaw,tick,true,[],[],[],null);
        if(scope&&p.activeSlot===scopeSlot)drawScopeGlass(ctx);
        check(canvas.width===w&&canvas.height===h&&ctx.getTransform().isIdentity,'draw context');
        check(view.depot?!view.depot.gl.getError():!!view.software,'renderer');
      };
      for(const [stage,p,scope] of [
        ['initial',base,false],['aim',base,true],['reload',reload,true],
        // Even a delayed scope flag must not magnify the replacement weapon.
        ['away',knife,true],['returned',back,false],['reaim',back,true],['released',back,false]]){
        tick+=96;
        const photo=backend==='webgl'&&((team==='cyan'&&w===960&&mode==='no-preference')||
          (team==='amber'&&w===321&&mode==='reduce'));
        if(photo){
          targets=[];
          draw(p,scope);
          images[team+'-'+stage+'.webp']=canvas.toDataURL('image/webp',.96).split(',')[1];
        }
        targets=marks;
        draw(p,scope);
        const output=ctx.getImageData(0,0,w,h).data;
        const data=worldPixels||output;
        const pixel=(x,y)=>4*(x+y*w);
        // The actual held mesh must leave the central aiming patch unobstructed.
        let covered=0;
        if(worldPixels)for(let y=Math.floor(cy)-3;y<=cy+3;y++)for(let x=Math.floor(cx)-3;x<=cx+3;x++){
          const i=pixel(x,y);
          if(output[i]!==data[i]||output[i+1]!==data[i+1]||output[i+2]!==data[i+2])covered++;
        }
        const corners=[[0,0],[w-1,0],[0,h-1],[w-1,h-1]].map(([x,y])=>
          [...data.slice(pixel(x,y),pixel(x,y)+3)]);
        const points=offsets.map(([sx,sy])=>{
          let xSum=0,ySum=0,n=0;
          for(let dy=0;dy<=.52*r;dy++)for(let dx=0;dx<=.52*r;dx++){
            const x=Math.floor(cx)+dx*sx,y=Math.floor(cy)+dy*sy,i=pixel(x,y);
            if(data[i]>=210&&data[i+1]<45&&data[i+2]>=210){
              n++;xSum+=x+.5;ySum+=y+.5;
            }
          }
          return n?[round(xSum/n),round(ySum/n),n]:[0,0,0];
        });
        samples.push({stage,covered,cross,rings,held,projection,points,corners});
      }
      rows.push({team,backend,w,h,samples});
    }
  }
  return {rows,images};
}"""


def verify(data, folder=None):
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    assert data['world']=='depot' and data['chrome']
    assert set(data['modules'])==set(MODULES)
    assert len(data['commit'])==40 and set(data['commit'])<=set('0123456789abcdef')
    for stamp in [data['worldRevision'],data['archiveSha256'],data['serverSha256'],
                  *data['modules'].values(),*data['images'].values()]:
        assert len(stamp)==64 and set(stamp)<=set('0123456789abcdef')
    assert set(data['modes'])==set(MODES)
    assert set(data['images'])=={f'{team}-{stage}.webp' for team in TEAMS for stage in STAGES}
    for team in TEAMS:
        photos=data['images']
        assert photos[team+'-initial.webp']!=photos[team+'-aim.webp']!=photos[team+'-away.webp']
        assert photos[team+'-aim.webp']==photos[team+'-reload.webp']==photos[team+'-reaim.webp']
    if folder is not None:
        for name,stamp in data['images'].items():
            image=(Path(folder)/name).read_bytes()
            assert image[8:12]==b'WEBP' and sha256(image).hexdigest()==stamp
    errors=[]
    scopes=0
    for mode,rows in data['modes'].items():
        todo=set(product(BACKENDS,SIZES,TEAMS))
        for row in rows:
            w,h,team=row['w'],row['h'],row['team']
            key=(row['backend'],(w,h),team)
            todo.remove(key)
            radius=.47*min(w,h)
            x,y=w/2,h/2
            samples=row['samples']
            assert tuple(r['stage'] for r in samples)==STAGES
            for s in samples:
                stage=s['stage']
                scoped=stage in ('aim','reload','reaim')
                factor=3 if scoped else 1
                assert abs(s['projection'][0]-min(w*.77,h*1.25)*factor)<1e-4
                assert s['projection'][1]==(1.33 if team=='cyan' else .95)
                assert s['covered']==0,(mode,key,stage,s['covered'])
                assert s['held']==([] if scoped else [35 if stage=='away' else 27])
                if scoped:
                    scopes+=1
                    assert s['corners']==[[7,9,11]]*4
                    assert len(s['rings'])==2 and len(s['cross'])==4
                    for a,b in zip(s['rings'],((x,y,radius),(x,y,radius*.996)),strict=True):
                        assert dist(a,b)<1e-4
                    for a,b in zip(s['cross'],((x-radius,y),(x+radius,y),(x,y-radius),(x,y+radius)),strict=True):
                        assert dist(a,b)<1e-4
                else:
                    assert not s['rings'] and not s['cross']
                for (u,v,count),(sx,sy) in zip(s['points'],((-1,-1),(1,-1),(-1,1),(1,1)),strict=True):
                    drift=dist((u,v),(x+sx*.12*radius*factor,y+sy*.12*radius*factor))
                    assert count>=10 and drift<=1.0,(mode,key,stage,count,drift)
                    errors.append(drift)
                assert s['points']==samples[int(scoped)]['points'],(key,stage)
        assert not todo
    return dict(frames=len(errors)//4,scopeFrames=scopes,markers=len(errors),maxErrorPx=round(max(errors),4))


def capture(game, receipt, out):
    from playwright.sync_api import sync_playwright
    from frontline_render_check import OPEN
    from prismline_art import LOAD
    import verify_web_package as package

    game,out=game.resolve(),out.resolve()
    inventory=game/'SHA256SUMS'
    record=json.loads(receipt.read_bytes())
    assert sha256(inventory.read_bytes()).hexdigest()==record['inventorySha256']
    expected={line[66:]:line[:64] for line in inventory.read_text('utf8').splitlines()}
    expected['SHA256SUMS']=record['inventorySha256']
    assert package.hashes(game)==expected and expected[package.DLL]==record['serverSha256']
    data=dict(commit=record['commit'],archiveSha256=record['sha256'],serverSha256=record['serverSha256'],
              modules={k:expected['wwwroot/'+k] for k in MODULES},world='depot',modes={},images={})
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with package.local_game(work,game,package.environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            data['chrome']=browser.version
            for mode in MODES:
                page=browser.new_page(viewport=dict(width=960,height=540),reduced_motion=mode)
                errors=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(f'http://127.0.0.1:{server.port}/health')
                page.evaluate(OPEN)
                data['worldRevision']=page.evaluate(LOAD,'depot')
                assert data['worldRevision']==record['worlds']['depot']
                result=page.evaluate(PROBE,dict(mode=mode,sizes=SIZES,backends=BACKENDS,teams=TEAMS))
                assert not errors,errors
                data['modes'][mode]=result['rows']
                for name,image in result['images'].items():
                    raw=b64decode(image)
                    (out/name).write_bytes(raw)
                    data['images'][name]=sha256(raw).hexdigest()
                print('Captured',mode,flush=True)
                page.close()
    print(verify(data,out))
    (out/'summary.json').write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory')
    capture(**vars(args))
