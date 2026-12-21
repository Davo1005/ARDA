"""Waxmark. Tideglass Works Explore, flask seals and water delivery."""
from argparse import ArgumentParser
from copy import deepcopy
from base64 import b64decode
import gzip
from math import hypot
from hashlib import sha256
from pathlib import Path
import json

from PIL import Image
from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE
from ferryman_tour_check import check, STOPS

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/waxmark/story'
WORLD='tideglass-works'
STAGES=('before','after')
SIZES=((1120,790),(320,568))
ROUTE=('pump cord wheel cord wheel clamp jam clamp gate blocked gate ready gate ready sail safe ready sail ready '
       'pump cord wheel clamp gate ready sail safe pump').split()
FRAMES=('default','expanded','wide','expanded1','cordDefault','cordExpanded','cordWide','cordExpanded1')
EXTRA=tuple(f for f in FRAMES if f not in ('default','cordDefault'))
TOUR=('front','crew','flasks','crewBack','frontBack','cross','reverse','crossBack','wheel','wheelBack',
      'machine','clamp','gate','clampBack','machineBack','restore')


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
    page.evaluate(OBSERVE.replace('window.visit =','window.checked=!!p.checkedSeal; window.travel=p.flaskTravel; window.visit ='))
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
        step='pump' if name in FRAMES[:4] else 'cord'
        _,x,z,_,_=STOPS[step]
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
    page.wait_for_function("window.arena?.world==='tideglass-works' && window.visit?.zoom===false")
    revision=page.evaluate('window.arena.mapRevision')
    origin=page.evaluate('visit')
    for i,label in enumerate(('Send water','Find loop')):
        press('story',label)
        expect(clue).to_contain_text(('Half gate','Sealed flasks')[i])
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
    ferry=[]
    labels=('Read gauge','Track rope','Tow line','Three drops','Send pair','Check seals','New run')
    for step,label in zip(('wheel','clamp','gate','ready','sail','safe','pump'),labels,strict=True):
        press('story-other'if step=='pump'else 'story',label)
        expect(clue).to_contain_text(STOPS[step][3])
        settle()
        progress=page.evaluate('window.travel??null')
        checked=page.evaluate('window.checked')
        assert checked==(step=='safe') and progress==dict(ready=0,sail=1,safe=1).get(step)
        ferry.append(dict(step=step,checked=checked,travel=progress))
    press('frontline','Return to start')
    expect(page.locator('#inspect-story')).to_have_text('Send water')
    settle()
    assert page.evaluate('visit')==origin
    survey=[]
    actions=('frontline','crew','platform','platform','district','frontline','reverse','reverse','cover','district',
             'frontline','machine','platform','platform','district','frontline')
    for name,action in zip(TOUR,actions,strict=True):
        press(action)
        settle()
        survey.append(dict(step=name,camera=page.evaluate('visit'),text=clue.inner_text() if clue.is_visible()else ''))
    assert survey[-1]['camera']==origin
    press('close')
    expect(page.locator('#inspect-lobby')).to_be_visible()
    page.close()
    assert not errors,errors
    return dict(revision=revision,origin=origin,wide=stops,survey=survey,ferry=ferry)


# Project the existing copper rectangles and reference geometry onto the
# actual Explore canvas. Read straight RGBA before JPEG compression.
PIXELS="""()=>{
  const canvas=document.querySelector('#inspect-view'),{width:w,height:h}=canvas,rect=canvas.getBoundingClientRect();
  const context=canvas.getContext('2d'),buffer=context.getImageData(0,0,w,h).data;
  const {x,y,z,crouch,zoom,yaw}=window.visit;
  const focal=Math.min(.77*w,1.25*h)*(zoom?2:1),eye=y+1.33-(crouch?.38:0);
  const s=Math.sin(yaw),c=Math.cos(yaw),sites=[.056,.228,.394];
  const project=(i,u,v,d)=>{
    const X=-1.5+sites[i]*3.5+u-x,Z=-13-1.15*d-z,depth=X*s+Z*c;
    return [w/2+focal*(X*c-Z*s)/depth,h/2-focal*(1.65*.729+v-eye)/depth];
  };
  const sample=(...p)=>{
    const [u,v]=project(...p).map(Math.floor);
    if(u<0||v<0||u>=w||v>=h)return null;
    const k=4*(v*w+u);
    const hit=document.elementFromPoint(rect.left+(u+.5)*rect.width/w,rect.top+(v+.5)*rect.height/h);
    return {u,v,rgb:Array.from(buffer.slice(k,k+3)),overlay:hit===canvas?null:hit?.closest("button")?.id??"other"};
  };
  const wax=sites.map((_,i)=>[[-1,-1],[1,-1],[1,1],[-1,1]].map(([u,v])=>
      project(i,.134+.0315*u,.148+.039*v,.405)));
  const drops=sites.map((_,i)=>sample(i,0,0,.404));
  const slits=sites.map((_,i)=>sample(i,.134,.15,.407));
  const splice=[[-.06,-.179],[-.046,-.184],[-.029,-.190],[.034,-.190],[.049,-.182],[.063,-.175]]
               .map(([u,v])=>sample(1,.81*u,.82*v,.394172));
  const panels=sites.flatMap((_,i)=>[[-1,-1],[1,-1],[1,1],[-1,1]].map(([u,v])=>
      project(i,.218*u,.221*v,.405)));
  const xs=panels.map(p=>p[0]),ys=panels.map(p=>p[1]);
  const left=Math.max(0,Math.floor(Math.min(...xs))-2),top=Math.max(0,Math.floor(Math.min(...ys))-2),
        width=Math.min(w,Math.ceil(Math.max(...xs))+2)-left,height=Math.min(h,Math.ceil(Math.max(...ys))+2)-top;
  const pixels=context.getImageData(left,top,width,height).data;
  let raw='';
  for(let i=0;i<pixels.length;i+=4096)raw+=String.fromCharCode(...pixels.slice(i,i+4096));
  return {bounds:[left,top,width,height],wax,drops,slits,splice,rgba:btoa(raw)};
}"""


def normalise(row,folder):
    for stop in row['visits']:
        if 'file' in stop:
            new=f"{stop['step']}-{row['width']}.jpg"
            (folder/new).write_bytes((folder/stop['file']).read_bytes())
            stop['file']=new
    return row


def record(url,folder,touches):
    folder.mkdir(exist_ok=True,parents=True)
    results=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for touch in touches:
            row=normalise(check(browser,url,folder,touch),folder)
            row.update(wide(browser,url,folder,touch))
            results.append(row)
            print(row['width'],row['revision'],len(row['visits']),flush=True)
    return results


def pictures(row):
    return {visit['file'] for visit in row['visits']+row['wide'] if 'file' in visit}


def pose(camera):
    # Repeated yaw updates may move the final binary digits of atan2(sin,cos).
    return dict(camera,yaw=round(camera['yaw'],10))


def validate(row):
    w,h=row['width'],row['height']
    assert (w,h)==SIZES[int(row['touchEmulation'])] and not row['errors']
    assert [v['step'] for v in row['visits']]==ROUTE
    assert pictures(row)=={f'{step}-{w}.jpg'for step in (*set(ROUTE),*EXTRA)}
    choices=set()
    for i,v in enumerate(row['visits']):
        if i not in (0,19):
            choices.add((ROUTE[i-1],ROUTE[i]))
        label=v['step']
        name,x,z,phrase,stage=STOPS[label]
        camera=v['camera']
        zoom=i<22
        assert v['stage']==stage and phrase in v['text'] and name in v['text']
        assert v['sceneHeight']>=120 and camera['zoom']==zoom
        assert camera['x']==x and camera['z']==z
        assert camera['crouch']==(zoom and label in ('pump','cord','clamp','jam'))
        assert camera['y']==(4.55 if label=='gate' and zoom else 1.21 if x==3 and zoom else 0)
        if zoom and label in ('pump','wheel'):
            assert v['walk']['clearance']>.45 and v['walk']['metres']>.25
    assert len(choices)==16
    assert [v['step'] for v in row['wide']]==list(FRAMES)
    for i,v in enumerate(row['wide']):
        surface=v['surface']
        assert surface['expanded']==(i%2==1)
        cropped=w==1120 and i in (4,6)
        assert surface['fits'] or cropped
        left,right,top,bottom,overflow=surface['inset']
        assert min(left,right,top,overflow)>=0 and bottom>=(-17 if cropped else 0)
        camera=v['camera']
        assert camera['zoom']==camera['crouch']==(i%4<2)
        expected=row['visits'][0 if i<4 else 1]['camera']
        assert all(pose(camera)[key]==pose(expected)[key]for key in ('x','y','z','yaw'))
        sample=v['samples']
        x,y,width,height=sample['bounds']
        assert x>=0 and y>=0 and x+width<=surface['width']
        assert y+height<=surface['height']+min(0,bottom)
        assert len(sample['wax'])==3 and all(len(p)==4 for p in sample['wax'])
        assert len(sample['slits'])==len(sample['drops'])==3 and len(sample['splice'])==6
        assert all(p and p['overlay'] is None for k in ('slits','drops','splice') for p in sample[k])
        for drop in sample['drops']:
            r,g,b=drop['rgb']
            assert r>g>120 and b<90
    assert [s['step'] for s in row['ferry']]==['wheel','clamp','gate','ready','sail','safe','pump']
    for s in row['ferry']:
        assert s['checked']==(s['step']=='safe')
        assert s['travel']==dict(ready=0,sail=1,safe=1).get(s['step'])
    survey=row['survey']
    assert [s['step']for s in survey]==list(TOUR)
    assert all(not s['camera']['zoom']for s in survey)
    for a,b in ((0,4),(1,3),(5,7),(5,9),(10,14),(11,13)):
        assert pose(survey[a]['camera'])==pose(survey[b]['camera'])
    assert survey[5]['camera']['z']!=survey[6]['camera']['z']
    for i,step in ((1,'pump'),(2,'cord'),(8,'wheel'),(11,'clamp'),(12,'gate')):
        title,x,z,_,_=STOPS[step]
        assert title in survey[i]['text']
        assert (x,z)==(survey[i]['camera']['x'],survey[i]['camera']['z'])
    assert survey[-1]['camera']==row['origin']


def buffer(sample):
    if 'rgba' in sample:
        data=b64decode(sample['rgba'])
    else:
        data=gzip.decompress((ROOT/sample['file']).read_bytes())
        assert sha256(data).hexdigest()==sample['sha256']
    assert len(data)==4*sample['bounds'][2]*sample['bounds'][3]
    return data


def inside(points,u,v,margin):
    # Test pixel centres against the four projected copper edges.
    for (x,y),(x1,y1) in zip(points,points[1:]+points[:1]):
        if (u-x)*(y1-y)-(v-y)*(x1-x)<-margin*hypot(y1-y,x1-x):
            return False
    return True


def delta(left,right):
    for key in ('bounds','drops','splice'):
        assert left[key]==right[key],key
    for a,b in zip(left['wax'],right['wax'],strict=True):
        for p,q in zip(a,b,strict=True):
            assert all(abs(x-y)<1e-7 for x,y in zip(p,q,strict=True))
    slits=[]
    for p,q in zip(left['slits'],right['slits'],strict=True):
        assert (p['u'],p['v'])==(q['u'],q['v'])
        slits.append(p['rgb']==q['rgb'])
    a,b=buffer(left),buffer(right)
    x,y,w,h=left['bounds']
    changed=[0]*3
    bright=[0]*3
    fringe=[0]*3
    outside=0
    for k in range(0,len(a),4):
        if a[k:k+3]==b[k:k+3]:
            continue
        u,v=x+(k//4)%w+.5,y+(k//4)//w+.5
        i=next((i for i,p in enumerate(left['wax']) if inside(p,u,v,.75)),None)
        if i is None:
            outside+=1
            continue
        if not inside(left['wax'][i],u,v,0):
            fringe[i]+=1
        changed[i]+=1
        r,g,blue=b[k:k+3]
        if r>=158 and g>=145 and blue>109 and r>a[k]+30:
            bright[i]+=1
    assert not outside and min(changed)>0,(outside,changed)
    return dict(changed=changed,fringe=fringe,outside=outside,bright=bright,
                slits=slits,drops=3,splice=6)


def compare(left,right):
    validate(left)
    validate(right)
    a,b=deepcopy(left),deepcopy(right)
    assert a.pop('revision')!=b.pop('revision')
    readings={v['step']:delta(v.pop('samples'),s.pop('samples'))
              for v,s in zip(a['wide'],b['wide'],strict=True)}
    for row in (a,b):
        for section in ('visits','wide','survey'):
            for visit in row[section]:
                visit['camera']=pose(visit['camera'])
    assert a==b
    for name,reading in readings.items():
        if not (name in ('cordWide','cordExpanded1') and a['touchEmulation']):
            assert all(reading['slits'])
    return dict(width=a['width'],input='touch' if a['touchEmulation'] else 'keyboard',
                visits=len(a['visits']),wide=len(a['wide']),photos=len(pictures(a)),choices=16,
                walks=sum('walk' in v for v in a['visits']),survey=len(a['survey']),frames=readings,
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
    assert len(data['photos'])==32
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
    print('Verified 56 story visits, 16 framing checks, 32 detour stops and 32 pairs of public screenshots.')


def live(url,touch,folder):
    run,=record(url,Path(folder),[touch])
    data=read(ROOT/'tour.json')
    index=int(touch)
    builds=data['builds']
    assert builds['after'][index]['revision']==run['revision']
    # A later desktop layout changes projection dimensions at two stops.
    # Keep both the historical art comparison and a direct release replay.
    fit=ROOT.parent/'fit/verification.json'
    if fit.exists():
        from urllib.request import urlopen
        proof=read(fit)
        if sha256(urlopen(url.rstrip('/')+'/yard.css',timeout=8).read()).hexdigest()==proof['css']:
            from waxmark_frame import check_tour
            measured=check_tour(run,builds['after'][index])
            assert measured==proof['story'][index]
            return dict(measured,browserErrors=[],sameAsPreview=True,input='touch' if touch else 'keyboard')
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
