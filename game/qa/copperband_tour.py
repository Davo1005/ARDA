"""Copperband. Salt Archive Explore, field radio, the hidden well and orchard."""
from argparse import ArgumentParser
from copy import deepcopy
from base64 import b64decode
import gzip
from math import atan2, degrees
from hashlib import sha256
from pathlib import Path
import json

from PIL import Image
from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE
from brinefold_tour_check import check

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/copperband/story'
WORLD='salt-archive'
STAGES=('before','after')
SIZES=((1120,790),(320,568))
ROUTE=('dish salt wall eye wall fox case error case band cold band core band core dish '
       'dish salt wall fox case band core band core dish '
       'dish wall eye salt dish wall fox wall fox case error fox case band cold case').split()
EXTRA=('wide','expanded','expanded1','water','harvest')
FRAMES=('default','expanded','wide','expanded1')
# Button index, caption, next stage and selected slot.
SURVEY=(
    (0,'Left','wrong',0),(0,'Retry','map',None),
    (1,'Middle','wrong',1),(0,'Retry','map',None),
    (2,'Right','water',2),(0,'Replay','water',2),(1,'Again','map',None),
    (2,'Right','water',2),(2,'Seeds','packets',None),
    (0,'Pear','sealed',0),(0,'Retry','packets',None),
    (2,'Plum','sealed',2),(0,'Retry','packets',None),
    (1,'Cherry','wheel',1),(1,'Seeds','packets',None),
    (1,'Cherry','wheel',1),(0,'Draw water','harvest',1),
    (0,'Replay','harvest',1),(1,'Again','packets',None),
    (1,'Cherry','wheel',1),(0,'Draw water','harvest',1),(2,'Map','map',None)
)
def read(path):
    return json.loads(path.read_bytes())


def write(path,data):
    path.write_bytes((json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode())


def wide(browser,url,folder,touch):
    w,h=SIZES[int(touch)]
    page=browser.new_page(viewport=dict(width=w,height=h),is_mobile=touch,has_touch=touch,reduced_motion='reduce')
    page.set_default_timeout(14000)
    errors,stops=[],[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.goto(url.rstrip('/')+'/?world='+WORLD,wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').tap() if touch else page.locator('#arda-intro-skip').press('Enter')
    page.evaluate(OBSERVE.replace('window.visit =','window.sheet=p.survey??null; window.visit ='))
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key',WORLD,timeout=20000)
    clue=page.locator('#inspect-arrival-text')


    def press(control,label=None):
        button=page.locator('#inspect-'+control)
        if label:
            expect(button).to_have_text(label)
        expect(button).to_be_in_viewport()
        if touch:
            button.tap()
        else:
            button.press('Enter')

    def capture(name,x,z,zoom,expanded=False,stage=None,slot=None):
        page.wait_for_function("""([x,z,on,stage,slot])=>visit.zoom===on&&
          Math.hypot(visit.x-x,visit.z-z)<1e-5&&(!stage?!sheet:
          (sheet?.still&&sheet.stage===stage&&sheet.slot===slot))""",arg=[x,z,zoom,stage,slot])
        page.evaluate("()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))")
        visible=page.evaluate("""()=>{
          const canvas=document.querySelector('#inspect-view'),rect=canvas.getBoundingClientRect();
          return {width:canvas.width,height:canvas.height,expanded:document.querySelector('#inspect-panel').classList.contains('expanded-view'),
                  fits:rect.left>=0&&rect.right<=innerWidth&&rect.top>=0&&rect.bottom<=innerHeight&&
                       document.documentElement.scrollWidth<=innerWidth};
        }""")
        assert visible['expanded']==expanded and visible['fits'],visible
        row=dict(step=name,camera=page.evaluate('visit'),surface=visible)
        if stage:
            row.update(stage=stage,slot=slot)
        if name in FRAMES:
            row['samples']=page.evaluate(PIXELS)
        if name in EXTRA and all(v['step']!=name for v in stops):
            row['file']=f'{name}-{w}.jpg'
            page.screenshot(path=folder/row['file'],quality=94)
        stops.append(row)

    press('lobby')
    page.wait_for_function("window.arena?.world==='salt-archive' && window.visit?.zoom===false")
    revision=page.evaluate('window.arena.mapRevision')
    origin=page.evaluate('visit')
    press('story','Find the well')
    press('story','Salt')
    expect(clue).to_contain_text('Salt peaks')
    for zoom in (True,False):
        if not zoom:
            press('magnify')
        capture('default' if zoom else 'wide',14.661,-15.86,zoom)
        press('expand')
        capture('expanded' if zoom else 'expanded1',14.661,-15.86,zoom,True)
        press('expand')
    press('magnify')
    page.wait_for_function("visit.zoom")
    for action,label in ((0,'Wall'),(1,'Fox'),(0,'Case'),(1,'Three'),(0,'Rust')):
        press('story-other' if action else 'story',label)
    press('thread','Mark well')
    capture('map',6.6,19.25,True,stage='map')
    for button,label,stage,slot in SURVEY:
        press(('story','story-other','story-third')[button],label)
        capture(stage,6.6,19.25,True,stage=stage,slot=slot)
    press('frontline','Return to start')
    expect(page.locator('#inspect-story')).to_have_text('Find the well')
    expect(page.locator('#inspect-thread')).to_have_text('Mark well')
    page.wait_for_function("""p=>!sheet&&Object.keys(p).every(k=>
      k==='yaw'?Math.abs(visit.yaw-p.yaw)<1e-10:visit[k]===p[k])""",arg=origin)
    press('close')
    expect(page.locator('#inspect-lobby')).to_be_visible()
    page.close()
    assert not errors,errors
    return dict(revision=revision,origin=origin,wide=stops)


# Same public camera projection as the game. Coordinates in the radio's local
# space are scaled to the existing cover. Collect pixels before JPEG compression.
PIXELS="""()=>{
  const canvas=document.querySelector('#inspect-view'),{width:w,height:h}=canvas;
  const context=canvas.getContext('2d'),buffer=context.getImageData(0,0,w,h).data;
  const {x,y,z,crouch,zoom,yaw}=window.visit;
  const focal=Math.min(.77*w,1.25*h)*(zoom?2:1),eye=y+1.33-(crouch?.38:0);
  const s=Math.sin(yaw),c=Math.cos(yaw);
  const project=(u,v,d)=>{
    const X=14.5+u*2.75-x,Z=-13-1.2*d-z,depth=X*s+Z*c;
    return [w/2+focal*(X*c-Z*s)/depth,h/2-focal*(v*1.85-eye)/depth];
  };
  const sample=(...p)=>{
    const [u,v]=project(...p).map(Math.floor);
    if(u<0||v<0||u>=w||v>=h)return null;
    const k=4*(v*w+u);
    return {u,v,rgb:Array.from(buffer.slice(k,k+3))};
  };
  const bands=[.18,.094,.138].map((span,i)=>sample(.075+span*.5,.814-.035*i,.4045));
  const register=[[-.15,.017],[.15,.017],[.02,-.104],[-.052,-.137]].map(([u,v])=>
      sample(.294+u*.116,.775+v*.215,.401+.39*(.539-.515)));
  const copies=[[.17,.679,.37025,.257,.109],[.372,.398,.45125,.126,.221]].map(([u,v,d,a,b])=>
    Array.from({length:6},(_,i)=>{const angle=(i+.5)*Math.PI/3;
      return sample(u+.13*Math.cos(angle)*Math.min(a,b*1.85/2.75),v+.13*Math.sin(angle)*b,d+.00088);
    }));
  const rims=[.045,.12,.27].map(u=>Array.from({length:8},(_,i)=>{
    const a=Math.PI/4*i;
    return project(u+.021*Math.cos(a),.632+.033*Math.sin(a),.3985);
  }));
  const xs=rims.flat().map(p=>p[0]),ys=rims.flat().map(p=>p[1]);
  const left=Math.max(0,Math.floor(Math.min(...xs))-3),top=Math.max(0,Math.floor(Math.min(...ys))-3),
        width=Math.min(w,Math.ceil(Math.max(...xs))+3)-left,height=Math.min(h,Math.ceil(Math.max(...ys))+3)-top;
  const pixels=context.getImageData(left,top,width,height).data;
  let raw='';
  for(let i=0;i<pixels.length;i+=4096)raw+=String.fromCharCode(...pixels.slice(i,i+4096));
  return {bounds:[left,top,width,height],rims,bands,register,copies,rgba:btoa(raw)};
}"""

def record(url,folder,touches):
    folder.mkdir(exist_ok=True,parents=True)
    results=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for touch in touches:
            row=check(browser,url,folder,touch)
            row.update(wide(browser,url,folder,touch))
            results.append(row)
            print(row['width'],row['revision'],len(row['visits']),flush=True)
    return results


def pictures(row):
    return {visit['file'] for visit in row['visits']+row['wide'] if 'file' in visit}


def validate(row):
    w,h=row['width'],row['height']
    assert (w,h)==SIZES[int(row['touchEmulation'])] and not row['errors']
    assert [v['step']for v in row['visits']]==ROUTE
    assert pictures(row)=={f'{step}-{w}.jpg'for step in (*set(ROUTE),*EXTRA)}
    choices=set()
    for i,v in enumerate(row['visits']):
        if i not in (0,16,26):
            choices.add((ROUTE[i-1],ROUTE[i]))
        assert v['camera']['zoom']==(i<17 or i>=26)
        assert v['sceneHeight']>=120
        if v['step'] in ('wall','eye','fox','band','cold','core'):
            assert v['walk']['clearance']>.45 and v['walk']['metres']>.25
        if v['step']=='error':
            assert 'Missing record' in v['text']
    assert len(choices)==20 and all(sum(x==src for x,y in choices)==2 for src in set(ROUTE))
    assert [v['step'] for v in row['wide'][:4]]==list(FRAMES)
    survey=[(v['stage'],v['slot'])for v in row['wide'][4:]]
    assert survey==[('map',None)]+[(stage,slot) for _,_,stage,slot in SURVEY]
    assert len(set(zip(survey,survey[1:])))==18
    for i,v in enumerate(row['wide']):
        assert v['surface']['expanded']==(i in (1,3)) and v['surface']['fits']
        if i>=4:
            assert v['camera']['zoom'] and v['camera']==row['wide'][4]['camera']
            assert v['camera']['x']==6.6 and v['camera']['z']==19.25
            continue
        assert v['camera']==row['visits'][1 if i<2 else 17]['camera']
        sample=v['samples']
        assert len(sample['rims'])==3 and all(len(rim)==8 for rim in sample['rims'])
        assert [len(copy) for copy in sample['copies']]==[6,6]
        assert all(p for copy in sample['copies'] for p in copy)
        full=(i>1 or (i==1 and row['touchEmulation']))
        assert [bool(p) for p in sample['bands']]==[full,full,True]
        assert [bool(p) for p in sample['register']]==[full,True,True,True]
        for j,p in enumerate(sample['bands']):
            if p:
                r,g,b=p['rgb']
                assert r>190 and (g>170 and b>110 if j!=1 else g<155 and b<95)


def buffer(sample):
    if 'rgba' in sample:
        data=b64decode(sample['rgba'])
    else:
        data=gzip.decompress((ROOT/sample['file']).read_bytes())
        assert sha256(data).hexdigest()==sample['sha256']
    assert len(data)==4*sample['bounds'][2]*sample['bounds'][3]
    return data


def inside(points,u,v):
    # Winding after the projection into screen coordinates with Y downwards.
    for (x,y),(x1,y1) in zip(points,points[1:]+points[:1]):
        if (u-x)*(y1-y)<(v-y)*(x1-x):
            return False
    return True


def delta(left,right):
    for key in ('bounds','bands','register','copies'):
        assert left[key]==right[key],key
    for a,b in zip(left['rims'],right['rims'],strict=True):
        for p,q in zip(a,b,strict=True):
            assert all(abs(x-y)<1e-7 for x,y in zip(p,q,strict=True))
    a,b=buffer(left),buffer(right)
    x,y,w,h=left['bounds']
    rims=left['rims']
    changed=[0]*3
    bright=[0]*3
    pale=[[] for _ in rims]
    outside=0
    for k in range(0,len(a),4):
        if a[k:k+3]==b[k:k+3]:
            continue
        u,v=x+(k//4)%w+.5,y+(k//4)//w+.5
        i=next((i for i,rim in enumerate(rims) if inside(rim,u,v)),None)
        if i is None:
            outside+=1
            continue
        changed[i]+=1
        r,g,blue=b[k:k+3]
        if r>=150 and g>=135 and blue>=105:
            bright[i]+=1
        if r>=100 and g>=100 and blue>=95 and abs(g-r)<=34 and g>=blue:
            pale[i].append((u,v))
    assert not outside and min(changed)>30 and min(bright)>=3 and all(pale),(outside,changed)
    angles=[]
    for rim,points in zip(rims,pale,strict=True):
        cx,cy=[sum(p[j]for p in rim)/8 for j in (0,1)]
        px,py=[sum(p[j]for p in points)/len(points) for j in (0,1)]
        angles.append(round(degrees(atan2(px-cx,cy-py)),1))
    assert -75<angles[0]<-20 and -5<angles[1]<45 and 45<angles[2]<86,angles
    return dict(changed=changed,outside=outside,bright=bright,pale=list(map(len,pale)),angles=angles,
                bands=sum(map(bool,left['bands'])),register=sum(map(bool,left['register'])),crystal=12)


def compare(left,right):
    validate(left)
    validate(right)
    a,b=deepcopy(left),deepcopy(right)
    assert a.pop('revision')!=b.pop('revision')
    readings={v['step']:delta(v.pop('samples'),s.pop('samples'))
              for v,s in zip(a['wide'],b['wide'],strict=True) if v['step'] in FRAMES}
    assert a==b
    return dict(width=a['width'],input='touch' if a['touchEmulation'] else 'keyboard',
                visits=len(a['visits']),wide=len(a['wide']),photos=len(pictures(a)),choices=20,
                walks=sum('walk' in v for v in a['visits']),surveyChoices=18,frames=readings,
                restored=True,replayed=True,exited=True,reducedMotion=True)


def seal(work):
    ROOT.mkdir(exist_ok=True,parents=True)
    photos,builds={},{}
    for stage in STAGES:
        src=work/f'story-{stage}'
        builds[stage]=rows=read(src/'records.json')
        assert [r['width']for r in rows]==[1120,320]
        for row in rows:
            for frame in row['wide']:
                if 'samples' in frame:
                    sample=frame['samples']
                    file=f"{stage}-{frame['step']}-{row['width']}.rgba.gz"
                    raw=b64decode(sample.pop('rgba'))
                    (ROOT/file).write_bytes(gzip.compress(raw,mtime=0))
                    sample.update(file=file,sha256=sha256(raw).hexdigest())
            for name in sorted(pictures(row)):
                raw=(src/name).read_bytes()
                photos.setdefault(name,{})[stage]=sha256(raw).hexdigest()
                (ROOT/(stage+'-'+name)).write_bytes(raw)
    matches=[compare(a,b)for a,b in zip(builds['before'],builds['after'],strict=True)]
    write(ROOT/'tour.json',dict(builds=builds,photos=photos,matches=matches))


def verify():
    data=read(ROOT/'tour.json')
    builds=data['builds']
    assert len(data['photos'])==30
    for stage in STAGES:
        names=set()
        assert len({row['revision']for row in builds[stage]})==1
        for row in builds[stage]:
            for file in pictures(row):
                path=ROOT/(stage+'-'+file)
                assert sha256(path.read_bytes()).hexdigest()==data['photos'][file][stage]
                with Image.open(path)as image:
                    assert image.size==(row['width'],row['height'])
                    image.verify()
                names.add(file)
        assert names==data['photos'].keys()
    assert builds['before'][0]['revision']!=builds['after'][0]['revision']
    assert data['matches']==[compare(a,b)for a,b in zip(builds['before'],builds['after'],strict=True)]
    print('Verified 84 story visits, 54 framing and survey checks and 30 pairs of public screenshots.')


def live(url,touch,folder):
    run,=record(url,Path(folder),[touch])
    data=read(ROOT/'tour.json')
    index=int(touch)
    builds=data['builds']
    assert builds['after'][index]['revision']==run['revision']
    result=compare(builds['before'][index],run)
    for step,values in result['frames'].items():
        preview=data['matches'][index]['frames'][step]
        for actual,expected in zip(values['changed'],preview['changed'],strict=True):
            assert abs(actual-expected)<=max(4,.03*expected),(step,actual,expected)
    return dict(result,browserErrors=[],sameAsPreview=True,revision=run['revision'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',help='Recording URL, seal, verify or live')
    parser.add_argument('folder',type=Path,nargs='?')
    parser.add_argument('--url')
    parser.add_argument('--touch',action='store_true')
    args=parser.parse_args()
    if args.action=='seal':
        seal(args.folder)
        verify()
    elif args.action=='verify':
        verify()
    elif args.action=='live':
        print(live(args.url,args.touch,args.folder))
    else:
        results=record(args.action,args.folder,[False,True])
        write(args.folder/'records.json',results)
