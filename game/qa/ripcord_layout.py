"""Measure outpost safe areas, story and cover controls on two running builds."""
from argparse import ArgumentParser
import gzip
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import hemline_landscape as landscape
from rivetmark_layout import BASE, CIRCUITS, WORLDS, read, write, setup, same_pose, by_step

ROOT=BASE/'verification/arda-worlds/ripcord/layout'
OPAL='opal-viaduct'
DUAL=(OPAL,'stockholm')
LAND=landscape.LAND
PORTRAIT=((320,568),(340,640),(360,640),(390,844))
STYLES=dict(before=landscape.STYLES['after'],after='53550e6ffdf3a10665533fde8da7e8e8f4dfe5f8ec93cebc6bc72062ffe0b07c')

# Keep the previous measurements, adding actual viewport insets and centre hits.
PROBE="""()=>{
    const result=(BASELINE)();
    const panel=document.querySelector('#inspect-panel');
    const active=el=>el.getClientRects().length;
    const controls=[...panel.querySelectorAll('button,select')].filter(active);
    const getBox=el=>el.getBoundingClientRect();
    const outer=controls.filter(el=>!el.closest('#field-journal')),boxes=outer.map(getBox);
    const anchor=document.createElement('span');
    anchor.style.cssText='position:fixed;padding:env(safe-area-inset-top) 0 env(safe-area-inset-bottom)';
    document.body.append(anchor);
    const style=getComputedStyle(anchor);
    result.insets=[parseFloat(style.paddingTop),parseFloat(style.paddingBottom)];
    anchor.remove();
    result.top=Math.min(...boxes.map(r=>r.top));
    result.bottom=innerHeight-Math.max(...boxes.map(r=>r.bottom));
    result.missed=outer.filter(el=>{
        const b=getBox(el);
        return !el.contains(document.elementFromPoint(b.left+b.width/2,b.top+b.height/2))
    }).map(el=>el.id||el.dataset.key);
    result.allMin=Math.min(...controls.flatMap(el=>[getBox(el).width,getBox(el).height]));
    result.expanded=panel.classList.contains('expanded-view');
    result.compass=getComputedStyle(document.querySelector('#inspect-heading'),'::before').content;
    result.labels=outer.map(b=>b.innerText);
    return result;
}""".replace('BASELINE',landscape.CHECK)


def snap(page,record,step,folder=None,photo=None):
    row=page.evaluate(PROBE)
    row['step']=step
    assert '\u2191' in row['compass']
    if photo:
        row['photo']=photo+'.jpg'
        row['sha256']=sha256(page.screenshot(path=folder/row['photo'],quality=92)).hexdigest()
    record['rows'].append(row)
    return row


def pocket(browser,url,folder,world,screen,brief=False):
    page,press,record=setup(browser,url,world,screen)
    cdp=page.context.new_cdp_session(page)
    for _ in range(3 if world=='stockholm' else 1):
        press('inspect-frontline')
    press('inspect-crew')
    def notice(target,text,step):
        sel='#'+target+'-status'
        original=page.eval_on_selector(sel,'(e,x)=>{const s=e.textContent;e.textContent=x;return s}',text)
        row=snap(page,record,step)
        row['notice']=page.eval_on_selector(sel,'e=>[e.textContent,e.getBoundingClientRect().height]')
        page.eval_on_selector(sel,'(e,x)=>e.textContent=x',original)
    for top in ((44,)if brief else(0,24,44)):
        cdp.send('Emulation.setSafeAreaInsetsOverride',dict(insets=dict(top=top,bottom=21 if top else 0,right=0,left=0)))
        landscape.size(page,*screen)
        photo=world==OPAL and screen==PORTRAIT[0]and top==44
        snap(page,record,f'crew{top}',folder,'inset-crew'if photo else None)
        notice('postcard','Could not save the postcard. Try again.',f'notice{top}')
        press('journal-toggle')
        snap(page,record,f'journal{top}',folder,'inset-journal'if photo else None)
        notice('journal','The city was updated. You are back at the entrance.',f'journalNotice{top}')
        press('journal-toggle')
        snap(page,record,f'closed{top}')
    for key in ('sign','returned'):
        press('inspect-platform')
        snap(page,record,key)
    page.close()
    assert not record['errors']
    return record


def story(browser,url,folder,screen):
    page,press,record=setup(browser,url,OPAL,(min(screen[0],844),screen[1]))
    landscape.size(page,*screen)
    record['size']=screen
    def photo(name):
        snap(page,record,name,folder,str(screen[0])+'-'+name if screen[0]==740 or name=='story'else None)
    press('inspect-frontline')
    press('inspect-frontline')
    press('inspect-cover')
    photo('cover')
    press('inspect-district')
    press('inspect-frontline')
    press('inspect-frontline')
    press('inspect-story')
    photo('story')
    for step,action in (('expanded','inspect-expand'),('restore','inspect-expand'),
                        ('normal','inspect-magnify'),('zoom','inspect-magnify'),
                        ('journal','journal-toggle'),('closed','journal-toggle')):
        press(action)
        snap(page,record,step)
    page.close()
    assert not record['errors']
    return record


def focus(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for world in DUAL:
            for screen in PORTRAIT:
                file=folder/f'{world}-{screen[0]}.json'
                if not file.exists():
                    record=pocket(browser,url,folder,world,screen)
                    write(file,record)
                    print(file.name,flush=True)
        for screen in LAND:
            file=folder/f'story-{screen[0]}.json'
            if not file.exists():
                write(file,story(browser,url,folder,screen))
                print(file.name,flush=True)


LABELS=('Find book five','Shelf','Four','Ring','Signal','Window','Send')


def cinder(url,folder):
    from playwright.sync_api import sync_playwright
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        page,press,data=setup(browser,url,'cinder-library',LAND[0])
        origin=page.evaluate('visit')
        for label in LABELS:
            assert page.locator('#inspect-story').inner_text().strip()==label
            press('inspect-story')
            snap(page,data,label,folder,'send'if label=='Send'else None)
        for step,action in (('wide','magnify'),('detail','magnify'),('expanded','expand'),
                            ('restore','expand'),('home','frontline')):
            press('inspect-'+action)
            snap(page,data,step)
        assert same_pose({'pose':origin},data['rows'][-1])
        page.close()
        assert not data['errors']
        write(folder/'send.json',data)


def journal(browser,url):
    page,press,record=setup(browser,url,OPAL,PORTRAIT[0])
    cdp=page.context.new_cdp_session(page)
    cdp.send('Emulation.setSafeAreaInsetsOverride',dict(insets=dict(top=44,bottom=21,left=0,right=0)))
    press('inspect-frontline')
    press('inspect-crew')
    snap(page,record,'crew')
    press('journal-toggle')
    snap(page,record,'open')
    record['filters']=landscape.scroll_test(page)
    snap(page,record,'all')
    press('journal-toggle')
    snap(page,record,'return')
    page.close()
    return record


def filters(url,folder):
    from playwright.sync_api import sync_playwright
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        result=journal(browser,url)
        write(folder/'filters.json',result)
        print(result['filters'])


POCKETS=tuple(f'{n}-{w}'for n in DUAL for w,h in PORTRAIT)
STORIES=tuple(f'story-{w}'for w,h in LAND)
MAIN=landscape.CASES
KEYS=(*MAIN,*POCKETS,*STORIES,'send')
STAGES=('before','after')


def versions(x,y):
    assert x['style']==STYLES['before'] and y['style']==STYLES['after']
    assert x['world']==y['world'] and tuple(x['size'])==tuple(y['size'])
    assert not x['errors'] and not y['errors']
    assert (x['revision']!=y['revision'])==(x['world']=='saffron-tideworks')


def fit(r,extra=False):
    assert r['overflow']==r['scroll']==r['across']==r['journalAcross']==0
    assert r['minSide']>=44 and not r['clipped'] and not r['overlap']
    assert r['controlInset']>=0 and r['font']==14
    assert r['canvas'][3]>=64 and min(r['canvas'])>=0 and min(r['clue'])>=0 and min(r['hint'])>=0
    if r['journal']:
        assert min(r['journal'])>=0
    if extra:
        assert r['compass']=='"\u2191"' and not r['missed'] and r['allMin']>=44
        assert r['top']>=r['insets'][0] and r['bottom']>=r['insets'][1]


def compare_sweep(name,a,b):
    versions(a,b)
    assert name.removeprefix('circuit-')==a['world']
    for x,y in zip(a['rows'],b['rows'],strict=True):
        assert same_pose(x,y)
        assert all(x[k]==y[k]for k in ('step','platform','size','text','font','buttons'))
        fit(y)
        if y['platform']:
            landscape.no_change(x,y)
        else:
            assert y['step'] in ('cover','story')
    for size in LAND:
        subset=[r for r in b['rows']if tuple(r['size'])==size]
        steps=[r['step']for r in subset]
        if name in WORLDS:
            assert {'crew','crewSign','machine','machineSign','journal','cover','story'}<=set(steps)
            assert len(steps)==7+(name in CIRCUITS)
        else:
            for direction in ('near','far'):
                leg=[r for r in subset if r['step'].startswith(direction)]
                assert len(leg)>=3 and leg[0]['text']==leg[-1]['text'] and same_pose(leg[0],leg[-1])
                assert [r['step']for r in leg]==[direction+str(i)for i in range(len(leg))]


def compare_focus(name,a,b):
    versions(a,b)
    x,y=by_step(a),by_step(b)
    assert tuple(x)==tuple(y)
    for step,r in y.items():
        fit(r,True)
        assert all(x[step][k]==r[k]for k in ('text','buttons','labels','expanded','insets','platform','compass'))
        if name=='send' and step in ('Send','expanded','detail','restore'):
            # The final close-up in this build also turns toward the ribbon.
            old,now=x[step]['pose'],r['pose']
            assert old['crouch'] and not now['crouch'] and now['yaw']==-.012
            assert old['zoom'] and now['zoom'] and abs(old['yaw']-.18940770554364536)<1e-9
            assert all(old[k]==now[k]for k in ('x','y','z'))
        else:
            assert same_pose(x[step],r)
    if name in POCKETS:
        assert b['world'] in DUAL and tuple(b['size'])in PORTRAIT
        assert name==b['world']+'-'+str(b['size'][0])
        steps=('crew','notice','journal','journalNotice','closed')
        assert tuple(y)==(*(key+str(i)for i in (0,24,44)for key in steps),'sign','returned')
        for i in (0,24,44):
            for key in steps:
                step=key+str(i)
                assert y[step]['insets']==[i,21 if i else 0]
                assert bool(y[step]['journal'])==key.startswith('journal')
                if key in ('notice','journalNotice'):
                    assert x[step]['notice'][0]==y[step]['notice'][0] and y[step]['notice'][1]>=16
                elif i==0:
                    assert x[step]['canvas']==y[step]['canvas']
            crew,closed=y[f'crew{i}'],y[f'closed{i}']
            assert same_pose(crew,closed) and crew['canvas']==closed['canvas']
            assert y['crew0']['canvas'][3]-crew['canvas'][3]==max(0,i-20)
        assert y['sign']['text']!=y['returned']['text']==y['crew44']['text']
        assert same_pose(y['crew44'],y['returned'])
    elif name in STORIES:
        assert tuple(y)==('cover','story','expanded','restore','normal','zoom','journal','closed')
        assert b['world']==OPAL and tuple(b['size'])in LAND and name=='story-'+str(b['size'][0])
        assert y['expanded']['expanded'] and not y['normal']['pose']['zoom'] and y['journal']['journal']
        for key in ('restore','zoom','closed'):
            assert y['story']['canvas']==y[key]['canvas'] and same_pose(y['story'],y[key])
    else:
        assert tuple(y)==(*LABELS,'wide','detail','expanded','restore','home')
        assert b['world']=='cinder-library' and tuple(b['size'])==LAND[0]
        assert y['expanded']['expanded'] and not y['wide']['pose']['zoom']
        assert same_pose(y['Send'],y['restore']) and y['Send']['canvas']==y['restore']['canvas']


def check_filters(run):
    assert run['world']==OPAL and tuple(run['size'])==PORTRAIT[0] and run['style']==STYLES['after']
    visits=by_step(run)
    assert tuple(visits)==('crew','open','all','return')
    for r in visits.values():
        fit(r,True)
        assert r['insets']==[44,21]
    assert same_pose(visits['crew'],visits['return'])
    assert visits['crew']['canvas']==visits['return']['canvas']
    moved=run['filters']['swipe']
    assert moved['journal']>0 and moved['panel']==0
    checks=run['filters']['checks']
    assert [c['filter']for c in checks]==['all','walks','landmarks','all']
    for c in checks:
        assert c['target']>=44 and c['count']>=24 and c['end']==c['range']>0
        assert all(c[k]==0 for k in ('start','restored','outer','outerAfter','overflow','widthOverflow'))


def photographs(data):
    for stage in STAGES:
        for run in data[stage].values():
            for r in run['rows']:
                if 'photo'in r:
                    name=r['photo']
                    assert Path(name).name==name and name.endswith('.jpg')
                    yield stage,name,stage+'-'+name,r['sha256']


def aggregate(runs):
    all_rows=[r for name in MAIN for r in runs[name]['rows']]
    signs=[r for r in all_rows if r['platform']]
    other=[r for r in all_rows if not r['platform']]
    assert len(all_rows)==990 and len(signs)==876 and len(other)==114
    breaks={}
    for w,h in LAND:
        subset=[r for r in other if r['size']==[w,h]]
        assert len(subset)==38
        breaks[str(w)]={s:sum(bool(r['overflow'])for r in subset if r['step']==s)for s in ('story','cover')}
    portrait=[r for name in POCKETS for r in runs[name]['rows']]
    assert len(portrait)==136
    return dict(overflow=sum(bool(r['overflow'])for r in other),byWidth=breaks,
                minTarget=min(r['minSide']for r in other),minCanvasHeight=min(r['canvas'][3]for r in other),
                affectedByInset=sum(r['top']<r['insets'][0]for r in portrait),
                portraitOverflow=sum(bool(r['overflow'])for r in portrait),
                portraitMinTarget=min(r['allMin']for r in portrait),
                sendHeight=by_step(runs['send'])['Send']['canvas'][3])


def summary(blob):
    data=json.loads(gzip.decompress(blob))
    a,b=data['before'],data['after']
    assert tuple(a)==tuple(b)==KEYS
    for name in MAIN:
        compare_sweep(name,a[name],b[name])
    for name in (*POCKETS,*STORIES,'send'):
        compare_focus(name,a[name],b[name])
    check_filters(data['filters'])
    photos=[]
    for stage,name,dest,digest in photographs(data):
        assert sha256((ROOT/dest).read_bytes()).hexdigest()==digest
        photos.append(dest)
    assert len(set(photos))==14
    result=dict(style=STYLES,worlds=len(WORLDS),circuits=len(CIRCUITS),pairs=990,unchangedSigns=876,
                stories=72,covers=42,portraitPairs=136,opalPairs=24,cinderPairs=12,
                before=aggregate(a),after=aggregate(b),swipe=data['filters']['filters']['swipe'],
                compass=data['filters']['rows'][0]['compass'],photos=sorted(photos),samples=sha256(blob).hexdigest())
    assert result['before']['overflow']==53 and result['after']['overflow']==0
    return result


def verify():
    report=summary((ROOT/'samples.json.gz').read_bytes())
    assert report==read(ROOT/'report.json')
    return report


def seal(folder):
    data={stage:{key:read(folder/stage/(key+'.json'))for key in KEYS}for stage in STAGES}
    data['filters']=read(folder/'after/filters.json')
    ROOT.mkdir(parents=True,exist_ok=True)
    for stage,name,dest,digest in photographs(data):
        image=(folder/stage/name).read_bytes()
        assert sha256(image).hexdigest()==digest
        (ROOT/dest).write_bytes(image)
    blob=gzip.compress(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode(),mtime=0)
    report=summary(blob)
    (ROOT/'samples.json.gz').write_bytes(blob)
    write(ROOT/'report.json',report)
    return verify()


def live(url,folder):
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=folder)as tmp, sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        portrait=pocket(browser,url,Path(tmp),OPAL,PORTRAIT[0])
        visit=story(browser,url,Path(tmp),LAND[0])
    prior=json.loads(gzip.decompress((ROOT/'samples.json.gz').read_bytes()))['before']
    for name,run in ((OPAL+'-320',portrait),('story-740',visit)):
        compare_focus(name,prior[name],run)
    return dict(style=visit['style'],revision=visit['revision'],portrait=len(portrait['rows']),story=len(visit['rows']),
                compass=visit['rows'][0]['compass'],errors=portrait['errors']+visit['errors'])


def capture(url,folder,after=False):
    landscape.sweep(url,folder)
    landscape.circuits(url,folder)
    focus(url,folder)
    cinder(url,folder)
    if after:
        filters(url,folder)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','seal','verify','live'))
    parser.add_argument('--scratch',type=Path,default=Path('.local-check/ripcord-layout'))
    parser.add_argument('--before',default='http://127.0.0.1:5081')
    parser.add_argument('--url',default='http://127.0.0.1:7274')
    args=parser.parse_args()
    if args.action=='capture':
        capture(args.before,args.scratch/'before')
        capture(args.url,args.scratch/'after',True)
    elif args.action=='live':
        print(json.dumps(live(args.url,args.scratch)))
    else:
        print(json.dumps(verify()if args.action=='verify'else seal(args.scratch)))
