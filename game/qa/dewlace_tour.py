"""Dewlace. Public Rain Gardens, 24 choices, the hidden tray and the nursery at both zooms."""
from argparse import ArgumentParser
from copy import deepcopy
from base64 import b64decode
import gzip
from hashlib import sha256
from pathlib import Path
import json

from PIL import Image
from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE
from dewmark_tour_check import check

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/dewlace/story'
WORLD='rain-gardens'
STAGES=('before','after')
SIZES=((1120,790),(320,568))
ROUTE=('leaf lens scan roof scan cloth flight eye flight bird marks blue marks chart bed chart bed leaf '
       'leaf lens scan cloth flight bird marks chart bed chart bed leaf '
       'leaf scan roof lens leaf scan cloth scan cloth flight eye cloth flight bird cloth flight bird '
       'marks blue bird marks chart marks').split()
EXTRA=('wide','expanded','open')
FRAMES=('default','expanded','wide','expanded1')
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
    page.evaluate(OBSERVE.replace('window.visit =','window.viewer=this; window.visit ='))
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key',WORLD,timeout=20000)
    clue=page.locator('#inspect-arrival-text')
    tray=page.locator('#inspect-tray')

    def press(control,label=None):
        button=page.locator('#inspect-'+control)
        if label:
            expect(button).to_have_text(label)
        expect(button).to_be_in_viewport()
        if touch:
            button.tap()
        else:
            button.press('Enter')

    def capture(name,x,z,zoom,expanded=False):
        page.wait_for_function("""([x,z,on])=>visit.zoom===on&&
          Math.hypot(visit.x-x,visit.z-z)<1e-5""",arg=[x,z,zoom])
        page.evaluate("()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))")
        visible=page.evaluate("""()=>{
          const canvas=document.querySelector('#inspect-view'),rect=canvas.getBoundingClientRect();
          return {width:canvas.width,height:canvas.height,expanded:document.querySelector('#inspect-panel').classList.contains('expanded-view'),
                  trayFaces:viewer.scene.meshes.find(m=>m.id==='frontline-screen-0').faces.length,
                  fits:rect.left>=0&&rect.right<=innerWidth&&rect.top>=0&&rect.bottom<=innerHeight&&
                       document.documentElement.scrollWidth<=innerWidth};
        }""")
        assert visible['expanded']==expanded and visible['fits'],visible
        row=dict(step=name,camera=page.evaluate('visit'),surface=visible)
        if name in FRAMES:
            row['samples']=page.evaluate(PIXELS)
        if name in EXTRA:
            row['file']=f'{name}-{w}.jpg'
            page.screenshot(path=folder/row['file'],quality=94)
        stops.append(row)

    press('lobby')
    page.wait_for_function("window.arena?.world==='rain-gardens' && window.visit?.zoom===false")
    revision=page.evaluate('window.arena.mapRevision')
    origin=page.evaluate('visit')
    for zoom in (True,False):
        press('story','Find tray nine')
        expect(clue).to_contain_text('Rain leaf')
        if not zoom:
            press('magnify')
        capture('default' if zoom else 'wide',-20.443,-7.677,zoom)
        press('expand')
        capture('expanded' if zoom else 'expanded1',-20.443,-7.677,zoom,True)
        press('expand')
        expect(tray).to_be_hidden()
        press('story-other','Wall')
        press('story-other','Low')
        expect(clue).to_contain_text('stitched cover')
        expect(tray).to_be_visible()
        if touch:
            assert tray.bounding_box()['height']>=44
        suffix='' if zoom else '1'
        capture('closed'+suffix,-1.32,8.86,zoom)
        for step,opened in (('open',True),('lower',False),('lift',True)):
            press('tray','Lift cloth' if opened else 'Lower cloth')
            expect(tray).to_have_attribute('aria-pressed',str(opened).lower())
            capture(step+suffix,-1.32,8.86,zoom)
        press('story','Look')
        expect(tray).to_be_hidden()
        expect(tray).to_have_attribute('aria-pressed','false')
        capture('reset'+suffix,-5.5,19.4,zoom)
        press('frontline')
        expect(page.locator('#inspect-story')).to_have_text('Find tray nine')
        page.wait_for_function("""p=>Object.keys(p).every(k=>
          k==='yaw'?Math.abs(visit.yaw-p.yaw)<1e-10:visit[k]===p[k])""",arg=origin)
    press('close')
    expect(page.locator('#inspect-lobby')).to_be_visible()
    page.close()
    assert not errors,errors
    return dict(revision=revision,origin=origin,wide=stops)

# Collect raw RGBA only for the tight bounds around the 13 original blades.
# The reference coordinates are those of frontline-salvage at the first cover.
PIXELS="""()=>{
  const canvas=document.querySelector('#inspect-view'),{width:w,height:h}=canvas;
  const context=canvas.getContext('2d'),buffer=context.getImageData(0,0,w,h).data;
  const {x,y,z,crouch,zoom,yaw}=window.visit;
  const focal=Math.min(.77*w,1.25*h)*(zoom?2:1),eye=y+1.33-(crouch?.38:0);
  const s=Math.sin(yaw),c=Math.cos(yaw);
  const project=(X,Y,Z)=>{
    const depth=(X-x)*s+(Z-z)*c;
    return [w/2+focal*((X-x)*c-(Z-z)*s)/depth,h/2-focal*(Y-eye)/depth];
  };
  const drops=[0,1,2].map(i=>Array.from({length:i+1},(_,j)=>{
    const [u,v]=project(-17-.577,1.057,-7.5-(.124+.543*i+.092*(j-i/2))).map(Math.floor);
    if(u<0||v<0||u>=w||v>=h)return null;
    const k=4*(v*w+u);
    return {u,v,rgb:Array.from(buffer.slice(k,k+3))};
  }));
  const plant=(u,v,d)=>project(-17+1.4*d,1.45*v,-7.5-3.25*u);
  const blades=Array.from({length:13},(_,i)=>{
    const u=.014+.036*i,d=Math.sin(i*1.97)*.281,v=.903+.087*Math.cos(i*4);
    return [plant(u-.051,.78,d),plant(u+.044,.78,d+.062),plant(u+.044*Math.cos(i*3),v,d+.11*Math.sin(i))];
  });
  const cols=blades.flat().map(p=>p[0]),rows=blades.flat().map(p=>p[1]);
  const left=Math.max(0,Math.floor(Math.min(...cols))),top=Math.max(0,Math.floor(Math.min(...rows))),
        width=Math.min(w,Math.ceil(Math.max(...cols)))-left,height=Math.min(h,Math.ceil(Math.max(...rows)))-top;
  const pixels=context.getImageData(left,top,width,height).data;
  let raw='';
  for(let i=0;i<pixels.length;i+=4096)raw+=String.fromCharCode(...pixels.slice(i,i+4096));
  return {bounds:[left,top,width,height],blades,drops,rgba:btoa(raw)};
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
        if i not in (0,18,30):
            choices.add((ROUTE[i-1],ROUTE[i]))
        assert v['camera']['zoom']==(i<19 or i>=30)
        assert v['sceneHeight']>=120
        if v['step'] in ('scan','flight','eye','bird','marks','blue','chart','bed'):
            assert v['walk']['clearance']>.45 and v['walk']['metres']>.25
    assert len(choices)==24 and all(sum(x==src for x,y in choices)==2 for src in set(ROUTE))
    for i in (0,7):
        shots=row['wide'][i:i+7]
        assert [s['step'] for s in shots]==(['default','expanded','closed','open','lower','lift','reset'] if i==0
             else ['wide','expanded1','closed1','open1','lower1','lift1','reset1'])
        assert [s['surface']['trayFaces'] for s in shots]==[436,436,436,426,436,426,436]
        for j,s in enumerate(shots):
            assert s['surface']['expanded']==(j==1) and s['surface']['fits']
            assert s['camera']['zoom']==(i==0)
            index=(0 if j<2 else 5 if j<6 else 6) if i==0 else (29 if j<2 else 21 if j<6 else 22)
            assert s['camera']==row['visits'][index]['camera']
            if j<2:
                sample=s['samples']
                assert len(sample['blades'])==13
                assert [len(group)for group in sample['drops']]==[1,2,3]
                points=[p for g in sample['drops'] for p in g]
                assert [p['u']for p in points]==sorted({p['u']for p in points})
                for p in points:
                    r,g,b=p['rgb']
                    assert b>=g>r+80 and g>155


def buffer(sample):
    if 'rgba' in sample:
        data=b64decode(sample['rgba'])
    else:
        data=gzip.decompress((ROOT/sample['file']).read_bytes())
        assert sha256(data).hexdigest()==sample['sha256']
    assert len(data)==4*sample['bounds'][2]*sample['bounds'][3]
    return data


def delta(left,right):
    assert left['bounds']==right['bounds'] and left['drops']==right['drops']
    for a,b in zip(left['blades'],right['blades'],strict=True):
        for p,q in zip(a,b,strict=True):
            assert all(abs(x-y)<1e-7 for x,y in zip(p,q,strict=True))
    a,b=buffer(left),buffer(right)
    changed=pale=0
    for k in range(0,len(a),4):
        if a[k:k+3]==b[k:k+3]:
            continue
        changed+=1
        r,g,blue=b[k:k+3]
        if g>145 and g>r+25 and g>blue+47 and g>a[k+1]+20:
            pale+=1
    assert changed>300 and pale>30,(changed,pale)
    return dict(changed=changed,pale=pale,drops=6)


def compare(left,right):
    validate(left)
    validate(right)
    a,b=deepcopy(left),deepcopy(right)
    assert a.pop('revision')!=b.pop('revision')
    readings={v['step']:delta(v.pop('samples'),s.pop('samples'))
              for v,s in zip(a['wide'],b['wide'],strict=True) if v['step'] in FRAMES}
    assert a==b
    return dict(width=a['width'],input='touch' if a['touchEmulation'] else 'keyboard',
                visits=len(a['visits']),wide=len(a['wide']),photos=len(pictures(a)),choices=24,
                walks=sum('walk' in v for v in a['visits']),trayCycles=2,frames=readings,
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
    print('Verified 106 story visits, 28 framing and tray checks and 30 pairs of public screenshots.')


def live(url,touch,folder):
    run,=record(url,Path(folder),[touch])
    data=read(ROOT/'tour.json')
    index=int(touch)
    builds=data['builds']
    assert builds['after'][index]['revision']==run['revision']
    result=compare(builds['before'][index],run)
    for step,values in result['frames'].items():
        preview=data['matches'][index]['frames'][step]
        for metric in ('changed','pale'):
            assert abs(values[metric]-preview[metric])<=max(10,.05*preview[metric]),(step,metric,values,preview)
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
