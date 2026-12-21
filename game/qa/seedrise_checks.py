"""Check 24 unchanged combat environments and the published Kiln walk for Seedrise."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.request import urlopen

from bowline_checks import BOTH, digest, fields, tools, sync_playwright
from brineglass_checks import GEOMETRY

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'verification/arda-worlds/pinroll'
WORLD = 'seoul'
GEOMETRY = GEOMETRY.replace('harbor', WORLD)


def read(path):
    return json.loads(path.read_bytes())


def save(path, data):
    path.write_bytes((json.dumps(data, indent=2, ensure_ascii=False)+'\n').encode())


def arena_shapes(root, package, tag, url):
    def get(route):
        with urlopen(url+'/'+route,timeout=12) as response:
            return response.read()

    catalog = json.loads(get('api/worlds'))['worlds']
    assert len(catalog)==24 and json.loads(get('health'))['status']=='ok'
    paths = ('client.js','yard.css','assets/worlds/seoul/seed-trays.js','assets/frontline-art.js',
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
    print(tag, len(meshes), 'combat scenes', meshes[WORLD]['faces'], 'Glaze Circuit faces')


def room_clocks(root, folders):
    # Compare assemblies and assets separately at eight fixed schedules per mode.
    import reedwax_rooms as gun
    import sealcut_rooms as classic
    labels = BOTH
    publications = dict(zip(labels, folders, strict=True))
    for mode, native in [('gun-game', gun.NATIVE.replace('gyumri',WORLD).replace('coalclay-qa','glaze-qa').replace('thread-sign.js','seed-trays.js')),
                         ('classic', classic.NATIVE.replace('tokyo',WORLD).replace('shelter.js','seed-trays.js')
                                                .replace('coil-qa','glaze-qa'))]:
        directory = root / 'clock' / mode
        directory.mkdir(parents=True,exist_ok=True)
        source = directory / 'rooms.cs'
        source.write_text(native, encoding='utf8', newline='\n')
        intervals = directory / 'steps.json'
        intervals.write_text(json.dumps([[35],[40],[45],[50],[55],[37,38],gun.STEPS[-3],gun.STEPS[-1]]),
                             encoding='utf8')
        def replay(label):
            binary = gun.build(directory / label, publications[label], [source])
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
        for i, tag in enumerate(BOTH):
            for j, web in enumerate(BOTH):
                row = read(prefix + tag + '-' + web)
                assert row.pop('server') == hashes[i] and row.pop('mapRevision') == revisions[j]
                assert row.pop('sign') == sha256((folders[j] / 'wwwroot' /
                    'assets/worlds/seoul/seed-trays.js').read_bytes()).hexdigest()
                assert [t['steps'] for t in row['tests']] == steps
                assert all(t['playing'] > 0 and t['ticks'] > 0 and t['users'] > 0 for t in row['tests'])
                runs.append(row)
        assert all(row == runs[0] for row in runs)
        result[mode] = dict(crosses=len(runs), windows=len(runs)*len(steps), tape=digest(runs[0]),
                            schedules=[fields(t,'steps','playing','botHits','hostHits','users','winner')
                                       for t in runs[0]['tests']])
    return result


def native(root, folders, i):
    tag = BOTH[i]
    tools.native(root, folders[0], folders[i], tag)
    tools.invoke('node', HERE / 'guided_walk_exit_check.mjs', output=root / (tag + '-exit.txt'))


def glaze(root, folders, i):
    tag, package = BOTH[i], folders[i]
    bot = root / (tag+'-bot/BotNavigationChecks.dll')
    assert (bot.parent/'PrismYard.Server.dll').read_bytes()==(package/'PrismYard.Server.dll').read_bytes()
    receipt = root/(tag+'-return.json')
    tools.invoke('dotnet',bot,'--glaze-return',package,receipt)
    tools.invoke(sys.executable,'-B',HERE/'GlazeArrivals/run.py',tag,package,root/'arrivals',
                 ('Pinroll','Seedrise')[i],'--return-control',receipt)
    tools.invoke('dotnet',bot,'--glaze-encounters',package,root/(tag+'-rooms.json'))
    if i:
        for key, name in [('room','damage'),('west','west-damage')]:
            tools.invoke('dotnet',bot,'--glaze-'+key+'-damage',*folders,root/(name+'.json'))


def browser(root, folders, i, url):
    prefix = str(root/BOTH[i])
    arena_shapes(root,folders[i],BOTH[i],url)
    tools.run('frontline_audio_check',url,'--output',prefix+'-audio.json')
    tools.run('station_walk_check',url,'--world',WORLD,'--channel','chrome','--evidence',prefix+'-walk')
    tools.run('ferry_banks_check',url,prefix+'-panels','--world',WORLD)


def controls(load, revisions):
    audio, walks, panels = {}, {}, {}
    manual = {}
    for i,tag in enumerate(BOTH):
        a = audio[tag] = load(tag+'-audio')
        assert a['defaults']==dict(bed=False,steps=False) and a['persisted'] and a['mutedMixStops']
        assert a['turnWithoutFootsteps'] and a['stepsOnlyHasNoBedSources'] and not a['pageErrors']
        assert a['hiddenOnNavigation']==dict(hidden=True,nodes=0,sources=0,footsteps=0)
        for path, input_type in [('walk','keyboard'),('portrait/walk','touch')]:
            steps = load(tag+'-walk/'+path)
            assert steps['world']==WORLD and steps['input']==input_type and not steps['browserErrors']
            assert steps['stops']==['Paper hall','Moon-jar studio','Drying rack','Kiln courtyard']
            assert all(steps[k] for k in ('reloadedCompleted','resumedFromFirstStop',
                                          'hiddenAndReopened','replayed','restoredLegacyYerevanCheckpoint'))
            assert len(steps.pop('feet'))==4
            assert walks.setdefault(input_type,steps)==steps
        for key in ('seed-tray','sorting-belt'):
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


def circuits(load, revisions, hashes):
    reports=[load(tag+'-return') for tag in BOTH]
    for i,tag in enumerate(BOTH):
        r=reports[i]
        assert r==load('arrivals/sealed/'+tag+'-glaze-returns')
        assert r.pop('revision')==revisions[i] and r.pop('serverSha256')==hashes[i]
        assert r['world']==WORLD and r['tickRate']==60
    assert reports[0]==reports[1]
    trips=r['trips']
    assert len(trips)==4 and {(x['team'],x['crouch']) for x in trips}=={
        (side,stance) for side in ('cyan','amber') for stance in (False,True)}
    summary={k:sum(len(t[k]) for t in trips) for k in
             ('rooms','routes','crossings','sight','views','kilnViews','visits','replans')}
    assert summary==dict(rooms=16,routes=112,crossings=16,sight=40,views=16,kilnViews=48,visits=20,replans=2)
    poses=[v for t in trips for v in t['views']]+[v['step'] for t in trips for v in t['kilnViews']]
    maximum=max([p['returnError'] for p in poses]+[t['spawnError'] for t in trips])
    assert maximum<=.002 and all(len(t['replans'])==int(t['crouch']) for t in trips)
    assert all(sum(n['blocked'] for n in t['nodes'])==int(t['crouch']) for t in r['studioTurns'])
    turns=[turn for b in r['bots'] for turn in b['turns']]
    assert len(turns)==36 and all(v['plans']==1 for v in turns)
    return dict(**summary,maxReturnErrorM=maximum,botTurns=len(turns),sha256=digest(r),
                retry=[dict(team=t['team'],**t['replans'][0]) for t in trips if t['replans']])


def combat(load, revisions, hashes):
    samples={}
    for label,shots in [('damage',124696),('west-damage',129056)]:
        data=load(label)
        assert data['comparison']['passed'] and not data['comparison']['newDamage']
        for i,tag in enumerate(BOTH):
            stage=data[tag]
            assert stage.pop('mapRevision')==revisions[i] and stage.pop('serverSha256')==hashes[i]
            assert stage['acceptedShots']==shots and not any(s['damagingShots'] for s in stage['fixtures'])
        assert data['before']==data['after']
        samples[label]=dict(shots=shots,sha256=digest(stage),newDamage=data['comparison']['newDamage'])
    comparison=load('arrivals/sealed/comparison')
    for i,p in enumerate(comparison['publications']):
        assert p['world']==WORLD and p['mapRevision']==revisions[i] and p['serverSha256']==hashes[i]
        assert load('arrivals/sealed/'+BOTH[i]+'-glaze')['equalities']==comparison['equalities']
    assert comparison['routeCount']==32 and comparison['samples']==29394
    assert comparison['arrivalFirsts']['races']==128
    assert comparison['parkedAmber2']['reachedByC1AimingAtA6']==[[29,38]]
    shots=comparison['exposure']['roomShots']
    assert sum(r['accepted'] for r in shots.values())==7808 and shots['occupied']['interception']==20
    return dict(static=samples,shots=shots,**fields(comparison,'routeCount','samples','arrivalFirsts',
                'equalities','parkedAmber2'))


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
            assert row['snapshots'] and row['deviceUsers'] and row['botToBotImpacts']
        results[tag]=[fields(row,'mode','sample','elapsedSeconds','snapshots','deviceUsers','botToBotImpacts')
                      for row in rows]
    return results


def verify(root, folders):
    def load(name):
        return read(root/(name+'.json'))

    prior = read(tools.REFERENCE)
    baseline = read(PREVIOUS/'checks/regression.json')
    hashes = [sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest() for folder in folders]
    old,new = (load(tag+'-catalog') for tag in BOTH)
    assert hashes[0]==baseline['assemblies']['after']
    assert old['versions']==read(PREVIOUS/'release.json')['worlds']
    assert old['layout']==new['layout']==prior['servedLayouts']
    for folder,row in zip(folders,(old,new),strict=True):
        for path,value in row['served'].items():
            assert sha256((folder/'wwwroot'/path).read_bytes()).hexdigest()==value, path
    revisions={k:[old['versions'][k],new['versions'][k]]for k in old['versions']}
    assert [k for k,(a,b) in revisions.items() if a!=b]==[WORLD]
    assert old['meshes']==new['meshes']
    meshes=new['meshes']
    details=meshes[WORLD]['details']
    for v in meshes.values():
        v.pop('details')
    assert meshes=={**baseline['geometry']['unchanged'],'rio-de-janeiro':baseline['geometry']['after']}
    totals={k:sum(s[k] for s in meshes.values()) for k in ('faces','meshes','instances')}
    assert totals==baseline['geometry']['totals']
    result,nav=tools.gameplay(load,root,hashes,revisions,prior)
    for k,v in result.items():
        if k=='quay':
            assert all(part==baseline[k][key] for key,part in v.items())
        else:
            assert v==baseline[k], k
    for phase in BOTH:
        assert nav[phase][WORLD]['reachableCover']
    result.update(assemblies=dict(zip(BOTH,hashes)),revisions=revisions,layout=digest(new['layout']),
                  served=dict(before=old['served'],after=new['served']),
                  geometry=dict(totals=totals,unchanged=meshes,glazeParts=details))
    paths=load('paths')
    assert len(paths)==286 and sum(p['matchingFrames']for p in paths)==196788
    assert (root/'before-exit.txt').read_bytes()==(root/'after-exit.txt').read_bytes()
    a,b=[(root/(tag+'-walks.txt')).read_bytes() for tag in BOTH]
    assert a==b and '22 walks, 76 stops, 9002 matching camera frames' in a.decode('utf-8-sig')
    assert tools.modules(*folders)==prior['walkModulesSha256']
    assert digest(load('progress'))==prior['progressSha256'] and load('progress')['total']==98
    fixed=load('static')['sectors']
    lights=load('lighting')['worlds']
    assert len(lights)==len(fixed)==24 and not any(r['differences']for r in fixed)
    assert {r['world']:r['revision'] for r in lights}==new['versions']
    assert {r['revision']for r in fixed}==set(new['versions'].values())
    assert all(h['culledPixelDifferences']==h['cachedPixelDifferences']==0
               for r in lights for h in r['headings'])
    result['rendering']={r['world']:dict(lighting=r,static=next(
        v for v in fixed if v['revision']==r['revision'])) for r in lights}
    result.update(guidedWalks=22,stops=76,guidedFrames=9002,walkProgress=98,
                  directedPaths=len(paths),pairedFrames=196788,staticFrames=sum(r['frames']for r in fixed),
                  floorChecks=sum(r['floorSamples']for r in fixed),lightingHeadings=sum(len(r['headings'])for r in lights))
    result.update(controls(load,revisions[WORLD]))
    visits=[v for v in load('after-motion')['visits']if v['world']==WORLD]
    moving=[v for v in load('after-chase')['runs']if v['world']==WORLD]
    cover=next(w for w in load('after-routes')['worlds'] if w['world']==WORLD)
    assert len(visits)==96 and len(moving)==16 and cover['coverCount']==11
    result['glaze']=dict(cover=cover,visits=tools.summarise(visits),pursuits=tools.pursuit(moving),
                         circuits=circuits(load,revisions[WORLD],hashes),
                         combat=combat(load,revisions[WORLD],hashes),
                         movingSight={k:v for k,v in prior['movingSight']['byLane'].items()if k.startswith(WORLD+'/')},
                         encounters=rooms(load,revisions[WORLD],hashes),
                         clocks=clock_report(load,folders,hashes,revisions[WORLD]))
    out=root/'verified'
    out.mkdir(exist_ok=True)
    save(out/'regression.json',result)
    print('Passed',totals,result['motion'],result['glaze']['visits'])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before',type=Path)
    parser.add_argument('after',type=Path)
    parser.add_argument('scratch',type=Path)
    parser.add_argument('--old',default='http://127.0.0.1:5081')
    parser.add_argument('--new',default='http://127.0.0.1:7288')
    parser.add_argument('--suite',choices=('all','native','glaze','browser','verify'),default='all')
    args=parser.parse_args()
    root=args.scratch.resolve()
    root.mkdir(exist_ok=True,parents=True)
    folders=[args.before.resolve(),args.after.resolve()]
    urls=[args.old.rstrip('/'),args.new.rstrip('/')]
    for i in range(2):
        if args.suite in ('native','all'):
            native(root,folders,i)
        if args.suite in ('glaze','all'):
            glaze(root,folders,i)
        if args.suite in ('browser','all'):
            browser(root,folders,i,urls[i])
    if args.suite in ('browser','all'):
        tools.run('frontline_static_check',urls[1],urls[0],root/'static.json')
        tools.run('frontline_lighting_check',urls[1],'--output',root/'lighting.json')
    if args.suite in ('verify','all'):
        verify(root,folders)
