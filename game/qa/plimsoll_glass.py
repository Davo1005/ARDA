"""Trace the visitors' real cameras from the glass cylinders to the pressure dials."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json
import shutil

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/plimsoll/glass'
WORLD='cloudbell-conservatory'
SIZES=((1120,790),(320,568),(390,844),(740,360),(915,412))
STEPS=('dome','full','detail','wide','gauges','back')
WATCH="""()=>{
  const c=document.getElementById('inspect-view'),ctx=c.getContext('2d'),p=visit,
      w=c.width,h=c.height,f=Math.min(.77*w,1.25*h)*(p.zoom?2:1),eye=p.y+1.33-(p.crouch?.38:0),
      sn=Math.sin(p.yaw),cs=Math.cos(p.yaw),bound=c.getBoundingClientRect();
  function sample(u,v,d){
    const x=-19.5-d-p.x,z=-6.5-u-p.z,depth=x*sn+z*cs,
      i=Math.floor(w/2+f*(x*cs-z*sn)/depth),j=Math.floor(h/2-f*(v-eye)/depth);
    if(depth<=0||i<0||i>=w||j<0||j>=h)return null;
    const target=document.elementFromPoint(bound.x+(i+.5)*bound.width/w,bound.y+(j+.5)*bound.height/h);
    return {i,j,rgb:[...ctx.getImageData(i,j,1,1).data].slice(0,3),clear:target===c};
  }
  const tanks=[.168,.684,1.182].map((u,i)=>{
    const water=[1.493,1.383,1.579][i];
    return {float:sample(u+.021,water-.012,.486),limit:sample(u,1.621,.479),
        water:sample(u-.074,water,.474),ticks:[0,1,2,3,4].map(j=>sample(u+.106,1.316+.095*j,.477))};
  });
  return {pose:p,surface:[w,h],tanks,clue:document.querySelector('#inspect-arrival-text').innerText};
}"""


def write(p,obj):
    p.write_bytes((json.dumps(obj,indent=2,ensure_ascii=False)+'\n').encode())


def read(p):
    return json.loads(p.read_bytes())


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def route(browser,url,folder,w,h):
    from platform_tour_check import OBSERVE
    from playwright.sync_api import expect
    touch=w!=1120
    page=browser.new_page(viewport=dict(width=w,height=h),has_touch=touch,is_mobile=touch,reduced_motion='reduce')
    page.set_default_timeout(9000)
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.goto(url.rstrip('/')+'/?world='+WORLD,wait_until='domcontentloaded')
    def press(name):
        button=page.locator('#inspect-'+name)
        button.tap()if touch else button.press('Enter')
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
    page.locator('#arda-intro-skip').click()
    page.evaluate(OBSERVE)
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key',WORLD)
    press('lobby')
    page.wait_for_function("window.arena?.world==='cloudbell-conservatory' && window.visit?.zoom===false")
    original=page.evaluate('visit')
    rev=page.evaluate('arena.mapRevision')
    rows={}
    def inspect(step):
        row=page.evaluate(WATCH)
        if w in (320,1120,740):
            row['file']=step+'-'+str(w)+'.jpg'
            page.screenshot(path=folder/row['file'],quality=94)
            row['digest']=digest(folder/row['file'])
        rows[step]=row
    for _ in range(3):
        press('frontline')
    press('crew')
    inspect('dome')
    assert rows['dome']['clue'].startswith('Glass dome')
    press('expand')
    inspect('full')
    press('expand')
    press('magnify')
    inspect('detail')
    press('expand')
    inspect('wide')
    press('expand')
    press('magnify')
    press('platform')
    inspect('gauges')
    assert rows['gauges']['clue'].startswith('Twin gauges')
    press('platform')
    inspect('back')
    press('district')
    press('frontline')
    returned=page.evaluate('visit')
    assert all(abs(original[k]-returned[k])<1e-9 for k in original)
    page.close()
    assert not errors
    return dict(size=[w,h],revision=rev,rows=rows,errors=errors,restored=True)


def capture(url,folder,sizes=SIZES):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for w,h in sizes:
            data=route(browser,url,folder,w,h)
            write(folder/f'screen-{w}.json',data)
            print(w,[(k,sum(bool(t['float']) for t in v['tanks']))for k,v in data['rows'].items()],flush=True)



def evaluate(data,final):
    assert not data['errors'] and data['restored'] and tuple(data['rows'])==STEPS
    totals={}
    for step,row in data['rows'].items():
        if step=='gauges':
            assert row['clue'].startswith('Twin gauges')
            continue
        assert row['clue'].startswith('Glass dome')
        readings=[t['float'] for t in row['tanks']]
        marks=[v for t in row['tanks'] for v in t['ticks']+[t['limit']]]
        count=lambda samples:sum(bool(v and v['clear']) for v in samples)
        totals[step]=[count(readings),count(marks)]
        if final:
            assert totals[step]==[3,18]
            assert all(v['rgb'][0]>=215 and v['rgb'][1]<120 and v['rgb'][2]<85 for v in readings)
            if step in ('detail','wide'):
                assert row['pose']['y']==.22 and not row['pose']['crouch']
    return totals


def compare(a,b):
    from plimsoll_tour import same_camera
    assert a['size']==b['size']
    for step in STEPS:
        old=a['rows'][step]
        pose=old['pose']
        if step in ('detail','wide'):
            assert pose['zoom'] and pose['crouch'] and pose['y']==0
            pose=dict(pose,y=.22,crouch=False)
        same_camera(pose,b['rows'][step]['pose'])
    return dict(size=a['size'],before=evaluate(a,False),after=evaluate(b,True))


def seal(folder):
    import gzip
    ROOT.mkdir(parents=True,exist_ok=True)
    builds={}
    for stage in ('before','after','level'):
        src=folder/stage
        builds[stage]=[]
        for w,h in SIZES:
            if stage=='level' and w!=320:
                continue
            data=read(src/f'screen-{w}.json')
            builds[stage].append(data)
            for step,row in data['rows'].items():
                if 'file' in row and (stage!='level' or step=='detail'):
                    name='trial-320.jpg' if stage=='level' else stage+'-'+row['file']
                    shutil.copyfile(src/row['file'],ROOT/name)
    proof=ROOT/'samples.json.gz'
    proof.write_bytes(gzip.compress(json.dumps(builds,ensure_ascii=False).encode(),mtime=0))
    write(ROOT/'report.json',dict(samples=digest(proof),trial=evaluate(builds['level'][0],False),
          sizes=[compare(a,b) for a,b in zip(builds['before'],builds['after'],strict=True)]))


def verify():
    import gzip
    report=read(ROOT/'report.json')
    proof=ROOT/'samples.json.gz'
    assert digest(proof)==report['samples']
    data=json.loads(gzip.decompress(proof.read_bytes()))
    assert [tuple(t['size']) for t in data['after']]==list(SIZES)
    trial=data['level'][0]
    assert report['trial']==evaluate(trial,False) and report['trial']['detail']==[2,15]
    assert digest(ROOT/'trial-320.jpg')==trial['rows']['detail']['digest']
    for i,(a,b) in enumerate(zip(data['before'],data['after'],strict=True)):
        assert report['sizes'][i]==compare(a,b)
        for side,d in [('before',a),('after',b)]:
            for row in d['rows'].values():
                if 'file' in row:
                    assert digest(ROOT/(side+'-'+row['file']))==row['digest']
    print('Five inset and expanded 2x pairs, three floats and eighteen marks clear in each final view.')


def live(url,folder):
    capture(url,folder,((320,568),))
    d=read(folder/'screen-320.json')
    totals=evaluate(d,True)
    assert totals==read(ROOT/'report.json')['sizes'][1]['after']
    return dict(revision=d['revision'],totals=totals,restored=d['restored'],browserErrors=d['errors'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action')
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
