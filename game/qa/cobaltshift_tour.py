"""Cobaltshift. Public Kiln Arcade delivery, every reader and both ends of the route."""
from argparse import ArgumentParser
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json

from PIL import Image
from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE
from slipmark_tour_check import check

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/cobaltshift/story'
WORLD='kiln-arcade'
STAGES=('before','after')
SIZES=((1120,790),(320,568))
ROUTE=('night tile0 miss0 tile0 pass0 tile1 miss1 tile1 pass1 tile2 miss2 tile2 pass2 cart signal '
       'cart pass2 night night tile0 pass0 tile1 pass1 tile2 pass2 cart signal night').split()
EXTRA=('wide','trolley','beacon')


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
    page.evaluate(OBSERVE.replace('window.visit =','window.reader=p.slipmark; window.visit ='))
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

    def capture(name,x,z,zoom=False,expanded=False):
        page.wait_for_function("""([x,z,on])=>window.reader==null&&visit.zoom===on&&
          Math.hypot(visit.x-x,visit.z-z)<1e-5""",arg=[x,z,zoom])
        page.evaluate("()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))")
        visible=page.evaluate("""()=>{
          const canvas=document.querySelector('#inspect-view'),rect=canvas.getBoundingClientRect();
          return {width:canvas.width,height:canvas.height,expanded:document.querySelector('#inspect-panel').classList.contains('expanded-view'),
                  fits:rect.left>=0&&rect.right<=innerWidth&&rect.top>=0&&rect.bottom<=innerHeight&&
                       document.documentElement.scrollWidth<=innerWidth};
        }""")
        assert visible['expanded']==expanded and visible['fits'],visible
        row=dict(step=name,camera=page.evaluate('visit'),surface=visible,samples=page.evaluate(PIXELS,name))
        if name in EXTRA:
            row['file']=f'{name}-{w}.jpg'
            page.screenshot(path=folder/row['file'],quality=92)
        stops.append(row)

    press('lobby')
    page.wait_for_function("window.arena?.world==='kiln-arcade' && window.visit?.zoom===false")
    revision=page.evaluate('window.arena.mapRevision')
    origin=page.evaluate('visit')
    press('story','Pass the splint')
    expect(clue).to_contain_text('Night furnaces')
    capture('default',-7.737,-21.591,True)
    press('expand')
    capture('expanded2',-7.737,-21.591,True,True)
    press('expand')
    press('magnify')
    capture('wide',-7.737,-21.591)
    press('expand')
    capture('expanded1',-7.737,-21.591,False,True)
    press('expand')
    for i,(door,answer) in enumerate(zip(('First door','Next door','Last door'),('Clay bowl','Flame','Splint'))):
        press('story',door)
        press('story-other'if i==1 else 'story',answer)
        page.wait_for_function('i=>reader?.still && reader.step===i && reader.accepted && !visit.zoom',arg=i)
    press('story','See trolley')
    expect(clue).to_contain_text('Two gold straps')
    capture('trolley',3.55,18.7)
    press('story','See signal')
    expect(clue).to_contain_text('gold spark')
    capture('beacon',-15.5,-34.5)
    press('story','Replay')
    capture('replay',-7.737,-21.591)
    press('frontline')
    expect(page.locator('#inspect-story')).to_have_text('Pass the splint')
    page.wait_for_function("""p=>!window.reader&&Object.keys(p).every(k=>
      k==='yaw'?Math.abs(visit.yaw-p.yaw)<1e-10:visit[k]===p[k])""",arg=origin)
    press('close')
    expect(page.locator('#inspect-lobby')).to_be_visible()
    page.close()
    assert not errors,errors
    return dict(revision=revision,origin=origin,wide=stops)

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

# Probe the live public canvas without hiding any art or forcing a pose.
# Use the centre of each diamond and the upper half of each strap.
PIXELS="""step=>{
  const canvas=document.querySelector('#inspect-view'),{width:w,height:h}=canvas;
  const buffer=canvas.getContext('2d').getImageData(0,0,w,h).data;
  const {x,y,z,crouch,zoom,yaw}=window.visit;
  const focal=Math.min(.77*w,1.25*h)*(zoom?2:1),eye=y+1.33-(crouch?.38:0);
  const s=Math.sin(yaw),c=Math.cos(yaw);
  const sample=(X,Y,Z)=>{
    const depth=(X-x)*s+(Z-z)*c;
    const u=Math.floor(w/2+focal*((X-x)*c-(Z-z)*s)/depth);
    const v=Math.floor(h/2-focal*(Y-eye)/depth);
    if(depth<=0 || u<0 || u>=w || v<0 || v>=h)return null;
    const i=4*(v*w+u);
    return {u,v,rgb:Array.from(buffer.slice(i,i+3))};
  };
  if(step==='beacon')return {spark:sample(-3.72,8.45,-7.926)};
  if(step==='trolley')return {ties:[-.26,.12].map(t=>sample(5.4+.736*t,.67,22.365))};
  return {
    diamonds:[.212,.515,.818].map((cx,i)=>Array.from({length:i+1},(_,j)=>
      sample(-8+cx+.05*(j-i/2),1.775,-19.497))),
    ties:[-.26,.12].map(t=>sample(-8+.54+.891*t,1.56,-19.484))
  };
}"""

def centres(row,candidate):
    # Use colour ranges, allowing small differences across Chrome drivers.
    flags={}
    counts={}
    for visit in row['wide']:
        step=visit['step']
        pixels=visit['samples']
        if step=='beacon':
            r,g,b=pixels['spark']['rgb']
            assert r>160 and g>140 and b>100
            continue
        visible=candidate or (step!='default' and (step!='expanded2' or row['touchEmulation']))
        if 'diamonds'in pixels:
            assert [len(line)for line in pixels['diamonds']]==[1,2,3]
            points=[p for group in pixels['diamonds'] for p in group]
            assert all(bool(p)==visible for p in points)
            if visible:
                assert [p['u']for p in points]==sorted({p['u']for p in points})
                for p in points:
                    r,g,b=p['rgb']
                    if candidate:
                        assert r>g+24 and g>b+45,(step,p)
                    else:
                        assert b>95 and r-g<50,(step,p)
            flags[step]=sum(bool(p)for p in points)
        assert len(pixels['ties'])==2
        assert all(bool(p)==visible for p in pixels['ties'])
        if visible:
            for p in pixels['ties']:
                r,g,b=p['rgb']
                assert r>g+24 and g>b+45
        counts[step]=sum(bool(p)for p in pixels['ties'])
    return dict(diamonds=flags,ties=counts)

def pictures(row):
    return {visit['file'] for visit in row['visits']+row['wide'] if 'file'in visit}


def validate(row,candidate):
    w,h=row['width'],row['height']
    assert (w,h)==SIZES[int(row['touchEmulation'])] and not row['errors']
    assert [v['step']for v in row['visits']]==ROUTE
    assert [v['step']for v in row['wide']]==['default','expanded2','wide','expanded1','trolley','beacon','replay']
    assert len(set(ROUTE))==12
    assert pictures(row)=={f'{step}-{w}.jpg'for step in (*set(ROUTE),*EXTRA)}
    for i,visit in enumerate(row['visits']):
        key=visit['step']
        camera=visit['camera']
        assert visit['sceneHeight']>=(112 if key=='night' else 130)
        response=visit['reply']
        assert camera['zoom']==(i<=18 and not key.startswith('tile'))
        if key.startswith('tile'):
            assert response is None
            assert ('Clay gate','Firing gate','Cooling gate')[int(key[-1])] in visit['text']
            assert visit['walk']['clearance']>.45 and visit['walk']['metres']>.25
        elif key.startswith(('miss','pass')):
            assert response['step']==int(key[-1])
            assert response['accepted']==key.startswith('pass')
            assert response['still']==(i>=19) and (response['still']or response['elapsed']>=680)
            assert ('Red cross' in visit['text'])==key.startswith('miss')
            assert camera['y']==(.596 if i<=18 else 0)
        else:
            assert response is None
            assert dict(night='Night furnaces',cart='Two gold straps',signal='gold spark')[key] in visit['text']
    for i,extra in enumerate(row['wide']):
        assert extra['surface']['expanded']==(i in (1,3)) and extra['surface']['fits']
        assert extra['camera']['zoom']==(i<2)
        if i<4:
            assert extra['camera']['crouch']==(i<2 and not candidate)
            assert extra['camera']['y']==(.31 if i<2 and candidate else 0)
    for shot in row['visits']:
        if shot['step']=='night' and shot['camera']['zoom']:
            assert shot['camera']==row['wide'][0]['camera']
    assert row['wide'][2]['camera']==row['wide'][-1]['camera']==row['visits'][-1]['camera']
    for i,j in ((0,0),(4,25),(5,26)):
        assert row['wide'][i]['camera']==row['visits'][j]['camera']


def compare(left,right):
    live_check=left['revision']==right['revision']
    validate(left,live_check)
    validate(right,True)
    observed=centres(right,True)
    previous=centres(left,live_check)
    a,b=deepcopy(left),deepcopy(right)
    for row in (a,b):
        row.pop('revision')
        for v in row['visits']:
            if v['reply']:
                v['reply'].pop('elapsed')
        for v in row['wide']:
            v.pop('samples')
    # Only the magnified storyteller's height and stance are expected to move.
    if not live_check:
        for frame in a['visits']+a['wide']:
            pose=frame['camera']
            if frame['step'] in ('night','default','expanded2') and pose['zoom']:
                pose.update(y=.31,crouch=False)
    assert a==b
    return dict(width=a['width'],input='touch' if a['touchEmulation'] else 'keyboard',
                visits=len(a['visits']),wide=len(a['wide']),photos=len(pictures(a)),previous=previous,centres=observed,
                mistakes=3,retries=3,restored=True,replayed=True,exited=True,reducedMotion=True)


def seal(work):
    ROOT.mkdir(exist_ok=True,parents=True)
    photos,builds={},{}
    for stage in STAGES:
        src=work/f'story-{stage}'
        builds[stage]=rows=read(src/'records.json')
        assert [r['width']for r in rows]==[1120,320]
        for row in rows:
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
    print('Verified 56 story choices, 14 framing checks and 30 pairs of public screenshots.')


def live(url,touch,folder):
    run,=record(url,Path(folder),[touch])
    ref=read(ROOT/'tour.json')['builds']['after'][int(touch)]
    assert ref['revision']==run['revision']
    return dict(compare(ref,run),browserErrors=[],sameAsPreview=True,revision=run['revision'])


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
