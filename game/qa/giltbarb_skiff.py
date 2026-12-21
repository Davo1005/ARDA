"""Verify all three Saffron choices on narrow landscape touchscreens."""
from argparse import ArgumentParser
import json
import gzip
from pathlib import Path
from PIL import Image
import slingpost_skiff as prev
from slingpost_skiff import old, game, setup, viewport, press, read, write, digest, trial, SAMPLE

ROOT=prev.ROOT.parent.parent/'giltbarb/skiff'
SCRATCH=Path('.local-check/giltbarb-skiff-final')
BUILDS=prev.BUILDS
ENGINES=prev.ENGINES
SIZES=((520,320),(521,320),(568,320),(638,320),(512,320))

# A rendered canvas can extend past the visible frame. Check the actual hit
# surface too, including the Expand button and the edges of the frame.
SCREEN="""()=>{
    const r=(SAMPLE)(),panel=document.querySelector('#inspect-panel');
    const rect=e=>e.getBoundingClientRect(),f=rect(document.querySelector('.inspection-frame'));
    const controls=[...panel.querySelectorAll('button,select')].filter(e=>e.getClientRects().length);
    const overlap=[];
    for(const [i,e]of controls.entries())for(const b of controls.slice(i+1)){
        const l=rect(e),u=rect(b);
        if(l.right>u.left&&l.left<u.right&&l.top<u.bottom&&l.bottom>u.top)overlap.push([e.id,b.id]);
    }
    const marks=r.sites.centres.map(c=>[[-21,0],[21,0],[0,-21],[0,21],[0,0]].map(([dx,dy])=>
        document.elementFromPoint(c.x+dx,c.y+dy)?.id==='inspect-view'));
    return {...r,visible:[f.left,f.top,f.width,f.height],marks,overlap,scroll:panel.scrollTop};
}""".replace('SAMPLE',SAMPLE)


def matrix():
    for size in SIZES:
        for inset in (True,False):
            for zoom in (False,True):yield size,inset,zoom


def trip(page,button,folder,size,stage,engine,inset,zoom):
    row=dict(size=list(size),zoom=zoom,inset=inset,picks=[])
    snap=engine=='webgl' and inset
    w,h=size
    def choose(part,slot,dx):
        sample=page.evaluate(SCREEN)
        assert sample['stage']==part and sample['zoom']==zoom
        if not sample['sites']['centres'][slot]['hit']:
            page.locator('#inspect-view').scroll_into_view_if_needed()
            game.settle(page)
            sample=page.evaluate(SCREEN)
        assert sample['sites']['centres'][slot]['hit']
        if snap and slot==0 and (part=='cargo' or w==520):
            sample.update(game.photo(page,folder,f'{stage}-{w}x{h}-{part}-{1+int(zoom)}.jpg'))
        point=sample['sites']['centres'][slot]
        # If an old clipped picture hides the outside probe, use the centre.
        actual=dx if sample['marks'][slot][0 if dx<0 else 1]else 0
        page.touchscreen.tap(point['x']+actual,point['y'])
        game.settle(page)
        result=page.evaluate('()=>[phase.stage,phase.slot]')
        sample.update(slot=slot,dx=actual,requested=dx,result=result)
        row['picks'].append(sample)
        return result
    button('inspect-thread','Deliver case')
    if not zoom:button('inspect-magnify')
    for part,success,miss in [('cargo','loaded','wrong'),('signal','answer','missed')]:
        for slot,dx in [(0,-21),(2,21)]:
            assert choose(part,slot,dx)==[miss,slot]
            button('inspect-story','Retry')
        result=choose(part,1,21 if part=='cargo'else-21)
        if result!=[success,1]:
            assert result[0]==miss,result
            button('inspect-story','Retry')
            button('inspect-story-other','Middle'if part=='cargo'else'Two')
        if part=='cargo':
            button('inspect-story','Shutter')
            button('inspect-story','Sail')
            button('inspect-story-third','Signal')
    assert choose('answer',0,21)==['home',1]
    button('inspect-frontline','Return to start')
    row['return']=page.evaluate('visit')
    return row


def stories(url,folder,stage):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    files=old.files(url)
    path=folder/'files.json'
    if path.exists():assert read(path)==files
    write(path,files)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for engine in ENGINES:
            p,button,errors,session=setup(browser,url,SIZES[0],engine)
            start=dict(origin=p.evaluate('visit'),revision=p.evaluate('arena.mapRevision'))
            write(folder/f'{engine}-start.json',start)
            for i,(size,inset,zoom)in enumerate(matrix()):
                target=folder/f'{engine}-{i}.json'
                if target.exists():continue
                viewport(p,session,size,inset)
                row=trip(p,button,folder,size,stage,engine,inset,zoom)
                assert row['return']==start['origin'] and not errors,errors
                write(target,row)
                if i%4==0:print(stage,engine,size,flush=True)
            button('inspect-close')
            p.close()
            assert not errors,errors


# Width, height, horizontal inset, top inset, and final coverage goal.
CONFIG=[
    *((w,320,side,0,True)for side in (44,0)for w in (512,520,521,568,638)),
    *((w,320,44,0,True)for w in (513,519,522,540,575,600,637,639,640,699)),
    (700,315,44,0,True),(700,320,47,0,True),(699,315,47,20,True),
    (915,441,44,0,True),(1024,768,44,0,True),(1366,900,44,0,True),
    (512,320,47,0,True),(520,320,47,20,True),(521,320,47,20,True),
    *((w,320,47,20,True)for w in (512,513,514,515,516,517,522,523,524)),
    (511,320,44,0,False),(390,844,0,0,False),(320,568,0,0,False),
]


def scope(url,folder,stage):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for engine in ENGINES:
            p,button,errors,session=setup(browser,url,SIZES[0],engine)
            button('inspect-thread')
            button('inspect-magnify')
            for i,(w,h,side,top,goal) in enumerate(CONFIG):
                path=folder/f'{engine}-edge-{i}.json'
                if path.exists():continue
                p.set_viewport_size(dict(width=w,height=h))
                session.send('Emulation.setSafeAreaInsetsOverride',dict(insets=dict(
                    top=top,left=side,right=side,bottom=21 if side else 0)))
                p.evaluate("document.querySelector('#inspect-panel').scrollTop=0")
                game.settle(p)
                row=dict(size=[w,h],side=side,top=top)
                def sample(key,suffix):
                    view=row[key]=p.evaluate(SCREEN)
                    if engine=='webgl' and side==44 and top==0 and (w in (512,520) or
                            key=='base'and w in (521,568,638,1024)):
                        view.update(game.photo(p,folder,f'{stage}-{w}x{h}{suffix}.jpg'))
                sample('base','')
                if goal:
                    old.notices(p,old.ALERTS)
                    sample('alerts','-alert')
                    row['messages']=p.evaluate("""()=>['journal-status','postcard-status'].map(id=>{
                        const e=document.getElementById(id),r=e.getBoundingClientRect();
                        return [e.innerText,r.top,r.bottom,e.scrollWidth<=e.clientWidth];
                    })""")
                    button('inspect-expand')
                    sample('full','-full')
                    button('inspect-expand')
                    old.notices(p,[])
                write(path,row)
            button('inspect-frontline')
            button('inspect-close')
            p.close()
            assert not errors,errors
            write(folder/f'{engine}-edges.json',old.files(url))
            print(stage,engine,'sizes',flush=True)
        p,button,errors=game.setup(browser,url,game.PORT,SIZES[0],False,game.PORT_OBSERVER)
        button('inspect-thread')
        button('inspect-magnify')
        desktop=p.evaluate(SCREEN)
        button('inspect-frontline')
        button('inspect-close')
        p.close()
        assert not errors,errors
        write(folder/'desktop.json',desktop)


def travel(p,button):
    button('journal-toggle')
    p.locator('#journal-filter').select_option('landmarks')
    p.locator('button[data-landmark="saffron-tideworks"]').tap()
    p.wait_for_function('arena.world==="saffron-tideworks"')
    game.settle(p)


JOURNAL=[(w,h,44,0)for w,h in SIZES]+[(512,320,47,20),(521,320,47,20)]


def journal(url,folder,stage):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for engine in ENGINES:
            path=folder/f'{engine}-journal.json'
            p,button,errors,session=setup(browser,url,SIZES[0],engine,'kiln-arcade')
            origin=p.evaluate('visit')
            travel(p,button)
            button('inspect-thread')
            button('inspect-magnify')
            rows=[]
            for part in ('cargo','signal','answer'):
                for w,h,side,top in JOURNAL:
                    p.set_viewport_size(dict(width=w,height=h))
                    session.send('Emulation.setSafeAreaInsetsOverride',dict(insets=dict(
                        top=top,left=side,right=side,bottom=21)))
                    game.settle(p)
                    for zoom in (False,True):
                        if p.evaluate('visit.zoom')!=zoom:button('inspect-magnify')
                        p.evaluate("document.querySelector('#inspect-panel').scrollTop=0")
                        game.settle(p)
                        clear=p.evaluate(SCREEN)
                        if engine=='webgl'and part=='cargo'and not zoom and w in (512,520) and side==44:
                            clear.update(game.photo(p,folder,f'{stage}-{w}x{h}-return.jpg'))
                        old.notices(p,old.ALERTS)
                        warnings=p.evaluate(SCREEN)
                        if engine=='webgl'and side==47 and part=='cargo':
                            warnings.update(game.photo(p,folder,f'{stage}-{w}x{h}-inset-{1+int(zoom)}.jpg'))
                        old.notices(p,[])
                        rows.append(dict(size=[w,h],side=side,top=top,zoom=zoom,stage=part,
                                         base=clear,alerts=warnings))
                viewport(p,session,SIZES[0],True)
                if part=='cargo':
                    for name in ('story-other','story','story','story-third'):button('inspect-'+name)
                elif part=='signal':button('inspect-story-other')
                else:button('inspect-story')
            assert p.evaluate("phase.stage==='home'")
            button('journal-toggle')
            assert p.locator('#field-journal').is_visible()
            button('journal-toggle')
            button('journal-city-return')
            p.wait_for_function('arena.world==="kiln-arcade"')
            game.settle(p)
            returned=p.evaluate('visit')
            assert not p.locator('#inspect-panel[data-skiff]').count()
            p.close()
            assert not errors and returned==origin
            write(path,dict(origin=origin,returned=returned,rows=rows,files=old.files(url)))
            print(stage,engine,'return',flush=True)


def live(url,folder):
    """Play the story from another world, then leave it via the journal return."""
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        p,button,errors,session=setup(browser,url,SIZES[0],'webgl','kiln-arcade')
        start=p.evaluate('visit')
        travel(p,button)
        revision=p.evaluate('arena.mapRevision')
        press(p,'thread','Deliver case')
        press(p,'magnify')
        taps=[]
        for stage,dx,result in [('cargo',21,'loaded'),('signal',-21,'answer'),('answer',0,'home')]:
            if stage=='signal':
                viewport(p,session,SIZES[-1],True)
            if stage!='answer':old.notices(p,old.ALERTS)
            view=p.evaluate(SCREEN)
            trial.controls(view,True)
            assert all(all(v)for v in view['marks']) and not view['overlap']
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
    summary=dict(revision=revision,frames=[t['view']['visible'][2:]for t in taps[:2]],
                 middle=[trial.width(t['view']['sites'])for t in taps[:2]],
                 taps=[t['result'][0]for t in taps],restored='kiln-arcade')
    write(folder/'skiff.json',dict(summary=summary,taps=taps))
    return summary


def collect(folder):
    result={key:read(folder/f'{key}.json')for key in ('files','desktop')}
    for engine in ENGINES:
        suite=result[engine]={key:read(folder/f'{engine}-{key}.json')for key in ('start','edges','journal')}
        suite['cases']=[read(folder/f'{engine}-{i}.json')for i,_ in enumerate(matrix())]
        suite['sizes']=[read(folder/f'{engine}-edge-{i}.json')for i,_ in enumerate(CONFIG)]
    return result


def clearance(view):
    x,y,w,h=view['visible']
    return min(min(c['x']-x,x+w-c['x'],c['y']-y,y+h-c['y']) for c in view['sites']['centres'])


def metrics(view):
    return dict(frame=view['visible'][2:],render=view['frame'][2:],edge=view['edge'],
                middle=trial.width(view['sites']),scroll=view['overflow'][1],
                margin=round(clearance(view),3))


def check(view,engine,part,zoom,inset):
    s=view['sites']
    assert (s['renderer'],s['stage'],s['zoom'])==(engine,part,zoom)
    trial.controls(view,inset)
    trial.projection(s)
    assert not view['scroll'] and not view['overlap']
    assert len(view['marks'])==len(s['centres'])
    assert all(all(m)and len(m)==5 for m in view['marks'])
    assert clearance(view)>=22
    if part!='answer':assert trial.width(s)>=44


def sizes(suite,engine,after):
    panel=[]
    for row,(w,h,side,top,goal)in zip(suite['sizes'],CONFIG,strict=True):
        assert (row['size'],row['side'],row['top'])==([w,h],side,top)
        value=dict(size=row['size'],side=side,top=top,focus=goal)
        for key in (('base','alerts','full')if goal else ('base',)):
            view=row[key]
            value[key]=metrics(view)
            if after and goal:
                check(view,engine,'cargo',False,bool(side))
                assert min(view['safe'][:2])>=side and view['visible'][1]>=top
                assert view['sites']['expanded']==(key=='full')
                messages=row['messages']
                assert [m[0]for m in messages]==old.ALERTS
                assert all(m[3]for m in messages)
                assert messages[0][2]<=messages[1][1]and messages[1][2]<=row['alerts']['visible'][1]
        panel.append(value)
    return panel


def story(suite,engine,stage,counts,table):
    for row,(size,inset,zoom)in zip(suite['cases'],matrix(),strict=True):
        assert (row['size'],row['inset'],row['zoom'])==(list(size),inset,zoom)
        assert row['return']==suite['start']['origin']
        counts['visits']+=1
        expected=[(part,i,dx)for part in ('cargo','signal')for i,dx in
                  [(0,-21),(2,21),(1,21 if part=='cargo'else-21)]]+[('answer',0,21)]
        for view,(part,i,dx)in zip(row['picks'],expected,strict=True):
            assert (view['stage'],view['slot'],view['requested'],view['dx'])==(part,i,dx,dx)
            if stage=='after':check(view,engine,part,zoom,inset)
            points=view['sites']['centres']
            x=points[i]['x']+dx
            chosen=min(range(len(points)),key=lambda j:abs(points[j]['x']-x))
            assert points[chosen]['hit'] and abs(x-points[chosen]['x'])<points[chosen]['radius']
            if part=='answer':
                assert view['result']==['home',1]
            else:
                labels=('loaded','wrong')if part=='cargo'else ('answer','missed')
                assert view['result']==[labels[chosen!=1],chosen]
                if i==1:
                    counts['middle']+=1
                    counts['wanted']+=chosen==1
                if inset and i==0:
                    group=table.setdefault(str(size[0]),{}).setdefault(stage,{})
                    key=('signal-'if part=='signal'else'')+('2x'if zoom else'1x')
                    sample=metrics(view)
                    assert group.setdefault(key,sample)==sample
            counts['picks']+=1
            counts['overflow']+=bool(view['overflow'][1])


def report(blob):
    data=json.loads(gzip.decompress(blob))
    assert data['before']['desktop']==data['after']['desktop']
    identity={k:v['files']for k,v in data.items()}
    assert identity['before']['yard.css']!=identity['after']['yard.css']
    for key in ('client.js','frontline-tour.js'):assert identity['before'][key]==identity['after'][key]
    start=data['before']['webgl']['start']
    counts,edges,table={},{},{}
    for stage in BUILDS:
        after=stage=='after'
        total=counts[stage]=dict(visits=0,picks=0,middle=0,wanted=0,overflow=0,journal=0,journalMargin=999)
        for engine in ENGINES:
            suite=data[stage][engine]
            assert suite['start']==start
            j=suite['journal']
            assert j['files']==suite['edges']==identity[stage] and j['origin']==j['returned']
            limits=sizes(suite,engine,after)
            assert edges.setdefault(stage,limits)==limits
            story(suite,engine,stage,total,table)
            expected=((part,[w,h],side,top,zoom)for part in ('cargo','signal','answer')
                      for w,h,side,top in JOURNAL for zoom in (False,True))
            for row,control in zip(j['rows'],expected,strict=True):
                assert (row['stage'],row['size'],row['side'],row['top'],row['zoom'])==control
                for view in (row['base'],row['alerts']):
                    assert 'journal-city-return'in view['ids']
                    if after:
                        check(view,engine,row['stage'],row['zoom'],True)
                        assert min(view['safe'][:2])>=row['side'] and view['visible'][1]>=row['top']
                    total['journal']+=1
                    total['journalMargin']=min(total['journalMargin'],round(clearance(view),3))
    assert counts['before']['wanted']==32 and counts['after']['wanted']==80
    for a,b in zip(edges['before'],edges['after'],strict=True):
        if b['size'][0]<512:assert a==b
    return dict(revision=start['revision'],files=identity,counts=counts,metrics=table,
                boundaries=edges,focus=sum(t[-1]for t in CONFIG),photos=dict(trial.photos(data)),samples=digest(blob))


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
    assert result==read(ROOT/'report.json')and len(result['photos'])==60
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
        for run in (stories,scope,journal):run(args.url,path,args.action)
    elif args.action=='live':
        print(live(args.url,args.folder/'live'))
    else:
        if args.action=='seal':seal(args.folder)
        verify()
