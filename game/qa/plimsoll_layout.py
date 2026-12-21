"""Verify short portrait outposts and the journal with inset screens and larger clues."""
import gzip
import json
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import ripcord_layout as prior
from ripcord_layout import read, write, same_pose, by_step, setup

ROOT=prior.ROOT.parent.parent/'plimsoll/layout'
MARKET='montreal'
DUAL=(MARKET,*prior.DUAL)
SIZE=(320,568)
STYLES=dict(before=prior.STYLES['after'],after='55745db2e2ef92f758101a9c358df1b643abcae996d925e9fdd1c3e8b919ca1a')
MESSAGE='The city was updated. You are back at the entrance.'

# Read each clue with the journal closed, open, and announcing a message.
# Test 125% text using the actual clue box, without altering the viewport.
CHECK="""()=>{
    const get=id=>document.getElementById(id),probe=PROBE;
    const journal=get('journal-toggle'),note=get('journal-status'),clue=get('inspect-arrival-text');
    const old=note.textContent;
    function read(){
        const r=probe();
        return {font:r.font,view:r.canvas[3],height:r.clue[3],overflow:r.overflow,across:r.across,
            min:r.allMin,obscured:r.missed,clipped:r.clipped,overlap:r.overlap,top:r.top,bottom:r.bottom,
            arrow:r.compass,insets:r.insets,journal:r.journal?.[3]??null,scroll:r.scroll,journalAcross:r.journalAcross};
    }
    const row={pose:{...visit},text:clue.innerText,normal:read()};
    const zoom=clue.style.fontSize;
    clue.style.fontSize='17.5px';row.large=read();clue.style.fontSize=zoom;
    journal.click();
    row.open=read();
    note.textContent=MSG;
    row.notice=read();
    clue.style.fontSize='17.5px';
    row.largeNotice=read();
    note.textContent=old;
    row.largeOpen=read();
    clue.style.fontSize=zoom;
    journal.click();
    row.restored=read();
    return row;
}""".replace('PROBE',prior.PROBE).replace('MSG',json.dumps(MESSAGE))


def insets(page,top):
    cdp=page.context.new_cdp_session(page)
    cdp.send('Emulation.setSafeAreaInsetsOverride',dict(insets=dict(top=top,bottom=21 if top else 0,left=0,right=0)))
    return cdp


def route(browser,url,world):
    page,press,data=setup(browser,url,world,SIZE)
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


def sweep(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for world in (*DUAL,*(w for w in prior.WORLDS if w not in DUAL)):
            path=folder/f'{world}.json'
            if not path.exists():
                run=route(browser,url,world)
                write(path,run)
                print(world,len(run['rows']),max(max(r[k]['overflow']for k in ('normal','open','notice'))for r in run['rows']),flush=True)


PLACES={MARKET:'wheel','rain-gardens':'tray'}
TEXT='e=>e.style.fontSize'
SCROLL="""()=>{
  const panel=document.getElementById('inspect-panel');
  const list=document.getElementById('field-journal');
  const controls=[...panel.querySelectorAll('button,select')].filter(el=>el.getClientRects().length&&!list.contains(el));
  const previous=panel.scrollTop;
  const results=controls.map(el=>{
    el.scrollIntoView({behavior:'instant',block:'center'});
    const b=el.getBoundingClientRect();
    return {id:el.id||el.dataset.key,side:Math.min(b.width,b.height),
      hit:el.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2))};
  });
  panel.scrollTop=previous;
  return results;
}"""


def demonstration(browser,url,folder,world):
    page,press,record=setup(browser,url,world,SIZE)
    insets(page,44)
    press('inspect-frontline')
    press('inspect-crew')
    if world=='rain-gardens':
        press('inspect-platform')
    prior.landscape.size(page,*SIZE)
    name=PLACES[world]
    def take(step,photo=False):
        return prior.snap(page,record,step,folder,name+'-'+step if photo else None)
    take('arrival',True)
    press('journal-toggle')
    take('journal',True)
    current=page.eval_on_selector('#journal-status','(e,m)=>{const old=e.textContent;e.textContent=m;return old}',MESSAGE)
    take('message',True)
    original=page.eval_on_selector('#inspect-arrival-text',TEXT)
    def set_font(font):
        page.eval_on_selector('#inspect-arrival-text','(e,s)=>e.style.fontSize=s',font)
    set_font('17.5px')
    take('enlarged',True)
    # A further increase may require scrolling. Check each outer control after centring it.
    set_font('21px')
    row=take('stress')
    row['targets']=page.evaluate(SCROLL)
    set_font(original)
    page.eval_on_selector('#journal-status','(e,s)=>e.textContent=s',current)
    if world==MARKET:
        record['filters']=prior.landscape.scroll_test(page)
    press('journal-toggle')
    take('closed')
    press('inspect-arrival-dismiss')
    take('dismissed')
    press('inspect-platform')
    take('opposite')
    press('inspect-platform')
    take('returned')
    page.close()
    assert not record['errors']
    return record


def phones(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for world,name in PLACES.items():
            path=folder/f'{name}.json'
            if not path.exists():
                write(path,demonstration(browser,url,folder,world))
                print(path.name,flush=True)
        for world in DUAL:
            for screen in prior.PORTRAIT:
                path=folder/f'{world}-{screen[0]}.json'
                if not path.exists():
                    write(path,prior.pocket(browser,url,folder,world,screen))
                    print(path.name,flush=True)


PHONES=tuple(f'{w}-{width}'for w in DUAL for width,height in prior.PORTRAIT)
KEYS=(*prior.WORLDS,*PHONES,*PLACES.values())
SAMPLES=('normal','open','notice','large','largeOpen','largeNotice')


def paired(a,b):
    assert a['world']==b['world'] and tuple(a['size'])==tuple(b['size'])
    assert a['style']==STYLES['before'] and b['style']==STYLES['after']
    assert (a['revision']!=b['revision'])==(a['world']=='cloudbell-conservatory')
    left,right=by_step(a),by_step(b)
    assert tuple(left)==tuple(right)
    for key,x in left.items():
        y=right[key]
        assert same_pose(x,y) and x['text']==y['text']
        if 'buttons'in x:
            assert x['buttons']==y['buttons'] and x['labels']==y['labels']
            assert x['compass']==y['compass']=='"\u2191"'
    return left,right


def fit(row):
    assert row['overflow']==row['across']==row['journalAcross']==row['scroll']==0
    assert row['minSide']>=44 and row['allMin']>=44 and row['controlInset']>=0
    assert row['top']>=row['insets'][0] and row['bottom']>=row['insets'][1]
    assert not row['missed'] and not row['overlap'] and not row['clipped']
    assert min(row['hint'])>=0 and min(row['canvas'])>=0 and row['canvas'][3]>=64
    if row['text']:
        assert min(row['clue'])>=0 and row['clue'][3]>=row['font']


def check_demo(a,b):
    old,rows=paired(a,b)
    assert b['world']in PLACES and tuple(b['size'])==SIZE
    assert tuple(rows)==('arrival','journal','message','enlarged','stress','closed','dismissed','opposite','returned')
    for step,row in rows.items():
        assert row['insets']==[44,21]
        assert row['font']=={'enlarged':17.5,'stress':21}.get(step,14)
        if step=='stress':
            for visit in (row,old[step]):
                targets=visit['targets']
                assert [q['id']for q in targets]==visit['buttons']
                assert all(q['side']>=44 and q['hit']for q in targets)
                assert visit['canvas'][3]>=64 and not visit['across']
        else:
            fit(row)
    assert not rows['dismissed']['text'] and rows['arrival']['text']!=rows['opposite']['text']
    assert rows['closed']['canvas']==rows['arrival']['canvas']
    assert same_pose(rows['returned'],rows['arrival'])
    if b['world']==MARKET:
        filters=b['filters']
        assert filters['swipe']['journal']>0 and not filters['swipe']['panel']
        assert [r['filter']for r in filters['checks']]==['all','walks','landmarks','all']
        for r in filters['checks']:
            assert r['target']>=44 and r['count']>=24
            assert r['start']==r['outer']==r['restored']==r['outerAfter']==r['overflow']==r['widthOverflow']==0
            assert r['end']==r['range']>0


def check_phone(a,b):
    x,y=paired(a,b)
    assert b['world']in DUAL and tuple(b['size'])in prior.PORTRAIT
    assert tuple(y)==(*(key+str(i)for i in (0,24,44)for key in ('crew','notice','journal','journalNotice','closed')),
                      'sign','returned')
    for key,r in y.items():
        fit(r)
        assert r['font']==14
        for top in (0,24,44):
            if key.endswith(str(top)):
                assert r['insets']==[top,21 if top else 0]
        if 'notice'in r:
            assert x[key]['notice'][0]==r['notice'][0] and r['notice'][1]>=16
    for i in (0,24,44):
        assert y['crew'+str(i)]['canvas']==y['closed'+str(i)]['canvas']
        assert y['crew0']['canvas'][3]-y['crew'+str(i)]['canvas'][3]==max(i-20,0)
    assert y['returned']['text']==y['crew44']['text'] and same_pose(y['returned'],y['crew44'])
    if b['size'][0]==390:
        assert x==y


def check_route(a,b,original):
    x,y=paired(a,b)
    world=b['world']
    visits={r['step']:r for name in (world,'circuit-'+world) if name in original
            for r in original[name]['rows'] if r['size'][0]==740 and r['platform']
            and r['step']not in ('cover','panel','journal')}
    assert visits.keys()==y.keys()
    for step,row in y.items():
        assert same_pose(row,visits[step]) and row['text']==visits[step]['text']
        assert x[step]['normal']==x[step]['restored'] and row['normal']==row['restored']
        for key in SAMPLES:
            r=row[key]
            assert x[step][key]['font']==r['font']==(17.5 if key.startswith('large')else 14)
            assert bool(r['journal'])==(key not in ('normal','large'))
            assert r['insets']==[44,21] and r['top']>=44 and r['bottom']>=21
            assert r['view']>=64 and r['height']>=r['font'] and r['min']>=44
            assert r['arrow']=='"\u2191"' and not r['obscured'] and not r['clipped'] and not r['overlap']
            assert r['overflow']==r['across']==r['journalAcross']==r['scroll']==0


def photos(data):
    for stage in STYLES:
        for name in (*PHONES,*PLACES.values()):
            for row in data[stage][name]['rows']:
                if 'photo'in row:
                    photo=row['photo']
                    assert Path(photo).name==photo and photo.endswith('.jpg')
                    yield stage,photo,stage+'-'+photo,row['sha256']


def stats(runs):
    scans=[r for world in prior.WORLDS for r in runs[world]['rows']]
    assert len(scans)==248 and len({r['text']for r in scans})==168
    totals={k:sum(r[k]['overflow']>0 for r in scans)for k in SAMPLES}
    return dict(overflows=totals,minTarget=min(r[k]['min']for r in scans for k in SAMPLES),
                minHeight=min(r[k]['view']for r in scans for k in SAMPLES),
                focus={s:{k:by_step(runs[s])[k]['overflow']for k in ('journal','message','enlarged','stress')}
                       for s in PLACES.values()},
                heights={world:by_step(runs[world+'-320'])['crew44']['canvas'][3]for world in DUAL})


def summary(blob):
    data=json.loads(gzip.decompress(blob))
    a,b=data['before'],data['after']
    assert tuple(a)==tuple(b)==KEYS
    original=json.loads(gzip.decompress((prior.ROOT/'samples.json.gz').read_bytes()))['after']
    for name in prior.WORLDS:
        assert name==b[name]['world']
        check_route(a[name],b[name],original)
    for name in PHONES:
        assert name==b[name]['world']+'-'+str(b[name]['size'][0])
        check_phone(a[name],b[name])
    for world,name in PLACES.items():
        assert b[name]['world']==world
        check_demo(a[name],b[name])
    assets=[]
    for stage,photo,archived,digest in photos(data):
        assert sha256((ROOT/archived).read_bytes()).hexdigest()==digest
        assets.append(archived)
    assert len(set(assets))==20
    return dict(style=STYLES,worlds=len(prior.WORLDS),circuits=len(prior.CIRCUITS),
                visits=248,clues=168,layoutPairs=248*len(SAMPLES),phonePairs=len(PHONES)*17,demoPairs=18,
                before=stats(a),after=stats(b),swipe=b['wheel']['filters']['swipe'],
                samples=sha256(blob).hexdigest(),photos=sorted(assets))


def verify():
    result=summary((ROOT/'samples.json.gz').read_bytes())
    assert result==read(ROOT/'report.json')
    return result


def seal(folder):
    data={s:{key:read(folder/s/f'{key}.json')for key in KEYS}for s in STYLES}
    ROOT.mkdir(exist_ok=True,parents=True)
    for stage,photo,archived,digest in photos(data):
        image=(folder/stage/photo).read_bytes()
        assert sha256(image).hexdigest()==digest
        (ROOT/archived).write_bytes(image)
    blob=gzip.compress(json.dumps(data,separators=(',',':'),ensure_ascii=False).encode(),mtime=0)
    stats=summary(blob)
    (ROOT/'samples.json.gz').write_bytes(blob)
    write(ROOT/'report.json',stats)
    return verify()


def live(url,folder):
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    before=json.loads(gzip.decompress((ROOT/'samples.json.gz').read_bytes()))['before']
    with TemporaryDirectory(dir=folder)as tmp,sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        runs={name:demonstration(browser,url,Path(tmp),world)for world,name in PLACES.items()}
    for name,run in runs.items():
        check_demo(before[name],run)
    return dict(style=runs['wheel']['style'],revision=runs['wheel']['revision'],errors=[],compass=runs['wheel']['rows'][0]['compass'],
                steps=sum(len(r['rows'])for r in runs.values()),swipe=runs['wheel']['filters']['swipe'],
                overflow={name:by_step(run)['message']['overflow']for name,run in runs.items()})


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','verify','seal','live'))
    parser.add_argument('--before',default='http://127.0.0.1:5081')
    parser.add_argument('--url',default='http://127.0.0.1:7274')
    parser.add_argument('--scratch',type=Path,default=Path('.local-check/plimsoll-layout'))
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='capture':
        for tag,url in (('before',args.before),('after',args.url)):
            sweep(url,args.scratch/tag)
            phones(url,args.scratch/tag)
    elif args.action=='live':
        print(json.dumps(live(args.url,args.scratch)))
    else:
        print(json.dumps(verify()if args.action=='verify'else seal(args.scratch)))
