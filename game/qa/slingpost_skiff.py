"""Exercise the Saffron skiff on narrow touchscreens with changing safe areas."""
from argparse import ArgumentParser
import gzip
import json
from pathlib import Path
from PIL import Image
import bowline_skiff as old
from bowline_skiff import game, trial, press, viewport, read, write, digest, MEASURE, SAMPLE

ROOT=old.ROOT.parent.parent/'slingpost/skiff'
SCRATCH=Path('.local-check/slingpost-skiff')
SIZES=((699,320),(700,315))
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
            if stage=='signal':
                viewport(p,session,SIZES[1],True)
                session.send('Emulation.setSafeAreaInsetsOverride',dict(insets=dict(top=20,left=47,right=47,bottom=21)))
                game.settle(p)
            if stage!='answer':old.notices(p,old.ALERTS)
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
            old.notices(p,[])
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


# The last flag marks sizes expected to keep a 44px middle target even with both notices.
# Keep narrower and shorter stress cases visible in the measurements as well.
CONFIG=[
    *((w,320,44,0,True)for w in (639,640,641,661,680,685,686,687,696,697,698,699,700,701,702)),
    *((700,h,44,0,True)for h in (311,312,313,314,315,316,317,332,333,340,341,353,354)),
    *((700,320,s,0,True)for s in (45,46,47,48,49)),
    *((700,320,44,t,True)for t in (18,19,20,21)),
    (699,315,47,20,True),(700,315,47,20,True),(640,320,0,0,True),
    (740,360,44,0,True),(844,390,44,0,True),(915,440,44,0,True),(915,441,44,0,True),
    (1024,768,44,0,True),(1366,900,44,0,True),
    (699,314,47,20,False),(700,300,44,0,False),(638,320,44,0,False),
    (600,320,44,0,False),(568,320,0,0,False),(521,320,44,0,False),
    (520,320,0,0,False),(390,844,0,0,False),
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
        p.evaluate("document.querySelector('#inspect-panel').scrollTop=0")
        game.settle(p)
        size=(w,h)
        def sample(suffix,save):
            row=p.evaluate(SAMPLE)
            if save and engine=='webgl':
                row.update(game.photo(p,folder,photo_name(build,size,suffix)))
            return row
        standard=side==44 and top==0
        tag=('-side47'if (w,h,side,top)==(700,320,47,0)else
             '-top20'if (w,h,side,top)==(700,320,44,20)else
             '-combined'if (w,h,side,top)==(699,315,47,20)else'')
        row=dict(size=list(size),side=side,top=top,base=sample('',standard and size in (*SIZES,(640,320),(1024,768))))
        if w>=521:
            old.notices(p,old.ALERTS)
            row['alerts']=sample(tag or '-alert',bool(tag) or standard and size in SIZES)
            row['text']=p.evaluate("""()=>['journal-status','postcard-status'].map(id=>{
                const e=document.getElementById(id),r=e.getBoundingClientRect();
                return [e.innerText,r.top,r.bottom,e.scrollWidth<=e.clientWidth];
            })""")
            button('inspect-expand')
            row['full']=sample('-full',standard and size in SIZES)
            button('inspect-expand')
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
    p,button,errors,_=setup(browser,url,size,engine,'kiln-arcade')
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



# The working centre line reaches 22 pixels in either direction.
# Always try the same position, even if the preceding build requires scrolling.
PROBES=[
    (699,320,44,0),(700,315,44,0),(700,320,46,0),(700,320,47,0),
    (700,320,44,19),(700,320,44,20),(699,315,47,20),(640,320,44,0),
]


def challenge(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for engine in ENGINES:
            p,button,errors,session=setup(browser,url,SIZES[0],engine)
            origin=p.evaluate('visit')
            results=[]
            for width,height,side,top in PROBES:
                p.set_viewport_size(dict(width=width,height=height))
                session.send('Emulation.setSafeAreaInsetsOverride',dict(insets=dict(
                    top=top,left=side,right=side,bottom=21)))
                game.settle(p)
                button('inspect-thread')
                button('inspect-magnify')
                old.notices(p,old.ALERTS)
                p.evaluate("document.querySelector('#inspect-panel').scrollTop=0")
                game.settle(p)
                visible=p.evaluate(game.SITES)['centres'][1]['hit']
                p.locator('#inspect-view').scroll_into_view_if_needed()
                game.settle(p)
                view=p.evaluate(SAMPLE)
                scroll=p.evaluate("document.querySelector('#inspect-panel').scrollTop")
                centre=view['sites']['centres'][1]
                assert centre['hit']
                p.touchscreen.tap(centre['x']+21,centre['y'])
                game.settle(p)
                actual=p.evaluate('()=>[phase.stage,phase.slot]')
                results.append(dict(size=[width,height],side=side,top=top,visible=visible,scroll=scroll,
                                    sample=view,dx=21,result=actual))
                old.notices(p,[])
                button('inspect-frontline')
                assert p.evaluate('visit')==origin
            button('inspect-close')
            p.close()
            assert not errors,errors
            write(folder/f'{engine}-challenge.json',dict(files=old.files(url),rows=results))


def collect(folder):
    result={key:read(folder/f'{key}.json')for key in ('files','desktop')}
    for engine in ENGINES:
        suite=result[engine]={key:read(folder/f'{engine}-{key}.json')for key in ('start','edges','challenge')}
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
        rec=dict(size=row['size'],side=side,top=top,focus=eligible,
                 base=metrics(row['base']))
        if w>=521:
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
                    assert min(view['safe'][:2])>=side
                    if eligible or key=='full':
                        trial.projection(s)
                        assert trial.width(s)>=44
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



def check_challenge(rows,counts,after):
    trials=[]
    for row,(w,h,side,top)in zip(rows,PROBES,strict=True):
        assert (row['size'],row['side'],row['top'],row['dx'])==([w,h],side,top,21)
        t=row['sample']
        s=t['sites']
        assert s['stage']=='cargo' and not s['expanded']and not s['zoom']
        points=s['centres']
        x=points[1]['x']+row['dx']
        slot=min(range(3),key=lambda i:abs(x-points[i]['x']))
        assert points[slot]['hit'] and abs(x-points[slot]['x'])<points[slot]['radius']
        assert row['result']==['loaded'if slot==1 else'wrong',slot]
        if after:
            trial.controls(t,True)
            trial.projection(s)
            assert row['visible'] and not row['scroll'] and slot==1
        counts['attempts']+=1
        counts['wanted']+=slot==1
        counts['scrolled']+=bool(row['scroll'])
        trials.append(dict(size=row['size'],side=side,top=top,middle=trial.width(s),
                           scroll=row['scroll'],result=row['result']))
    return trials


def report(blob):
    data=json.loads(gzip.decompress(blob))
    assert data['before']['desktop']==data['after']['desktop']
    identity={k:v['files']for k,v in data.items()}
    assert identity['before']['yard.css']!=identity['after']['yard.css']
    assert identity['before']['frontline-tour.js']==identity['after']['frontline-tour.js']
    start=data['before']['webgl']['start']
    counts,edges,table,journal,stress={},{},{},{},{}
    for stage in BUILDS:
        total=counts[stage]=dict(visits=0,views=0,picks=0,outside=0,attempts=0,wanted=0,scrolled=0)
        after=stage=='after'
        for engine in ENGINES:
            suite=data[stage][engine]
            assert suite['start']==start
            for part in ('edges','challenge'):assert suite[part]['files']==identity[stage]
            limits=check_edges(suite['edges'],engine,after)
            assert edges.setdefault(stage,limits)==limits
            probes=check_challenge(suite['challenge']['rows'],total,after)
            assert stress.setdefault(stage,probes)==probes
            check_journeys(suite,engine,stage,total,table)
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
    assert counts['before']['wanted']==4 and counts['after']['wanted']==16
    for previous,current in zip(edges['before'],edges['after'],strict=True):
        if current['size'][0]<521:assert current==previous
        if not current['focus']:
            assert current['base']['middle']>=previous['base']['middle']
            assert current['base']['scroll']<=previous['base']['scroll']
    return dict(revision=start['revision'],files=identity,counts=counts,metrics=table,
                journal=journal,stress=stress,boundaries=edges,focus=sum(t[-1]for t in CONFIG),
                photos=dict(trial.photos(data)),samples=digest(blob))


def seal(folder):
    data={stage:collect(folder/stage)for stage in BUILDS}
    raw=json.dumps(data,separators=(',',':'),ensure_ascii=False).encode()
    blob=gzip.compress(raw,mtime=0)
    result=report(blob)
    ROOT.mkdir(exist_ok=True,parents=True)
    for name,value in result['photos'].items():
        image=(folder/name.split('-')[0]/name).read_bytes()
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
            assert im.size==tuple(map(int,name.removesuffix('.jpg').split('-')[1].split('x')))
            im.verify()
    print(result['counts'])


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('action',choices=['before','after','seal','verify','live'])
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    args=parser.parse_args()
    if args.action in BUILDS:
        path=args.folder/args.action
        story(args.url,path,args.action)
        extra(args.url,path,args.action)
        challenge(args.url,path)
    elif args.action=='live':
        print(live(args.url,args.folder/'live'))
    else:
        if args.action=='seal':seal(args.folder)
        verify()
