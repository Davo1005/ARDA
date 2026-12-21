"""Verify the Saffron skiff at the two landscape height boundaries."""
from argparse import ArgumentParser
import gzip
import json
from pathlib import Path
from PIL import Image
import bowline_skiff as old
from bowline_skiff import game, trial, press, viewport, read, write, digest, MEASURE, SAMPLE

ROOT=old.ROOT.parent.parent/'quillmark/skiff'
SCRATCH=Path('.local-check/quillmark-skiff')
SIZES=((700,320),(915,441))
BUILDS=old.BUILDS
ENGINES=old.ENGINES


def matrix():
    for size in SIZES:
        for inset,expanded in ((True,False),(True,True),(False,False)):
            for zoom in (False,True):
                yield size,inset,expanded,zoom


def setup(browser,url,size,engine,world=game.PORT):
    page,button,errors=game.setup(browser,url,world,size,True,game.PORT_OBSERVER,engine=='canvas')
    session=page.context.new_cdp_session(page)
    viewport(page,session,size,True)
    return page,button,errors,session


def story(url,folder,stage):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    files=old.files(url)
    path=folder/'files.json'
    if path.exists():assert read(path)==files,'Use fresh scratch after a rebuild'
    write(path,files)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for engine in ENGINES:
            p,button,errors,session=setup(browser,url,SIZES[0],engine)
            start=dict(origin=p.evaluate('visit'),revision=p.evaluate('arena.mapRevision'))
            path=folder/f'{engine}-start.json'
            if path.exists():assert read(path)==start
            write(path,start)
            for i,(size,inset,expanded,zoom)in enumerate(matrix()):
                target=folder/f'{engine}-{i}.json'
                if target.exists():continue
                viewport(p,session,size,inset)
                row=dict(mode=stage,size=list(size),inset=inset,expanded=expanded,zoom=zoom)
                trial.execute(p,folder,row,engine=='canvas')
                assert row['return']==start['origin']and not errors,errors
                assert not p.locator('#inspect-panel[data-skiff]').count()
                write(target,row)
                if i%3==0:print(stage,engine,i,flush=True)
            button('inspect-close')
            p.close()
            assert not errors,errors


def live(url,folder):
    """Play the story from another world, then leave it via the journal return."""
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        p,button,errors,session=setup(browser,url,SIZES[0],'webgl','kiln-arcade')
        start=p.evaluate('visit')
        button('journal-toggle')
        p.locator('#journal-filter').select_option('landmarks')
        p.locator('button[data-landmark="saffron-tideworks"]').tap()
        p.wait_for_function('arena.world==="saffron-tideworks"')
        game.settle(p)
        revision=p.evaluate('arena.mapRevision')
        press(p,'thread','Deliver case')
        press(p,'magnify')
        taps=[]
        for stage,dx,result in [('cargo',18,'loaded'),('signal',-18,'answer'),('answer',0,'home')]:
            if stage=='signal':viewport(p,session,SIZES[1],True)
            view=p.evaluate(SAMPLE)
            trial.controls(view,True)
            sites=view['sites']
            trial.projection(sites)
            assert sites['stage']==stage and not sites['zoom']
            assert 'journal-city-return'in view['ids'] and (stage=='answer'or trial.width(sites)>=44)
            if stage!='answer':view.update(game.photo(p,folder,f'skiff-{stage}.jpg'))
            c=sites['centres'][0 if stage=='answer'else 1]
            p.touchscreen.tap(c['x']+dx,c['y'])
            game.settle(p)
            actual=p.evaluate('()=>[phase.stage,phase.slot]')
            assert actual==[result,1],actual
            taps.append(dict(view=view,result=actual,dx=dx))
            if stage=='cargo':
                press(p,'story','Shutter')
                press(p,'story','Sail')
                press(p,'story-third','Signal')
        button('journal-city-return')
        p.wait_for_function('arena.world==="kiln-arcade"')
        game.settle(p)
        assert p.evaluate('visit')==start and not p.locator('#inspect-panel[data-skiff]').count()
        button('inspect-close')
        p.close()
        assert not errors,errors
    summary=dict(revision=revision,frames=[t['view']['frame'][2:]for t in taps[:2]],
                 middle=[trial.width(t['view']['sites'])for t in taps[:2]],
                 taps=[t['result'][0]for t in taps],restored='kiln-arcade')
    write(folder/'skiff.json',dict(summary=summary,taps=taps))
    return summary


# Width, height, side inset, top inset and whether a column should fit.
# All rows use a 21 px bottom inset except the zero-inset controls.
CONFIG=[
    *((700,h,44,0,True)for h in (316,319,320,321,332,333,353,354,359,360,440,441)),
    *((915,h,44,0,True)for h in (412,439,440,441,442,480)),
    (740,360,44,0,True),(844,390,44,0,True),
    (1024,768,44,0,True),(1366,900,44,0,True),
    (700,320,0,0,True),(915,441,0,0,True),
    (700,320,46,0,True),(700,320,47,0,False),
    (700,320,44,19,True),(700,320,44,20,False),
    (699,320,44,0,False),(700,315,44,0,False),(390,844,0,0,False),
]


def photo_name(stage,size,suffix=''):
    return f'{stage}-{size[0]}x{size[1]}{suffix}.jpg'


def boundary(browser,url,folder,build,engine):
    p,button,errors,session=setup(browser,url,SIZES[0],engine)
    press(p,'thread')
    press(p,'magnify')
    result=[]
    for w,h,side,top,eligible in CONFIG:
        p.set_viewport_size(dict(width=w,height=h))
        session.send('Emulation.setSafeAreaInsetsOverride',dict(insets=dict(
            top=top,left=side,right=side,bottom=21 if side else 0)))
        game.settle(p)
        size=(w,h)
        def sample(suffix,save):
            row=p.evaluate(SAMPLE)
            if save and side==44 and not top and engine=='webgl':
                row.update(game.photo(p,folder,photo_name(build,size,suffix)))
            return row
        row=dict(size=list(size),side=side,top=top,base=sample('',size in (*SIZES,(915,440),(1024,768))))
        if eligible:
            old.notices(p,old.ALERTS)
            row['alerts']=sample('-alert',size in SIZES)
            row['text']=p.evaluate("""()=>['journal-status','postcard-status'].map(id=>{
                const e=document.getElementById(id),r=e.getBoundingClientRect();
                return [e.innerText,r.top,r.bottom,e.scrollWidth<=e.clientWidth];
            })""")
            press(p,'expand')
            row['full']=sample('-full',size in SIZES)
            press(p,'expand')
            old.notices(p,[])
        result.append(row)
    viewport(p,session,SIZES[1],True)
    press(p,'arrival-dismiss')
    dismissed=p.evaluate(SAMPLE)
    press(p,'frontline')
    button('inspect-close')
    p.close()
    assert not errors,errors
    return dict(rows=result,dismissed=dismissed)


def journal(browser,url,folder,build,engine,size):
    p,button,errors,cdp=setup(browser,url,size,engine,'kiln-arcade')
    origin=p.evaluate('visit')
    button('journal-toggle')
    p.locator('#journal-filter').select_option('landmarks')
    p.locator('button[data-landmark="saffron-tideworks"]').tap()
    p.wait_for_function('arena.world==="saffron-tideworks"')
    game.settle(p)
    press(p,'thread')
    press(p,'magnify')
    judge=p.evaluate(SAMPLE)
    if engine=='webgl':judge.update(game.photo(p,folder,photo_name(build,size,'-return')))
    old.notices(p,old.ALERTS)
    alerts=p.evaluate(SAMPLE)
    old.notices(p,[])
    actions=[]
    def act(key,label):
        press(p,key,label)
        actions.append(p.evaluate(MEASURE))
    for key,label in [
        ('story','Left'),('story','Retry'),('story-third','Right'),('story','Retry'),
        ('story-other','Middle'),('story-other','Sail'),('story-other','Retry'),
        ('story','Shutter'),('story','Sail'),('story-third','Signal'),('story','One'),
        ('story','Retry'),('story-third','Three'),('story','Retry'),('story-other','Two'),
        ('story-other','Sail'),('story','Retry'),('story','Go dark')]:
        act(key,label)
    assert p.evaluate("phase.stage==='home'")
    button('journal-toggle')
    assert p.locator('#field-journal').is_visible()
    button('journal-toggle')
    assert p.locator('#field-journal').is_hidden()
    restored=p.evaluate(MEASURE)
    button('journal-city-return')
    p.wait_for_function('arena.world==="kiln-arcade"')
    game.settle(p)
    returned=p.evaluate('visit')
    assert not p.locator('#inspect-panel[data-skiff]').count()
    p.close()
    assert not errors,errors
    return dict(origin=origin,returned=returned,cargo=judge,alerts=alerts,actions=actions,restored=restored,errors=errors)



def extra(url,folder,build):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    identity=old.files(url)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for engine in ENGINES:
            path=folder/f'{engine}-edges.json'
            if not path.exists():
                write(path,dict(files=identity,**boundary(browser,url,folder,build,engine)))
            print(build,engine,'edges',flush=True)
            for size in SIZES:
                path=folder/f'{engine}-journal-{size[0]}.json'
                if not path.exists():
                    write(path,dict(files=identity,**journal(browser,url,folder,build,engine,size)))
                print(build,engine,'journal',size,flush=True)
        p,button,errors=game.setup(browser,url,game.PORT,SIZES[1],False,game.PORT_OBSERVER)
        button('inspect-thread')
        button('inspect-magnify')
        desktop=p.evaluate(SAMPLE)
        button('inspect-frontline')
        button('inspect-close')
        p.close()
        assert not errors,errors
        write(folder/'desktop.json',desktop)


# In-memory only. Keep the postcard warning beside zoom and save in the expanded panel.
PILOT="""
@media (pointer: coarse) and (orientation: landscape) and (min-width: 700px)
       and (min-height: 316px) and (max-height: 340px) {
  #inspect-panel[open][data-skiff].expanded-view {
    & .inspect-toolbar { margin-bottom: 2px; }
    & #inspect-touch { margin-top: 3px; }
    &:has(#postcard-status:not(:empty)) {
      display: grid;
      grid-template-columns: minmax(0,1fr) auto;
      grid-template-rows: auto minmax(0,1fr) auto;
      column-gap: 6px;
      & #postcard-status { grid-area: 1 / 1; align-self: center; }
      & .inspect-toolbar { grid-area: 1 / 2; }
      & .inspection-frame { grid-area: 2 / 1 / 3 / -1; height: 100%; }
      & #inspect-touch { grid-area: 3 / 1 / 4 / -1; }
    }
  }
}
"""


def pilot(url,folder,build):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for engine in ENGINES:
            p,button,errors,session=setup(browser,url,SIZES[0],engine)
            session.send('Emulation.setSafeAreaInsetsOverride',dict(insets=dict(top=19,left=44,right=44,bottom=21)))
            if build=='trial':p.add_style_tag(content=PILOT)
            rows=[]
            for h in (316,320,321,340,341):
                p.set_viewport_size(dict(width=700,height=h))
                press(p,'thread')
                press(p,'magnify')
                press(p,'expand')
                row=dict(height=h,plain=p.evaluate(SAMPLE))
                old.notices(p,old.ALERTS)
                view=row['alerts']=p.evaluate(SAMPLE)
                row['notice']=p.evaluate("""()=>{
                    const e=document.querySelector('#postcard-status'),r=e.getBoundingClientRect();
                    const bar=document.querySelector('#inspect-magnify').getBoundingClientRect();
                    const canvas=document.querySelector('#inspect-view').getBoundingClientRect();
                    return [e.innerText,r.bottom<=canvas.top,r.bottom<=bar.top||r.top>=bar.bottom||r.right<=bar.left,
                            e.scrollWidth<=e.clientWidth,r.width,r.height];
                }""")
                if h==320 and engine=='webgl':
                    view.update(game.photo(p,folder,f'{build}-full-notice.jpg'))
                c=view['sites']['centres'][1]
                p.touchscreen.tap(c['x']+21,c['y'])
                game.settle(p)
                row['result']=p.evaluate('()=>[phase.stage,phase.slot]')
                old.notices(p,[])
                press(p,'expand')
                press(p,'frontline')
                rows.append(row)
            button('inspect-close')
            p.close()
            assert not errors,errors
            write(folder/f'{engine}-pilot.json',dict(files=old.files(url),rows=rows))


def collect(folder):
    result={key:read(folder/f'{key}.json')for key in ('files','desktop')}
    for engine in ENGINES:
        suite=result[engine]={key:read(folder/f'{engine}-{key}.json')for key in ('start','edges','pilot')}
        suite['cases']=[read(folder/f'{engine}-{i}.json')for i,_ in enumerate(matrix())]
        suite['journals']=[read(folder/f'{engine}-journal-{size[0]}.json')for size in SIZES]
    return result


def metrics(view):
    return dict(frame=view['frame'][2:],edge=view['edge'],middle=trial.width(view['sites']),
                scroll=view['overflow'][1],safe=view['safe'])


def check_edges(edges,engine,after):
    result=[]
    for row,(w,h,side,top,eligible)in zip(edges['rows'],CONFIG,strict=True):
        assert row['size']==[w,h] and row['side']==side and row['top']==top
        rec=dict(size=row['size'],side=side,top=top,column=eligible and after,
                 base=metrics(row['base']))
        if eligible:
            assert [x[0]for x in row['text']]==old.ALERTS
            assert all(x[3]for x in row['text'])and row['text'][0][2]<=row['text'][1][1]
            assert row['text'][1][2]<=row['alerts']['frame'][1]
            for key in ('base','alerts','full'):
                view=row[key]
                s=view['sites']
                assert s['renderer']==engine and s['expanded']==(key=='full')
                assert not s['zoom'] and s['stage']=='cargo'
                if after:
                    trial.controls(view,side>0)
                    trial.projection(s)
                    assert trial.width(s)>=44 and min(view['safe'][:2])>=side
                    assert view['frame'][2]>=291 and view['frame'][3]>=179
                    assert all(p['hit']for p in s['centres'])
                rec[key]=metrics(view)
        result.append(rec)
    if after:trial.controls(edges['dismissed'],True)
    assert 'inspect-arrival-dismiss'not in edges['dismissed']['ids']
    return result


def check_journeys(suite,engine,stage,counts,table):
    after=stage=='after'
    for row,(size,inset,expanded,zoom)in zip(suite['cases'],matrix(),strict=True):
        assert row['mode']==stage and row['return']==suite['start']['origin']
        assert [row[k]for k in ('size','inset','expanded','zoom')]==[list(size),inset,expanded,zoom]
        assert [t['action']for t in row['commands']]==['Retry','Retry','Shutter','Sail','Signal','Retry','Retry']
        assert row['home']['stage']=='home'
        frames=[*row['samples'],*(c['view']for c in row['commands']),row['home']]
        counts['visits']+=1
        counts['views']+=len(frames)
        for frame in frames:
            assert not frame['covered'] and not frame['clipped']
            if after:trial.controls(frame,inset)
        for t,(part,slot,label)in zip(row['samples'],game.SEQUENCE,strict=True):
            s=t['sites']
            assert s['stage']==t['stage']==part and t['slot']==slot
            assert s['renderer']==engine and s['zoom']==zoom and s['expanded']==expanded
            assert [b['label']for b in s['buttons']]==([] if expanded else game.BUTTONS[part])
            assert all(c['hit']for c in s['centres']) and all(b['hit']for b in s['buttons'])
            assert t['result']==[label,1 if part=='answer'else slot]
            if after:trial.projection(s)
            counts['picks']+=1
            if slot==0:
                assert t['outside']==[part,1 if part=='answer'else None]
                counts['outside']+=1
            if part=='answer':
                assert t['offset']==0
                continue
            width=trial.width(s)
            if after:assert width>=44
            assert abs(abs(t['offset'])+2-width/2)<.001
            if inset and not expanded:
                group=table.setdefault(str(size[0]),{}).setdefault(stage,{})
                value=metrics(t)
                key=('signal-'if part=='signal'else '')+('2x'if zoom else '1x')
                assert group.setdefault(key,value)==value


def check_pilot(samples,stage):
    observations=[]
    for row,h in zip(samples['rows'],(316,320,321,340,341),strict=True):
        assert row['height']==h and row['notice'][:4]==[old.ALERTS[1],True,True,True]
        t=row['alerts']
        trial.controls(t,True)
        trial.projection(t['sites'])
        w=trial.width(t['sites'])
        middle=w>42
        assert row['result']==(['loaded',1]if middle else ['wrong',2])
        if stage in ('trial','after'):
            assert w>=44 and trial.width(row['plain']['sites'])>=44
        observations.append(dict(height=h,frame=t['frame'][2:],middle=w,result=row['result']))
    return observations


def report(blob):
    records=json.loads(gzip.decompress(blob))
    assert records['before']['desktop']==records['after']['desktop']
    identity={stage:records[stage]['files']for stage in BUILDS}
    identity['interim']=records['interim']['webgl']['files']
    for name in ('frontline-tour.js','client.js'):
        assert len({v[name]for v in identity.values()})==1
    assert len({v['yard.css']for v in identity.values()})==3
    start=records['before']['webgl']['start']
    counts,edges,table,journal,pilot={},{},{},{},{}
    for stage in BUILDS:
        counts[stage]=dict(visits=0,views=0,picks=0,outside=0)
        after=stage=='after'
        for engine in ENGINES:
            suite=records[stage][engine]
            assert suite['start']==start and suite['edges']['files']==identity[stage]
            bounds=check_edges(suite['edges'],engine,after)
            assert edges.setdefault(stage,bounds)==bounds
            check_journeys(suite,engine,stage,counts[stage],table)
            for j,size in zip(suite['journals'],SIZES,strict=True):
                assert j['files']==identity[stage] and not j['errors']and j['returned']==j['origin']
                assert len(j['actions'])==18 and j['restored']['stage']=='home'
                if after:
                    old.check_journal(j)
                    trial.controls(j['alerts'],True)
                    assert trial.width(j['alerts']['sites'])>=44
                value=dict(cargo=metrics(j['cargo']),alerts=metrics(j['alerts']))
                group=journal.setdefault(str(size[0]),{})
                assert group.setdefault(stage,value)==value
    for stage in ('before','interim','trial','after'):
        for engine in ENGINES:
            suite=records[stage][engine]
            sample=suite['pilot'] if stage in BUILDS else suite
            assert sample['files']==identity['interim'if stage=='trial'else stage]
            results=check_pilot(sample,stage)
            assert pilot.setdefault(stage,results)==results
    assert pilot['trial']==pilot['after']
    for first,last in zip(edges['before'],edges['after'],strict=True):
        if not last['column']:
            assert last['base']['scroll']<=first['base']['scroll']
            assert last['base']['middle']>=first['base']['middle']
    return dict(revision=start['revision'],files=identity,counts=counts,metrics=table,
                journal=journal,stress=pilot,boundaries=edges,trialCSS=digest(PILOT.encode()),
                photos=dict(trial.photos(records)),samples=digest(blob))


def seal(folder):
    paths={stage:folder/('final'if stage=='after'else stage)for stage in (*BUILDS,'interim','trial')}
    records={stage:collect(paths[stage])for stage in BUILDS}
    for stage in ('interim','trial'):
        records[stage]={engine:read(paths[stage]/f'{engine}-pilot.json')for engine in ENGINES}
    raw=json.dumps(records,separators=(',',':'),ensure_ascii=False).encode()
    blob=gzip.compress(raw,mtime=0)
    result=report(blob)
    ROOT.mkdir(exist_ok=True,parents=True)
    for name,value in result['photos'].items():
        image=(paths[name.split('-')[0]]/name).read_bytes()
        assert digest(image)==value
        (ROOT/name).write_bytes(image)
    (ROOT/'samples.json.gz').write_bytes(blob)
    write(ROOT/'report.json',result)


def verify():
    result=report((ROOT/'samples.json.gz').read_bytes())
    assert result==read(ROOT/'report.json')and len(result['photos'])==26
    for name,value in result['photos'].items():
        assert digest((ROOT/name).read_bytes())==value
        with Image.open(ROOT/name)as im:
            expected=next((s for s in (*SIZES,(915,440),(1024,768))if f'-{s[0]}x{s[1]}'in name),None)
            if '-915-cargo'in name:expected=(915,441)
            assert im.size==(expected or SIZES[0])
            im.verify()
    print(result['counts'])


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('action',choices=['before','after','interim','seal','verify','live'])
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    args=parser.parse_args()
    if args.action in BUILDS:
        path=args.folder/('final'if args.action=='after'else 'before')
        story(args.url,path,args.action)
        extra(args.url,path,args.action)
        pilot(args.url,path,args.action)
    elif args.action=='interim':
        for stage in ('interim','trial'):pilot(args.url,args.folder/stage,stage)
    elif args.action=='live':
        print(live(args.url,args.folder/'live'))
    else:
        if args.action=='seal':seal(args.folder)
        verify()
