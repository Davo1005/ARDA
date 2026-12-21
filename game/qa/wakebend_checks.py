"""Compare Claylight and Wakebend in all 24 worlds, including Breakwater's two ramp approaches."""
import argparse
from base64 import b64decode
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.request import urlopen

from bowline_checks import BOTH, digest, fields, tools, sync_playwright
from brineglass_checks import GEOMETRY
import goldrim_checks as goldrim
from giltbarb_checks import view
from raincurl_checks import read, save
from seedrise_checks import native

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'verification/arda-worlds/claylight'
WORLD = 'harbor'
EDITIONS = ('Claylight', 'Wakebend')


def arena_shapes(root, package, tag, url):
    def get(route):
        with urlopen(url+'/'+route,timeout=12) as response:
            return response.read()

    catalog = json.loads(get('api/worlds'))['worlds']
    assert len(catalog)==24 and json.loads(get('health'))['status']=='ok'
    paths = ('client.js','depot-renderer.js','frontline-tour.js','yard.css','assets/worlds/harbor/fenders.js','assets/worlds/harbor/drawdown.js','assets/frontline-art.js',
             'assets/frontlines.json','arena.js','world-renderer.js')
    hashes = {}
    for path in paths:
        raw = get(path)
        assert raw==(package/'wwwroot'/path).read_bytes(), path
        hashes[path] = sha256(raw).hexdigest()
    layouts, meshes = {}, {}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page = browser.new_page()
        page.goto(url+'/health')
        for entry in catalog:
            world = entry['key']
            scene = page.evaluate(GEOMETRY, world)
            layout = json.loads(get('api/arena?world='+world))
            assert scene.pop('revision') == entry['mapRevision'] == layout.pop('mapRevision')
            layouts[world] = digest(layout)
            meshes[world] = scene
    versions = {c['key']:c['mapRevision'] for c in catalog}
    save(root/(tag+'-catalog.json'), dict(versions=versions,layout=layouts,served=hashes,meshes=meshes))
    print(tag, len(meshes), 'combat scenes', meshes[WORLD]['faces'], 'Breakwater faces')


CAMERAS="""async stations=>{
    const {SoloCamera}=await import('/solo-camera.js');
    const map=await (await fetch('/api/arena?world=harbor')).json();
    await view.setArena(map);
    const result={revision:map.mapRevision};
    for(const {name,pose:{x,z},yaw} of stations){
        const walker=new SoloCamera(map,{x,z,yaw}), y=walker.y;
        walker.setKey('KeyW',true);
        for(let n=0;n<10;n++)walker.step(1/60);
        const distance=Math.hypot(walker.x-x,walker.z-z);
        if(Math.abs(distance-1)>.0001)throw Error(name+' blocked '+distance);
        result[name]={x,y,z,yaw,distance,actor:{x:walker.x,z:walker.z}};
    }
    return result;
}"""


def actors(root, tag, url):
    result = {}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as chrome:
        page=chrome.new_page()
        page.goto(url+'/health')
        page.evaluate(view.OPEN)
        page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
        trip=read(root/(tag+'-return.json'))['trips'][0]
        stops=trip['views']
        scene=page.evaluate(CAMERAS,stops)
        result['revision']=scene['revision']
        samples=result['samples']={}
        for i,key in enumerate(v['name'] for v in stops):
            pose=scene[key]
            for side in ('cyan','amber'):
                camera=dict(id='observer',y=pose['y'],crouching=i%2==1,**fields(pose,'x','z','yaw'))
                config=dict(camera=camera,targets=[dict(**pose['actor'],crouching=c) for c in (False,True)],
                            targetTeam=side,model='fitter',slot=18)
                for zoom in (1,2):
                    page.evaluate('''z=>{view.exploreMagnified=z===2;view.depot.stillReady=false;
                                       view.depot.lastView=null;view.movement.reset()}''',zoom)
                    masks=page.evaluate(view.DEPTH.replace('337.5,',f'{337.5*zoom},'),config)['samples']
                    colour=[page.evaluate(goldrim.COLOUR,dict(config,low=low)) for low in (False,True)]
                    samples[f'{key}-{side}-{zoom}']=dict(config=config,distance=pose['distance'],masks=masks,colour=colour)
        save(root/(tag+'-actors.json'),result)
        print(tag,len(samples),'Breakwater views')


def captures(root,folders,i):
    native(root,folders,i)
    tag=BOTH[i]
    bot=root/(tag+'-bot/BotNavigationChecks.dll')
    receipt=root/(tag+'-return.json')
    tools.invoke('dotnet',bot,'--breakwater-return',folders[i],receipt)
    tools.invoke('dotnet',bot,'--breakwater-sight',folders[i],root/(tag+'-sight.json'))
    tools.invoke(sys.executable,'-B',HERE/'BreakwaterArrivals/run.py',tag,folders[i],root/'arrivals',
                 EDITIONS[i],'--return-control',receipt)
    tools.invoke('dotnet',bot,'--breakwater-encounters',folders[i],root/(tag+'-rooms.json'))
    if i:
        tools.invoke('dotnet',bot,'--breakwater-room-damage',*folders,root/'damage.json')
        room_clocks(root,folders)


def browser(root,package,tag,url):
    prefix=str(root/tag)
    arena_shapes(root,package,tag,url)
    actors(root,tag,url)
    tools.run('frontline_audio_check',url,'--output',prefix+'-audio.json','--waiting-room')
    tools.run('station_walk_check',url,'--world',WORLD,'--channel','chrome','--evidence',prefix+'-walk')
    tools.run('ferry_banks_check',url,prefix+'-panels','--world',WORLD)


def controls(load, revisions):
    audio, walks, panels = {}, {}, {}
    manual = {}
    for i,tag in enumerate(BOTH):
        a = audio[tag] = load(tag+'-audio')
        assert a['defaults']==dict(bed=False,steps=False) and a['persisted'] and a['mutedMixStops']
        assert a['turnWithoutFootsteps'] and a['stepsOnlyHasNoBedSources'] and not a['pageErrors']
        assert a['waitingRoom']['roomAfterClosingExplore']=='silent'
        assert a['hiddenOnNavigation']==dict(hidden=True,nodes=0,sources=0,footsteps=0)
        for path, input_type in [('walk','keyboard'),('portrait/walk','touch')]:
            steps = load(tag+'-walk/'+path)
            assert steps['world']==WORLD and steps['input']==input_type and not steps['browserErrors']
            assert steps['stops']==['Torn net','North gangway','Tide staff']
            assert all(steps[k] for k in ('resumedFromJournal','reloadedCompleted','resumedFromFirstStop',
                                          'hiddenAndReopened','replayed','restoredLegacyYerevanCheckpoint'))
            assert len(steps.pop('feet'))==3
            assert walks.setdefault(input_type,steps)==steps
        for key in ('transfer-hose','battery-feed'):
            records = load(tag+'-panels/'+key)
            assert sorted(r['width'] for r in records)==[320,1120]
            for row in records:
                assert row.pop('revision')==revisions[i] and row['world']==WORLD
                assert not row['pageErrors'] and row['scenicReturn']
                assert row['directOutpostReturn'] and row['directTourExit']
                assert abs(row['travel']['metres']-1)<1e-6
                # A timed step can end on different frames. The panel driver checks the
                # exact return against each player's own pose before opening the detail.
                name, = [k for k in row if k.startswith('restoredMoved')]
                manual.setdefault(tag,{}).setdefault(key,[]).append(dict(width=row['width'],**row[name]))
                row[name]=fields(row[name],'yaw','crouch','zoom','y')
            assert panels.setdefault(key,records)==records
    # Keep the pose and travel receipts without pointers to ephemeral browser screenshots.
    return dict(audio=audio,walks=walks,manual=manual,panels={k:[fields(r,'width','touch','destination','travel',
                'viewpoint','scenicReturn','directOutpostReturn','directTourExit','postcard') for r in v]
                for k,v in panels.items()})


def actor_report(load,revs):
    previous,current=[load(tag+'-actors') for tag in BOTH]
    assert [p['revision'] for p in (previous,current)]==revs
    a,b=previous['samples'],current['samples']
    assert len(a)==len(b)==12 and a.keys()==b.keys()
    assert {r['config']['targetTeam'] for r in b.values()}=={'amber','cyan'}
    counts=Counter()
    for key,row in b.items():
        assert a[key]==row, key
        assert len(row['masks'])==6
        for mask in row['masks']:
            assert mask['visible']==mask['silhouette']>0 and mask['visibleHash']==mask['fullHash']
            counts['masks']+=1
        assert len(row['colour'])==2
        for stance in row['colour']:
            for mode in ('WebGL','Canvas'):
                empty,occupied=stance['frames'][mode]
                assert empty!=occupied
                counts[mode]+=1
    return dict(views=len(b),sha256=digest(b),**counts)


def rooms(load, revisions, hashes):
    results={}
    for i,tag in enumerate(BOTH):
        d=load(tag+'-rooms')
        rows=d['observations']
        assert d['serverSha256']==hashes[i]
        assert len(rows)==4 and {(r['mode'],r['sample'])for r in rows}=={
            (mode,n) for mode in ('classic','gun-game')for n in (1,2)}
        for row in rows:
            assert row['MapRevision']==revisions[i] and row['Key']==WORLD
            assert row['elapsedSeconds']>=90 and row['snapshots'] and row['deviceUsers'] and row['botToBotImpacts']
        results[tag]=[fields(row,'mode','sample','elapsedSeconds','snapshots','deviceUsers','botToBotImpacts')
                      for row in rows]
    return results


def room_clocks(root, folders):
    # Compare assemblies and assets separately at eight fixed schedules per mode.
    import reedwax_rooms as gun
    import sealcut_rooms as classic
    labels = BOTH
    publications = dict(zip(labels, folders, strict=True))
    for mode, native in [('gun-game', gun.NATIVE.replace('gyumri',WORLD).replace('coalclay-qa','breakwater-qa').replace('thread-sign.js','drawdown.js')),
                         ('classic', classic.NATIVE.replace('tokyo',WORLD).replace('shelter.js','drawdown.js')
                                                .replace('coil-qa','breakwater-qa'))]:
        directory = root / 'clock' / mode
        directory.mkdir(parents=True,exist_ok=True)
        source = directory / 'rooms.cs'
        native = (native.replace('    var ids =', '    var headings = new WakebendHeadings(room);\n    var ids =')
                       .replace('room.Tick();','room.Tick();\n        headings.Sample(timer.Elapsed, ms, players, host);')
                       .replace('var result = new {','var result = new { probe = WakebendHeadings.MovingRespawn(world),')
                       .replace('steps, ticks, playing,','headings = headings.Summary(), steps, ticks, playing,'))
        source.write_text(native, encoding='utf8', newline='\n')
        intervals = directory / 'steps.json'
        intervals.write_text(json.dumps([[35],[40],[45],[50],[55],[37,38],gun.STEPS[-3],gun.STEPS[-1]]),
                             encoding='utf8')
        def replay(label):
            binary = gun.build(directory / label, publications[label], [source, HERE/'wakebend_checks_heading.cs'])
            for web, package in publications.items():
                out = directory / (label + '-' + web + '.json')
                tools.invoke('dotnet',binary,package,intervals,out)
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(replay,labels))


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
            assert a['changed']==0<b['changed']
            assert 0<b['maxWalkingStepDegrees']<=.36*max(schedule)+1e-5
            assert b['maxWalkingStepDegrees']<a['maxWalkingStepDegrees']
            assert all(a[k]==b[k] for k in a if k not in ('changed','maxWalkingStepDegrees'))
        result[mode] = dict(crosses=len(runs), windows=len(runs)*len(steps), tape=digest(runs[0]),
                            publicPlayers=metrics,isolatedRespawn=runs[0]['probe'],
                            schedules=[fields(t,'steps','playing','botHits','hostHits','users','winner')
                                       for t in runs[0]['tests']])
    return result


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


def circuits(load,revisions,hashes):
    def paired(rows,label='revision'):
        assert [r.pop(label) for r in rows]==revisions
        assert [r.pop('serverSha256') for r in rows]==hashes
        assert rows[0]==rows[1]
        return rows[1]

    trace,rays=(paired([load(tag+'-'+name) for tag in BOTH]) for name in ('return','sight'))
    assert trace['world']==rays['world']==WORLD and trace['tickRate']==rays['tickRate']==60
    trips=trace['trips']
    assert {(t['team'],t['crouch']) for t in trips}=={(s,c) for s in ('cyan','amber') for c in (False,True)}
    assert len(trips)==4 and len(trace['bots'])==2 and all(len(t['turns'])==21 for t in trace['bots'])
    assert len(rays['motion'])==len(rays['shelters'])==8
    assert all(len(t['routes'])==30 and len(t['crossings'])==4 and len(t['sight'])==12
               and not t['replans'] and len(t['rooms'])==2 for t in trips)
    damage=load('damage')
    assert damage['comparison']['passed'] and damage['world']==WORLD and len(damage['aims'])==109
    shots=paired([damage[tag] for tag in BOTH],'mapRevision')
    assert shots['acceptedShots']==120336
    return dict(sha256=digest(trace),crossings=16,routes=120,rooms=8,sight=48,botLegs=42,
                maxSpawnErrorM=max(t['spawnError'] for t in trips),shelterWalks=8,motionPairs=8,
                sightSha256=digest(rays),shots=shots['acceptedShots'],
                damagingShots=sum(f['damagingShots'] for f in shots['fixtures']),damageSha256=digest(shots))


def local_report(load,folders,hashes,revisions):
    visits=[v for v in load('after-motion')['visits'] if v['world']==WORLD]
    searches=[v for v in load('after-chase')['runs'] if v['world']==WORLD]
    cover=next(w for w in load('after-routes')['worlds'] if w['world']==WORLD)
    assert len(visits)==64 and len(searches)==16 and cover['coverCount']==12
    assert all(not v['contacts'] for v in visits+searches)
    bits=[b64decode(rec['rays']) for rec in load('after-directions')['recordings'] if rec['Key']==WORLD]
    assert len(bits)==2
    return dict(cover=cover,visits=tools.summarise(visits),pursuits=tools.pursuit(searches),
                circuits=circuits(load,revisions,hashes),arrivals=arrivals(load,revisions[0],hashes),
                encounters=rooms(load,revisions,hashes),clocks=clock_report(load,folders,hashes,revisions),
                movingSight=dict(samples=sum(len(v)*2 for v in bits),visible=sum(k.bit_count() for v in bits for k in v)),
                silhouettes=actor_report(load,revisions))


def verify(root,folders):
    def load(name):
        return read(root/(name+'.json'))

    prior=read(PREVIOUS/'checks/regression.json')
    old,new=[load(tag+'-catalog') for tag in BOTH]
    hashes=[sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest() for folder in folders]
    assert hashes[0]==prior['assemblies']['after']
    assert old['versions']==read(PREVIOUS/'release.json')['worlds']
    revisions={k:[old['versions'][k],new['versions'][k]] for k in old['versions']}
    assert old['layout']==new['layout'] and digest(new['layout'])==prior['layout']
    for folder,row in zip(folders,(old,new)):
        assert all(sha256((folder/'wwwroot'/path).read_bytes()).hexdigest()==sig
                   for path,sig in row['served'].items())
    assert old==new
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
    result.update(assemblies=dict(zip(BOTH,hashes)),revisions=revisions,layout=digest(new['layout']),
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
    result['rendering']['nativeTiming']={}
    for tag in BOTH:
        rows=load(tag+'-motion')['times']
        assert len(rows)==24 and {r['world'] for r in rows}==set(revisions)
        assert all(r['wallMs']>0 and r['cpuMs']>=0 for r in rows)
        result['rendering']['nativeTiming'][tag]=dict(
            breakwater=next(r for r in rows if r['world']==WORLD),
            allWallMs=round(sum(r['wallMs'] for r in rows),4),allCpuMs=sum(r['cpuMs'] for r in rows))
    result.update(controls(load,revisions[WORLD]))
    result['breakwater']=local_report(load,folders,hashes,revisions[WORLD])
    (root/'verified').mkdir(exist_ok=True)
    save(root/'verified/regression.json',result)
    print('Passed',result['moving'],result['breakwater']['silhouettes'])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('before','after','scratch'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--old',default='http://127.0.0.1:5081')
    parser.add_argument('--new',default='http://127.0.0.1:7299')
    parser.add_argument('--suite',choices=('all','native','browser','verify'),default='all')
    args=parser.parse_args()
    root=args.scratch.resolve()
    root.mkdir(parents=True,exist_ok=True)
    folders=[args.before.resolve(),args.after.resolve()]
    if args.suite in ('all','native'):
        for i in range(2):
            captures(root,folders,i)
    if args.suite in ('all','browser'):
        for tag,folder,url in zip(BOTH,folders,[args.old,args.new]):
            browser(root,folder,tag,url)
        tools.run('frontline_static_check',args.new,args.old,root/'static.json')
        tools.run('frontline_lighting_check',args.new,'--output',root/'lighting.json')
    if args.suite in ('all','verify'):
        verify(root,folders)
