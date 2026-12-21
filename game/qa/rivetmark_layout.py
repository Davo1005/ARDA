"""Fit shared outpost signs and check the regular Explore controls."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import gzip
import json

BASE=Path(__file__).resolve().parents[1]
ROOT=BASE/'verification/arda-worlds/rivetmark/layout'
STUDY=BASE/'verification/arda-worlds/potsherd/outpost/study.json.gz'
WORLD='reedline-conservatory'
WORLDS=tuple(json.loads((BASE/'work/full-game/PrismYard.Server/wwwroot/assets/frontlines.json').read_bytes()))
SIZES=((1120,790),(960,540),(1024,600),(1280,720),(1366,768),(1440,900),(320,568),(844,390))
READ="""()=>{
 const get=id=>document.querySelector('#'+id),panel=get('inspect-panel'),canvas=get('inspect-view');
 const rect=e=>{
    if(!e.getClientRects().length)return null;
    const b=e.getBoundingClientRect();
    return [b.x,b.y,b.width,b.height,innerWidth-b.right,innerHeight-b.bottom];
 };
 const visible=el=>!!el.getClientRects().length;
 const buttons=[...panel.querySelectorAll('.inspect-toolbar button')].filter(visible);
 return {pose:visit,canvas:rect(canvas),pixels:[canvas.width,canvas.height],hint:rect(get('inspect-hint')),
   scroll:panel.scrollTop,overflow:panel.scrollHeight-panel.clientHeight,horizontal:document.documentElement.scrollWidth-innerWidth,
   clue:visible(get('inspect-arrival-text'))?get('inspect-arrival-text').innerText:'',
   panel:rect(panel),extra:!!get('inspect-platform').getClientRects().length,expanded:panel.classList.contains('expanded-view'),
   journal:visible(get('field-journal')),walk:visible(get('station-walk')),
   rows:[...new Set(buttons.map(b=>b.getBoundingClientRect().y))].length,
   buttons:buttons.map(b=>b.id),expand:rect(get('inspect-expand'))};
}"""


def read(path):
    return json.loads(path.read_bytes())


def write(path,data):
    path.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())


def setup(browser,url,world,size,override=None):
    from playwright.sync_api import expect
    from platform_tour_check import OBSERVE
    w,h=size
    touch=w<900
    page=browser.new_page(viewport=dict(width=w,height=h),is_mobile=touch,has_touch=touch,reduced_motion='reduce')
    page.set_default_timeout(9000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    styles=[]
    if override:
        def patch(route):
            response=route.fetch()
            src=response.body().decode().replace('\r\n','\n')
            assert sha256(src.encode()).hexdigest()==override['shipped']
            data=src.replace(override['anchor'],override['anchor']+override['insertAfter']).encode()
            styles.append(sha256(data).hexdigest())
            route.fulfill(response=response,body=data)
        page.route('**/yard.css*',patch)
    else:
        def observe(response):
            if response.url.split('?')[0].endswith('/yard.css'):
                styles.append(sha256(response.body().replace(b'\r\n',b'\n')).hexdigest())
        page.on('response',observe)
    page.goto(url.rstrip('/')+'/?world='+world,wait_until='domcontentloaded')
    def press(name):
        btn=page.locator('#'+name)
        btn.tap() if touch else btn.press('Enter')
    press('arda-intro-skip')
    page.evaluate(OBSERVE)
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key',world,timeout=20000)
    press('inspect-lobby')
    page.wait_for_function('w=>window.arena?.world===w && window.visit?.zoom===false',arg=world)
    page.evaluate('document.fonts.ready.then(()=>true)')
    assert len(styles)==1
    return page,press,dict(world=world,size=size,style=styles[0],revision=page.evaluate('arena.mapRevision'),rows=[],errors=errors)


def sample(page,result,step):
    page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
    row=page.evaluate(READ)
    row['step']=step
    result['rows'].append(row)
    return row


def survey(browser,url,world):
    page,press,result=setup(browser,url,world,(1120,790))
    def go(name,step):
        press('inspect-'+name)
        return sample(page,result,step)
    sample(page,result,'origin')
    for index in (0,1,2):
        go('frontline','front'+str(index))
        if index==1:
            go('cover','cover')
            if page.locator('#inspect-platform').is_visible():
                go('platform','panel')
            go('district','coverBack')
        else:
            side='crew' if page.locator('#inspect-crew').is_visible() else 'machine'
            go(side,side)
            go('platform',side+'Sign')
            go('platform',side+'Back')
            go('district',side+'District')
    go('frontline','restore')
    if page.locator('#inspect-story').is_visible():
        go('story','story')
        go('frontline','storyBack')
    page.close()
    assert not result['errors']
    return result


def sweep(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as b:
        for w in WORLDS:
            path=folder/(w+'.json')
            if path.exists():
                continue
            row=survey(b,url,w)
            write(path,row)
            print(w,len(row['rows']),flush=True)


def detail(browser,url,size,folder,override):
    from potsherd_tour import PIXELS
    from place_postcard_check import install_postcard_observer,download
    page,press,result=setup(browser,url,WORLD,size,override)
    w,h=size
    if w in (1120,320):
        install_postcard_observer(page)
    def step(action,name):
        press(action if action.startswith(('station-','journal-'))else 'inspect-'+action)
        row=sample(page,result,name)
        if name in ('crew','lamp'):
            sampleData=page.evaluate(PIXELS)
            row['centres']=sampleData['centres']
            row['lamps']=sampleData['lamps']
        if w in (1120,960,320,844) and name in ('crew','lamp'):
            row['photo']=f'{w}-{name}.jpg'
            row['sha256']=sha256(page.screenshot(path=folder/row['photo'],quality=93)).hexdigest()
        if name=='lamp' and w in (1120,320):
            row['postcard']=download(page,WORLD,'Nursery lamp',folder/f'{w}-card.png',
                                     trigger=lambda:press('inspect-postcard'))
        return row
    sample(page,result,'origin')
    for i in range(3):
        step('frontline','front'+str(i))
    step('crew','crew')
    step('magnify','zoom')
    step('expand','expanded')
    step('expand','restored')
    step('magnify','normal')
    step('journal-toggle','journal')
    step('journal-toggle','journalBack')
    step('platform','lamp')
    step('expand','lampExpanded')
    step('expand','lampBack')
    step('platform','crewBack')
    step('district','outpost')
    step('frontline','start')
    step('story','story')
    step('frontline','storyBack')
    step('station-walk-toggle','walk')
    step('scenic','scenic')
    step('scenic-return','walkReturn')
    step('station-walk-toggle','walkHidden')
    page.close()
    assert not result['errors']
    return result


def details(url,folder,mode='direct',sizes=SIZES):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    override=json.loads(gzip.decompress(STUDY.read_bytes())) if mode=='trial' else None
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as b:
        for size in sizes:
            path=folder/f'{size[0]}.json'
            if path.exists():
                continue
            r=detail(b,url,size,folder,override)
            write(path,r)
            print(size,[(s['step'],s['overflow'],round(s['canvas'][3]))for s in r['rows']
                        if s['step'] in ('crew','lamp','journal')],flush=True)


CIRCUITS=('depot','harbor','lisbon','marrakesh','montreal','rio-de-janeiro','seoul','stockholm','tokyo','yerevan')


def circuits(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for world in CIRCUITS:
            path=folder/('circuit-'+world+'.json')
            if path.exists():
                continue
            page,press,result=setup(browser,url,world,(1120,790))
            press('inspect-frontline')
            press('inspect-frontline')
            for side in ('near','far'):
                if side=='far':
                    if not page.locator('#inspect-reverse').is_visible():
                        break
                    press('inspect-reverse')
                sample(page,result,side)
                press('inspect-cover')
                first=sample(page,result,side+'0')
                for i in range(1,20):
                    press('inspect-platform')
                    state=sample(page,result,side+str(i))
                    if state['clue']==first['clue']:
                        break
                else:
                    raise AssertionError('Open circuit '+world)
                press('inspect-district')
                sample(page,result,side+'Back')
            page.close()
            assert not result['errors']
            write(path,result)
            print(world,len(result['rows']),flush=True)


def walking(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for size in (SIZES[0],SIZES[-2]):
            path=folder/f'walked-{size[0]}.json'
            if path.exists():
                continue
            page,press,result=setup(browser,url,WORLD,size)
            press('station-walk-toggle')
            start=sample(page,result,'entrance')
            if size[0]==320:
                touch=page.context.new_cdp_session(page)
                button=page.locator('[data-key="ArrowUp"]').bounding_box()
                point={k:button[k]+button[d]/2 for k,d in [('x','width'),('y','height')]}
                touch.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[point]))
            else:
                page.keyboard.down('w')
            page.wait_for_function('p=>Math.hypot(visit.x-p.x,visit.z-p.z)>.33',arg=start['pose'])
            if size[0]==320:
                touch.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
            else:
                page.keyboard.up('w')
            page.wait_for_timeout(250)
            sample(page,result,'walked')
            for action,step in [('scenic','scenic'),('scenic-return','walkReturn'),
                                ('station-walk-toggle','walkHidden'),('frontline','front0'),
                                ('frontline','front1'),('frontline','front2'),('crew','crew'),('platform','lamp'),
                                ('frontline','return')]:
                press(action if action=='station-walk-toggle'else 'inspect-'+action)
                sample(page,result,step)
            page.close()
            assert not result['errors']
            write(path,result)
            print(path.name,flush=True)


STAGES=('before','after')
CASES=(*WORLDS,*('circuit-'+w for w in CIRCUITS))
DETAILS=tuple(str(w)for w,h in SIZES)
HELD=('walked-1120','walked-320')
NAMES=(*CASES,*DETAILS,*HELD)


def same_pose(a,b):
    # An additional draw can change the last bit of the normalized yaw.
    return all(abs(a['pose'][key]-b['pose'][key])<1e-9 for key in ('x','y','z','yaw','crouch','zoom'))


def by_step(run):
    rows={row['step']:row for row in run['rows']}
    assert len(rows)==len(run['rows']) and not run['errors']
    return rows


def validate(run,kind):
    rows=by_step(run)
    if kind=='world':
        returns=[('crew','crewBack'),('machine','machineBack'),('front1','coverBack'),
                 ('origin','restore'),('origin','storyBack')]
        assert all(rows[k]['extra'] for k in ('crew','crewSign','machine','machineSign'))
        assert rows['cover']['extra']==(run['world'] in CIRCUITS)
        assert not rows['story']['extra']
    elif kind=='circuit':
        returns=[]
        for side in ('near','far'):
            panels=[k for k in rows if k.startswith(side) and rows[k]['extra']]
            assert panels==[side+str(i)for i in range(len(panels))] and len(panels)>=3
            assert rows[panels[0]]['clue']==rows[panels[-1]]['clue']
            returns.extend([(panels[0],panels[-1]),(side,side+'Back')])
    elif kind=='walk':
        returns=[('walked',k)for k in ('walkReturn','walkHidden','return')]
        assert rows['walked']['walk'] and rows['walkReturn']['walk']
        assert not rows['walkHidden']['walk']
        assert rows['walked']['pose']['z']-rows['entrance']['pose']['z']>.33
    else:
        returns=[('origin','start'),('origin','storyBack'),('crew','crewBack'),('normal','journalBack'),
                 ('zoom','restored'),('lamp','lampBack'),('walk','walkReturn')]
        assert rows['walkReturn']['walk'] and rows['journal']['journal'] and not rows['journalBack']['journal']
        assert rows['zoom']['pose']['zoom'] and not rows['normal']['pose']['zoom']
        assert rows['expanded']['expanded'] and rows['lampExpanded']['expanded']
        assert 'Reed cuttings' in rows['crew']['clue'] and 'Nursery lamp' in rows['lamp']['clue']
        for step in ('crew','lamp'):
            row=rows[step]
            assert all(p and p['overlay'] is None for p in row['centres']+row['lamps'])
            a,b,c=[p['rgb']for p in row['lamps']]
            assert b[0]>max(a[0],c[0])+70
        if run['size'][0]>=900:
            assert all(max(point['rgb'])<40 for point in rows['crew']['centres'])
        if run['size'][0] in (1120,320) and kind!='trial':
            card=rows['lamp']['postcard']
            assert card['world']==WORLD and card['caption']=='Nursery lamp' and card['exactFrame']
            assert card['frame']==rows['lamp']['pixels']
    for a,b in returns:
        assert same_pose(rows[a],rows[b]),(run['world'],a,b)
    return rows


def compare(old,new,kind):
    assert old['world']==new['world'] and old['size']==new['size']
    assert (old['revision']!=new['revision'])==(old['world']=='opal-viaduct')
    left,right=validate(old,kind),validate(new,kind)
    assert list(left)==list(right)
    for step,s in left.items():
        t=right[step]
        if kind!='walk' or step not in ('walked','walkReturn','walkHidden','return'):
            assert same_pose(s,t),(old['world'],step)
        for key in ('buttons','expanded','journal','walk','rows','clue','extra','panel','horizontal'):
            assert s[key]==t[key],(old['world'],step,key)
        assert not t['horizontal']
        if s['extra'] and old['size'][0]>=900:
            assert s['overflow']>0 and t['overflow']==t['scroll']==0,(old['world'],step)
            assert t['canvas'][3]>=64 and min(t['canvas'])>=0 and min(t['hint'])>=0
            assert t['canvas'][5]>60 and t['hint'][5]>25
            assert min(t['expand'])>=0 and t['expand'][2:4]==[44,44]
        else:
            for key in ('hint','canvas','pixels','overflow','expand','scroll'):
                assert s[key]==t[key],(old['world'],step,key)
    return left,right


def screen(old,new):
    a,b=compare(old,new,'detail')
    for stage in (a,b):
        for first,last in [('zoom','restored'),('crew','journalBack'),('lamp','lampBack'),('walk','walkReturn')]:
            assert stage[first]['canvas']==stage[last]['canvas']
    return dict(size=old['size'],pairs=len(a),overflow=[a['crew']['overflow'],b['crew']['overflow']],
                canvasInset=[a['crew']['canvas'][5],b['crew']['canvas'][5]],hintInset=b['crew']['hint'][5],
                height=b['crew']['canvas'][3],journalHeight=b['journal']['canvas'][3],
                journalOverflow=b['journal']['overflow'])


def analyse(data,folder):
    from PIL import Image
    reference=json.loads(gzip.decompress(STUDY.read_bytes()))
    styles=dict(before=reference['shipped'],after=reference['trial'])
    files={}
    for side in STAGES:
        assert set(data[side])==set(NAMES)
        for run in data[side].values():
            assert run['style']==styles[side]
            for row in run['rows']:
                if 'photo' in row:
                    name=side+'-'+row['photo']
                    files[name]=row['sha256']
                    with Image.open(folder/name)as im:
                        assert im.size==tuple(run['size'])
                        im.verify()
                if 'postcard' in row:
                    card=row['postcard']
                    name=side+'-'+card['file']
                    files[name]=card['sha256']
                    with Image.open(folder/name)as im:
                        assert im.format=='PNG' and im.width==card['frame'][0] and im.height>card['frame'][1]
                        im.verify()
    assert len(files)==20
    for name,digest in files.items():
        assert sha256((folder/name).read_bytes()).hexdigest()==digest
    def both(k):
        return data['before'][k],data['after'][k]
    pairs=0
    before=[]
    after=[]
    unique=set()
    for key in CASES:
        x,y=both(key)
        a,b=compare(x,y,'world' if key in WORLDS else 'circuit')
        assert x['size']==[1120,790] and x['world']==key.removeprefix('circuit-')
        pairs+=len(a)
        for step,s in a.items():
            if s['extra']:
                unique.add((x['world'],s['clue']))
                before.append(s)
                after.append(b[step])
    assert (pairs,len(before),len(unique))==(610,316,168)
    worlds=dict(pairs=pairs,platform=len(before),unique=len(unique),controls=pairs-len(before),
                clippedBefore=sum(r['canvas'][5]<0 for r in before),worlds=len(WORLDS),circuits=2*len(CIRCUITS),
                minHeight=min(r['canvas'][3]for r in after),maxHeight=max(r['canvas'][3]for r in after),
                overflowBefore=[min(r['overflow']for r in before),max(r['overflow']for r in before)],
                overflowAfter=max(r['overflow']for r in after),hintInset=min(r['hint'][5]for r in after))
    screens=[screen(*both(k))for k in DETAILS]
    assert [tuple(r['size']) for r in screens]==list(SIZES)
    walks=[]
    for k in HELD:
        a,b=compare(*both(k),'walk')
        walks.append(dict(width=both(k)[0]['size'][0],pairs=len(a),
                          metres=[round(t['walked']['pose']['z']-t['entrance']['pose']['z'],4)for t in (a,b)]))
    for width in (1120,960,844):
        simulated=data['trial'][str(width)]
        assert simulated['style']==styles['after']
        x,y=validate(simulated,'trial'),validate(data['after'][str(width)],'detail')
        for k,row in x.items():
            assert same_pose(row,y[k])
            for field in ('canvas','hint','overflow','buttons','expand','pixels','centres','lamps'):
                assert row.get(field)==y[k].get(field)
    return dict(styles=styles,worlds=worlds,screens=screens,walks=walks,files=files)


def seal(work):
    ROOT.mkdir(exist_ok=True,parents=True)
    data={side:{k:read(work/side/(k+'.json'))for k in NAMES}for side in STAGES}
    data['trial']={str(w):read(work/'trial'/f'{w}.json')for w in (1120,960,844)}
    # Keep only the layout measurements for intercepted trial pages.
    for run in data['trial'].values():
        for row in run['rows']:
            for key in ('photo','sha256','postcard'):
                row.pop(key,None)
    for side in STAGES:
        for k in DETAILS:
            for row in data[side][k]['rows']:
                for name in (row.get('photo'),row.get('postcard',{}).get('file')):
                    if name:
                        (ROOT/(side+'-'+name)).write_bytes((work/side/name).read_bytes())
    report=analyse(data,ROOT)
    raw=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()
    (ROOT/'samples.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    write(ROOT/'report.json',dict(report,samples=sha256(raw).hexdigest()))


def verify():
    raw=gzip.decompress((ROOT/'samples.json.gz').read_bytes())
    report=read(ROOT/'report.json')
    assert sha256(raw).hexdigest()==report.pop('samples')
    assert analyse(json.loads(raw),ROOT)==report
    print('Verified 24 worlds, 20 circuits, 8 screen sizes, held walks and 4 postcards.')


def live(url,folder):
    from tempfile import TemporaryDirectory
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    data=json.loads(gzip.decompress((ROOT/'samples.json.gz').read_bytes()))
    report=read(ROOT/'report.json')
    sizes=(SIZES[0],SIZES[-2])
    steps=0
    with TemporaryDirectory(dir=folder)as tmp:
        details(url,Path(tmp),sizes=sizes)
        for w,h in sizes:
            run=read(Path(tmp)/f'{w}.json')
            assert run['style']==report['styles']['after']
            assert screen(data['before'][str(w)],run) in report['screens']
            steps+=len(run['rows'])
    return dict(style=report['styles']['after'],sizes=[list(s)for s in sizes],steps=steps,postcards=2,errors=[])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','seal','verify','live'))
    parser.add_argument('--scratch',type=Path)
    parser.add_argument('--before')
    parser.add_argument('--url')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='capture':
        for side,url in zip(STAGES,(args.before,args.url),strict=True):
            folder=args.scratch/side
            sweep(url,folder)
            circuits(url,folder)
            details(url,folder)
            walking(url,folder)
        details(args.before,args.scratch/'trial','trial',(SIZES[0],SIZES[1],SIZES[-1]))
    elif args.action=='seal':
        seal(args.scratch)
        verify()
    elif args.action=='verify':
        verify()
    else:
        print(live(args.url,args.scratch))
