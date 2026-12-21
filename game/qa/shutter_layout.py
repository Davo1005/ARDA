"""Recheck the outpost actions and journal with 150 percent clue text."""
import gzip
import json
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import plimsoll_layout as base
from plimsoll_layout import MARKET, SIZE, DUAL, PLACES, insets, setup, write, read, by_step, same_pose, prior

ROOT=base.ROOT.parent.parent/'shutter/layout'
STYLES=dict(before=base.STYLES['after'],after='e39592c57737e6e5da32c214a929ecfbb6fb4e5275dc0ce2c8fcfd4b1b45f3df')
CHECK=base.CHECK.replace('17.5px','21px')
PILOT="""@media (pointer: coarse) and (orientation: portrait) and (max-width: 360px) and (max-height: 650px) {
  #inspect-panel[open]:not(.expanded-view):has(#inspect-platform:not([hidden])):has(#field-journal:not([hidden])) {
    & .inspect-toolbar { display: grid; grid-template-columns: 48px minmax(0,1fr) minmax(0,1fr) 74px; gap: 4px; }
    & .inspect-destination { grid-column: 1 / -1; }
    & .inspect-toolbar > button { width: 100%; max-width: none; padding: 1px; white-space: normal; line-height: 1.1; }
    & #inspect-magnify { grid-column: 1; }
    & #journal-toggle { flex-direction: column; gap: 0; justify-content: center; }
  }
}"""


def route(browser,url,world,trial):
    page,press,data=setup(browser,url,world,SIZE)
    if trial:
        page.add_style_tag(content=PILOT)
    insets(page,44)
    def go(control):
        page.eval_on_selector('#inspect-'+control,"el=>{if(el.hidden||el.disabled)throw Error(el.id);el.click()}")
    def sample(name):
        row=page.evaluate(CHECK)
        row['step']=name
        data['rows'].append(row)
        return row['text']
    for index in range(3):
        go('frontline')
        if index==1:
            if world not in prior.CIRCUITS:
                continue
            for direction in ('near','far'):
                if direction=='far':
                    go('reverse')
                go('cover')
                first=sample(direction+'0')
                for i in range(1,20):
                    go('platform')
                    if sample(direction+str(i))==first:
                        break
                else:
                    raise AssertionError('Open crossing')
                go('district')
        else:
            side='crew' if page.locator('#inspect-crew').is_visible() else 'machine'
            go(side)
            sample(side)
            go('platform')
            sample(side+'Sign')
            go('district')
    page.close()
    assert not data['errors']
    return data


def sweep(url,folder,trial=False):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for world in (*DUAL,*(w for w in prior.WORLDS if w not in DUAL)):
            path=folder/f'{world}.json'
            if not path.exists():
                run=route(browser,url,world,trial)
                write(path,run)
                print(world,len(run['rows']),max(max(r[k]['overflow']for k in ('normal','open','notice'))for r in run['rows']),flush=True)


# Check a real touch sequence, including swiping at the larger type size.
def demo(browser,url,folder,world):
    page,press,data=setup(browser,url,world,SIZE)
    insets(page,44)
    press('inspect-frontline')
    press('inspect-crew')
    if world=='rain-gardens':
        press('inspect-platform')
    prior.landscape.size(page,*SIZE)
    def step(name,photo=False):
        row=prior.snap(page,data,name,folder,PLACES[world]+'-'+name if photo else None)
        if row['journal']:
            row['lines']=page.evaluate("""()=>[...new Set([...document.querySelectorAll('.inspect-toolbar > button')]
              .filter(b=>b.getClientRects().length).map(b=>b.getBoundingClientRect().y))].length""")
        return row
    def font(value):
        page.eval_on_selector('#inspect-arrival-text','(e,s)=>e.style.fontSize=s',value)
    step('original')
    initial=page.eval_on_selector('#inspect-arrival-text','e=>e.style.fontSize')
    font('21px')
    step('large')
    press('journal-toggle')
    step('open',True)
    note=page.eval_on_selector('#journal-status','(e,msg)=>{const old=e.textContent;e.textContent=msg;return old}',base.MESSAGE)
    step('notice',True)
    font('17.5px')
    step('medium')
    font('21px')
    page.eval_on_selector('#journal-status','(e,msg)=>e.textContent=msg',note)
    data['filters']=prior.landscape.scroll_test(page)
    step('scrolled')
    press('journal-toggle')
    step('restored')
    font(initial)
    press('journal-toggle')
    step('regular',True)
    press('journal-toggle')
    step('closed')
    press('inspect-platform')
    step('other')
    press('inspect-platform')
    step('returned')
    page.close()
    assert not data['errors']
    return data


def phones(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for world,name in PLACES.items():
            path=folder/f'{name}.json'
            if not path.exists():
                write(path,demo(browser,url,folder,world))
                print(path.name,flush=True)
        for world in DUAL:
            for screen in prior.PORTRAIT:
                path=folder/f'{world}-{screen[0]}.json'
                if not path.exists():
                    write(path,prior.pocket(browser,url,folder,world,screen))
                    print(path.name,flush=True)


def scale(url,folder):
    """Repeat the journal test at 100, 125 and 150 percent across the four phones."""
    from playwright.sync_api import sync_playwright
    extra=base.CHECK.replace('17.5px','21px')
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for world in DUAL:
            path=folder/f'scale-{world}.json'
            page,press,data=setup(browser,url,world,SIZE)
            for _ in range(3 if world=='stockholm'else 1):
                press('inspect-frontline')
            press('inspect-crew')
            cdp=insets(page,0)
            for w,h in prior.PORTRAIT:
                for top in (0,24,44):
                    cdp.send('Emulation.setSafeAreaInsetsOverride',dict(insets=dict(top=top,bottom=21 if top else 0,left=0,right=0)))
                    prior.landscape.size(page,w,h)
                    baseline=page.evaluate(base.CHECK)
                    large=page.evaluate(extra)
                    assert all(baseline[k]==large[k]for k in ('normal','open','notice','restored'))
                    for key in ('large','largeOpen','largeNotice'):
                        baseline[key.replace('large','largest')]=large[key]
                    baseline.update(step=f'{w}-{top}',size=[w,h])
                    data['rows'].append(baseline)
            page.close()
            assert not data['errors']
            write(path,data)
            print(path.name,flush=True)


SCALES=tuple('scale-'+n for n in DUAL)
KEYS=(*base.KEYS,*SCALES)
EXTRA=('largest','largestOpen','largestNotice')
KESTREL='kestrel-cableway'


def compare(a,b):
    assert (a['style'],b['style'])==(STYLES['before'],STYLES['after'])
    assert a['world']==b['world'] and tuple(a['size'])==tuple(b['size'])
    assert (a['revision']!=b['revision'])==(b['world']==KESTREL)
    x,y=by_step(a),by_step(b)
    assert tuple(x)==tuple(y)
    for step,row in y.items():
        assert same_pose(x[step],row)
        if b['world']==KESTREL and step=='crew':
            assert 'brass shutter on the radio' in row['text'] and 'Choose Rescue watch'in row['text']
        else:
            assert x[step]['text']==row['text']
        if 'buttons'in row:
            assert all(x[step][k]==row[k]for k in ('buttons','labels','compass','insets'))
            assert row['compass']=='"\u2191"'
            base.fit(row)
    return x,y


def verify_measurements(old,new,scale=False,changed_clue=False):
    assert old['restored']==old['normal'] and new['restored']==new['normal']
    keys=(*base.SAMPLES,*EXTRA)if scale else base.SAMPLES
    for k in keys:
        value=new[k]
        font=21 if k.startswith('largest')else (17.5 if scale else 21) if k.startswith('large')else 14
        assert old[k]['font']==value['font']==font
        assert value['min']>=44 and value['view']>=64 and value['height']>=font
        assert value['insets']==old[k]['insets']
        assert value['top']>=value['insets'][0] and value['bottom']>=value['insets'][1]
        assert value['overflow']==value['across']==value['scroll']==value['journalAcross']==0
        assert not value['obscured'] and not value['clipped'] and not value['overlap']
        assert value['arrow']=='"\u2191"'
        if k in ('normal','large','largest'):
            assert value['journal']is None
            if not changed_clue:
                assert old[k]==value
        else:
            assert value['journal']>=60


def catalog(world,a,b,pilot,archive):
    assert a['world']==world and pilot['style']==a['style'] and pilot['revision']==a['revision']
    assert tuple(a['size'])==SIZE
    x,y=compare(a,b)
    trial=by_step(pilot)
    assert tuple(trial)==tuple(x)==tuple(by_step(archive))
    for step,row in y.items():
        prior_row=by_step(archive)[step]
        variant=trial[step]
        assert x[step]['text']==prior_row['text']==variant['text']
        assert same_pose(prior_row,row) and same_pose(variant,row)
        assert row['normal']['insets']==[44,21]
        changed=world==KESTREL and step=='crew'
        verify_measurements(x[step],row,changed_clue=changed)
        verify_measurements(x[step],variant)
        if not changed:
            assert all(variant[k]==row[k] for k in base.SAMPLES)


def phone(a,b):
    x,y=compare(a,b)
    assert a['world']in DUAL and tuple(a['size'])in prior.PORTRAIT
    for step,row in y.items():
        assert row['font']==14
        if not row['journal'] or b['size'][0]==390:
            prior.landscape.no_change(x[step],row)
    for top in (0,24,44):
        crew=y[f'crew{top}']
        assert crew['insets']==[top,21 if top else 0]
        assert y[f'journal{top}']['journal'] and y[f'journalNotice{top}']['notice'][1]>=16
        assert same_pose(crew,y[f'closed{top}']) and crew['canvas']==y[f'closed{top}']['canvas']
    assert same_pose(y['crew44'],y['returned']) and y['sign']['text']!=y['returned']['text']


def check_demo(a,b):
    x,y=compare(a,b)
    assert tuple(y)==('original','large','open','notice','medium','scrolled','restored','regular','closed','other','returned')
    for step,row in y.items():
        assert row['insets']==[44,21]
        assert row['font']==(21 if step in ('large','open','notice','scrolled','restored')else 17.5 if step=='medium'else 14)
        if row['journal']:
            assert x[step]['lines']==3 and row['lines']==2
        else:
            prior.landscape.no_change(x[step],row)
    assert y['large']['canvas']==y['restored']['canvas']
    assert y['original']['canvas']==y['closed']['canvas']
    assert same_pose(y['original'],y['returned'])
    assert y['other']['text']!=y['returned']['text']==y['original']['text']
    result=b['filters']
    assert result['swipe']['journal']>0 and result['swipe']['panel']==0
    assert [r['filter']for r in result['checks']]==['all','walks','landmarks','all']
    for r in result['checks']:
        assert r['target']>=44 and r['count']>=24 and r['end']==r['range']>0
        assert r['start']==r['restored']==r['outer']==r['outerAfter']==r['overflow']==r['widthOverflow']==0


def stats(runs):
    records=[r for world in prior.WORLDS for r in runs[world]['rows']]
    assert len(records)==248 and len({r['text']for r in records})==168
    scales=[r for n in SCALES for r in runs[n]['rows']]
    measures=[r[k]for r in records for k in base.SAMPLES]
    return dict(overflows={k:sum(bool(r[k]['overflow'])for r in records)for k in base.SAMPLES},
                minTarget=min(m['min']for m in measures),minHeight=min(m['view']for m in measures),
                scaleOverflow=sum(bool(r[k]['overflow'])for r in scales for k in (*base.SAMPLES,*EXTRA)),
                focus={key:{step:by_step(runs[key])[step]['overflow']for step in ('open','notice','medium','regular')}
                       for key in PLACES.values()})


def summary(blob):
    data=json.loads(gzip.decompress(blob))
    a,b=data['before'],data['after']
    prior_runs=json.loads(gzip.decompress((base.ROOT/'samples.json.gz').read_bytes()))['after']
    assert tuple(a)==tuple(b)==KEYS
    for world in prior.WORLDS:
        catalog(world,a[world],b[world],data['trial'][world],prior_runs[world])
    for key in base.PHONES:
        assert key==b[key]['world']+'-'+str(b[key]['size'][0])
        phone(a[key],b[key])
    for n in SCALES:
        x,y=compare(a[n],b[n])
        assert tuple(y)==tuple(f'{w}-{top}'for w,h in prior.PORTRAIT for top in (0,24,44))
        for step,row in y.items():
            assert row['size']in [list(s)for s in prior.PORTRAIT]
            assert step==str(row['size'][0])+'-'+str(row['normal']['insets'][0])
            verify_measurements(x[step],row,scale=True)
    for world,key in PLACES.items():
        assert b[key]['world']==world
        check_demo(a[key],b[key])
    photos=[]
    for stage,name,archive,digest in base.photos(data):
        assert sha256((ROOT/archive).read_bytes()).hexdigest()==digest
        photos.append(archive)
    assert len(set(photos))==16
    return dict(style=STYLES,worlds=len(prior.WORLDS),circuits=len(prior.CIRCUITS),visits=248,clues=168,
                layoutPairs=248*len(base.SAMPLES),phonePairs=len(base.PHONES)*17,demoPairs=22,
                scalePairs=len(SCALES)*len(prior.PORTRAIT)*3*9,
                before=stats(a),after=stats(b),swipe={k:b[k]['filters']['swipe']for k in PLACES.values()},
                photos=sorted(photos),samples=sha256(blob).hexdigest())


def seal(folder):
    data={k:{key:read(folder/k/f'{key}.json')for key in KEYS}for k in STYLES}
    data['trial']={w:read(folder/'trial'/f'{w}.json')for w in prior.WORLDS}
    ROOT.mkdir(parents=True,exist_ok=True)
    for stage,name,archive,digest in base.photos(data):
        photo=(folder/stage/name).read_bytes()
        assert sha256(photo).hexdigest()==digest
        (ROOT/archive).write_bytes(photo)
    blob=gzip.compress(json.dumps(data,separators=(',',':'),ensure_ascii=False).encode(),mtime=0)
    result=summary(blob)
    (ROOT/'samples.json.gz').write_bytes(blob)
    write(ROOT/'report.json',result)
    return verify()


def verify():
    report=summary((ROOT/'samples.json.gz').read_bytes())
    assert report==read(ROOT/'report.json')
    return report


def live(url,folder):
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    before=json.loads(gzip.decompress((ROOT/'samples.json.gz').read_bytes()))['before']
    with TemporaryDirectory(dir=folder)as tmp,sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        runs={name:demo(browser,url,Path(tmp),world)for world,name in PLACES.items()}
    for name,run in runs.items():
        check_demo(before[name],run)
    wheel=runs['wheel']
    return dict(style=wheel['style'],revision=wheel['revision'],errors=[],compass=wheel['rows'][0]['compass'],
                steps=sum(len(v['rows'])for v in runs.values()),swipe=wheel['filters']['swipe'],
                overflow={name:by_step(run)['notice']['overflow']for name,run in runs.items()})


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','seal','verify','live'))
    parser.add_argument('--before',default='http://127.0.0.1:5081')
    parser.add_argument('--url',default='http://127.0.0.1:7276')
    parser.add_argument('--scratch',default=Path('.local-check/shutter-layout'),type=Path)
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='capture':
        sweep(args.before,args.scratch/'trial',trial=True)
        for tag,url in (('before',args.before),('after',args.url)):
            sweep(url,args.scratch/tag)
            phones(url,args.scratch/tag)
            scale(url,args.scratch/tag)
    elif args.action=='live':
        print(json.dumps(live(args.url,args.scratch)))
    else:
        print(json.dumps(verify()if args.action=='verify'else seal(args.scratch)))
