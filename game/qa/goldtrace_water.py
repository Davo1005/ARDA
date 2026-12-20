"""Private depth-tested paint study. Intercept two module responses in this browser tab only."""
import argparse
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import expect, sync_playwright

from goldtrace_tug import PROBE, OBSERVE, STOPS, ROUTE, WORLD

HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'verification/arda-worlds/goldtrace/water'
PAINT=HERE/'goldtrace_water.js'
ROUTING={
    'client.js': ('      if(detail?.mirror!=null){',
                  '      if(detail?.signal==="water" && inspectionArena.world==="harbor")view={...view,tugWater:true};\n'),
    'scene.js': ('export const worldScene=withDrawdown(withPilotLanding(withMendingShed(harbor)));',
                 'export const worldScene={...withDrawdown(withPilotLanding(withMendingShed(harbor))),viewFaces:tugSignal};')
}


def patch(route,hashes):
    response=route.fetch()
    key=response.url.split('?')[0].rsplit('/',1)[-1]
    old,new=ROUTING[key]
    source=response.text()
    assert source.count(old)==1,key
    hashes[key]=sha256(source.encode()).hexdigest()
    replacement=(new+old if key=='client.js' else PAINT.read_text('utf8')+'\n'+new)
    route.fulfill(response=response,body=source.replace(old,replacement))


# Record the actual Explore camera. One extra render without our flag, then the
# same original frame, isolates the mark from weather, zoom and layout changes.
INSTRUMENT=OBSERVE.replace('window.arena =',r"""
  window.tugView=this;
  window.enabledMark=!!p.tugWater;
  window.repeatMark=(flag,software)=>{
    const gpu=this.depot;
    if(software)this.depot=null;
    try{draw.call(this,{...p,tugWater:flag},...args)}
    finally{this.depot=gpu}
  };
  window.arena =""")

COMPARE=r"""software=>{
  const view=window.tugView,{ctx,canvas,scene}=view, p=visit;
  const {width:w,height:h}=canvas;
  const get=()=>ctx.getImageData(0,0,w,h).data;
  const mode={active:false,player:{tugWater:true}};
  const paint=scene.viewFaces(p,1.33,mode);
  if(!paint?.length || scene.viewFaces({...p,z:-18.5},1.33,mode)?.length || scene.viewFaces(p,1.33,{...mode,active:true})?.length ||
     scene.viewFaces(p,1.33,{...mode,player:{}})?.length)throw Error('Exposure guard');
  const s=Math.sin(p.yaw),c=Math.cos(p.yaw),f=Math.min(w*.77,h*1.25)*(p.zoom?2:1);
  const project=([x,y,z])=>{
    const a=x-p.x,b=z-p.z,d=a*s+b*c;
    return [w/2+f*(a*c-b*s)/d,h/2-f*(y-1.33)/d];
  };
  const model=scene.meshes.find(m=>m.id==='frontline-folio');
  const corners=model.faces[459].indices.map(i=>project(model.vertices[i]));
  const inside=(x,y)=>{
    const sides=corners.map(([a,b],k)=>{
      const [m,n]=corners[(k+1)%4];
      return (m-a)*(y-b)-(n-b)*(x-a);
    });
    return sides.every(v=>v>=0)||sides.every(v=>v<=0);
  };
  try{
    repeatMark(false,software);
    const base=get();
    repeatMark(true,software);
    const delivered=get();
    repeatMark(false,software);
    const control=get();
    let changes=0,outside=0,drift=0,strong=0,left=w,right=-1,top=h,bottom=-1;
    for(let i=0;i<base.length;i+=4){
      if(base[i]!==control[i]||base[i+1]!==control[i+1]||base[i+2]!==control[i+2])drift++;
      const delta=Math.max(...[0,1,2].map(k=>Math.abs(delivered[i+k]-base[i+k])));
      if(!delta)continue;
      const x=i/4%w,y=Math.floor(i/4/w);
      changes++; if(delta>=64)strong++;
      if(!inside(x+.5,y+.5))outside++;
      left=Math.min(x,left);top=Math.min(y,top);right=Math.max(x,right);bottom=Math.max(y,bottom);
    }
    return {changes,outside,strong,drift,guards:true,box:[left,top,right,bottom],faces:paint.length,
      triangles:paint.reduce((n,p)=>n+p.points.length-2,0)};
  }finally{repeatMark(window.enabledMark,false)}
}"""


def capture(browser,url,out,width,height,*,study=True):
    touch=width==360
    page=browser.new_page(viewport={'width':width,'height':height},
                          is_mobile=touch,has_touch=touch,device_scale_factor=1)
    page.set_default_timeout(12000)
    session=page.context.new_cdp_session(page)
    errors,frames,controls,hashes=[],[],[],{}
    page.on('pageerror',lambda e:errors.append(str(e)))
    if study:
        for name in ('client.js','assets/worlds/harbor/scene.js'):
            page.route('**/'+name+'*',lambda route:patch(route,hashes))
    else:
        # Exercise the unmodified build and keep the three response digests.
        for name in ('client.js','assets/worlds/harbor/scene.js','assets/worlds/harbor/sounding.js'):
            response=page.request.get(url+'/'+name)
            assert response.ok
            hashes[name]=sha256(response.body()).hexdigest()
    page.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')

    def press(name):
        control=page.locator('#'+name)
        expect(control).to_be_in_viewport()
        if touch:
            control.tap()
        else:
            control.press('Enter')

    press('arda-intro-skip')
    page.evaluate(INSTRUMENT)
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key',WORLD)
    press('inspect-lobby')
    page.wait_for_function("window.arena?.world==='harbor' && window.visit?.zoom===false")
    origin,revision=page.evaluate('[visit,arena.mapRevision]')
    clue=page.locator('#inspect-arrival-text')
    badge=page.locator('#inspect-signal')
    for lap,steps in enumerate((ROUTE,ROUTE[:2])):
        expect(page.locator('#inspect-story')).to_have_text('Follow the sand')
        press('inspect-story')
        expect(clue).to_contain_text('Water tug · ')
        for step,action,other in steps:
            name,x,z,phrase,phase=STOPS[step]
            control='inspect-story-other' if other else 'inspect-story'
            expect(page.locator('#'+control)).to_have_text(action)
            press(control)
            expect(clue).to_contain_text(phrase)
            expect(badge).to_have_attribute('data-stage',phase)
            page.wait_for_function('([x,z])=>visit.zoom && Math.hypot(visit.x-x,visit.z-z)<1e-5',arg=[x,z])
            water=step=='water'
            assert page.evaluate('enabledMark')==water and badge.locator('.pilot-water').is_visible()==water
            controls.append(dict(step=step,lap=lap,phase=phase,mark=water))
            if step not in ('hoist','water'):
                continue
            stage='reset' if lap else step
            for zoom in (2,1):
                if zoom==1:
                    page.emulate_media(reduced_motion='reduce')
                    press('inspect-magnify')
                    page.wait_for_function('!visit.zoom')
                page.evaluate('document.fonts.ready.then(()=>true)')
                page.wait_for_timeout(550)
                camera=page.evaluate('visit')
                screen=page.evaluate(PROBE)
                target=screen.pop('target')
                assert camera['zoom']==(zoom==2) and target['index']==459
                info=dict(stage=stage,zoom=zoom,reducedMotion=zoom==1,camera=camera,screen=screen)
                if stage!='reset' and (width!=1920 if study else water):
                    shot=session.send('Page.captureScreenshot',{'format':'webp','quality':94,'fromSurface':True})
                    raw=b64decode(shot['data'])
                    filename=f'{width}-{stage}-{zoom}x.webp'
                    (out/filename).write_bytes(raw)
                    info.update(file=filename,sha256=sha256(raw).hexdigest())
                if water:
                    assert page.evaluate('!!tugView.depot?.gl')
                    info['webgl']=page.evaluate(COMPARE,False)
                    info['canvas']=page.evaluate(COMPARE,True)
                    with page.expect_download() as saved:
                        press('inspect-postcard')
                    with Image.open(saved.value.path()) as image:
                        assert image.format=='PNG' and image.width==screen['width'] and image.height>screen['height']
                        raw=image.convert('RGBA').tobytes()[:4*image.width*screen['height']]
                        info['postcard']=sha256(raw).hexdigest()
                        assert info['postcard']==screen['rgba']
                print(width,stage,zoom,screen['width'],screen['height'],info.get('webgl'),info.get('canvas'),flush=True)
                frames.append(info)
            press('inspect-magnify')
            page.wait_for_function('visit.zoom')
            page.emulate_media(reduced_motion='no-preference')
        press('inspect-frontline')
        expect(badge).to_be_hidden()
        page.wait_for_function('p=>!enabledMark&&Object.keys(p).every(k=>p[k]===visit[k])',arg=origin)
    assert not errors,errors
    page.close()
    return dict(width=width,height=height,revision=revision,target=target,controls=controls,
                origin=origin,sources=hashes,frames=frames,reset=True)


SIZES=((360,740),(1120,900),(1920,1200))


def paint_hash():
    return sha256(PAINT.read_text(encoding='utf8').encode()).hexdigest()


def verify(data,out,*,release=None):
    baseline=json.loads((OUT.parent/'tug/photos.json').read_bytes())
    if release is None:
        assert data['paintSha256']==paint_hash()
    refs={r['width']:r for r in baseline['runs']}
    for (w,h),run in zip(SIZES,data['runs'],strict=True):
        assert (run['width'],run['height'])==(w,h)
        assert run['revision']==(release['version'] if release else refs[360]['revision']) and run['target']==baseline['target']
        assert run['reset'] and run['origin']==refs[360]['origin']
        if release:
            assert run['sources']==release['changed']
        else:
            assert run['sources']==data['runs'][0]['sources'] and set(run['sources'])==set(ROUTING)
        assert [c['phase'] for c in run['controls']]==['choose','fish','ready','water','clear','choose','fish']
        assert all(c['mark']==(c['phase']=='water') for c in run['controls'])
        assert len(run['frames'])==6
        for i,frame in enumerate(run['frames']):
            stage,zoom=frame['stage'],frame['zoom']
            assert frame['reducedMotion']==(zoom==1)
            assert stage==('hoist','water','reset')[i//2] and zoom==(2,1)[i%2]
            assert frame['camera']==refs[360]['frames'][i%2]['camera']
            screen=frame['screen']
            original=run['frames'][i%2]['screen']
            if (stage=='water' if release else stage!='reset' and w!=1920):
                path=out/frame['file']
                assert sha256(path.read_bytes()).hexdigest()==frame['sha256']
                with Image.open(path) as photo:
                    assert photo.size==(w,h)
            if stage!='water':
                assert original['rgba']==screen['rgba'] and original['windowRgba']==screen['windowRgba']
                if w in refs:
                    assert screen['rgba']==refs[w]['frames'][i%2]['canvas']['rgba']
                continue
            for mode in ('webgl','canvas'):
                test=frame[mode]
                assert test['changes']>=test['strong']>0 and not test['outside'] and not test['drift']
                assert test['guards'] and test['faces']==20 and test['triangles']==65
            assert frame['postcard']==screen['rgba']
            if w in refs:
                diff=screen['difference']
                assert diff['changed']==diff['inPane']==frame['webgl']['changes']
                assert screen['windowRgba']!=original['windowRgba']
    print('Passed 12 paired renders, 6 postcards, 6 resets and',6 if release else 8,'screenshots.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','verify'))
    parser.add_argument('--url',default='http://127.0.0.1:7251')
    parser.add_argument('--out',type=Path,default=OUT)
    args=parser.parse_args()
    path=args.out/'comparison.json'
    if args.action=='verify':
        verify(json.loads(path.read_bytes()),args.out)
        return
    args.out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        runs=[capture(browser,args.url.rstrip('/'),args.out,w,h) for w,h in SIZES]
        data=dict(paintSha256=paint_hash(),chrome=browser.version,runs=runs)
    verify(data,args.out)
    path.write_bytes((json.dumps(data,indent=2)+'\n').encode())


if __name__=='__main__':
    main()
