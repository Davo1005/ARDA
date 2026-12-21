"""Potsherd. Follow the moth and visit both sides of the portable bed."""
from argparse import ArgumentParser
from copy import deepcopy
from base64 import b64decode
import gzip
from math import hypot
from hashlib import sha256
from pathlib import Path
import json

from PIL import Image

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/potsherd/story'
WORLD='reedline-conservatory'
STAGES=('before','after')
SIZES=((1120,790),(320,568))
ROUTE=('feed notice pipe moth fault moth trail reeds trail bells vault light vault bells trail bells vault light feed '
       'feed notice pipe moth trail bells vault light vault bells trail bells vault light feed '
       'feed pipe notice moth fault pipe moth trail reeds moth').split()
FRAMES=('default','expanded','wide','expanded1','reedsDefault','reedsExpanded','reedsWide','reedsExpanded1')
EXTRA=tuple(f for f in FRAMES if f not in ('default','reedsDefault'))
TOUR=('front','cross','freight','crossBack','nursery','cuttings','lamp','cuttingsBack','nurseryBack','restore')
GUIDE=(('thread','Guide moth','watch',None),('story-third','Fly','caught',2),('story','Up','glare',None),
       ('story','Down','shade',None),('story','Left','wrong',0),('story','Retry','shade',None),
       ('story-other','Middle','wrong',1),('story','Retry','shade',None),('story-third','Right','bloom',2),
       ('story','Replay','bloom',2),('story-other','Again','watch',None))


def read(path):
    return json.loads(path.read_bytes())


def write(path,data):
    path.write_bytes((json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode())


def wide(browser,url,folder,touch):
    from playwright.sync_api import expect
    from platform_tour_check import OBSERVE

    w,h=SIZES[int(touch)]
    page=browser.new_page(viewport=dict(width=w,height=h),is_mobile=touch,has_touch=touch,reduced_motion='reduce')
    page.set_default_timeout(14000)
    errors,stops=[],[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.goto(url.rstrip('/')+'/?world='+WORLD,wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').tap() if touch else page.locator('#arda-intro-skip').press('Enter')
    page.evaluate(OBSERVE.replace('window.visit =','window.lamp=p.moonwake??null; window.visit ='))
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

    def capture(name,zoom,expanded):
        x,z=(-20,-2.4) if name in FRAMES[:4] else (-19.737,-11.706)
        page.wait_for_function("""([x,z,on])=>visit.zoom===on&&Math.hypot(visit.x-x,visit.z-z)<1e-5""",
                               arg=[x,z,zoom])
        settle()
        visible=page.evaluate("""()=>{
          const canvas=document.querySelector('#inspect-view'),rect=canvas.getBoundingClientRect();
          return {inset:[rect.left,innerWidth-rect.right,rect.top,innerHeight-rect.bottom,innerWidth-document.documentElement.scrollWidth],width:canvas.width,height:canvas.height,expanded:document.querySelector('#inspect-panel').classList.contains('expanded-view'),
                  fits:rect.left>=0&&rect.right<=innerWidth&&rect.top>=0&&rect.bottom<=innerHeight&&
                       document.documentElement.scrollWidth<=innerWidth};
        }""")
        assert visible['expanded']==expanded,(name,visible)
        row=dict(step=name,camera=page.evaluate('visit'),surface=visible,samples=page.evaluate(PIXELS))
        if name in EXTRA:
            row['file']=f'{name}-{w}.jpg'
            page.screenshot(path=folder/row['file'],quality=94)
        stops.append(row)

    def settle():
        page.evaluate("()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))")

    press('lobby')
    page.wait_for_function("window.arena?.world==='reedline-conservatory' && window.visit?.zoom===false")
    revision=page.evaluate('window.arena.mapRevision')
    origin=page.evaluate('visit')
    for i,choice in enumerate(('Light','Reeds')):
        for label in ('Save a bloom','Notice','Pipe','Wings','Two'):
            press('story',label)
        if i==0:
            press('story-other','Bells')
            press('story','Vault')
        press('story',choice)
        expect(clue).to_contain_text(('Nursery lamp','Reed cuttings')[i])
        for j,name in enumerate(FRAMES[4*i:4*i+4]):
            if j==2:
                press('expand')
                press('magnify')
            if j%2:
                press('expand')
            capture(name,j<2,j%2==1)
        press('expand')
        press('magnify')
        page.wait_for_function('visit.zoom')
        press('frontline','Return to start')
        expect(page.locator('#inspect-story')).to_have_text('Save a bloom')
        settle()
        assert pose(page.evaluate('visit'))==pose(origin)
    guide=[]
    for action,label,stage,slot in GUIDE:
        press(action,label)
        page.wait_for_function('([s,i])=>lamp?.stage===s && lamp.slot===i && lamp.still',arg=[stage,slot])
        guide.append(dict(step=stage,slot=slot,camera=page.evaluate('visit'),text=clue.inner_text()))
    press('frontline','Return to start')
    page.wait_for_function('!lamp && !visit.zoom')
    survey=[]
    actions=('frontline','frontline','cover','district','frontline','crew','platform','platform','district','frontline')
    for name,action in zip(TOUR,actions,strict=True):
        press(action)
        settle()
        survey.append(dict(step=name,camera=page.evaluate('visit'),text=clue.inner_text() if clue.is_visible()else ''))
    assert pose(survey[-1]['camera'])==pose(origin)
    press('close')
    expect(page.locator('#inspect-lobby')).to_be_visible()
    page.close()
    assert not errors,errors
    return dict(revision=revision,origin=origin,wide=stops,survey=survey,guide=guide)


# Read uncompressed pixels from the ordinary Explore canvas. The lamps and
# hoods sit above the pots on a 3 x 2.05 x 1.4 m board painted on both sides.
PIXELS="""()=>{
  const canvas=document.querySelector('#inspect-view'),{width:w,height:h}=canvas,rect=canvas.getBoundingClientRect();
  const context=canvas.getContext('2d'),buffer=context.getImageData(0,0,w,h).data;
  const {x,y,z,crouch,zoom,yaw}=window.visit;
  const focal=Math.min(.77*w,1.25*h)*(zoom?2:1),eye=y+1.33-(crouch?.38:0);
  const s=Math.sin(yaw),c=Math.cos(yaw),sites=[.039,.208,.377],side=z>-9?1:-1;
  const project=(i,u,v,d)=>{
    const X=-20+(sites[i]+u)*3-x,Z=-9+side*1.4*d-z,depth=X*s+Z*c;
    return [w/2+focal*(X*c-Z*s)/depth,h/2-focal*(2.05*v-eye)/depth];
  };
  const sample=(...p)=>{
    const [u,v]=project(...p).map(Math.floor);
    if(u<0||v<0||u>=w||v>=h)return null;
    const k=4*(v*w+u);
    const hit=document.elementFromPoint(rect.left+(u+.5)*rect.width/w,rect.top+(v+.5)*rect.height/h);
    return {u,v,rgb:Array.from(buffer.slice(k,k+3)),overlay:hit===canvas?null:hit?.closest("button")?.id??"other"};
  };
  const labels=sites.map((_,i)=>[[-1,-1],[1,-1],[1,1],[-1,1]].map(([u,v])=>
      project(i,.028*u,.625+.0105*v,.433)));
  const centres=sites.map((_,i)=>sample(i,0,.625,.433));
  const lamps=sites.map((_,i)=>sample(i,0,.733,i===1?.425:.422));
  const rims=sites.map((_,i)=>sample(i,0,.644,.431));
  const panels=sites.flatMap((_,i)=>[[-1,-1],[1,-1],[1,1],[-1,1]].map(([u,v])=>
      project(i,.056*u,.68+.08*v,.434)));
  const xs=panels.map(p=>p[0]),ys=panels.map(p=>p[1]);
  const left=Math.max(0,Math.floor(Math.min(...xs))-2),top=Math.max(0,Math.floor(Math.min(...ys))-2),
        width=Math.min(w,Math.ceil(Math.max(...xs))+2)-left,height=Math.min(h,Math.ceil(Math.max(...ys))+2)-top;
  const pixels=context.getImageData(left,top,width,height).data;
  let raw='';
  for(let i=0;i<pixels.length;i+=4096)raw+=String.fromCharCode(...pixels.slice(i,i+4096));
  return {bounds:[left,top,width,height],labels,centres,lamps,rims,rgba:btoa(raw)};
}"""


def record(url,folder,touches):
    from playwright.sync_api import sync_playwright
    from wildleaf_tour_check import check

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


def pose(camera):
    # Repeated yaw updates may move the final binary digits of atan2(sin,cos).
    return dict(camera,yaw=round(camera['yaw'],10))


STOPS={
    'feed':('Nursery feed',-4.845,23.038,0),
    'notice':('Sorter',-6.5,23.45,1.46),
    'pipe':('Downpipe',-9.925,18.7,.815),
    'moth':('Gold wings',-15.7,8.2,.31),
    'fault':('Broken feed',-26,15,2.98),
    'trail':('Pollen',-27.85,-.9,0),
    'reeds':('Reed cuttings',-19.737,-11.706,0),
    'bells':('Moonbells',-36.5,11.48,0),
    'vault':('Seed vault',-29.72,20.55,0),
    'light':('Nursery lamp',-20,-2.4,0),
}


def validate(row):
    w,h=row['width'],row['height']
    assert (w,h)==SIZES[int(row['touchEmulation'])] and not row['errors']
    assert [v['step'] for v in row['visits']]==ROUTE
    assert pictures(row)=={f'{step}-{w}.jpg'for step in (*STOPS,*EXTRA)}
    choices=set()
    for i,v in enumerate(row['visits']):
        if i not in (0,19,34):
            choices.add((ROUTE[i-1],ROUTE[i]))
        step=v['step']
        name,x,z,y=STOPS[step]
        camera=v['camera']
        zoom=step!='trail' and not 20<=i<=33
        assert v['text'].startswith(name) and v['sceneHeight']>=120
        assert camera['zoom']==zoom and camera['x']==x and camera['z']==z
        assert camera['crouch']==(zoom and step in ('feed','reeds'))
        assert camera['y']==(y if zoom else 0)
        if step in ('notice','pipe','moth','trail','bells','vault'):
            assert v['walk']['clearance']>.45 and v['walk']['metres']>.25
    assert len(choices)==20 and all(sum(source==key for source,_ in choices)==2 for key in STOPS)
    assert [v['step'] for v in row['wide']]==list(FRAMES)
    for i,v in enumerate(row['wide']):
        surface=v['surface']
        assert surface['expanded']==(i%2==1)
        assert surface['fits'] and min(surface['inset'])>=0
        camera=v['camera']
        assert camera['zoom']==(i%4<2) and camera['crouch']==(i in (4,5))
        expected=row['visits'][11 if i<4 else 7]['camera']
        assert all(pose(camera)[key]==pose(expected)[key]for key in ('x','y','z','yaw'))
        sample=v['samples']
        x,y,width,height=sample['bounds']
        assert 0<=x<x+width<=surface['width'] and 0<=y<y+height<=surface['height']
        assert len(sample['labels'])==3 and all(len(p)==4 for p in sample['labels'])
        assert len(sample['centres'])==len(sample['lamps'])==len(sample['rims'])==3
        assert all(p and p['overlay'] is None for k in ('centres','rims')for p in sample[k])
        if i==4 or (i==5 and w==1120):
            assert sample['lamps']==[None]*3
        else:
            assert all(p and p['overlay'] is None for p in sample['lamps'])
            a,b,c=[p['rgb'] for p in sample['lamps']]
            assert a==c and b[0]>a[0]+100 and b[1]>a[1]+70
    assert len(row['guide'])==len(GUIDE)
    for s,(_,_,stage,slot) in zip(row['guide'],GUIDE,strict=True):
        assert (s['step'],s['slot'])==(stage,slot)
        camera=s['camera']
        assert (camera['x'],camera['y'],camera['z'])==(-20,.9,-2.4)
    survey=row['survey']
    assert [s['step']for s in survey]==list(TOUR)
    assert all(not s['camera']['zoom']for s in survey)
    for a,b in ((1,3),(4,8),(5,7)):
        assert pose(survey[a]['camera'])==pose(survey[b]['camera'])
    for i,step in ((5,'reeds'),(6,'light')):
        title,x,z,_=STOPS[step]
        assert title in survey[i]['text']
        assert (x,z)==(survey[i]['camera']['x'],survey[i]['camera']['z'])
    assert 'Seed freight' in survey[2]['text'] and 'Seed nursery' in survey[4]['text']
    assert pose(survey[-1]['camera'])==pose(row['origin'])


def buffer(sample):
    if 'rgba' in sample:
        data=b64decode(sample['rgba'])
    else:
        data=gzip.decompress((ROOT/sample['file']).read_bytes())
        assert sha256(data).hexdigest()==sample['sha256']
    x,y,w,h=sample['bounds']
    assert len(data)==4*w*h
    for key in ('centres','rims','lamps'):
        for point in sample[key]:
            if point is None:
                continue
            u,v=point['u']-x,point['v']-y
            assert 0<=u<w and 0<=v<h
            k=4*(v*w+u)
            assert point['rgb']==list(data[k:k+3])
    return data


def inside(points,u,v,margin):
    # Winding reverses at the opposite face of the bed.
    sign=1 if points[0][0]<points[1][0] else -1
    for (x,y),(x1,y1) in zip(points,points[1:]+points[:1]):
        if sign*((u-x)*(y1-y)-(v-y)*(x1-x))<-margin*hypot(y1-y,x1-x):
            return False
    return True


def delta(left,right,frame,size):
    for key in ('bounds','lamps'):
        assert left[key]==right[key],key
    for a,b in zip(left['labels'],right['labels'],strict=True):
        for p,q in zip(a,b,strict=True):
            assert all(abs(x-y)<1e-7 for x,y in zip(p,q,strict=True))
    centres=[]
    for p,q in zip(left['centres'],right['centres'],strict=True):
        assert (p['u'],p['v'])==(q['u'],q['v'])
        centres.append(p['rgb'][0]-q['rgb'][0])
    rims=[]
    for p,q in zip(left['rims'],right['rims'],strict=True):
        assert (p['u'],p['v'])==(q['u'],q['v'])
        for r,g,b in (p['rgb'],q['rgb']):
            assert r>g>b and g>95
        rims.append(p['rgb']==q['rgb'])
    a,b=buffer(left),buffer(right)
    # Map raw pixel centres back to the public page. Reeds places Expand in the bottom
    # right. Other views use the top right. Expand and Grid use 44 px buttons inset by 6 CSS px.
    s=frame['surface']
    l,r,t,bottom,_=s['inset']
    sx=(size[0]-l-r)/s['width']
    sy=(size[1]-t-bottom)/s['height']
    underButton=[0]*3
    x,y,w,h=left['bounds']
    changed=[0]*3
    dark=[0]*3
    fringe=[0]*3
    outside=0
    for k in range(0,len(a),4):
        if a[k:k+3]==b[k:k+3]:
            continue
        u,v=x+(k//4)%w+.5,y+(k//4)//w+.5
        # The nominal plane uses depth .433. On the close oblique side
        # the .429 backing and raster coverage extend up to two pixels.
        i=next((i for i,p in enumerate(left['labels']) if inside(p,u,v,2)),None)
        if i is None:
            outside+=1
            continue
        if not inside(left['labels'][i],u,v,0):
            fringe[i]+=1
        changed[i]+=1
        buttonY=(s['height']-v if frame['step'].startswith('reeds') else v)*sy
        expand=6<=buttonY<50 and 6<=(s['width']-u)*sx<50
        grid=s['expanded'] and 6<=v*sy<50 and 6<=u*sx<50
        if expand or grid:
            underButton[i]+=1
        r,g,blue=b[k:k+3]
        if r<95 and g<105 and r+35<a[k]:
            dark[i]+=1
    assert outside==0 and min(changed)>0
    assert min(centres)>50
    return dict(underButton=underButton,changed=changed,fringe=fringe,outside=outside,dark=dark,
                centreRedDrop=centres,lamps=sum(bool(p) for p in left['lamps']),sameRimRGB=rims)


def compare(left,right):
    validate(left)
    validate(right)
    a,b=deepcopy(left),deepcopy(right)
    assert a.pop('revision')!=b.pop('revision')
    readings={v['step']:delta(v.pop('samples'),s.pop('samples'),v,(a['width'],a['height']))
              for v,s in zip(a['wide'],b['wide'],strict=True)}
    for row in (a,b):
        for section in ('visits','wide','survey','guide'):
            for visit in row[section]:
                visit['camera']=pose(visit['camera'])
    assert a==b
    for name,reading in readings.items():
        if not (name=='wide' and a['touchEmulation']):
            assert all(reading['sameRimRGB'])
        assert sum(reading['underButton'])==0,(name,reading)
    return dict(width=a['width'],input='touch' if a['touchEmulation'] else 'keyboard',
                visits=len(a['visits']),wide=len(a['wide']),photos=len(pictures(a)),choices=20,
                walks=sum('walk' in v for v in a['visits']),survey=len(a['survey']),frames=readings,guide=len(a['guide']),
                restored=True,replayed=True,exited=True,reducedMotionFrames=True)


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
    assert len(data['photos'])==32
    for stage in STAGES:
        assert [r['width']for r in builds[stage]]==[1120,320]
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
    print('Verified 88 story visits, 16 framing checks, 20 detour stops, 22 Guide moth visits and 32 pairs of public screenshots.')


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
    if not __debug__:
        parser.error('Enable assertions')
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
