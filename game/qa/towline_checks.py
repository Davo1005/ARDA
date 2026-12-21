"""Compare Waypane and Towline at the Water tug and across all published worlds."""
import argparse
from base64 import b64decode
from hashlib import sha256
from pathlib import Path
import sys

from bowline_checks import BOTH, digest, fields, tools, sync_playwright
import goldrim_checks as goldrim
from raincurl_checks import read, save
from seedrise_checks import native
import wakebend_checks as pier
from waypane_panels import SAMPLE
from kilnrest_checks import ready

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'verification/arda-worlds/waypane'
WORLD = 'harbor'
EDITIONS = ('Waypane','Towline')


def snapshots(root,package,tag):
    from reedwax_rooms import build
    binary=build(root/(tag+'-snapshots'),package,[HERE/'towline_checks_snapshots.cs'])
    tools.invoke('dotnet',binary,package,root/(tag+'-wire.json'))


def captures(root,folders,i):
    native(root,folders,i)
    tag=BOTH[i]
    snapshots(root,folders[i],tag)
    bot=root/(tag+'-bot/BotNavigationChecks.dll')
    receipt=root/(tag+'-return.json')
    tools.invoke('dotnet',bot,'--breakwater-return',folders[i],receipt)
    tools.invoke('dotnet',bot,'--breakwater-sight',folders[i],root/(tag+'-sight.json'))
    tools.invoke(sys.executable,'-B',HERE/'BreakwaterArrivals/run.py',tag,folders[i],root/'arrivals',
                 EDITIONS[i],'--return-control',receipt)
    tools.invoke('dotnet',bot,'--breakwater-encounters',folders[i],root/(tag+'-rooms.json'))
    if i:
        tools.invoke('dotnet',bot,'--breakwater-room-damage',*folders,root/'damage.json')
        pier.room_clocks(root,folders)


def silent_entry(root,tag,url):
    from frontline_audio_check import OBSERVE as audio
    results=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as chrome:
        for bed,steps in ((False,False),(True,False),(False,True),(True,True)):
            page=chrome.new_page(viewport=dict(width=1120,height=790),reduced_motion='reduce')
            page.set_default_timeout(10000)
            if bed or steps:
                page.add_init_script("localStorage.setItem('arda.sector-audio.v1',JSON.stringify({bed:"+
                                     str(bed).lower()+",steps:"+str(steps).lower()+"}))")
            page.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')
            page.locator('#arda-intro-skip').press('Enter')
            page.evaluate(audio)
            page.evaluate("""()=>{
                const button=document.querySelector('#inspect-lobby');
                window.opening={};
                button.addEventListener('click',()=>opening.start=performance.now(),true);
                const request=window.fetch;
                window.fetch=function(path,...args){
                    if(opening.start && path==='/api/arena?world=harbor')opening.request=performance.now();
                    return request.call(this,path,...args);
                };
            }""")
            page.locator('#inspect-lobby').click()
            page.wait_for_function("window.mix && opening.request && document.querySelector('#inspect-hint').innerText.includes('WASD')")
            if bed or steps:
                page.wait_for_function("mix.game.context?.state==='running' && mix.game.cues")
            row=page.evaluate("""()=>({bed:mix.bed,steps:mix.steps,context:!!mix.game.context,
                ambient:mix.sources.length,requestMs:+(opening.request-opening.start).toFixed(3)})""")
            assert row['bed']==bed and row['steps']==steps
            assert (row['ambient']>0)==bed and row['requestMs']>=0
            assert row['context']==(bed or steps),row
            page.keyboard.press('Escape')
            page.wait_for_function("!mix.sources.length && !mix.nodes.length")
            results.append(row)
            page.close()
    save(root/(tag+'-silent.json'),results)


def resources(root,package,tag,url):
    from urllib.request import urlopen
    values={}
    for key in ('index.html','rival-motion.js','sector-brief.js'):
        file=package/'wwwroot'/key
        with urlopen(url+'/'+key,timeout=12) as response:
            data=response.read()
        assert data==file.read_bytes(),key
        values[key]=sha256(data).hexdigest()
    save(root/(tag+'-resources.json'),values)


def touch_visit(browser,url,mode,folder):
    from math import hypot
    from platform_tour_check import OBSERVE
    from world_scenic_check import observe

    page=browser.new_page(viewport=dict(width=320,height=568),reduced_motion='reduce',
                          is_mobile=True,has_touch=True)
    page.set_default_timeout(10000)
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')
    def tap(name):
        page.locator('#'+name).tap()
    tap('arda-intro-skip')
    observe(page)
    page.evaluate(OBSERVE)
    control=page.context.new_cdp_session(page)

    def measure():
        ready(page)
        row=page.evaluate(SAMPLE)
        assert row['renderer']==mode and page.evaluate('scenicFrame.world')==WORLD
        assert not row['missed'] and row['hint'] and row['overflow']==[0,0] and not row['scroll'],row
        assert all(w>=44 and h>=44 for _,w,h in row['touch']),row['touch']
        return row

    def enter():
        page.evaluate('window.visit=null')
        tap('inspect-lobby')
        page.wait_for_function("window.visit && window.arena?.world==='harbor' && !visit.zoom")
        return measure()

    def leave():
        tap('inspect-close')
        page.locator('#inspect-panel').wait_for(state='hidden')
        assert page.evaluate('document.activeElement.id')=='inspect-lobby'

    def move(cancel):
        start=page.evaluate('visit')
        rect=page.locator('button[data-key=ArrowUp]').bounding_box()
        point=dict(x=rect['x']+rect['width']/2,y=rect['y']+rect['height']/2)
        control.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[point]))
        try:
            page.wait_for_function('s=>Math.hypot(visit.x-s.x,visit.z-s.z)>.12',arg=start)
        finally:
            event='touchCancel' if cancel else 'touchEnd'
            control.send('Input.dispatchTouchEvent',dict(type=event,touchPoints=[]))
        page.wait_for_timeout(120)
        end=page.evaluate('visit')
        page.wait_for_timeout(170)
        assert end==page.evaluate('visit'),(cancel,start,end,page.evaluate('visit'))
        return round(hypot(end['x']-start['x'],end['z']-start['z']),4)

    first=enter()
    rows=[]
    for zoom in (False,True):
        if zoom:
            tap('inspect-magnify')
        initial=measure()
        assert initial['pose']['zoom']==zoom
        tap('inspect-story')
        a=measure()
        assert a['clue'].startswith('Water tug') and a['readable'],a
        tap('inspect-magnify')
        b=measure()
        assert a['pose']['zoom']!=b['pose']['zoom']
        tap('inspect-frontline')
        restored=measure()
        assert restored['pose']==initial['pose'] and restored['frame']==initial['frame']
        tap('inspect-story')
        tug=measure()
        assert tug['pose']==a['pose']
        if tug['pose']['zoom']!=zoom:
            tap('inspect-magnify')
            tug=measure()
        assert tug['pose']['zoom']==zoom
        file=folder/f'{mode}-{2 if tug["pose"]["zoom"] else 1}.jpg'
        photo=page.screenshot(path=file,quality=90)
        distance=move(zoom)
        leave()
        reopened=enter()
        assert reopened['pose']==first['pose'] and reopened['frame']==first['frame']
        page.wait_for_timeout(200)
        assert page.evaluate('visit')==first['pose']
        d=move(not zoom)
        leave()
        rows.append(dict(zoom=zoom,entry=initial,story=a,magnified=b,returned=restored,
                         tugStep=distance,entryStep=d,tug=tug,photo=file.name,sha256=sha256(photo).hexdigest()))
        if not zoom:
            assert enter()['pose']==first['pose']
    control.detach()
    page.close()
    assert not errors,errors
    return rows


def mobile(root,tag,url):
    folder=root/(tag+'-screens')
    folder.mkdir(exist_ok=True)
    results={}
    with sync_playwright() as pw:
        for mode in ('webgl','canvas'):
            args=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
            with pw.chromium.launch(channel='chrome',args=args) as browser:
                rows=touch_visit(browser,url,mode,folder)
                print(mode,[t['story']['frame'] for t in rows],flush=True)
                results[mode]=rows
    save(root/(tag+'-mobile.json'),results)


def wire_report(load,hashes,revisions):
    before,after=[load(tag+'-wire') for tag in BOTH]
    assert [before['assembly'],after['assembly']]==hashes
    isolated=dict(movingHost=True,movingStaleBot=True)
    assert before['probe']==dict(isolated,flags=0) and after['probe']==dict(isolated,flags=2)
    expected={(world,mode) for world in revisions for mode in ('classic','gun-game')}
    counters={'frames':0,'projected':0,'aiming':0,'instant':0,'stale':0,'marked':0}
    records=[]
    for a,b in zip(before['samples'],after['samples'],strict=True):
        world=a['key']
        expected.remove((world,a['mode']))
        assert a['mapRevision']==b['mapRevision']==revisions[world][0]
        assert a['projected']==4*a['frames']>0
        assert a.pop('fields')==a.pop('marked')==0
        marked=b.pop('marked')
        assert b.pop('fields')==b['projected']
        assert a==b,(world,b['mode'])
        assert len(a['names'])==36 and 'snapYaw' in a['names']
        if world=='harbor':
            assert marked==a['eligible']>0 and a['instant']==a['aiming']>0
            records.append(dict(mode=a['mode'],players=a['projected'],snapYaw=a['instant'],walkYaw=marked))
        else:
            assert marked==a['eligible']==a['instant']==0
        counters['marked']+=marked
        for key in ('frames','projected','aiming','instant','stale'):
            counters[key]+=a[key]
    assert not expected and counters['stale']>0
    return dict(rooms=len(after['samples']),**counters,respawn=after['probe'],breakwater=records,priorFields=a['names'],
                matches=digest(after['samples']))


def arrivals(load,revision,hashes):
    records=[load('arrivals/sealed/'+tag+'-breakwater') for tag in BOTH]
    for i,row in enumerate(records):
        assert row['release']==EDITIONS[i] and row['serverSha256']==hashes[i]
        assert row['world']==WORLD and row['mapRevision']==revision and row['routeCount']==32
        assert row['samples']==13140 and row['arrivalFirsts']['races']==128
        assert row['patrolLegs']==dict(cyan=21,amber=21)
        assert sum(r['accepted'] for r in row['exposure']['roomShots'].values())==7808
        for key in ('release','serverSha256'):
            del row[key]
    assert records[0]==records[1]
    row=records[1]
    signed=load('arrivals/sealed/comparison')
    assert signed['equalities']==row['equalities']
    assert signed['interception']['sameGeometryAndRecipients']
    assert signed['interception']['acceptedAdditionalPerEdition']==122
    return dict(**fields(row,'routeCount','samples','arrivalFirsts','patrolLegs','equalities'),
                roomShots=row['exposure']['roomShots'],directShots=122)


def local_report(load,folders,hashes,revisions):
    visits=[v for v in load('after-motion')['visits'] if v['world']==WORLD]
    searches=[v for v in load('after-chase')['runs'] if v['world']==WORLD]
    cover=next(w for w in load('after-routes')['worlds'] if w['world']==WORLD)
    assert len(visits)==64 and len(searches)==16 and cover['coverCount']==12
    assert all(not v['contacts'] for v in visits+searches)
    bits=[b64decode(rec['rays']) for rec in load('after-directions')['recordings'] if rec['Key']==WORLD]
    assert len(bits)==2
    return dict(cover=cover,visits=tools.summarise(visits),pursuits=tools.pursuit(searches),
                circuits=pier.circuits(load,revisions,hashes),arrivals=arrivals(load,revisions[0],hashes),
                encounters=pier.rooms(load,revisions,hashes),clocks=clock_report(load,folders,hashes,revisions),
                movingSight=dict(samples=sum(len(v)*2 for v in bits),visible=sum(k.bit_count() for v in bits for k in v)),
                silhouettes=pier.actor_report(load,revisions))


def clock_report(read, folders, hashes, revisions):
    result = {}
    for mode in ('gun-game','classic'):
        prefix = 'clock/' + mode + '/'
        steps = read(prefix+'steps')
        assert len(steps) == 8
        runs = []
        headings = {}
        for i, tag in enumerate(BOTH):
            for j, web in enumerate(BOTH):
                row = read(prefix + tag + '-' + web)
                assert row.pop('server') == hashes[i] and row.pop('mapRevision') == revisions[j]
                assert row.pop('sign') == sha256((folders[j] / 'wwwroot' /
                    'assets/worlds/harbor/drawdown.js').read_bytes()).hexdigest()
                assert row['probe']==dict(checkedPlayers=2,movingHuman=True,obsoleteMind=True)
                assert [t['steps'] for t in row['tests']] == steps
                assert all(t['playing'] > 0 and t['ticks'] > 0 and t['users'] > 0 for t in row['tests'])
                probes=[t.pop('headings') for t in row['tests']]
                assert headings.setdefault(tag,probes)==probes
                runs.append(row)
        assert all(row == runs[0] for row in runs)
        metrics={}
        for tag,records in headings.items():
            metrics[tag]={k:sum(item[k] for item in records) for k in records[0] if k!='maxWalkingStepDegrees'}
            metrics[tag]['maxWalkingStepDegrees']=max(item['maxWalkingStepDegrees'] for item in records)
            assert all(v>0 for k,v in metrics[tag].items() if k!='changed')
        for a,b,schedule in zip(headings['before'],headings['after'],steps,strict=True):
            assert a==b and b['changed']>0
            assert 0<b['maxWalkingStepDegrees']<=.36*max(schedule)+1e-5
        result[mode] = dict(crosses=len(runs), windows=len(runs)*len(steps), tape=digest(runs[0]),
                            publicPlayers=metrics,isolatedRespawn=runs[0]['probe'],
                            schedules=[fields(t,'steps','playing','botHits','hostHits','users','winner')
                                       for t in runs[0]['tests']])
    return result


def mobile_report(root,load):
    from shutil import copyfile
    saved={}
    for tag in BOTH:
        modes=load(tag+'-mobile')
        assert set(modes)=={'canvas','webgl'}
        rows=saved[tag]={}
        for mode,records in modes.items():
            assert [x['zoom'] for x in records]==[False,True]
            for r in records:
                key=f"{mode}-{1+int(r['zoom'])}"
                assert min(r['entryStep'],r['tugStep'])>.12
                assert r['returned']['pose']==r['entry']['pose']
                assert r['tug']['pose']['zoom']==r['entry']['pose']['zoom']==r['zoom']
                assert r['story']['pose']['zoom']!=r['magnified']['pose']['zoom']
                for name in ('entry','story','magnified','returned','tug'):
                    sample=r[name]
                    assert sample['renderer']==mode and sample['hint'] and not sample['missed']
                    assert sample['overflow']==[0,0] and not sample['scroll']
                    assert len(sample['touch'])==5 and all(min(w,h)>=44 for _,w,h in sample['touch'])
                tug=r['tug']
                assert tug['readable'] and tug['choices']==['Transfer hose','Signal tug']
                source=root/(tag+'-screens')/r['photo']
                assert sha256(source.read_bytes()).hexdigest()==r['sha256']
                row=rows[key]=dict(entry=r['entry']['frame'],tug=tug['frame'],pose=tug['pose'],
                                   stepMetres=[r['entryStep'],r['tugStep']],buttons=tug['touch'])
                if mode=='webgl':
                    image=tag+'-'+r['photo']
                    copyfile(source,root/'verified'/image)
                    row.update(photo=image,sha256=r['sha256'])
    for key,old in saved['before'].items():
        new=saved['after'][key]
        assert old['tug']==[288,69] and new['tug'][0]==288 and new['tug'][1]>old['tug'][1]
        assert old['pose']==new['pose'] and old['entry']==new['entry']
    return dict(views=saved,movements=8,cancellations=4,releases=4,returns=4,reopens=4)



PAIR_ORDERS=(BOTH,tuple(reversed(BOTH)),BOTH,tuple(reversed(BOTH)))


def benchmark(root,folders):
    # Each replay is a fresh native process, so startup order alternates.
    for pair,order in enumerate(PAIR_ORDERS):
        for tag in order:
            bot=root/(tag+'-wheeltrack/BotNavigationChecks.dll')
            tools.invoke('dotnet',bot,folders[BOTH.index(tag)],root/f'pair-{pair}-{tag}.json')


def benchmark_report(load):
    from statistics import median
    baseline={tag:load(tag+'-motion') for tag in BOTH}
    pairs=[]
    for pair,order in enumerate(PAIR_ORDERS):
        sample=dict(order=order)
        for tag in order:
            run=load(f'pair-{pair}-{tag}')
            assert run['assembly']==baseline[tag]['assembly']
            assert run['visits']==baseline[tag]['visits']
            times=run['times']
            assert len(times)==24 and [r['world'] for r in times]==[r['world'] for r in baseline[tag]['times']]
            local=next(r for r in times if r['world']==WORLD)
            sample[tag]=dict(allWallMs=round(sum(r['wallMs'] for r in times),4),allCpuMs=sum(r['cpuMs'] for r in times),
                             harborWallMs=local['wallMs'],harborCpuMs=local['cpuMs'])
        pairs.append(sample)
    medians={tag:{k:round(median(row[tag][k] for row in pairs),4) for k in pairs[0][tag]} for tag in BOTH}
    return dict(pairs=pairs,medians=medians)


def verify(root,folders):
    def load(name):
        return read(root/(name+'.json'))

    prior=read(PREVIOUS/'checks/regression.json')
    old,new=[load(tag+'-catalog') for tag in BOTH]
    hashes=[sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest() for folder in folders]
    assert hashes[0]==prior['assemblies']['after']
    assert old['versions']==new['versions']==read(PREVIOUS/'release.json')['worlds']
    revisions={k:[old['versions'][k],new['versions'][k]] for k in old['versions']}
    assert old['layout']==new['layout'] and digest(new['layout'])==prior['layout']
    for folder,row,tag in zip(folders,(old,new),BOTH):
        row['served'].update(load(tag+'-resources'))
        assert all(sha256((folder/'wwwroot'/path).read_bytes()).hexdigest()==sig
                   for path,sig in row['served'].items())
    changed_web={'client.js','yard.css','rival-motion.js'}
    assert {k for k in old['served'] if old['served'][k]!=new['served'][k]}==changed_web
    assert new['served'].keys()==old['served'].keys()
    def manifest(folder):
        public=folder/'wwwroot'
        return {p.relative_to(public).as_posix():sha256(p.read_bytes()).hexdigest()
                for p in public.rglob('*') if p.is_file()}
    left,right=map(manifest,folders)
    assert left.keys()==right.keys()
    changed=sorted(k for k in left if left[k]!=right[k])
    def assets(files):
        return {k.removesuffix('.gz').removesuffix('.br') for k in files}
    assert assets(changed)==changed_web
    assert old['meshes']==new['meshes']
    meshes=new['meshes']
    totals={k:sum(s[k] for s in meshes.values()) for k in ('faces','meshes','instances')}
    assert totals==prior['geometry']['totals']
    for sector in meshes.values():
        sector.pop('details')
    assert meshes==prior['geometry']['unchanged']
    # The shared gameplay verifier expects ledgers grouped by edition.
    baseline=dict(prior,motion={'after':prior['motion']},chase={'after':prior['chase']})
    result=goldrim.gameplay(root,load,revisions,hashes,baseline)
    assert result['sightSha256']==prior['sightSha256'] and result['openingsSha256']==prior['openingsSha256']
    result.update(assets=dict(files=len(right),changed=changed),assemblies=dict(zip(BOTH,hashes)),revisions=revisions,layout=digest(new['layout']),
                  served=dict(before=old['served'],after=new['served']),
                  geometry=dict(totals=totals,unchanged=meshes))
    paths=load('paths')
    assert len(paths)==286 and sum(r['matchingFrames'] for r in paths)==196788
    assert load('progress')['total']==98
    for name in ('walks','exit'):
        a,b=[(root/f'{tag}-{name}.txt').read_bytes() for tag in BOTH]
        assert a==b and (name!='walks' or b'22 walks, 76 stops, 9002 matching camera frames' in a)
    fixed=load('static')['sectors']
    lights=load('lighting')['worlds']
    assert len(fixed)==len(lights)==24
    assert {s['revision'] for s in fixed}==set(new['versions'].values())
    assert {s['world']:s['revision'] for s in lights}==new['versions']
    assert all(s['differences']==0 and s['candidate']==s['reference'] for s in fixed)
    assert all(h['culledPixelDifferences']==h['cachedPixelDifferences']==0 for s in lights for h in s['headings'])
    result.update(light=sum(len(r['headings']) for r in lights),static=sum(r['frames'] for r in fixed),
                  floorChecks=sum(r['floorSamples'] for r in fixed),guidedWalks=22,stops=76,guidedFrames=9002,
                  directedPaths=286,pairedFrames=196788,walkProgress=98)
    totals={k:sum(s['candidate'][k] for s in fixed) for k in ('draws','ranges','vertices')}
    result['rendering']=dict(submissions=totals,breakwater=next(s for s in fixed if s['revision']==revisions[WORLD][1]),
                             lighting=next(s for s in lights if s['world']==WORLD))
    result.update(pier.controls(load,revisions[WORLD]))
    assert all(r['waitingRoom']['profileStatus']==200 and r['waitingRoom']['roomAfterClosingExplore']=='silent'
               for r in result['audio'].values())
    result['breakwater']=local_report(load,folders,hashes,revisions[WORLD])
    (root/'verified').mkdir(exist_ok=True)
    result['mobile']=mobile_report(root,load)
    result['wire']=wire_report(load,hashes,revisions)
    result['breakwater']['entrySound']={tag:load(tag+'-silent') for tag in BOTH}
    for tag,rows in result['breakwater']['entrySound'].items():
        assert [(item['bed'],item['steps']) for item in rows]==[(False,False),(True,False),(False,True),(True,True)]
        for item in rows:
            assert item['context']==(item['bed'] or item['steps'])
            assert (item['ambient']>0)==item['bed'] and item['requestMs']>=0
    result['rendering']['alternating']=benchmark_report(load)
    result['rendering']['nativeTiming']={}
    for tag in BOTH:
        rows=load(tag+'-motion')['times']
        assert len(rows)==24 and {r['world'] for r in rows}==set(revisions)
        assert all(r['wallMs']>0 and r['cpuMs']>=0 for r in rows)
        result['rendering']['nativeTiming'][tag]=dict(
            breakwater=next(r for r in rows if r['world']==WORLD),
            allWallMs=round(sum(r['wallMs'] for r in rows),4),allCpuMs=sum(r['cpuMs'] for r in rows))
    save(root/'verified/regression.json',result)
    print('Passed',result['moving'],result['breakwater']['silhouettes'])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('before','after','scratch'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--old',default='http://127.0.0.1:5081')
    parser.add_argument('--new',default='http://127.0.0.1:7304')
    parser.add_argument('--suite',choices=('all','native','benchmark','browser','verify'),default='all')
    args=parser.parse_args()
    root=args.scratch.resolve()
    root.mkdir(parents=True,exist_ok=True)
    folders=[args.before.resolve(),args.after.resolve()]
    if args.suite in ('all','native'):
        for i in range(2):
            captures(root,folders,i)
    if args.suite in ('all','benchmark'):
        benchmark(root,folders)
    if args.suite in ('all','browser'):
        for tag,folder,url in zip(BOTH,folders,[args.old,args.new]):
            resources(root,folder,tag,url)
            pier.browser(root,folder,tag,url)
            mobile(root,tag,url)
            silent_entry(root,tag,url)
        tools.run('frontline_static_check',args.new,args.old,root/'static.json')
        tools.run('frontline_lighting_check',args.new,'--output',root/'lighting.json')
    if args.suite in ('all','verify'):
        verify(root,folders)
