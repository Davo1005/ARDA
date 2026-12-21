"""Run the port delivery, the night voyage and their alternatives on landscape phones."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import gzip
import json
import shutil

from ripcord_tour import read,write,same_camera,digest

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/ripcord/passage'
SIZES=[(740,360),(844,390),(915,412)]
# The label is the public action. Numeric keys are the three existing choice buttons.
CHOICES=['story','story-other','story-third']
PATH=[
    (0,'Free the case'),(1,'Scan'),(1,'Locker'),(0,'Badge'),(1,'Three'),(0,'Badge'),
    (0,'Two'),(0,'Left'),(0,'Retry'),(1,'Middle'),(0,'Vane'),(0,'Unlatch'),
    ('thread','Deliver case'),(0,'Left'),(0,'Retry'),(2,'Right'),(0,'Retry'),
    (1,'Middle'),(1,'Sail'),(1,'Retry'),(0,'Shutter'),(0,'Sail'),
    (2,'Signal'),(0,'One'),(0,'Retry'),(2,'Three'),(0,'Retry'),(1,'Two'),
    (1,'Sail'),(0,'Retry'),(0,'Go dark'),('frontline','Return to start')
]
MEASURE="""()=>{
 const panel=document.getElementById('inspect-panel');
 const frame=document.getElementById('inspect-view').getBoundingClientRect();
 const controls=[...panel.querySelectorAll('button,select')].filter(e=>e.offsetWidth).map(e=>{
   const b=e.getBoundingClientRect(),x=b.x+b.width/2,y=b.y+b.height/2;
   return {id:e.id,edge:Math.min(b.width,b.height),hit:e.contains(document.elementFromPoint(x,y))};
 });
 const clue=document.getElementById('inspect-arrival-text');
 return {pose:visit,clue:clue.innerText,controls,frame:[frame.width,frame.height],
   scroll:panel.scrollTop,overflow:panel.scrollHeight-panel.clientHeight,
   clipped:clue.scrollHeight>clue.clientHeight+1 || clue.scrollWidth>clue.clientWidth+1};
}"""


def run(browser,url,folder,size):
    from playwright.sync_api import expect
    from platform_tour_check import OBSERVE
    width,height=size
    page=browser.new_page(viewport=dict(width=width,height=height),is_mobile=True,has_touch=True,reduced_motion='reduce')
    page.set_default_timeout(6500)
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(url.rstrip('/')+'/?world=saffron-tideworks',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').tap()
    page.evaluate(OBSERVE)
    lobby=page.locator('#inspect-lobby')
    expect(lobby).to_have_attribute('data-world-key','saffron-tideworks')
    lobby.tap()
    page.wait_for_function("window.arena?.world==='saffron-tideworks' && window.visit?.zoom===false")
    start=page.evaluate('visit')
    rows=[]
    for i,(step,label) in enumerate(PATH):
        key=CHOICES[step] if isinstance(step,int) else step
        button=page.locator('#inspect-'+key)
        expect(button).to_have_text(label)
        button.tap()
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
        state=page.evaluate(MEASURE)
        state.update(action=label,control=key)
        if i in (0,11,12,27,30) and width==740:
            name=f'{width}-{i}.jpg'
            state['photo']=name
            state['sha256']=sha256(page.screenshot(path=folder/name,quality=93)).hexdigest()
        rows.append(state)
    same_camera(start,rows[-1]['pose'])
    assert not errors
    page.close()
    return dict(screen=list(size),rows=rows,errors=errors)


def capture(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as p,p.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for size in SIZES:
            path=folder/f'{size[0]}.json'
            if not path.exists():
                write(path,run(browser,url,folder,size))
            rows=read(path)['rows']
            print(size,len(rows),sum(r['overflow']>0 for r in rows),
                  min(r['frame'][1] for r in rows),min(c['edge'] for r in rows for c in r['controls']),
                  [(i,c['id']) for i,r in enumerate(rows)for c in r['controls'] if not c['hit']][:3],flush=True)


def analyse(samples):
    results=[]
    for width,height in SIZES:
        first,second=(samples[s][str(width)] for s in ('before','after'))
        assert first['screen']==second['screen']==[width,height]
        assert not first['errors'] and not second['errors']
        for a,b,(step,label) in zip(first['rows'],second['rows'],PATH,strict=True):
            assert a['action']==b['action']==label
            assert a['control']==b['control']==(CHOICES[step] if isinstance(step,int)else step)
            same_camera(a['pose'],b['pose'])
            assert a['clue']==b['clue']
            assert [c['id']for c in a['controls']]==[c['id']for c in b['controls']]
            assert not b['overflow'] and not b['scroll'] and not b['clipped']
            assert all(c['edge']>=44 and c['hit'] for c in b['controls'])
            assert b['frame'][1]>=a['frame'][1]
        def metrics(data):
            rows=data['rows']
            return dict(overflow=sum(r['overflow']>0 for r in rows),
                        minView=min(r['frame'][1] for r in rows),
                        minTarget=min(c['edge']for r in rows for c in r['controls']),
                        missed=sum(not c['hit']for r in rows for c in r['controls']))
        results.append(dict(screen=[width,height],pairs=len(PATH),before=metrics(first),after=metrics(second)))
    return results


def seal(folder):
    ROOT.mkdir(parents=True,exist_ok=True)
    samples={}
    for stage in ('before','after'):
        samples[stage]={}
        for w,h in SIZES:
            data=read(folder/stage/f'{w}.json')
            samples[stage][str(w)]=data
            for row in data['rows']:
                if 'photo' in row:
                    name=row['photo']
                    shutil.copyfile(folder/stage/name,ROOT/(stage+'-'+name))
    write(ROOT/'report.json',analyse(samples))
    (ROOT/'samples.json.gz').write_bytes(gzip.compress(json.dumps(samples,sort_keys=True).encode(),mtime=0))


def verify():
    data=json.loads(gzip.decompress((ROOT/'samples.json.gz').read_bytes()))
    report=analyse(data)
    assert read(ROOT/'report.json')==report
    for stage,sizes in data.items():
        for entry in sizes.values():
            for row in entry['rows']:
                if 'photo'in row:
                    assert digest(ROOT/(stage+'-'+row['photo']))==row['sha256']
    print(report)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',help='Recording URL, seal or verify')
    parser.add_argument('folder',type=Path,nargs='?')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='verify':
        verify()
    elif args.action=='seal':
        seal(args.folder)
        verify()
    else:
        capture(args.action,args.folder)
