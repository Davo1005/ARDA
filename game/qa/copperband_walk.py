"""Breakwater · private camera walk with real Explore inputs and a controlled browser clock."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
import datetime
import gzip
import json
import math

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/copperband/walk'
SIZES=((1120,790),(320,568))
CODES=('shipped','trial')
OBSERVE="""async()=>{
 const {ArenaView}=await import('/arena.js'),{SoloCamera}=await import('/solo-camera.js');
 const step=SoloCamera.prototype.step,draw=ArenaView.prototype.render;
 window.frames=[];
 SoloCamera.prototype.step=function(dt,...args){
   const pose=step.call(this,dt,...args);
   window.body={...pose,dt};
   return pose;
 };
 ArenaView.prototype.render=function(view,players,heading,...args){
   const result=draw.call(this,view,players,heading,...args);
   if(this.canvas.id==='inspect-view'){
     window.revision=this.layout.mapRevision;
     const row={phase:window.phase,body,x:view.x,z:view.z,
       eye:view.y+1.33-(view.crouching?.38:0),yaw:view.yaw,heading,zoom:this.exploreMagnified};
     window.pose=row;
     queueMicrotask(()=>{
       row.compass=document.querySelector('#inspect-heading').textContent;
       if(row.phase)frames.push(row);
     });
   }
   return result;
 };
}"""


def run(browser,url,tag,size,folder):
    from playwright.sync_api import expect
    w,h=size
    touch=w==320
    page=browser.new_page(viewport=dict(width=w,height=h),is_mobile=touch,has_touch=touch,reduced_motion='reduce')
    page.set_default_timeout(7000)
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    start=datetime.datetime(2026,12,20,10,0,tzinfo=datetime.timezone.utc)
    page.clock.install(time=start)
    page.goto(url.rstrip('/')+'/?world=harbor',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    page.evaluate(OBSERVE)
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key','harbor',timeout=20000)
    shots={}
    def press(key):
        control=page.locator('#inspect-'+key)
        control.tap() if touch else control.press('Enter')

    def phase(label):
        page.evaluate('key=>window.phase=key',label)

    def tick(n):
        page.clock.run_for(n*16)

    def snap(key):
        name=f'{tag}-{w}-{key}.jpg'
        image=page.screenshot(path=folder/name,quality=91)
        shots[key]=dict(file=name,sha256=sha256(image).hexdigest(),index=page.evaluate('frames.length-1'))

    press('lobby')
    page.wait_for_function('window.pose?.zoom===false')
    origin=page.evaluate('pose.body')
    press('story')
    page.wait_for_function('pose.zoom && Math.abs(pose.x+3.529)<.00001')
    entry=page.evaluate('pose')
    press('heading')
    page.wait_for_function('pose.yaw===0')
    page.locator('#inspect-view').focus()
    if touch:
        session=page.context.new_cdp_session(page)
        def finger(action,key=None):
            points=[]
            if key:
                button=page.locator('#inspect-touch [data-key="'+key+'"]')
                box=button.bounding_box()
                assert button.evaluate('e=>{let b=e.getBoundingClientRect();return e.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2))}')
                points=[dict(id=1,x=box['x']+box['width']/2,y=box['y']+box['height']/2)]
            session.send('Input.dispatchTouchEvent',dict(type='touch'+action,touchPoints=points))

    def leg(label,count,forward=True):
        phase(label)
        key='ArrowUp' if forward else 'ArrowDown'
        if touch:
            finger('Start',key)
        else:
            page.keyboard.down(key)
        tick(count)
        if touch:
            finger('End')
        else:
            page.keyboard.up(key)

    def magnify(label):
        phase(label)
        if touch:
            b=page.locator('#inspect-magnify').bounding_box()
            page.touchscreen.tap(b['x']+b['width']/2,b['y']+b['height']/2)
        else:
            page.keyboard.press('z')
        tick(2)

    page.clock.pause_at(start+datetime.timedelta(minutes=2))
    tick(3)
    phase('north')
    tick(2)
    snap('start')
    leg('out',15)
    snap('away')
    leg('back',15,False)
    snap('home')
    def crouch(active):
        if touch:
            page.locator('#inspect-pace').select_option('crouch' if active else 'walk')
        elif active:
            page.keyboard.down('c')
        else:
            page.keyboard.up('c')

    phase('down')
    crouch(True)
    tick(2)
    snap('low')
    leg('crouchOut',26)
    leg('crouchBack',26,False)
    phase('stand')
    crouch(False)
    tick(2)
    if not touch:
        phase('jump')
        page.keyboard.press('j')
        tick(16)
        snap('jump')
        tick(19)
    # A held release only stops immediately after the 125 ms minimum touch.
    phase('turn')
    if touch:
        finger('Start','ArrowRight')
    else:
        page.keyboard.down('ArrowRight')
    tick(8)
    if touch:
        finger('End')
    else:
        page.keyboard.up('ArrowRight')
    leg('half',8)
    snap('mid')
    magnify('zoomOff')
    snap('wide')
    leg('wideWalk',8)
    leg('wideBack',8,False)
    magnify('zoomOn')
    leg('return',8,False)
    tick(2)
    phase(None)
    frames=page.evaluate('frames')
    if touch:
        session.detach()
    page.clock.resume()
    press('frontline')
    expect(page.locator('#inspect-story')).to_have_text('Follow the sand')
    page.wait_for_function('p=>Math.hypot(p.x-body.x,p.z-body.z)<1e-8&&!pose.zoom',arg=origin)
    restored=page.evaluate('pose.body')
    revision=page.evaluate('revision')
    page.close()
    assert not errors,errors
    return dict(viewport=[w,h],input='touch' if touch else 'keyboard',revision=revision,
                origin=origin,restored=restored,entry=entry,frames=frames,shots=shots,errors=errors)


def capture(folder,urls):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    records={}
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for tag,url in zip(CODES,urls,strict=True):
            scripts={f:sha256(urlopen(url+'/'+f,timeout=8).read()).hexdigest()
                     for f in ('solo-camera.js','client.js','frontline-tour.js')}
            runs=[]
            for size in SIZES:
                row=run(browser,url,tag,size,folder)
                runs.append(row)
                print(tag,size,len(row['frames']),flush=True)
                (folder/f'{tag}-{size[0]}.json').write_text(json.dumps(row),encoding='utf8')
            records[tag]=dict(scripts=scripts,runs=runs)
    (folder/'input.json').write_text(json.dumps(records),encoding='utf8')



def check_run(tag,record,base):
    start=record['origin']
    assert all(start[k]==record['restored'][k]for k in start if k!='dt')
    assert not record['errors']
    touch=record['input']=='touch'
    assert tuple(record['viewport'])==SIZES[int(touch)]
    trial=tag=='trial'
    entry=record['entry']
    expected=.026 if trial else .18952093661032016
    assert entry['body']['yaw']==entry['yaw']==entry['heading']==expected and entry['zoom']
    assert abs(entry['eye']-(.99 if trial else .95))<1e-8
    frames=record['frames']
    counts=dict(north=2,out=15,back=15,down=2,crouchOut=26,crouchBack=26,stand=2,
                jump=0 if touch else 35,turn=8,half=8,zoomOff=3,wideWalk=8,wideBack=8,zoomOn=3,**{'return':10})
    route=[(phase,i)for phase,n in counts.items()for i in range(n)]
    assert len(frames)==len(route)
    direction=dict(out=1,back=-1,crouchOut=1,crouchBack=-1,half=1,wideWalk=1,wideBack=-1)
    history={}
    x,z,yaw=-3.529,-7.99,0
    for (label,index),row in zip(route,frames,strict=True):
        assert row['phase']==label and row['compass']=='Facing N'
        body=row['body']
        assert abs(body['dt']-.016)<1e-8 and not body['sprinting']
        low=label in ('down','crouchOut','crouchBack')
        zoom=label not in ('zoomOff','wideWalk','wideBack')
        assert body['crouching']==low and row['zoom']==zoom
        if label=='turn':
            yaw+=2.3*.016
        sign=-1 if label=='return' and index<8 else direction.get(label,0)
        length=sign*(3 if low else 6)*.016
        x+=math.sin(yaw)*length
        z+=math.cos(yaw)*length
        elapsed=(index+1)*.016 if label=='jump' else 0
        y=max(0,3*elapsed-6*elapsed**2)
        assert abs(body['y']-y)<1e-8
        assert row['x']==body['x'] and row['z']==body['z'] and math.hypot(x-row['x'],z-row['z'])<1e-8
        assert abs(row['yaw']-yaw)<1e-8 and row['yaw']==row['heading']==body['yaw']
        distance=math.hypot(x+3.529,z+7.99)
        physical=y+1.33-(.38 if low else 0)
        if trial:
            t=min(1,distance/1.2)
            eye=physical-.34*(1-t*t*(3-2*t)) if zoom else physical
        else:
            eye=physical if not zoom or y>0 or low or distance>1e-8 else physical-.38
        assert abs(row['eye']-eye)<1e-8,(tag,label,index,row,eye)
        history.setdefault(label,[]).append(row['eye'])
    expected=dict(start='north',away='out',home='back',low='down',mid='half',wide='zoomOff')
    if not touch:
        expected['jump']='jump'
    assert record['shots'].keys()==expected.keys()
    for key,item in record['shots'].items():
        assert frames[item['index']]['phase']==expected[key]
        assert sha256((base/item['file']).read_bytes()).hexdigest()==item['sha256']
    linear=history['north'][-1:]+history['out']+history['back']
    estimate=dict(frameCount=len(frames),maxWalkingStepMm=max(abs(a-b)*1000 for a,b in zip(linear,linear[1:])),
                  firstStepMm=1000*(linear[1]-linear[0]),returnStepMm=1000*(linear[-1]-linear[-2]),
                  zoomOutMm=1000*(history['zoomOff'][0]-history['half'][-1]),
                  zoomInMm=1000*(history['zoomOn'][0]-history['wideBack'][-1]),
                  crouchEyeMm=1000*history['down'][0],homeEyeMm=1000*linear[-1])
    if not touch:
        estimate.update(jumpMaxEyeMm=1000*max(history['jump']),
                        jumpFirstMm=1000*(history['jump'][0]-history['stand'][-1]))
    return {k:round(value,4) for k,value in estimate.items()}


def analyse(data,base):
    revisions={run['revision']for build in data.values()for run in build['runs']}
    assert len(revisions)==1
    a,b=[data[tag]for tag in CODES]
    for key,sha in a['scripts'].items():
        assert (sha==b['scripts'][key])==(key=='solo-camera.js')
    summary={}
    for tag in CODES:
        summary[tag]={run['input']:check_run(tag,run,base) for run in data[tag]['runs']}
    for left,right in zip(a['runs'],b['runs'],strict=True):
        for p,q in zip(left['frames'],right['frames'],strict=True):
            assert {k:v for k,v in p.items()if k!='eye'}=={k:v for k,v in q.items()if k!='eye'}
        for key in ('away','wide'):
            assert left['shots'][key]['sha256']==right['shots'][key]['sha256']
    return dict(revision=revisions.pop(),builds=summary)


def seal(folder):
    ROOT.mkdir(exist_ok=True,parents=True)
    data=json.loads((folder/'input.json').read_bytes())
    canonical={}
    for stage in CODES:
        for run in data[stage]['runs']:
            for shot in run['shots'].values():
                original=(folder/shot['file']).read_bytes()
                assert sha256(original).hexdigest()==shot['sha256']
                name=canonical.setdefault(shot['sha256'],shot['file'])
                (ROOT/name).write_bytes(original)
                shot['file']=name
    report=analyse(data,ROOT)
    raw=gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0)
    (ROOT/'frames.json.gz').write_bytes(raw)
    report.update(sha256=sha256(raw).hexdigest(),photos=len(canonical))
    (ROOT/'walk.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


def verify():
    report=json.loads((ROOT/'walk.json').read_bytes())
    raw=(ROOT/'frames.json.gz').read_bytes()
    assert sha256(raw).hexdigest()==report.pop('sha256')
    data=json.loads(gzip.decompress(raw))
    names={shot['file']for build in data.values()for run in build['runs']for shot in run['shots'].values()}
    assert len(names)==report.pop('photos')
    assert report==analyse(data,ROOT)
    print('Breakwater camera study verified across 614 frames and 26 photographs.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','seal','verify'))
    parser.add_argument('--shipped')
    parser.add_argument('--trial')
    parser.add_argument('--scratch',type=Path)
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='capture':
        capture(args.scratch,[args.shipped,args.trial])
    elif args.action=='seal':
        seal(args.scratch)
        verify()
    else:
        verify()
