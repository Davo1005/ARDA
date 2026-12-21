"""Compare the Coil Market receipt, crew silhouettes and 24-world routes."""
import argparse
import gzip
from base64 import b64decode
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import math
from pathlib import Path
import sys
from urllib.request import urlopen

from bowline_checks import BOTH, digest, fields, tools, sync_playwright
from brineglass_checks import GEOMETRY
from pinroll_checks import view
from quilltip_checks import locker
from seedrise_checks import native

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'verification/arda-worlds/quaymark'
WORLD = 'tokyo'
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
    paths = ('client.js','depot-renderer.js','assets/worlds/seoul/seed-trays.js','frontline-tour.js','assets/worlds/tokyo/waxwing.js','assets/frontline-art.js',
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
    print(tag, len(meshes), 'combat scenes', meshes[WORLD]['faces'], 'Coil Market faces')


def room_clocks(root, folders):
    # Compare assemblies and assets separately at eight fixed schedules per mode.
    import reedwax_rooms as gun
    import sealcut_rooms as classic
    labels = BOTH
    publications = dict(zip(labels, folders, strict=True))
    for mode, native in [('gun-game', gun.NATIVE.replace('gyumri',WORLD).replace('coalclay-qa','raincurl-qa').replace('thread-sign.js','waxwing.js')),
                         ('classic', classic.NATIVE.replace('tokyo',WORLD).replace('shelter.js','waxwing.js')
                                                .replace('coil-qa','raincurl-qa'))]:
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
                    'assets/worlds/tokyo/waxwing.js').read_bytes()).hexdigest()
                assert [t['steps'] for t in row['tests']] == steps
                assert all(t['playing'] > 0 and t['ticks'] > 0 and t['users'] > 0 for t in row['tests'])
                runs.append(row)
        assert all(row == runs[0] for row in runs)
        result[mode] = dict(crosses=len(runs), windows=len(runs)*len(steps), tape=digest(runs[0]),
                            schedules=[fields(t,'steps','playing','botHits','hostHits','users','winner')
                                       for t in runs[0]['tests']])
    return result


PAPER="""async()=>{
  const {handDelivery}=await import('/assets/worlds/tokyo/waxwing.js');
  const camera={x:.125,y:0,z:-18.5,yaw:Math.PI};
  const data=[], stable=[], moments={}, count=[];
  const draw=(stage,elapsed,active=false,pose=camera,still=false)=>
      handDelivery(pose,1.6,{active,player:{waxwing:{stage,elapsed,still}}});
  const hash=async obj=>{
    const bytes=new TextEncoder().encode(JSON.stringify(obj));
    const raw=await crypto.subtle.digest('SHA-256',bytes);
    return Array.from(new Uint8Array(raw),b=>b.toString(16).padStart(2,'0')).join('');
  };
  let minX=Infinity,maxX=-Infinity,minY=Infinity,maxY=-Infinity,minZ=Infinity,maxZ=-Infinity;
  for(let ms=0;ms<=2100;ms++){
    if(draw('send',ms,true)||draw('send',ms,false,{...camera,z:-21.186}))
      throw Error('Visible outside inspection at '+ms);
    const faces=draw('send',ms),other=[];
    let strokes=0;
    for(const f of faces){
      if(f.points.length<3||f.opacity!==1||f.points.some(p=>!p.every(Number.isFinite)))
        throw Error('Invalid printed face');
      const [x,y,z]=f.points[0];
      const depth=(y-1.108)*Math.sin(.082)+(z+21.171)*Math.cos(.082);
      const ink=ms>=1100 && String(f.color)==='32,44,59' && Math.abs(depth-.006)<1e-7;
      if(!ink){other.push(f);continue;}
      strokes++;
      for(const [u,v,w] of f.points){
        minX=Math.min(minX,u);maxX=Math.max(maxX,u);minY=Math.min(minY,v);
        maxY=Math.max(maxY,v);minZ=Math.min(minZ,w);maxZ=Math.max(maxZ,w);
      }
    }
    data.push(await hash(faces));
    stable.push(await hash(other));
    count.push(strokes);
    if([0,230,740,1060,1100,1500,1700,2020,2100].includes(ms))moments[ms]={faces:faces.length,strokes};
  }
  const receipt=await hash(draw('receipt',0));
  if(receipt!==data[2020]||receipt!==data[2100]||receipt!==await hash(draw('send',0,false,camera,true))
      ||data[0]!==await hash(draw('offer',2100)))throw Error('Different hold or replay');
  return {start:0,end:2100,frames:data,stable:await hash(stable),moments,count,
          bounds:[[minX,maxX],[minY,maxY],[minZ,maxZ]]};
}"""


CAMERAS="""async world=>{
    const {SoloCamera}=await import('/solo-camera.js');
    window.cornerEye=(await import('/movement-stance.js')).eyeHeight;
    const map=await (await fetch('/api/arena?world='+world)).json();
    await view.setArena(map);
    const result={};
    const hand={x:.125,z:-18.5,yaw:Math.PI};
    const poses={hand,receipt:hand,offer:hand,gate:{x:-3.51,z:-17.829,yaw:Math.atan2(-.49,2.829)},
      sorter:{x:.125,z:-24.5,yaw:0},stall:{x:-1.375,z:-5.85,yaw:0},drawer:{x:3.93,z:-19.25,yaw:0}};
    for(const [key,pose] of Object.entries(poses)){
        const {x,z,yaw}=pose,walker=new SoloCamera(map,pose);
        const camera={x,z,yaw,y:walker.y,id:'observer'};
        walker.setKey('KeyW',true);
        for(let i=0;i<12;i++)walker.step(1/60);
        const metres=Math.hypot(x-walker.x,z-walker.z);
        if(Math.abs(metres-1.2)>1e-6)throw Error('Blocked '+key+' '+metres);
        const clearance=Math.min(...[pose,walker].flatMap(p=>[
          map.halfSize-Math.abs(p.x),map.halfSize-Math.abs(p.z),
          ...map.blocks.map(b=>Math.hypot(Math.max(0,Math.abs(p.x-b.x)-b.w/2),
           Math.max(0,Math.abs(p.z-b.z)-b.d/2)))]));
        if(clearance<.45)throw Error('Clearance '+key+' '+clearance);
        result[key]={camera,clearance,metres,targets:[false,true].map(crouching=>
          ({x:walker.x,z:walker.z,crouching}))};
    }
    return result;
}"""


def actors(root,tag,url):
    mask=view.DEPTH.replace(
        "let count=0;", """if(!clearDepth){
            let raw='';
            for(let i=0;i<alpha.length;i+=4096)raw+=String.fromCharCode(...alpha.slice(i,i+4096));
            sample.alpha=btoa(raw);
        }
        let count=0;""")
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        page.goto(url+'/health')
        page.evaluate(view.OPEN)
        save(root/(tag+'-paper.json'),page.evaluate(PAPER))
        poses=page.evaluate(CAMERAS,WORLD)
        for key,p in poses.items():
            for zoom in (1,2):
                low=key in ('drawer','stall')
                camera=dict(p['camera'],crouching=low)
                if key in ('receipt','offer'):
                    camera.update(y=-.21 if zoom==2 else 0,waxwing=dict(stage=key,elapsed=2300,still=True))
                config=dict(camera=camera,targets=p['targets'],targetTeam='cyan' if low else 'amber',
                            model='fitter',slot=18,low=low)
                page.evaluate("""z=>{view.exploreMagnified=z===2; view.depot.stillReady=false;
                           view.depot.lastView=null;view.movement.reset()}""",zoom)
                samples=page.evaluate(mask.replace('337.5,',f'{337.5*zoom},'),config)['samples']
                assert len(samples)==6 and all(v['visible'] for v in samples)
                for stance in (False,True):
                    cfg=dict(config,low=stance)
                    colour=page.evaluate(view.RAW,cfg)
                    save(root/f'{tag}-{key}-{zoom}-{int(stance)}.json',
                         dict(config=cfg,masks=samples,colour=colour,zoom=zoom,clearance=p['clearance']))
            print(tag,key,flush=True)


def approaches(root, package, tag):
    label = 'Quaymark' if tag == 'before' else 'Raincurl'
    output = root / 'arrivals'
    output.mkdir(parents=True, exist_ok=True)
    binary = output / (tag + '-bin')
    project = tools.QA / 'ParallaxArrivals/Parallax.csproj'
    tools.invoke('dotnet', 'build', project, '-c', 'Release', '--artifacts-path', output / (tag + '-obj'),
                 '-o', binary, '-p:GameDir=' + str(package), '-v:q')
    bot = binary / 'BotNavigationChecks.dll'
    tools.invoke('dotnet', bot, package, output / tag, label, 'coil')
    tools.invoke('dotnet', bot, '--coil-walk', package, output / (tag + '-walk.json'))
    tools.invoke('dotnet', bot, '--coil-couriers', package, output / (tag + '-coil'), label)
    for flags in ([], ['--east-pair']):
        tools.invoke(sys.executable, '-B', tools.QA / 'CoilFoot/run.py', tag, package, root / 'locker', label, *flags)


def feed(load):
    before, after = (load(tag+'-paper') for tag in BOTH)
    assert before['stable'] == after['stable']
    assert len(before['frames']) == len(after['frames']) == 2101
    changed = [i for i,(a,b) in enumerate(zip(before['frames'], after['frames'], strict=True)) if a != b]
    assert changed == list(range(1345,2101))
    first = [next(i for i,n in enumerate(row['count']) if n) for row in (before,after)]
    assert first == [1366,1345]
    for row in (before,after):
        assert row['moments']['2020'] == dict(faces=64,strokes=9)
        assert min(row['bounds'][2]) > -21.186
    return dict(samples=2101, comparedThroughMs=2100, changed=len(changed),
                earliestChangeMs=changed[0], unchangedPaperSha256=before['stable'],
                firstInkMs=first, builds={tag:dict(**fields(row,'moments','bounds'),
                allFacesSha256=digest(row['frames'])) for tag,row in zip(BOTH,(before,after))})


def market(root, folders, i):
    tag, package = BOTH[i], folders[i]
    bot = root/(tag+'-bot/BotNavigationChecks.dll')
    assert (bot.parent/'PrismYard.Server.dll').read_bytes() == (package/'PrismYard.Server.dll').read_bytes()
    for test, name in [('return','return'),('sight','rays'),('encounters','rooms')]:
        tools.invoke('dotnet',bot,'--coil-'+test,package,root/(tag+'-coil-'+name+'.json'))
    approaches(root,package,tag)
    if i:
        tools.invoke('dotnet',bot,'--moving-sight',WORLD,*folders,root/'sight.json')
        room_clocks(root,folders)


def browser(root, folders, i, url):
    prefix = str(root/BOTH[i])
    arena_shapes(root,folders[i],BOTH[i],url)
    actors(root,BOTH[i],url)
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
            assert steps['stops']==['Fish counter','Indigo curtains','Soba kitchen']
            assert all(steps[k] for k in ('reloadedCompleted','resumedFromFirstStop',
                                          'hiddenAndReopened','replayed','restoredLegacyYerevanCheckpoint'))
            assert len(steps.pop('feet'))==3
            assert walks.setdefault(input_type,steps)==steps
        for key in ('locker-row','sorting-tray'):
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


def circuits(root, read, revisions, hashes):
    summaries = {}

    def paired(name):
        previous = None
        for tag, rev, sha, label in zip(BOTH, revisions, hashes, ('Quaymark', 'Raincurl'), strict=True):
            if name == 'tracks':
                path = root / 'arrivals' / (tag + '-coil-tracks.json.gz')
                row = json.loads(gzip.decompress(path.read_bytes()))
            elif name in ('rays', 'return'):
                row = read(tag + '-coil-' + name)
            else:
                row = read('arrivals/' + tag + ('-' if name == 'walk' else '-coil-') + name)
            assert row.pop('revision' if 'revision' in row else 'mapRevision') == rev
            if name not in ('contact', 'parked'):
                assert row.pop('serverSha256') == sha
            if 'release' in row:
                assert row.pop('release') == label
            if 'race' in row:
                assert row['race'].pop('mapRevision') == rev
            if name != 'walk':
                assert row['tickRate'] == 60
            if previous is not None:
                assert row == previous, name
            previous = row
        summaries[name] = digest(previous)
        return previous

    paths = paired('return')
    assert paths == paired('returns')
    trips = paths['trips']
    assert {(r['team'], r['crouch']) for r in trips} == {(t, s) for t in ('cyan', 'amber') for s in (True, False)}
    assert all(not r['replans'] and r['spawnError'] <= .002 for r in trips)
    assert [len(r['turns']) for r in paths['bots']] == [13, 13]
    rays = paired('rays')
    assert len(rays['motion']) == len(rays['shelters']) == 16
    assert all(not r[direction]['tickZero']['ray']['pulseReaches']
               for r in rays['motion'] for direction in ('cyanToAmber', 'amberToCyan'))
    tracks = paired('tracks')['tracks']
    assert len(tracks) == 32 and sum(map(len, tracks.values())) == 23746
    opening = paired('openings')
    races = opening['contacts']
    assert len({(r['cyan'], r['amber'], r['cyanMark']) for r in races}) == len(races) == 128
    split = sum(len(r['cyanToAmber']) > 1 for r in races)
    held = sum(r['cyanToAmber'] != r['stopped']['cyanToAmber'] for r in races)
    assert (split, held) == (79, 14)
    samples = {}
    for name in ('contact', 'parked'):
        details = paired(name)['assignments']
        assert len(details) == 12
        samples[name] = sum(len(r['samples']) for r in details)
    walks = paired('walk')['paths']
    assert len(walks) == 32 and all(len(r['sequence']) == 10 and r['returnError'] < .0021 for r in walks)
    couriers = paired('couriers')['results']
    assert len(couriers) == 16 and all(len(row['legs']) == 10 for row in couriers)
    seats = paired('seats')
    starts = [r for stance in seats['protections'] for r in stance['matrices']]
    assert len(starts) == 4 and all(r['lines'] == r['pulses'] == [0] * 8 for r in starts)
    doors = [door for r in seats['doorReturns'] for door in r['doors']]
    assert len(doors) == 416 and max(r['returnError'] for r in doors) <= .002
    totals = {key: sum(len(r[key]) for r in trips)
              for key in ('visits', 'routes', 'rooms', 'crossings', 'sight', 'views')}
    return dict(totals, timings=opening['race']['summary'], sha256=summaries, patrolTurns=26, shelterWalks=16, pairedMotions=16,
                directedStarts=256, clear=0, hits=0, doorReturns=len(doors), deckPaths=len(tracks),
                positions=sum(map(len, tracks.values())), sightWindows=split, heldChanges=held,
                samples=samples, walkSteps=320, courierLegs=160)


def local_report(root, read, revisions, hashes, prior):
    views = read('sight')
    assert [views['priorRevision'], views['revision']] == revisions and views['samples'] == 92160
    assert views['serverSha256'] == hashes[1]
    assert not any(views[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    live = {}
    for tag, rev, sha in zip(BOTH, revisions, hashes, strict=True):
        play = read(tag + '-coil-rooms')
        assert play['serverSha256'] == sha
        samples = play['observations']
        assert len(samples) == 4 and {(r['mode'], r['sample']) for r in samples} == {
            (m, i) for m in ('classic', 'gun-game') for i in (1, 2)}
        assert all(r['MapRevision'] == rev and r['elapsedSeconds'] >= 90 and r['snapshots']
                   and r['deviceUsers'] and r['botToBotImpacts'] for r in samples)
        live[tag] = [fields(r, 'mode', 'sample', 'snapshots', 'deviceUsers', 'botToBotImpacts',
                            'botToStationaryHostImpacts') for r in samples]
    fixed = [v for v in read('after-motion')['visits'] if v['world'] == WORLD]
    moving = [v for v in read('after-chase')['runs'] if v['world'] == WORLD]
    assert len(fixed) == 160 and len(moving) == 16 and not any(v['contacts'] for v in fixed + moving)
    routes = next(w for w in read('after-routes')['worlds'] if w['world'] == WORLD)
    return dict(cover=routes, encounters=live,
                circuits=circuits(root, read, revisions, hashes), movingSight=views,
                lockers=locker(read, revisions, hashes), visits=tools.summarise(fixed),
                pursuits=tools.pursuit(moving), openings=prior['races']['Coil Market'])


def compare_actors(load):
    result={}
    for pose in ('gate','hand','offer','receipt','sorter','stall','drawer'):
        for zoom in (1,2):
            base=f'{pose}-{zoom}'
            for stance in (0,1):
                key=f'{base}-{stance}'
                a,b=[load(tag+'-'+key)for tag in BOTH]
                assert a['config']==b['config'] and a['clearance']==b['clearance']>=.45
                assert a['masks']==b['masks'] and len(a['masks'])==6
                if not stance:
                    result[base]=dict(visible=[row['visible']for row in a['masks']],camera=a['config']['camera'],
                        maskSha256=digest(a['masks']),clearance=a['clearance'],team=a['config']['targetTeam'])
                sample=a['masks'][stance*3]
                raw_alpha=b64decode(sample['alpha'])
                assert sha256(raw_alpha).hexdigest()==sample['visibleHash'] and sample['crouching']==bool(stance)
                images={}
                for mode in ('WebGL','Canvas'):
                    buffers=[b64decode(v)for stage in (a,b) for v in stage['colour']['samples'][mode]]
                    assert all(len(buf)==4*480*270 for buf in buffers)
                    hashes=[sha256(buf).hexdigest()for buf in buffers]
                    assert hashes==a['colour']['frames'][mode]+b['colour']['frames'][mode]
                    x,y,u,v=buffers
                    first,last=view.changed(x,y),view.changed(u,v)
                    empty,occupied=view.changed(x,u),view.changed(y,v)
                    assert bool(empty)==(pose=='receipt'),(key,mode,len(empty))
                    assert first and first==last,(key,mode,len(first^last))
                    assert not occupied-empty,(key,mode,'extra occupied pixels',len(occupied-empty))
                    edge=occupied&first
                    coverage=Counter(raw_alpha[i]for i in edge)if mode=='WebGL' else {}
                    assert set(coverage)<={64,128,191} and (mode=='WebGL' or not edge),(key,mode,coverage)
                    images[mode]=dict(actor=len(first),empty=len(empty),occupied=len(occupied),edge=dict(coverage),
                                      hidden=len(empty-occupied),hashes=hashes)
                result[base]['crouched' if stance else 'standing']=images
    return result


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
    assert all(a!=b for a,b in revisions.values())
    assert old['meshes']==new['meshes']
    meshes=new['meshes']
    details=meshes[WORLD]['details']
    for v in meshes.values():
        v.pop('details')
    assert meshes=={**baseline['geometry']['unchanged'],'stockholm':baseline['geometry']['after']}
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
                  geometry=dict(totals=totals,unchanged=meshes,marketParts=details))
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
    result['coil']=dict(**local_report(root,load,revisions[WORLD],hashes,prior),
                        paper=feed(load),actors=compare_actors(load),
                        clocks=clock_report(load,folders,hashes,revisions[WORLD]))
    out=root/'verified'
    out.mkdir(exist_ok=True)
    save(out/'regression.json',result)
    print('Passed',totals,result['motion'],result['coil']['visits'])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before',type=Path)
    parser.add_argument('after',type=Path)
    parser.add_argument('scratch',type=Path)
    parser.add_argument('--old',default='http://127.0.0.1:5081')
    parser.add_argument('--new',default='http://127.0.0.1:7292')
    parser.add_argument('--suite',choices=('all','native','coil','browser','verify'),default='all')
    args=parser.parse_args()
    root=args.scratch.resolve()
    root.mkdir(exist_ok=True,parents=True)
    folders=[args.before.resolve(),args.after.resolve()]
    urls=[args.old.rstrip('/'),args.new.rstrip('/')]
    for i in range(2):
        if args.suite in ('native','all'):
            native(root,folders,i)
        if args.suite in ('coil','all'):
            market(root,folders,i)
        if args.suite in ('browser','all'):
            browser(root,folders,i,urls[i])
    if args.suite in ('browser','all'):
        tools.run('frontline_static_check',urls[1],urls[0],root/'static.json')
        tools.run('frontline_lighting_check',urls[1],'--output',root/'lighting.json')
    if args.suite in ('verify','all'):
        verify(root,folders)
