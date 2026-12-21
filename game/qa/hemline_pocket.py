"""Measure ordinary portrait outpost visits and their controls on two publications."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
import shutil

from rivetmark_layout import BASE, WORLDS, read, write, setup
from rivetmark_pocket import SELECTOR, VIEW

ROOT=BASE/'verification/arda-worlds/hemline/pocket'
INDEX=BASE/'verification/arda-worlds/rivetmark/layout/samples.json.gz'
SIZES=((320,568),(340,640),(360,640),(390,844))
STAGES=('before','after')
OPAL='opal-viaduct'
MEASURE="""()=>{
  const panel=document.querySelector('#inspect-panel');
  const eligible=!!document.querySelector(SELECTOR);
  const frame=()=>{const v=VIEWER();
    v.overflow=panel.scrollHeight-panel.clientHeight;
    v.inset=innerHeight-document.querySelector('#inspect-view').getBoundingClientRect().bottom;
    v.scroll=panel.scrollTop;
    return v};
  const result={eligible,clue:document.querySelector('#inspect-arrival-text').innerText,
    pose:visit,normal:frame()};
  if(eligible){
    const count=document.querySelector('#journal-progress');
    const old=count.textContent;
    count.textContent='11/11';
    result.full=frame();
    count.textContent=old;
    const note=document.querySelector('#postcard-status'),msg=note.textContent;
    note.textContent='Postcard saved.';
    result.notice=frame();
    note.textContent=msg;
    void panel.offsetWidth;
  }
  return result
}""".replace('SELECTOR',json.dumps(SELECTOR)).replace('VIEWER','('+VIEW+')')


def eligible_worlds():
    # The preceding sweep includes all signs and both directions of each crossing.
    scans=json.loads(gzip.decompress(INDEX.read_bytes()))['after']
    assert all(k in scans for k in WORLDS)and len(WORLDS)==24
    records=[v for key,v in scans.items() if key in WORLDS or key.startswith('circuit-')]
    return {v['world'] for v in records for row in v['rows'] if row['extra'] and
            {'inspect-side-place','station-walk-toggle'}<=set(row['buttons'])}


def route(browser,url,folder,world,size,brief=False):
    from place_postcard_check import install_postcard_observer,download
    page,press,data=setup(browser,url,world,size)
    w,h=size
    special=world==OPAL and w==320
    if special:
        install_postcard_observer(page)
    def visit(control,label):
        press('inspect-'+control)
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
        row=page.evaluate(MEASURE)
        row['step']=label
        data['rows'].append(row)
        if label=='crew' and world==OPAL and w in (320,360,390):
            name=f'crew-{w}.jpg'
            row['photo']=name
            row['sha256']=sha256(page.screenshot(path=folder/name,quality=94)).hexdigest()
        return row
    for i in range(3):
        visit('frontline','front'+str(i))
        if i==1:
            row=visit('cover','near0')
            if row['eligible']:
                for j in range(1,13):
                    if visit('platform','near'+str(j))['clue']==row['clue']:
                        break
                else:
                    raise AssertionError('Unclosed crossing')
            visit('district','nearBack')
            if row['eligible']:
                visit('reverse','reverse')
                row=visit('cover','far0')
                for j in range(1,13):
                    if visit('platform','far'+str(j))['clue']==row['clue']:
                        break
                else:
                    raise AssertionError('Unclosed reverse crossing')
                visit('district','farBack')
            continue
        side='crew' if page.locator('#inspect-crew').is_visible()else 'machine'
        first=visit(side,side)
        if side=='crew' and special:
            card=folder/'crew.png'
            download(page,world,'Broken span',card,trigger=lambda:press('inspect-postcard'))
            first['card']=sha256(card.read_bytes()).hexdigest()
            visit('magnify','close')
            visit('expand','expanded')
            visit('expand','expandedBack')
            visit('magnify','closeBack')
        visit('platform',side+'Sign')
        assert visit('platform',side+'Return')['clue']==first['clue']
        visit('district',side+'Base')
        if brief and side=='crew':
            break
    if not brief:
        visit('frontline','home')
    page.close()
    assert not data['errors']
    return data


def capture(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as p,p.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for world in sorted(eligible_worlds(),reverse=True):
            for size in SIZES:
                dest=folder/f'{world}-{size[0]}.json'
                if dest.exists():
                    continue
                row=route(browser,url,folder,world,size)
                write(dest,row)
                print(world,size,len(row['rows']),flush=True)


def same_visit(a,b):
    for k in ('clue','eligible','step'):
        assert a[k]==b[k]
    same_pose(a['pose'],b['pose'])


def same_pose(first,second):
    for k,v in first.items():
        if k=='yaw':
            assert abs(v-second[k])<1e-12
        else:
            assert v==second[k]


def analyse(dataset):
    samples=eligible_worlds()
    assert len(samples)==2 and OPAL in samples
    images={}
    pairs=0
    changes={}
    for world in sorted(samples):
        for w,h in SIZES:
            key=f'{world}-{w}'
            a,b=(dataset[stage][key] for stage in STAGES)
            assert a['revision']==b['revision'] and len(a['rows'])==len(b['rows'])
            assert all(not d['errors'] and d['world']==world and d['size']==[w,h] for d in (a,b))
            for left,right in zip(a['rows'],b['rows']):
                pairs+=1
                same_visit(left,right)
                for stage,row in zip(STAGES,(left,right)):
                    if 'photo' in row:
                        images[stage+'-'+row['photo']]=row['sha256']
                    if 'card' in row:
                        images[stage+'-crew.png']=row['card']
                if not right['eligible']:
                    assert left['normal']['frameHeight']==right['normal']['frameHeight']
                    continue
                gains=changes.setdefault(key,dict(normal=[],notice=[],full=[]))
                for state,deltas in gains.items():
                    first,last=left[state],right[state]
                    assert [b['id'] for b in first['buttons']]==[b['id'] for b in last['buttons']]
                    assert last['fits'] and not last['overflow'] and not last['scroll']
                    assert all(not b['clip'] and b['hit'] and min(b['box'][2:])>=44 for b in last['buttons'])
                    delta=last['frameHeight']-first['frameHeight']
                    assert delta==0 if w==390 else delta>0
                    deltas.append(delta)
    assert pairs==176 and len(images)==8
    count=sum(len(v['normal']) for v in changes.values())
    assert count==107
    return dict(pairs=pairs,signs=count,other=pairs-count,images=images,
                gain={k:{s:[min(v),max(v)] for s,v in row.items()} for k,row in changes.items()})


def seal(folder):
    ROOT.mkdir(exist_ok=True,parents=True)
    records={s:{p.stem:read(p) for p in sorted((folder/s).glob('*.json'))} for s in STAGES}
    report=analyse(records)
    for name in report['images']:
        stage,f=name.split('-',1)
        shutil.copyfile(folder/stage/f,ROOT/name)
    write(ROOT/'report.json',report)
    (ROOT/'samples.json.gz').write_bytes(gzip.compress(json.dumps(records,sort_keys=True).encode(),mtime=0))


def saved():
    return json.loads(gzip.decompress((ROOT/'samples.json.gz').read_bytes()))


def verify():
    data=analyse(saved())
    assert data==read(ROOT/'report.json')
    assert all(sha256((ROOT/k).read_bytes()).hexdigest()==v for k,v in data['images'].items())
    runs=read(ROOT/'edges.json')
    assert len(runs)==48
    for a,b in zip(runs[::2],runs[1::2]):
        assert not a['trial'] and b['trial'] and a['insets']==b['insets']
        assert a['eligible'] and b['eligible'] and not (a['overflow'] or b['overflow'])
        assert b['top']>=b['insets'][0] and b['bottom']>=b['insets'][1]
        assert a['frame']-b['frame']==max(0,b['insets'][0]-20)
    print(data['pairs'],'portrait pairs,',data['signs'],'dual destination visits')


PAD="""@media (pointer: coarse) and (orientation: portrait) and (max-width: 390px){
    #inspect-panel[open]:not(.expanded-view):has(#inspect-platform:not([hidden])){
        padding-top:max(8px,env(safe-area-inset-top,0px) - 12px);
    }
}"""


def edges(url):
    """Check both ends of the toolbar and the walk pad inside simulated phone insets."""
    from playwright.sync_api import sync_playwright
    records=[]
    with sync_playwright()as p,p.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for world in sorted(eligible_worlds()):
            for w,h in SIZES:
                page,press,data=setup(browser,url,world,(w,h))
                cdp=page.context.new_cdp_session(page)
                press('inspect-frontline')
                press('inspect-crew')
                page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                original=page.evaluate('visit')
                for inset in (0,24,44):
                    cdp.send('Emulation.setSafeAreaInsetsOverride',dict(insets=dict(top=inset,bottom=21 if inset else 0,left=0,right=0)))
                    for trial in (False,True):
                        if trial:
                            style=page.add_style_tag(content=PAD)
                        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                        row=page.evaluate(MEASURE)
                        bounds=page.evaluate("""()=>{
                          const boxes=[...document.querySelectorAll('#inspect-panel button')].filter(el=>el.offsetWidth)
                            .map(el=>el.getBoundingClientRect());
                          const probe=document.createElement('div');
                          probe.style.cssText='position:fixed;padding:env(safe-area-inset-top) 0 env(safe-area-inset-bottom)';
                          document.body.append(probe);
                          const css=getComputedStyle(probe),insets=[parseFloat(css.paddingTop),parseFloat(css.paddingBottom)];
                          probe.remove();
                          return {insets,top:Math.min(...boxes.map(r=>r.top)),bottom:innerHeight-Math.max(...boxes.map(r=>r.bottom))};
                        }""")
                        assert not data['errors']
                        records.append(dict(trial=trial,world=world,size=[w,h],style=data['style'],**bounds,
                                            eligible=row['eligible'],frame=row['normal']['frameHeight'],overflow=row['normal']['overflow']))


                        same_pose(row['pose'],original)
                        if trial:
                            style.evaluate('el=>el.remove()')
                print(world,w,[(r['top'],r['frame'],r['overflow']) for r in records[-6:]])
                page.close()
    write(ROOT/'edges.json',records)


def live(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as p,p.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        d=route(browser,url,folder,OPAL,SIZES[0],brief=True)
    expected=saved()['after'][OPAL+'-320']
    assert (d['revision'],d['style'])==(expected['revision'],expected['style'])
    assert d['rows'][-1]['step']=='crewBase'
    for a,b in zip(d['rows'],expected['rows']):
        same_visit(a,b)
        assert a['normal']['frameHeight']==b['normal']['frameHeight']
        if a['eligible']:
            assert a['normal']['fits'] and all(c['hit'] for c in a['normal']['buttons'])
    crew=d['rows'][1]
    return dict(revision=d['revision'],style=d['style'],steps=len(d['rows']),errors=d['errors'],
                postcard=bool(crew['card']),frame=crew['normal']['frameHeight'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',help='Recording URL, seal or verify')
    parser.add_argument('folder',nargs='?',type=Path)
    parser.add_argument('--url')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='edges':
        edges(args.url)
    elif args.action=='verify':
        verify()
    elif args.action=='seal':
        seal(args.folder)
        verify()
    else:
        capture(args.action,args.folder)
