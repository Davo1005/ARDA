"""Compare the Rime Ferry markers, crew silhouettes and 24-world routes."""
import argparse
from base64 import b64decode
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import math
from pathlib import Path
import sys
from urllib.request import urlopen

import latchmark_checks as rime
from seedrise_checks import native
from pinroll_checks import view, MESH as RADIO_MESH
from bowline_checks import BOTH, digest, fields, tools, sync_playwright
from brineglass_checks import GEOMETRY

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'verification/arda-worlds/seedrise'
WORLD = 'stockholm'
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
    paths = ('client.js','frontline-tour.js','depot-renderer.js','assets/worlds/seoul/seed-trays.js','assets/worlds/stockholm/catkin.js','assets/worlds/stockholm/nursery-load.js','assets/frontline-art.js',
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
    print(tag, len(meshes), 'combat scenes', meshes[WORLD]['faces'], 'Rime Ferry faces')


def room_clocks(root, folders):
    # Compare assemblies and assets separately at eight fixed schedules per mode.
    import reedwax_rooms as gun
    import sealcut_rooms as classic
    labels = BOTH
    publications = dict(zip(labels, folders, strict=True))
    for mode, native in [('gun-game', gun.NATIVE.replace('gyumri',WORLD).replace('coalclay-qa','quaymark-qa').replace('thread-sign.js','nursery-load.js')),
                         ('classic', classic.NATIVE.replace('tokyo',WORLD).replace('shelter.js','nursery-load.js')
                                                .replace('coil-qa','quaymark-qa'))]:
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
                    'assets/worlds/stockholm/nursery-load.js').read_bytes()).hexdigest()
                assert [t['steps'] for t in row['tests']] == steps
                assert all(t['playing'] > 0 and t['ticks'] > 0 and t['users'] > 0 for t in row['tests'])
                runs.append(row)
        assert all(row == runs[0] for row in runs)
        result[mode] = dict(crosses=len(runs), windows=len(runs)*len(steps), tape=digest(runs[0]),
                            schedules=[fields(t,'steps','playing','botHits','hostHits','users','winner')
                                       for t in runs[0]['tests']])
    return result


HULL=RADIO_MESH.replace('rio-de-janeiro',WORLD).replace('frontline-salvage','rime-ferry').replace(
    'return {revision:arena.mapRevision', 'return {halfSize:arena.halfSize,revision:arena.mapRevision')
CAMERAS="""async world=>{
    const {SoloCamera}=await import('/solo-camera.js');
    window.cornerEye=(await import('/movement-stance.js')).eyeHeight;
    const map=await (await fetch('/api/arena?world='+world)).json();
    await view.setArena(map);
    const t=await import('/frontline-tour.js');
    const panels=t.platformViews(world,view.scene,t.coverView(world,view.scene),false);
    const gate=panels.find(v=>v.name==='Frozen gate'),ship=panels.find(v=>v.name==='Waiting ferry');
    const crane={...gate,yaw:Math.atan2(-.35-gate.x,-41.84-gate.z)};
    const result={};
    const frame=(x,z,u)=>({x,z,yaw:Math.atan2(u-x,-41.84-z)});
    for(const [key,pose] of Object.entries({gate,ship,crane,sun:frame(0,-22.25,.84),
      fir:frame(0,-22.25,-1.54),bank:frame(-6,-27,-.35)})){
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
        save(root/(tag+'-hull.json'),page.evaluate(HULL,WORLD))
        poses=page.evaluate(CAMERAS,WORLD)
        for key,p in poses.items():
            for zoom in (1,2):
                low=key in ('fir','bank')
                camera=dict(p['camera'],crouching=low)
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


def rime_local(root,folders,i):
    tag,package=BOTH[i],folders[i]
    bot=root/(tag+'-bot/BotNavigationChecks.dll')
    server='PrismYard.Server.dll'
    assert (bot.parent/server).read_bytes()==(package/server).read_bytes()
    tools.invoke('dotnet',bot,'--rime-return',package,root/(tag+'-return.json'))
    tools.invoke('dotnet',bot,'--rime-encounters',package,root/(tag+'-encounters.json'))
    fixtures=root/(tag+'-pairs.json')
    tools.run('inkferry_checks_local','fixtures',fixtures)
    room=root/(tag+'-room')
    tools.invoke('dotnet','build',HERE/'inkferry_checks.csproj','-c','Release','-p:Publication='+str(package),
                 '--artifacts-path',root/(tag+'-room-obj'),'-o',room,'-v:q')
    assert (room/server).read_bytes()==(package/server).read_bytes()
    tools.invoke('dotnet',room/bot.name,package,fixtures,root/(tag+'-damage.json'))
    if i:
        tools.invoke('dotnet',bot,'--moving-sight',WORLD,*folders,root/'sight.json')
        tools.invoke('dotnet',bot,'--rime-timing',*folders,root/'timings.json')
        room_clocks(root,folders)


def ferry(load,revisions,hashes):
    live,shots=rime.rooms(load,revisions,hashes)
    result=dict(encounters=live,shots=shots,circuits=rime.circuits(load,revisions,hashes))
    row=load('sight')
    assert [row['priorRevision'],row['revision']]==revisions
    assert row['serverSha256']==hashes[1] and row['samples']==92160
    assert not any(row[k] for k in ('screened','exposed','positionChanges','relocatedSamples'))
    result['movingSight']=row
    times=load('timings')
    assert times['world']==WORLD and times['equal']==times['evaluated']==128
    assert [times[t]['serverSha256'] for t in BOTH]==hashes
    assert [times[t]['mapRevision'] for t in BOTH]==revisions
    for key in ('botDuels','deckControl','cyan7Amber5SixSeconds'):
        assert times[key]['before']==times[key]['after']
    assert times['deckArrivals']==dict(tested=32,unchanged=32,changed=[])
    result['timing']=dict(contacts=times['equal'],marks=times['deckArrivals']['unchanged'],
                          deck=times['deckControl']['after'],duels=times['botDuels']['after'],
                          samples=digest(times['cyan7Amber5SixSeconds']['after']))
    return result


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
            assert steps['stops']==['Ticket window','Waiting porch','Chart table']
            assert all(steps[k] for k in ('reloadedCompleted','resumedFromFirstStop',
                                          'hiddenAndReopened','replayed','restoredLegacyYerevanCheckpoint'))
            assert len(steps.pop('feet'))==3
            assert walks.setdefault(input_type,steps)==steps
        for key in ('ferry-banks','hand-release'):
            records = load(tag+'-panels/'+key)
            assert sorted(r['width'] for r in records)==[320,1120]
            for row in records:
                if 'bank' in row:
                    row['viewpoint']=row.pop('bank')
                assert row.pop('revision')==revisions[i] and row['world']==WORLD
                assert not row['pageErrors'] and row['scenicReturn']
                assert row['directOutpostReturn'] and row['directTourExit'] and row['muted']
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


def compare_hull(load,revisions,parts):
    def bounds(points):
        return [[min(axis),max(axis)]for axis in zip(*points)]
    def dimensions(face):
        return [high-low for low,high in bounds(face[1])]
    volumes,triangles,counts=[],[],[]
    for i,tag in enumerate(BOTH):
        r=load(tag+'-hull')
        mesh=r['mesh']
        assert mesh['id']=='rime-ferry' and r['revision']==revisions[i]
        assert r['instance']==dict(mesh=mesh['id'],position=[0,0,0],rotationY=0,scale=[1,1,1])
        assert r['halfSize']==32 and parts[i][1]==len(mesh['faces']) and parts[i][3]==len(mesh['vertices'])
        aggregates=Counter((f['material'],tuple(tuple(mesh['vertices'][n])for n in f['indices']))
                           for f in mesh['faces'])
        counts.append(aggregates)
        volumes.append(bounds(mesh['vertices']))
        triangles.append(sum(len(f['indices'])-2 for f in mesh['faces']))
    assert volumes[0]==volumes[1] and volumes[1][2][1] < -32
    old,new=counts
    removed=list((old-new).elements())
    added=list((new-old).elements())
    assert len(removed)==3 and all(k=='rimeInsulation' for k,_ in removed)
    assert len(added)==29 and len(added)-len(removed)==parts[1][1]-parts[0][1]
    centres=[]
    for mat,points in added:
        assert len(points)==4 and all(math.isfinite(n)for p in points for n in p)
        x,y,z=bounds(points)
        assert x[0]>-3 and x[1]<2.3 and y[0]>2 and y[1]<2.6 and z[0]>-42.1 and z[1]<-41.6
        u,v,w=dimensions((mat,points))
        assert sum(n>1e-9 for n in [u,v,w])==2
        if mat=='rimeInsulation':
            assert round(u,3)==.16 and round(v,3)==.282 and w==0
            centres.append([round(sum(pair)/2,4)for pair in (x,y,z)])
    assert len(centres)==3 and sum(c[0]>.0 for c in centres)==1
    return dict(bounds=volumes[0],outsideArenaM=round(-32-volumes[0][2][1],6),
                unchanged=sum((old&new).values()),removed=len(removed),added=len(added),
                triangles=triangles,addedBounds=bounds([v for _,pts in added for v in pts]),
                centres=sorted(centres),materials=dict(Counter(k for k,_ in added)))


def compare_actors(load):
    result={}
    for pose in ('gate','ship','crane','sun','fir','bank'):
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
    clues=[(folder/'wwwroot/frontline-tour.js').read_bytes() for folder in folders]
    assert clues[0]!=clues[1] and clues[0].replace(
        b'Watch the white marks above the frames.',b'Read the white marks beside the frames.')==clues[1]
    before,after=old['meshes'],new['meshes']
    assert [k for k in before if before[k]!=after[k]]==[WORLD]
    parts=[r[WORLD]['details']for r in (before,after)]
    changed,=[(a,b)for a,b in zip(*parts,strict=True) if a!=b]
    assert [r[:2]for r in changed]==[['rime-ferry',892],['rime-ferry',918]]
    for group in (before,after):
        for v in group.values():
            v.pop('details')
    assert before==baseline['geometry']['unchanged']
    assert after[WORLD]==dict(before[WORLD],faces=before[WORLD]['faces']+26,data=after[WORLD]['data'])
    totals={k:sum(s[k]for s in after.values())for k in ('faces','meshes','instances')}
    assert totals==dict(baseline['geometry']['totals'],faces=664546)
    geometry=dict(totals=totals,unchanged={k:v for k,v in after.items() if k!=WORLD},changedMesh=changed,
                  before=before[WORLD],after=after[WORLD],hull=compare_hull(load,revisions[WORLD],changed))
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
                  geometry=geometry)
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
    assert len(visits)==80 and len(moving)==16 and cover['coverCount']==2
    assert not any(v['contacts'] for v in visits+moving)
    result['ferry']=dict(cover=cover,visits=tools.summarise(visits),pursuits=tools.pursuit(moving),
                         **ferry(load,revisions[WORLD],hashes),actors=compare_actors(load),
                         clocks=clock_report(load,folders,hashes,revisions[WORLD]))
    out=root/'verified'
    out.mkdir(exist_ok=True)
    save(out/'regression.json',result)
    print('Passed',totals,result['motion'],result['ferry']['visits'])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before',type=Path)
    parser.add_argument('after',type=Path)
    parser.add_argument('scratch',type=Path)
    parser.add_argument('--old',default='http://127.0.0.1:5081')
    parser.add_argument('--new',default='http://127.0.0.1:7291')
    parser.add_argument('--suite',choices=('all','native','ferry','browser','verify'),default='all')
    args=parser.parse_args()
    root=args.scratch.resolve()
    root.mkdir(exist_ok=True,parents=True)
    folders=[args.before.resolve(),args.after.resolve()]
    urls=[args.old.rstrip('/'),args.new.rstrip('/')]
    for i in range(2):
        if args.suite in ('native','all'):
            native(root,folders,i)
        if args.suite in ('ferry','all'):
            rime_local(root,folders,i)
        if args.suite in ('browser','all'):
            browser(root,folders,i,urls[i])
    if args.suite in ('browser','all'):
        tools.run('frontline_static_check',urls[1],urls[0],root/'static.json')
        tools.run('frontline_lighting_check',urls[1],'--output',root/'lighting.json')
    if args.suite in ('verify','all'):
        verify(root,folders)
