"""Hemline. Public landscape sign layout and journal checks."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import gzip
import json
import rivetmark_layout as outpost
from rivetmark_landscape import scroll_test

ROOT=outpost.BASE/'verification/arda-worlds'/'hemline/landscape'
LAND=((740,360),(844,390),(915,412))
WORLD=outpost.WORLD
CHECK="""()=>{
 const get=id=>document.querySelector('#'+id),panel=get('inspect-panel'),canvas=get('inspect-view');
 const buttonList=[...panel.querySelectorAll('button,select')].filter(b=>b.getClientRects().length&&!b.closest('#field-journal'));
 const box=b=>b.getBoundingClientRect(),rect=b=>{const r=box(b);return [r.x,r.y,r.width,r.height,innerWidth-r.right,innerHeight-r.bottom]};
 const clipped=buttonList.filter(b=>b.scrollWidth>b.clientWidth+1 || b.scrollHeight>b.clientHeight+1).map(b=>b.id);
 const overlap=buttonList.flatMap((a,i)=>buttonList.slice(i+1).filter(b=>{
    const f=box(a),g=box(b);
    return Math.min(f.right,g.right)>Math.max(f.left,g.left)+.5 && Math.min(f.bottom,g.bottom)>Math.max(f.top,g.top)+.5
 }).map(b=>[a.id,b.id]));
 const title=get('inspect-arrival-text'),journal=get('field-journal');
 return {pose:visit,canvas:rect(canvas),hint:rect(get('inspect-hint')),clue:rect(title),text:title.textContent,
   font:parseFloat(getComputedStyle(title).fontSize),buttons:buttonList.map(b=>b.id||b.dataset.key),clipped,overlap,
   minSide:Math.min(...buttonList.map(b=>Math.min(box(b).width,box(b).height))),
   overflow:panel.scrollHeight-panel.clientHeight,across:panel.scrollWidth-panel.clientWidth,
   scroll:panel.scrollTop,controlInset:Math.min(...buttonList.map(b=>Math.min(...rect(b)))),
   journal:journal.hidden?null:rect(journal),journalAcross:journal.hidden?0:journal.scrollWidth-journal.clientWidth,
   platform:!get('inspect-platform').hidden};
}"""


def size(page,w,h):
    page.set_viewport_size(dict(width=w,height=h))
    page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')


def survey(browser,url,world):
    page,press,data=outpost.setup(browser,url,world,LAND[0])
    def snap(step):
        for w,h in LAND:
            size(page,w,h)
            row=page.evaluate(CHECK)
            row.update(step=step,size=[w,h])
            data['rows'].append(row)
    for index in range(3):
        press('inspect-frontline')
        if index==1:
            press('inspect-cover')
            snap('cover')
            if page.locator('#inspect-platform').is_visible():
                press('inspect-platform')
                snap('panel')
        else:
            key='crew' if page.locator('#inspect-crew').is_visible() else 'machine'
            press('inspect-'+key)
            snap(key)
            press('inspect-platform')
            snap(key+'Sign')
            if key=='crew' and page.locator('#journal-toggle').is_visible():
                press('journal-toggle')
                snap('journal')
                press('journal-toggle')
            press('inspect-platform')
        press('inspect-district')
    press('inspect-frontline')
    press('inspect-story')
    snap('story')
    page.close()
    assert not data['errors']
    return data


def sweep(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for world in outpost.WORLDS:
            dest=folder/f'{world}.json'
            if dest.exists():
                continue
            data=survey(browser,url,world)
            outpost.write(dest,data)
            print(world,len(data['rows']),flush=True)


DETAILS=LAND+((1120,790),)
ACTIONS=(('crew','crew'),('zoom','magnify'),('expanded','expand'),('restore','expand'),('normal','magnify'),
         ('journal','journal-toggle'),('back','journal-toggle'),('lamp','platform'),('lampJournal','journal-toggle'),
         ('lampBack','journal-toggle'),('crewBack','platform'),('district','district'),('origin','frontline'))


def details(browser,url,folder,screen,mode):
    from place_postcard_check import install_postcard_observer,download
    w,h=screen
    touch=w!=1120
    page,press,data=outpost.setup(browser,url,WORLD,(min(844,w) if touch else w,h))
    size(page,w,h)
    data['size']=[w,h]
    assert page.evaluate("matchMedia('(pointer: coarse)').matches")==touch
    install_postcard_observer(page)
    data['compass']=page.evaluate("getComputedStyle(document.querySelector('#inspect-heading'),'::before').content")
    assert '\u2191' in data['compass']
    for _ in range(3):
        press('inspect-frontline')
    for step,action in ACTIONS:
        press(action if action=='journal-toggle' else 'inspect-'+action)
        row=outpost.sample(page,data,step)
        row['status']=page.evaluate(CHECK)
        if step in ('crew','lamp','journal') and touch:
            name=f'{w}-{step}.jpg'
            row['photo']=name
            row['sha256']=sha256(page.screenshot(path=folder/name,quality=93)).hexdigest()
        if step=='journal' and touch and mode!='before':
            row['filters']=scroll_test(page)
        if step=='expanded' and touch:
            row['postcard']=download(page,WORLD,'Reed cuttings',folder/f'{w}-card.png',
                                     trigger=lambda:press('inspect-postcard'))
        if step in ('normal','lampJournal') and touch:
            # Exercise an error announcement without breaking storage or the download.
            target='postcard-status' if step=='normal' else 'journal-status'
            message='Could not save the postcard. Try again.' if step=='normal' else 'The city was updated. You are back at the entrance.'
            previous=page.eval_on_selector('#'+target,'(el,msg)=>{const old=el.textContent;el.textContent=msg;return old}',message)
            row['message']=page.evaluate(CHECK)
            row['message']['rect']=page.eval_on_selector('#'+target,'el=>{const b=el.getBoundingClientRect();return [b.x,b.y,b.width,b.height,innerWidth-b.right,innerHeight-b.bottom]}')
            page.eval_on_selector('#'+target,'(el,msg)=>el.textContent=msg',previous)
    page.close()
    assert not data['errors']
    return data


def transitions(browser,url):
    page,press,data=outpost.setup(browser,url,WORLD,(390,844))
    for _ in range(3):
        press('inspect-frontline')
    press('inspect-crew')
    cdp=page.context.new_cdp_session(page)
    data['compass']=page.evaluate("getComputedStyle(document.querySelector('#inspect-heading'),'::before').content")
    assert '\u2191' in data['compass']
    def probe(step):
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
        row=page.evaluate(CHECK)
        row.update(step=step,safe=page.evaluate("""()=>{
          const e=document.createElement('div');
          e.style.cssText='position:absolute;inset:auto;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)';
          document.body.append(e);
          const s=getComputedStyle(e),values=[s.paddingTop,s.paddingRight,s.paddingBottom,s.paddingLeft].map(parseFloat);
          e.remove();return values;
        }"""))
        data['rows'].append(row)
    probe('portrait')
    size(page,844,390)
    probe('landscape')
    cdp.send('Emulation.setSafeAreaInsetsOverride',dict(insets=dict(top=0,right=44,bottom=21,left=44)))
    probe('safe')
    press('journal-toggle')
    probe('safeJournal')
    press('journal-toggle')
    press('inspect-expand')
    probe('safeExpanded')
    press('inspect-expand')
    cdp.send('Emulation.setSafeAreaInsetsOverride',dict(insets={}))
    probe('landscapeAgain')
    size(page,390,844)
    probe('portraitAgain')
    page.close()
    assert not data['errors']
    return data


def scenarios(url,folder,mode,screens=DETAILS,rotate=True):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for screen in screens:
            dest=folder/f'visit-{screen[0]}.json'
            if not dest.exists():
                result=details(browser,url,folder,screen,mode)
                outpost.write(dest,result)
                print(screen,'ready',flush=True)
        if rotate:
            result=transitions(browser,url)
            outpost.write(folder/'rotation.json',result)
            print('rotation',result['rows'][2]['safe'],flush=True)


def circuits(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for world in outpost.CIRCUITS:
            dest=folder/f'circuit-{world}.json'
            if dest.exists():
                continue
            page,press,data=outpost.setup(browser,url,world,LAND[0])
            press('inspect-frontline')
            press('inspect-frontline')
            for side in ('near','far'):
                if side=='far':
                    press('inspect-reverse')
                press('inspect-cover')
                for i in range(20):
                    if i:
                        press('inspect-platform')
                    for w,h in LAND:
                        size(page,w,h)
                        row=page.evaluate(CHECK)
                        row.update(step=side+str(i),size=[w,h])
                        data['rows'].append(row)
                    if not i:
                        first=row['text']
                    elif row['text']==first:
                        break
                else:
                    raise AssertionError('Open circuit '+world)
                press('inspect-district')
            page.close()
            assert not data['errors']
            outpost.write(dest,data)
            print(world,len(data['rows']),flush=True)


STYLES=dict(before='7bd8c6cbacbe5fc9cd649be1e17383fb2a4b8d4c706d4ba122f04463bde9fbca',
            after='60e7fa17ed5a2fc98df490cb3c897eafc41b74bb4a7bf1fdbb1e9a07cce182cd')
CASES=(*outpost.WORLDS,*('circuit-'+w for w in outpost.CIRCUITS))
NAMES=(*CASES,*('visit-'+str(w)for w,h in DETAILS),'rotation')


def basic(a,b):
    assert a['world']==b['world'] and a['size']==b['size']
    assert (a['revision']!=b['revision'])==(a['world']=='cinder-library')
    assert not a['errors'] and not b['errors']
    assert a['style']==STYLES['before'] and b['style']==STYLES['after']


def no_change(a,b):
    assert a.keys()==b.keys()
    for field in a:
        if field!='pose':
            assert a[field]==b[field],(field,a[field],b[field])
    assert outpost.same_pose(a,b)


def fit(row):
    assert row['platform']
    assert row['overflow']==row['scroll']==row['across']==0
    assert not row['clipped'] and not row['overlap'] and not row['journalAcross']
    assert row['font']==14 and row['minSide']>=44 and row['controlInset']>=0
    assert row['canvas'][3]>=64 and min(row['canvas'])>=0 and min(row['hint'])>=0
    assert min(row['clue'])>=0
    if row['journal']:
        assert min(row['journal'])>=0
        assert row['journal'][0]+row['journal'][2]<=row['canvas'][0]


def compare_legs(key,a,b):
    basic(a,b)
    assert a['world']==key.removeprefix('circuit-')
    for x,y in zip(a['rows'],b['rows'],strict=True):
        assert outpost.same_pose(x,y),(key,x['step'],x['size'])
        assert all(x[k]==y[k]for k in ('platform','step','size','text','font','buttons'))
        if x['platform']:
            fit(y)
        else:
            no_change(x,y)
    for screen in LAND:
        visits=[s for s in b['rows']if tuple(s['size'])==screen]
        steps=[v['step']for v in visits]
        if key in outpost.WORLDS:
            assert {'crew','crewSign','machine','machineSign','journal','cover','story'}<=set(steps)
            assert ('panel' in steps)==(key in outpost.CIRCUITS)
            assert sum(v['platform']for v in visits)==(7 if key in outpost.CIRCUITS else 5)
        else:
            for side in ('near','far'):
                circuit=[s for s in visits if s['step'].startswith(side)]
                assert len(circuit)>=3 and circuit[0]['text']==circuit[-1]['text']
                assert outpost.same_pose(circuit[0],circuit[-1])
                assert [s['step']for s in circuit]==[side+str(i)for i in range(len(circuit))]


def compare_focus(a,b):
    basic(a,b)
    assert a['world']==WORLD and a['compass']==b['compass'] and '\u2191' in b['compass']
    x,y=outpost.by_step(a),outpost.by_step(b)
    assert tuple(x)==tuple(y)==tuple(k for k,v in ACTIONS)
    for key,row in y.items():
        ref=x[key]
        assert outpost.same_pose(ref,row)
        assert row['clue']==ref['clue'] and row['buttons']==ref['buttons']
        if b['size'][0]==1120 or not row['status']['platform']:
            no_change(ref['status'],row['status'])
            no_change({k:v for k,v in ref.items()if k!='status'},{k:v for k,v in row.items()if k!='status'})
        elif row['expanded']:
            assert key=='expanded' and row['canvas']==ref['canvas']
            assert row['status']['minSide']>=44 and not row['overflow'] and not row['horizontal']
            assert not row['status']['clipped'] and not row['status']['overlap']
        else:
            fit(row['status'])
            if key in ('normal','lampJournal'):
                fit(row['message'])
                assert min(row['message']['rect'])>=0 and row['message']['rect'][3]>=16
    assert y['zoom']['pose']['zoom'] and y['expanded']['expanded']
    assert not y['normal']['pose']['zoom']
    for returned,original in (('restore','zoom'),('back','normal'),('lampBack','lamp'),('crewBack','crew')):
        assert outpost.same_pose(y[returned],y[original]) and y[returned]['canvas']==y[original]['canvas']
    if b['size'][0]==1120:
        return
    assert y['expanded']['postcard']==x['expanded']['postcard']
    assert y['expanded']['postcard']['exactFrame']
    result=y['journal']['filters']
    assert result['swipe']['journal']>0 and result['swipe']['panel']==0
    assert [r['filter']for r in result['checks']]==['all','walks','landmarks','all']
    for c in result['checks']:
        assert c['count']>=24 and c['target']>=44 and c['end']==c['range']>0
        assert all(c[field]==0 for field in ('start','restored','outer','outerAfter','overflow','widthOverflow'))


def compare_rotation(a,b):
    basic(a,b)
    assert a['world']==WORLD and a['compass']==b['compass'] and '\u2191' in b['compass']
    x,y=outpost.by_step(a),outpost.by_step(b)
    assert tuple(x)==tuple(y)==('portrait','landscape','safe','safeJournal','safeExpanded','landscapeAgain','portraitAgain')
    for key,row in y.items():
        assert outpost.same_pose(x[key],row) and row['text']==x[key]['text']
        assert row['safe']==x[key]['safe']==([0,44,21,44]if key.startswith('safe')else[0]*4)
        if key.startswith('portrait'):
            no_change(x[key],row)
        elif key=='safeExpanded':
            assert row['canvas']==x[key]['canvas'] and row['minSide']>=44
        else:
            fit(row)
        if key.startswith('safe'):
            rect=row['canvas']
            assert min(rect[0],rect[4])>=44 and rect[5]>=21
    for key in ('landscape','portrait'):
        assert y[key]['canvas']==y[key+'Again']['canvas']
        assert outpost.same_pose(y[key],y[key+'Again'])


def media(data):
    for stage,runs in data.items():
        for w,h in LAND:
            rows=outpost.by_step(runs['visit-'+str(w)])
            card=rows['expanded']['postcard']
            assert card['file']==f'{w}-card.png'
            yield stage,card['file'],card['file'],card['sha256'],card['frame']
            for step in ('crew','journal','lamp'):
                row=rows[step]
                assert row['photo']==f'{w}-{step}.jpg'
                yield stage,row['photo'],stage+'-'+row['photo'],row['sha256'],[w,h]


def summary(blob):
    data=json.loads(gzip.decompress(blob))
    a,b=data['before'],data['after']
    assert tuple(a)==tuple(b)==NAMES
    for key in CASES:
        compare_legs(key,a[key],b[key])
    for w,h in DETAILS:
        key='visit-'+str(w)
        assert b[key]['size']==[w,h]
        compare_focus(a[key],b[key])
    compare_rotation(a['rotation'],b['rotation'])
    for stage,name,archive,digest,size in media(data):
        content=(ROOT/archive).read_bytes()
        assert sha256(content).hexdigest()==digest
        if archive.endswith('.png'):
            width,height=(int.from_bytes(content[i:i+4],'big')for i in (16,20))
            # The saved image includes a caption strip below the exact frame.
            assert width==size[0] and height>size[1]
    rows=[r for key in CASES for r in b[key]['rows']]
    assert len(rows)==990 and sum(r['platform']for r in rows)==876
    screens=[]
    for w,h in LAND:
        screen=dict(size=[w,h])
        for stage,runs in data.items():
            visits=[r for key in CASES for r in runs[key]['rows']if r['size']==[w,h]]
            signs=[r for r in visits if r['platform']]
            assert len(signs)==292 and len(visits)==330
            focus=outpost.by_step(runs['visit-'+str(w)])
            screen[stage]=dict(overflow=sum(r['overflow']>0 for r in signs),
                otherOverflow=sum(r['overflow']>0 and not r['platform']for r in visits),
                minTarget=min(r['minSide']for r in signs),minCanvasHeight=min(r['canvas'][3]for r in signs),
                reedline={step:focus[step]['overflow']for step in ('crew','lamp','journal','lampJournal')})
        screens.append(screen)
    return dict(style=STYLES,worlds=len(outpost.WORLDS),circuits=len(outpost.CIRCUITS),pairs=len(rows),signs=876,
                unaffected=114,overflowBefore=sum(s['before']['overflow']for s in screens),
                overflowAfter=sum(s['after']['overflow']for s in screens),screens=screens,compass=b['rotation']['compass'],
                focusPairs=len(ACTIONS)*len(DETAILS),rotationPairs=len(b['rotation']['rows']),postcardPairs=len(LAND),
                files=sorted({m[2]for m in media(data)}),samples=sha256(blob).hexdigest())


def verify():
    report=summary((ROOT/'samples.json.gz').read_bytes())
    assert report==outpost.read(ROOT/'report.json')
    return report


def seal(folder):
    source={'before':folder/'before','after':folder/'final'}
    data={k:{n:outpost.read(path/(n+'.json'))for n in NAMES}for k,path in source.items()}
    ROOT.mkdir(parents=True,exist_ok=True)
    for stage,name,archive,digest,size in media(data):
        content=(source[stage]/name).read_bytes()
        assert sha256(content).hexdigest()==digest
        (ROOT/archive).write_bytes(content)
    blob=gzip.compress(json.dumps(data,separators=(',',':'),ensure_ascii=False).encode(),mtime=0)
    report=summary(blob)
    (ROOT/'samples.json.gz').write_bytes(blob)
    outpost.write(ROOT/'report.json',report)
    return verify()


def live(url,folder):
    from tempfile import TemporaryDirectory
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=folder)as tmp:
        scenarios(url,Path(tmp),'after',screens=((844,390),),rotate=False)
        run=outpost.read(Path(tmp)/'visit-844.json')
    old=json.loads(gzip.decompress((ROOT/'samples.json.gz').read_bytes()))['before']['visit-844']
    compare_focus(old,run)
    rows=outpost.by_step(run)
    return dict(style=run['style'],revision=run['revision'],screen=run['size'],steps=len(rows),errors=run['errors'],
                compass=run['compass'],postcard=rows['expanded']['postcard'],filters=rows['journal']['filters'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','seal','verify','live'))
    parser.add_argument('--scratch',type=Path,default=Path('.local-check/hemline-landscape'))
    parser.add_argument('--before',default='http://127.0.0.1:5081')
    parser.add_argument('--url',default='http://127.0.0.1:7274')
    args=parser.parse_args()
    if args.action=='capture':
        for dest,url,stage in (('before',args.before,'before'),('final',args.url,'after')):
            folder=args.scratch/dest
            sweep(url,folder)
            circuits(url,folder)
            scenarios(url,folder,stage)
    elif args.action=='live':
        print(json.dumps(live(args.url,args.scratch)))
    else:
        print(json.dumps(verify()if args.action=='verify'else seal(args.scratch)))
