"""Saffron Deliver case. Exercise the shipped Explore panel with touch input."""
from argparse import ArgumentParser
import gzip
import json
from pathlib import Path
from urllib.request import urlopen
from PIL import Image
import shutter_skiff as trial
from shutter_skiff import game, read, write, digest, press, viewport, MEASURE, SAMPLE

ROOT=trial.ROOT.parent.parent/'bowline/skiff'
SCRATCH=Path('.local-check/bowline-skiff')
BUILDS=('before','after')
ENGINES=('webgl','canvas')


def matrix():
    for size in game.LAND:
        for inset,expanded in ((True,False),(True,True),(False,False)):
            for zoom in (False,True):
                yield size,inset,expanded,zoom


def files(url):
    return {key:digest(urlopen(url.rstrip('/')+'/'+key,timeout=10).read())
            for key in ('client.js','yard.css','frontline-tour.js')}


def story(browser,url,folder,build,engine):
    canvas=engine=='canvas'
    page,button,errors=game.setup(browser,url,game.PORT,game.LAND[0],True,game.PORT_OBSERVER,canvas)
    cdp=page.context.new_cdp_session(page)
    start=dict(origin=page.evaluate('visit'),revision=page.evaluate('arena.mapRevision'))
    path=folder/f'{engine}-start.json'
    if path.exists():assert read(path)==start,'Map or entry pose changed'
    write(path,start)
    for i,(size,inset,expanded,zoom) in enumerate(matrix()):
        dest=folder/f'{engine}-{i}.json'
        if dest.exists():continue
        viewport(page,cdp,size,inset)
        row=dict(mode=build,size=list(size),inset=inset,expanded=expanded,zoom=zoom)
        trial.execute(page,folder,row,canvas)
        assert row['return']==start['origin'] and not errors,errors
        assert not page.locator('#inspect-panel[data-skiff]').count()
        write(dest,row)
        if i%3==0:print(build,engine,i,size,flush=True)
    button('inspect-close')
    page.close()
    assert not errors,errors


def journeys(url,folder,build):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    identity=files(url)
    path=folder/'files.json'
    if path.exists():assert read(path)==identity,'Use empty scratch after a rebuild'
    write(path,identity)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for engine in ENGINES:story(browser,url,folder,build,engine)


def offsets(page,cdp,folder,software,mode):
    result=[]
    for size in game.LAND:
        viewport(page,cdp,size,True)
        press(page,'thread','Deliver case')
        press(page,'magnify')
        def challenge(stage,dx):
            state=page.evaluate(game.SITES)
            assert state['stage']==stage and not state['expanded'] and not state['zoom']
            p=state['centres'][1]
            page.touchscreen.tap(p['x']+dx,p['y'])
            game.settle(page)
            phase=page.evaluate('()=>[phase.stage,phase.slot]')
            row=dict(size=list(size),mode=mode,stage=stage,offset=dx,sites=state,result=phase)
            if size==game.LAND[0] and not software and stage=='cargo':
                row.update(game.photo(page,folder,mode+'-offset.jpg'))
            result.append(row)
            if phase[1]!=1:
                press(page,'story','Retry')
                press(page,'story-other','Middle'if stage=='cargo'else'Two')
        challenge('cargo',18)
        press(page,'story','Shutter')
        press(page,'story','Sail')
        press(page,'story-third','Signal')
        challenge('signal',-18)
        press(page,'story','Go dark')
        assert page.evaluate("phase.stage==='home'")
        press(page,'frontline','Return to start')
    return result


def journal(browser,url,folder,build,software):
    p,button,errors=game.setup(browser,url,'kiln-arcade',game.LAND[0],True,game.PORT_OBSERVER,software)
    origin=p.evaluate('visit')
    cdp=p.context.new_cdp_session(p)
    viewport(p,cdp,game.LAND[0],True)
    button('journal-toggle')
    p.locator('#journal-filter').select_option('landmarks')
    p.locator('button[data-landmark="saffron-tideworks"]').tap()
    p.wait_for_function('arena.world==="saffron-tideworks"')
    game.settle(p)
    press(p,'thread')
    press(p,'magnify')
    judge=p.evaluate(SAMPLE)
    if not software:judge.update(game.photo(p,folder,build+'-return.jpg'))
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
    return dict(origin=origin,returned=returned,cargo=judge,actions=actions,restored=restored,errors=errors)


# target width / height, horizontal / top insets (bottom 21), expected column
BOUNDARIES=[
    (740,360,44,0,True), (740,360,46,0,True), (740,360,47,0,False),
    (740,360,44,29,False), (739,360,44,0,False), (740,359,44,0,False),
    (700,320,44,0,False), (390,844,0,0,False),
    (915,441,44,0,False), (915,440,44,0,True), (844,390,44,0,True),
]

ALERTS=['The city was updated. You are back at the entrance.','Could not save the postcard. Try again.']


def notices(p,messages):
    p.evaluate("""t=>['journal-status','postcard-status'].forEach((key,i)=>{
        document.getElementById(key).textContent=t[i]||'';
    })""",messages)
    game.settle(p)


def boundaries(p,cdp,folder,build,software):
    rows=[]
    press(p,'thread','Deliver case')
    press(p,'magnify')
    for i,(w,h,side,top,_)in enumerate(BOUNDARIES):
        p.set_viewport_size(dict(width=w,height=h))
        cdp.send('Emulation.setSafeAreaInsetsOverride',dict(insets=dict(
            top=top,left=side,right=side,bottom=21)))
        game.settle(p)
        base=p.evaluate(SAMPLE)
        row=dict(size=[w,h],side=side,top=top,base=base)
        if i in (0,1,10):
            notices(p,ALERTS)
            row['alerts']=p.evaluate(SAMPLE)
            row['messages']=p.evaluate("""()=>['journal-status','postcard-status'].map(k=>{
                const t=document.getElementById(k), b=t.getBoundingClientRect();
                return [t.innerText,b.x,b.y,b.width,b.height,t.scrollWidth<=t.clientWidth];
            })""")
            if not software and i==0:
                row['alerts'].update(game.photo(p,folder,build+'-alerts.jpg'))
            notices(p,[])
        if i==2 and not software:base.update(game.photo(p,folder,build+'-fallback.jpg'))
        rows.append(row)
    viewport(p,cdp,game.LAND[0],True)
    press(p,'arrival-dismiss')
    dismissed=p.evaluate(SAMPLE)
    if not software:dismissed.update(game.photo(p,folder,build+'-dismissed.jpg'))
    press(p,'frontline')
    return dict(rows=rows,dismissed=dismissed)


def extras(url,folder,build):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    identity=files(url)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for engine in ENGINES:
            canvas=engine=='canvas'
            p,button,errors=game.setup(browser,url,game.PORT,game.LAND[0],True,game.PORT_OBSERVER,canvas)
            cdp=p.context.new_cdp_session(p)
            result=offsets(p,cdp,folder,canvas,build)
            edge=boundaries(p,cdp,folder,build,canvas)
            button('inspect-close')
            p.close()
            assert not errors,errors
            write(folder/f'{engine}-checks.json',dict(offsets=result,boundary=edge,files=identity,
                  journal=journal(browser,url,folder,build,canvas)))
        p,button,errors=game.setup(browser,url,game.PORT,game.LAND[0],False,game.PORT_OBSERVER)
        button('inspect-thread')
        button('inspect-magnify')
        desktop=p.evaluate(SAMPLE)
        button('inspect-frontline')
        button('inspect-close')
        p.close()
        assert not errors,errors
        write(folder/'desktop.json',desktop)


def live(url,folder):
    """Play the story from another world, then leave it via the journal return."""
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        p,button,errors=game.setup(browser,url,'kiln-arcade',game.LAND[0],True,game.PORT_OBSERVER)
        viewport(p,p.context.new_cdp_session(p),game.LAND[0],True)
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
            view=p.evaluate(SAMPLE)
            trial.controls(view,True)
            sites=view['sites']
            trial.projection(sites)
            assert sites['stage']==stage and not sites['zoom']
            assert 'journal-city-return'in view['ids'] and (stage=='answer'or trial.width(sites)>=44)
            if stage=='cargo':view.update(game.photo(p,folder,'skiff.jpg'))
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
    summary=dict(revision=revision,frame=taps[0]['view']['frame'][2:],middle=trial.width(taps[0]['view']['sites']),
                 taps=[t['result'][0]for t in taps],restored='kiln-arcade')
    write(folder/'skiff.json',dict(summary=summary,taps=taps))
    return summary


def motion(url,folder):
    """Use Chrome touchscreen holds for pace, turns, release, facing, and walking."""
    from playwright.sync_api import sync_playwright
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        p,button,errors=game.setup(browser,url,game.PORT,game.LAND[0],True,game.PORT_OBSERVER)
        cdp=p.context.new_cdp_session(p)
        viewport(p,cdp,game.LAND[0],True)
        start=p.evaluate('visit')
        press(p,'thread')
        press(p,'magnify')
        notices(p,ALERTS)
        cargo=p.evaluate(SAMPLE)
        c=cargo['sites']['centres'][1]
        p.touchscreen.tap(c['x']+18,c['y'])
        game.settle(p)
        result=p.evaluate('()=>[phase.stage,phase.slot]')
        notices(p,[])
        if result[0]=='wrong':press(p,'story','Retry')
        else:
            press(p,'frontline')
            press(p,'thread')
            press(p,'magnify')
        actions=[]
        for direction,pace in [('Right','walk'),('Left','walk'),('Up','run'),('Down','crouch')]:
            p.locator('#inspect-pace').select_option(pace)
            game.settle(p)
            begin=p.evaluate('visit')
            r=p.locator(f'button[data-key="Arrow{direction}"]').bounding_box()
            cdp.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[
                dict(x=r['x']+r['width']/2,y=r['y']+r['height']/2,id=1)]))
            p.wait_for_timeout(190)
            cdp.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
            game.settle(p)
            end=p.evaluate('visit')
            p.wait_for_timeout(220)
            release=p.evaluate('visit')
            press(p,'heading')
            actions.append(dict(direction=direction,pace=pace,begin=begin,end=end,
                                release=release,north=p.evaluate('visit')))
        p.locator('#inspect-pace').select_option('walk')
        press(p,'frontline')
        restored=p.evaluate('visit')
        button('inspect-close')
        p.close()
        assert not errors,errors
        write(folder/'motion.json',dict(origin=start,cargo=cargo,result=result,actions=actions,
                                       restored=restored,files=files(url)))


def check_motion(m,after):
    assert m['origin']==m['restored']
    assert m['result']==(['loaded',1]if after else['wrong',2])
    trial.projection(m['cargo']['sites'])
    assert [t['direction']for t in m['actions']]==['Right','Left','Up','Down']
    assert [t['pace']for t in m['actions']]==['walk','walk','run','crouch']
    for a in m['actions']:
        old,end=a['begin'],a['end']
        assert a['release']==end and a['north']['yaw']==0
        if a['direction']=='Right':assert end['yaw']>old['yaw']
        if a['direction']=='Left':assert end['yaw']<old['yaw']
        if a['direction']=='Up':assert end['z']>old['z'] and not end['crouch']
        if a['direction']=='Down':assert end['z']<old['z'] and end['crouch']


def check_story(r,engine,case,counts,metrics):
    size,inset,expanded,zoom=case
    assert [r[k]for k in ('size','inset','expanded','zoom')]==[list(size),inset,expanded,zoom]
    assert [t['action']for t in r['commands']]==['Retry','Retry','Shutter','Sail','Signal','Retry','Retry']
    assert r['home']['stage']=='home'
    frames=r['samples']+[t['view']for t in r['commands']]+[r['home']]
    for t in frames:trial.controls(t,inset)
    counts['visits']+=1
    counts['views']+=len(frames)
    for t,(stage,slot,result) in zip(r['samples'],game.SEQUENCE,strict=True):
        sites=t['sites']
        trial.projection(sites)
        assert (sites['renderer'],sites['expanded'],sites['zoom'])==(engine,expanded,zoom)
        assert sites['stage']==t['stage']==stage and t['slot']==slot
        assert sites['rect']==t['frame'] and all(c['hit']for c in sites['centres'])
        assert [b['label']for b in sites['buttons']]==([] if expanded else game.BUTTONS[stage])
        assert all(b['edge']>=44 and b['hit']for b in sites['buttons'])
        assert t['result']==[result,1 if stage=='answer'else slot]
        counts['picks']+=1
        if slot==0:
            assert t['outside']==[stage,1 if stage=='answer'else None]
            counts['outside']+=1
        if stage=='answer':
            assert t['offset']==0
            continue
        target=trial.width(sites)
        sign=1 if slot==0 or slot==1 and stage=='cargo'else -1
        assert abs(t['offset']*sign+2-target/2)<.001
        if r['mode']=='after':assert target>=44
        if inset and not expanded:
            table=metrics.setdefault(str(size[0]),{}).setdefault(r['mode'],{})
            entry=dict(frame=t['frame'][2:],middle=target)
            assert table.setdefault('2x'if zoom else '1x',entry)==entry
    return [(t['stage'],t['ids'],t['text'],t['zoom'])for t in frames]


def check_offsets(rows,engine,counts):
    expected=[(list(size),stage,dx)for size in game.LAND for stage,dx in [('cargo',18),('signal',-18)]]
    for r,(size,stage,dx)in zip(rows,expected,strict=True):
        sites=r['sites']
        assert sites['renderer']==engine and not sites['zoom']and not sites['expanded']
        assert r['size']==size and r['offset']==dx and r['stage']==stage==sites['stage']
        trial.projection(sites)
        points=sites['centres']
        x=points[1]['x']+dx
        slot=min(range(3),key=lambda i:abs(x-points[i]['x']))
        assert abs(x-points[slot]['x'])<points[slot]['radius']
        label=('loaded'if slot==1 else'wrong')if stage=='cargo'else('answer'if slot==1 else'missed')
        assert r['result']==[label,slot]
        counts['attempts']+=1
        counts['wanted']+=slot==1


def check_journal(j):
    assert j['origin']==j['returned'] and not j['errors'] and j['restored']['stage']=='home'
    assert [t['stage']for t in j['actions']]==[
        'wrong','cargo','wrong','cargo','loaded','caught','loaded','screen','delivered',
        'signal','missed','signal','missed','signal','answer','exposed','answer','home']
    for t in [j['cargo'],*j['actions'],j['restored']]:
        assert 'journal-city-return'in t['ids']
        trial.controls(t,True)
    return j['cargo']['safe'][2]


def check_bounds(before,after):
    observations=[]
    for r,s,spec in zip(before['rows'],after['rows'],BOUNDARIES,strict=True):
        w,h,side,top,column=spec
        assert [r['side'],r['top'],r['size']]==[s['side'],s['top'],s['size']]==[side,top,[w,h]]
        t=s['base']
        if column:
            trial.controls(t,True)
            assert trial.width(t['sites'])>=44 and t['frame'][0]>w*.3
        else:
            # Preserve all measurements, including existing limits outside this change.
            assert {k:v for k,v in t.items()if k!='file'}=={k:v for k,v in r['base'].items()if k!='file'}
        record=dict(size=[w,h],side=side,top=top,column=column,edge=t['edge'],overflow=t['overflow'],
                    frame=t['frame'][2:],middle=trial.width(t['sites']))
        if 'alerts'in s:
            for row in (r,s):
                m=row['messages']
                assert [t[0]for t in m]==ALERTS and all(t[-1]for t in m)
                assert m[0][2]+m[0][4]<=m[1][2] and m[1][2]+m[1][4]<=row['alerts']['frame'][1]
            a=s['alerts']
            trial.controls(a,True)
            assert a['frame'][2]>=291 and a['frame'][3]>=179 and trial.width(a['sites'])>=44
            record.update(alertFrame=a['frame'][2:],previousAlertOverflow=r['alerts']['overflow'])
        observations.append(record)
    for result in (before,after):
        trial.controls(result['dismissed'],True)
        assert 'inspect-arrival-dismiss'not in result['dismissed']['ids']
    return observations


def report(blob):
    data=json.loads(gzip.decompress(blob))
    assert data['before']['desktop']==data['after']['desktop']
    identity={k:v['files']for k,v in data.items()}
    for name in ('client.js','yard.css'):assert identity['before'][name]!=identity['after'][name]
    assert identity['before']['frontline-tour.js']==identity['after']['frontline-tour.js']
    start=data['before']['webgl']['start']
    counts,metrics,bottom,labels={},{},{},{}
    edges=None
    for build in BUILDS:
        block=data[build]
        totals=counts[build]=dict(visits=0,views=0,picks=0,outside=0,wanted=0,attempts=0)
        assert block['motion']['files']==identity[build]
        check_motion(block['motion'],build=='after')
        for engine in ENGINES:
            suite=block[engine]
            checks=suite['checks']
            assert suite['start']==start and checks['files']==identity[build]
            clearance=check_journal(checks['journal'])
            assert bottom.setdefault(build,clearance)==clearance
            check_offsets(checks['offsets'],engine,totals)
            if build=='after':
                bounds=check_bounds(data['before'][engine]['checks']['boundary'],checks['boundary'])
                if edges is None:edges=bounds
                assert edges==bounds
            for i,(row,case) in enumerate(zip(suite['cases'],matrix(),strict=True)):
                assert row['return']==start['origin'] and row['mode']==build
                views=check_story(row,engine,case,totals,metrics)
                assert labels.setdefault(i,views)==views
                if build=='after'and row['expanded']:
                    assert row['samples']==data['before'][engine]['cases'][i]['samples']
    assert counts['before']['wanted']==0 and counts['after']['wanted']==12
    return dict(revision=start['revision'],counts=counts,metrics=metrics,journalBottom=bottom,
                boundaries=edges,files=identity,samples=digest(blob),photos=dict(trial.photos(data)))


def seal(folder):
    data={}
    for stage in BUILDS:
        path=folder/stage
        block=data[stage]={name:read(path/f'{name}.json')for name in ('files','motion','desktop')}
        for engine in ENGINES:
            block[engine]=dict(start=read(path/f'{engine}-start.json'),checks=read(path/f'{engine}-checks.json'),
                               cases=[read(path/f'{engine}-{i}.json')for i,_ in enumerate(matrix())])
    raw=json.dumps(data,separators=(',',':'),ensure_ascii=False).encode()
    blob=gzip.compress(raw,mtime=0)
    result=report(blob)
    ROOT.mkdir(exist_ok=True,parents=True)
    for name,value in result['photos'].items():
        photo=(folder/name.split('-')[0]/name).read_bytes()
        assert digest(photo)==value
        (ROOT/name).write_bytes(photo)
    (ROOT/'samples.json.gz').write_bytes(blob)
    write(ROOT/'report.json',result)


def verify():
    result=report((ROOT/'samples.json.gz').read_bytes())
    assert result==read(ROOT/'report.json')and len(result['photos'])==22
    for name,value in result['photos'].items():
        assert digest((ROOT/name).read_bytes())==value
        with Image.open(ROOT/name)as im:
            assert im.size==next((s for s in game.LAND if '-'+str(s[0])+'-'in name),game.LAND[0])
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
        journeys(args.url,path,args.action)
        extras(args.url,path,args.action)
        motion(args.url,path)
    elif args.action=='live':
        print(live(args.url,args.folder/'live'))
    else:
        if args.action=='seal':seal(args.folder)
        verify()
