"""Private CSS response interception for the Sealed flasks panel."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/waxmark/layout'
SIZES=((1120,790),(320,568),(1366,768),(1024,720),(390,844))
OLD='#station-walk:not([hidden]), #inspect-story-other:not([hidden])'
NEW=OLD+', #inspect-ferry:where([data-stage="seal"], [data-stage="rope"]):not(.expanded-view *)'
READ="""()=>{
 const panel=document.querySelector('#inspect-panel'),canvas=document.querySelector('#inspect-view');
 const rect=e=>{const {x,y,width,height,right,bottom}=e.getBoundingClientRect();
   return [x,y,width,height,innerWidth-right,innerHeight-bottom]};
 const controls=[...panel.querySelectorAll('button,select,#inspect-arrival-text,#inspect-hint')]
    .filter(e=>e.getClientRects().length).map(e=>[e.id||e.dataset.key,rect(e)]);
 return {canvas:rect(canvas),controls:Object.fromEntries(controls),overflow:panel.scrollHeight-panel.clientHeight,
        panel:rect(panel),display:getComputedStyle(panel).display,clue:document.querySelector('#inspect-arrival-text').innerText,
        pose:visit,revision:arena.mapRevision,horizontal:document.documentElement.scrollWidth-innerWidth,
        expanded:panel.classList.contains('expanded-view'),stage:document.querySelector('#inspect-ferry').dataset.stage};
}"""


def run(browser,url,folder,size,trial):
    from platform_tour_check import OBSERVE
    from playwright.sync_api import expect
    w,h=size
    touch=w<500
    page=browser.new_page(viewport=dict(width=w,height=h),is_mobile=touch,has_touch=touch,reduced_motion='reduce')
    page.set_default_timeout(6500)
    scripts=[]
    errors=[]
    def style(route):
        response=route.fetch()
        old=response.body()
        if NEW.encode() in old:
            assert old.count(NEW.encode())==3
            old=old.replace(NEW.encode(),OLD.encode())
        assert old.count(OLD.encode())==3
        data=old.replace(OLD.encode(),NEW.encode()) if trial else old
        scripts.append(sha256(data).hexdigest())
        route.fulfill(response=response,body=data)
    if trial is None:
        def observe(response):
            if response.url.split('?')[0].endswith('/yard.css'):
                scripts.append(sha256(response.body()).hexdigest())
        page.on('response',observe)
    else:
        page.route('**/yard.css*',style)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url.rstrip('/')+'/?world=tideglass-works',wait_until='domcontentloaded')
    def press(name):
        btn=page.locator('#'+name)
        expect(btn).to_be_in_viewport()
        btn.tap() if touch else btn.press('Enter')

    def read(step):
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
        row=page.evaluate(READ)
        row['step']=step
        if step=='rope' and w in (1120,320):
            name=('live' if trial is None else 'trial' if trial else 'shipped')+f'-{w}.jpg'
            row['photo']=name
            row['sha256']=sha256(page.screenshot(path=folder/name,quality=93)).hexdigest()
        rows.append(row)
    rows=[]
    press('arda-intro-skip')
    page.evaluate(OBSERVE)
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key','tideglass-works')
    press('inspect-lobby')
    page.wait_for_function('window.arena?.world==="tideglass-works"')
    page.evaluate('document.fonts.ready.then(()=>true)')
    press('inspect-story')
    read('seal')
    press('inspect-story')
    read('rope')
    press('inspect-expand')
    read('expanded2')
    press('inspect-magnify')
    read('expanded1')
    press('inspect-expand')
    read('wide')
    press('inspect-story')
    read('gauge')
    press('inspect-story-other')
    read('ropeAgain')
    press('inspect-frontline')
    expect(page.locator('#inspect-story')).to_have_text('Send water')
    page.close()
    assert not errors and len(scripts)==1,(errors,scripts)
    return dict(stylesheet=scripts[0],screen=[w,h],rows=rows,errors=errors)


def collect(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    data={'shipped':[],'trial':[]}
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for size in SIZES:
            for label in data:
                row=run(browser,url,folder,size,label=='trial')
                print(label,size,row['rows'][1]['canvas'],flush=True)
                data[label].append(row)
                (folder/'report.json').write_bytes(json.dumps(data).encode())

def fits(rect,container):
    return min(rect[i]-container[i] for i in (0,1,4,5))>=0 and min(rect[2:4])>0


def overlaps(a,b):
    return all(max(a[i],b[i])<min(a[i]+a[i+2],b[i]+b[i+2]) for i in (0,1))


def check(data,folder):
    from itertools import combinations
    steps=('seal','rope','expanded2','expanded1','wide','gauge','ropeAgain')
    results=[]
    assert len({case['stylesheet'] for cases in data.values() for case in cases})==2
    assert len({r['revision'] for cases in data.values() for case in cases for r in case['rows']})==1
    for size,baseline,trial in zip(SIZES,data['shipped'],data['trial'],strict=True):
        w,h=size
        touch=w<500
        assert trial['stylesheet']!=baseline['stylesheet']
        for case in (baseline,trial):
            assert tuple(case['screen'])==size and not case['errors']
            assert tuple(v['step']for v in case['rows'])==steps
            if w in (1120,320):
                source=case['rows'][1]
                raw=(folder/source['photo']).read_bytes()
                assert sha256(raw).hexdigest()==source['sha256']
        for old,new in zip(baseline['rows'],trial['rows'],strict=True):
            step=new['step']
            expanded=step in ('expanded2','expanded1')
            for key in ('clue','revision','stage','pose','expanded','panel'):
                assert old[key]==new[key]
            assert new['stage']==(step if step in ('seal','gauge')else 'rope')
            assert new['expanded']==expanded
            assert new['pose']['zoom']==(step in ('seal','rope','expanded2'))
            assert new['display']=='flex' and new['overflow']==0 and new['horizontal']==0
            assert fits(new['panel'],[0,0,w,h,0,0])
            panel,canvas,controls=new['panel'],new['canvas'],new['controls']
            assert canvas[3]>=120 and fits(canvas,panel)
            assert old['controls'].keys()==controls.keys()
            assert {'inspect-expand','inspect-magnify','inspect-postcard'}<=controls.keys()
            if expanded:
                assert 'inspect-grid'in controls and 'inspect-arrival-text' not in controls
            else:
                assert {'inspect-arrival-text','inspect-story','inspect-hint','inspect-close'}<=controls.keys()
                title={'seal':'Half gate','gauge':'Sluice wheel','rope':'Sealed flasks'}[new['stage']]
                assert new['clue'].startswith(title)
            for name,box in controls.items():
                assert fits(box,panel), (size,step,name)
                if name in ('inspect-grid','inspect-expand'):
                    assert fits(box,canvas)
                else:
                    assert not overlaps(box,canvas)
                if touch and name not in ('inspect-hint','inspect-arrival-text'):
                    assert min(box[2:4])>=44
            assert not any(overlaps(a,b)for a,b in combinations(controls.values(),2))
            if touch or expanded or step=='gauge':
                assert old['canvas']==canvas and old['controls']==controls
                assert old['overflow']==new['overflow']
            else:
                assert old['overflow']>0 and old['display']=='block'
                assert all(old['controls'][k]==r for k,r in controls.items() if k!='inspect-hint')
                assert old['canvas'][:3]==canvas[:3] and old['canvas'][3]>canvas[3]
                assert not fits(old['controls']['inspect-hint'],panel)
                if step!='seal':
                    assert old['canvas'][5]<0
        if w==320:
            assert baseline['rows'][1]['sha256']==trial['rows'][1]['sha256']
        def measure(case):
            frame=case['rows'][1]
            return dict(height=frame['canvas'][3],bottomInset=frame['canvas'][5],overflow=frame['overflow'])
        results.append(dict(size=list(size),before=measure(baseline),trial=measure(trial)))
    return results


def seal(folder):
    data=json.loads((folder/'report.json').read_bytes())
    summary=check(data,folder)
    ROOT.mkdir(exist_ok=True,parents=True)
    for cases in data.values():
        for case in cases:
            for row in case['rows']:
                if 'photo' in row:
                    name=row['photo']
                    (ROOT/name).write_bytes((folder/name).read_bytes())
    report=dict(selector=OLD,trialSelector=NEW,results=summary,runs=data)
    (ROOT/'report.json').write_bytes((json.dumps(report,ensure_ascii=False,separators=(',',':'))+'\n').encode())


def verify():
    report=json.loads((ROOT/'report.json').read_bytes())
    assert report['selector']==OLD and report['trialSelector']==NEW
    assert report['results']==check(report['runs'],ROOT)
    print('Verified five paired layouts, seven stops each and four screenshots.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('verify','capture','seal'))
    parser.add_argument('--url')
    parser.add_argument('--scratch',type=Path)
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='capture':
        collect(args.url,args.scratch)
    elif args.action=='seal':
        seal(args.scratch)
        verify()
    else:
        verify()
