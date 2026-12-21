"""Move Expand off the third clay tag in a private client response."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/potsherd/layout'
SIZES=((320,568),(390,844),(412,915),(844,390),(1120,790))
OLD='dial?.moonwake || dial?.bellows || dial?.haulback'
NEW=OLD+' || (world==="reedline-conservatory" && followingStory && crew && dial?.name===crew.name)'
READ="""()=>{
 const el=n=>document.querySelector('#inspect-'+n),view=el('view'),panel=el('panel');
 const rect=e=>{const {x,y,width,height,right,bottom}=e.getBoundingClientRect();
   return [x,y,width,height,innerWidth-right,innerHeight-bottom]};
 const buttons=['expand','grid','magnify','story','story-other','close'].filter(k=>el(k).getClientRects().length);
 return {canvas:rect(view),controls:Object.fromEntries(buttons.map(k=>[k,rect(el(k))])),
    overflow:panel.scrollHeight-panel.clientHeight,scroll:panel.scrollTop,
    upper:view.hasAttribute('data-upper-detail'),grid:el('grid').getAttribute('aria-pressed'),
    pose:visit,revision:arena.mapRevision,horizontal:document.documentElement.scrollWidth-innerWidth,
    expanded:panel.classList.contains('expanded-view'),clue:el('arrival-text').innerText};
}"""


def run(browser,url,folder,size,trial):
    from platform_tour_check import OBSERVE
    from playwright.sync_api import expect
    from potsherd_tour import PIXELS
    w,h=size
    touch=w<1000
    page=browser.new_page(viewport=dict(width=w,height=h),is_mobile=touch,has_touch=touch,reduced_motion='reduce')
    page.set_default_timeout(6500)
    scripts=[]
    errors=[]
    def patch(route):
        response=route.fetch()
        old=response.body().replace(NEW.encode(),OLD.encode())
        assert old.count(OLD.encode())==1
        data=old.replace(OLD.encode(),NEW.encode()) if trial else old
        scripts.append(sha256(data).hexdigest())
        route.fulfill(response=response,body=data)
    if trial is None:
        def observe(response):
            if response.url.split('?')[0].endswith('/client.js'):
                scripts.append(sha256(response.body()).hexdigest())
        page.on('response',observe)
    else:
        page.route('**/client.js*',patch)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url.rstrip('/')+'/?world=reedline-conservatory',wait_until='domcontentloaded')
    def press(name):
        btn=page.locator('#'+name)
        btn.tap() if touch else btn.press('Enter')

    def read(step):
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
        row=page.evaluate(READ)
        row['step']=step
        if step in ('reeds','expanded','wide','crew'):
            probe=page.evaluate(PIXELS)
            row['labels']=probe['labels']
            row['centres']=probe['centres']
            row['size']=page.evaluate("()=>{let e=document.querySelector('#inspect-view');return [e.width,e.height]}")
        if step=='reeds':
            name=('live' if trial is None else 'trial' if trial else 'shipped')+f'-{w}.jpg'
            row['photo']=name
            row['sha256']=sha256(page.screenshot(path=folder/name,quality=93)).hexdigest()
        rows.append(row)
    rows=[]
    press('arda-intro-skip')
    page.evaluate(OBSERVE)
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key','reedline-conservatory')
    press('inspect-lobby')
    page.wait_for_function('window.arena?.world==="reedline-conservatory"')
    page.evaluate('document.fonts.ready.then(()=>true)')
    for _ in range(5):
        press('inspect-story')
    read('trail')
    press('inspect-story')
    read('reeds')
    press('inspect-expand')
    read('expanded')
    press('inspect-grid')
    read('grid')
    press('inspect-grid')
    press('inspect-magnify')
    read('expanded1')
    press('inspect-expand')
    read('wide')
    press('inspect-story')
    read('back')
    press('inspect-frontline')
    for _ in range(3):
        press('inspect-frontline')
    press('inspect-crew')
    read('crew')
    press('inspect-platform')
    read('lamp')
    press('inspect-frontline')
    expect(page.locator('#inspect-story')).to_have_text('Save a bloom')
    page.close()
    assert not errors and len(scripts)==1,(errors,scripts)
    return dict(client=scripts[0],screen=[w,h],rows=rows,errors=errors)


def collect(url,folder,live=False):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for size in SIZES:
            for trial in ([None] if live else [False,True]):
                key='live' if live else 'trial' if trial else 'shipped'
                result=run(browser,url,folder,size,trial)
                (folder/f"{key}-{size[0]}.json").write_text(json.dumps(result),encoding='utf-8')
                print(size,key,[x['upper'] for x in result['rows']],flush=True)


def overlap(frame):
    x,y,w,h=frame['canvas'][:4]
    pw,ph=frame['size']
    bx,by,bw,bh=frame['controls']['expand'][:4]
    gaps=[]
    for points in frame['labels']:
        xs=[x+u*w/pw for u,v in points]
        ys=[y+v*h/ph for u,v in points]
        gap=max(bx-max(xs),min(xs)-bx-bw,by-max(ys),min(ys)-by-bh)
        gaps.append(round(gap,3))
    return gaps


STEPS=('trail','reeds','expanded','grid','expanded1','wide','back','crew','lamp')


def read(path):
    return json.loads(path.read_bytes())


def save(path,data):
    path.write_bytes((json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode())


def check(run,guarded):
    assert not run['errors'] and [s['step']for s in run['rows']]==list(STEPS)
    gaps={}
    for row in run['rows']:
        step=row['step']
        assert row['upper']==(guarded and step in STEPS[1:6])
        assert row['pose']['zoom']==row['pose']['crouch']==(step in STEPS[1:4])
        assert row['expanded']==(step in STEPS[2:5])
        assert (row['grid']=='true')==(step=='grid')
        assert row['horizontal']==0
        cx,cy,w,h,_,bottom=row['canvas']
        if run['screen'][0]==1120 and step in ('crew','lamp'):
            assert -48<bottom<0
        else:
            assert min(row['canvas'])>=0
        controls=row['controls']
        assert all(min(r)>=0 for r in controls.values())
        bx,by,bw,bh=controls['expand'][:4]
        assert bw==bh==44 and abs(bx-(cx+w-50))<.02
        assert abs(by-(cy+h-50 if row['upper'] else cy+6))<.02
        if row['expanded']:
            assert controls['grid'][0]+44<bx
        if step in ('reeds','expanded','wide','crew'):
            assert row['clue'].startswith('Reed cuttings')
            assert len(row['labels'])==len(row['centres'])==3
            assert all(p is not None and not p['overlay']for p in row['centres'])
            gaps[step]=overlap(row)
            conflict=not guarded and step=='reeds' and run['screen'][0]==320
            assert min(gaps[step])<0 if conflict else min(gaps[step])>40
        elif step in ('trail','back'):
            assert row['clue'].startswith('Pollen')
        elif step=='lamp':
            assert row['clue'].startswith('Nursery lamp')
    return gaps


def pair(a,b):
    assert a['screen']==b['screen'] and a['client']!=b['client']
    before=check(a,False)
    after=check(b,True)
    for s,t in zip(a['rows'],b['rows'],strict=True):
        assert s.keys()==t.keys()
        for field in s:
            if field in ('controls','upper','photo','sha256'):
                continue
            assert s[field]==t[field],(a['screen'],s['step'],field)
        assert s['controls'].keys()==t['controls'].keys()
        for key in s['controls']:
            if key!='expand' or not t['upper']:
                assert s['controls'][key]==t['controls'][key]
    return dict(size=a['screen'],before=before,after=after)


def files(source):
    return [read(source/f'live-{w}.json')for w,h in SIZES]


def measurements(run):
    # Compare the intercepted and directly served layouts independently
    # of photo filenames and transient scrollbar pixels in screenshots.
    rows=[{k:v for k,v in row.items() if k not in ('photo','sha256')}for row in run['rows']]
    return dict(run,rows=rows)


def seal(folder):
    ROOT.mkdir(parents=True,exist_ok=True)
    original,final=(files(folder/key)for key in ('original','final'))
    results=[]
    for old,new in zip(original,final,strict=True):
        w=old['screen'][0]
        for run,stage,variant in [(old,'original','shipped'),(new,'final','trial')]:
            simulation=read(folder/f'{variant}-{w}.json')
            frame=run['rows'][1]
            name=f'{stage}-{w}.jpg'
            path=folder/stage/frame['photo']
            frame['photo']=name
            assert measurements(run)==measurements(simulation),(variant,w)
            (ROOT/name).write_bytes(path.read_bytes())
        results.append(pair(old,new))
    data=dict(before=original,after=final,results=results,oldSelector=OLD,newSelector=NEW)
    save(ROOT/'report.json',data)


def verify():
    from PIL import Image
    data=read(ROOT/'report.json')
    assert (data['oldSelector'],data['newSelector'])==(OLD,NEW)
    for side in ('before','after'):
        runs=data[side]
        assert [tuple(r['screen']) for r in runs]==list(SIZES)
        assert len({r['client'] for r in runs})==1
        assert len({s['revision']for r in runs for s in r['rows']})==1
        for run in runs:
            row=run['rows'][1]
            path=ROOT/row['photo']
            assert sha256(path.read_bytes()).hexdigest()==row['sha256']
            with Image.open(path)as image:
                assert image.size==tuple(run['screen'])
                image.verify()
    assert data['results']==[pair(a,b)for a,b in zip(data['before'],data['after'],strict=True)]
    print('Five paired layouts, 45 matched states and ten photographs verified.')


def live(url,folder):
    folder=Path(folder)
    collect(url,folder,True)
    data=read(ROOT/'report.json')
    runs=files(folder)
    results=[pair(a,b)for a,b in zip(data['before'],runs,strict=True)]
    assert results==data['results']
    assert all(r['client']==data['after'][0]['client']for r in runs)
    return results


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['capture','seal','verify','live'])
    parser.add_argument('--url')
    parser.add_argument('--final')
    parser.add_argument('--scratch',type=Path)
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='capture':
        collect(args.url,args.scratch)
        collect(args.url,args.scratch/'original',True)
        collect(args.final,args.scratch/'final',True)
    elif args.action=='seal':
        seal(args.scratch)
        verify()
    elif args.action=='verify':
        verify()
    else:
        print(live(args.url,args.scratch))
