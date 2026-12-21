"""Compare Amberfold and Goldrim in all 24 worlds, with direct Dyer’s Cut checks."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.request import urlopen

from bowline_checks import BOTH, digest, fields, tools, sync_playwright
from brineglass_checks import GEOMETRY
import giltbarb_checks as dyer
from raincurl_checks import read, save
from seedrise_checks import native

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'verification/arda-worlds/amberfold'
WORLD = dyer.WORLD
GEOMETRY = GEOMETRY.replace('harbor', WORLD)
EDITIONS = ('Amberfold', 'Goldrim')


def arena_shapes(root, package, tag, url):
    def get(route):
        with urlopen(url+'/'+route,timeout=12) as response:
            return response.read()

    catalog = json.loads(get('api/worlds'))['worlds']
    assert len(catalog)==24 and json.loads(get('health'))['status']=='ok'
    paths = ('client.js','depot-renderer.js','frontline-tour.js','yard.css','assets/worlds/marrakesh/quill.js','assets/frontline-art.js',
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
    print(tag, len(meshes), 'combat scenes', meshes[WORLD]['faces'], 'Dyer’s Cut faces')


# Both paths use a fixed 480 × 270 drawing buffer. Preserve the same lens and
# the same actors across releases even when surrounding page layout changes.
COLOUR = dyer.view.RAW.replace("if(hashes[0]===hashes[1])throw Error('No actor contribution '+mode);", "")
COLOUR = COLOUR.replace('return {model,slot,targetTeam,crouching,frames,samples};',
                        'return {model,slot,targetTeam,crouching,frames};')


def actors(root, tag, url):
    result = {}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as chrome:
        page=chrome.new_page()
        page.goto(url+'/health')
        page.evaluate(dyer.view.OPEN)
        page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
        scene=page.evaluate(dyer.CAMERAS,WORLD)
        result['revision']=scene['revision']
        samples=result['samples']={}
        for key in dyer.POSES:
            pose=scene[key]
            camera=dict(id='observer',y=pose['y'],crouching=key.startswith('low'),**fields(pose,'x','z','yaw'))
            config=dict(camera=camera,targets=[dict(**pose['actor'],crouching=c) for c in (False,True)],
                        targetTeam='cyan' if key.startswith('low') else 'amber',model='fitter',slot=18)
            for zoom in (1,2):
                page.evaluate('''z=>{view.exploreMagnified=z===2;view.depot.stillReady=false;
                                   view.depot.lastView=null;view.movement.reset()}''',zoom)
                masks=page.evaluate(dyer.view.DEPTH.replace('337.5,',f'{337.5*zoom},'),config)['samples']
                colour=[page.evaluate(COLOUR,dict(config,low=low)) for low in (False,True)]
                samples[f'{key}-{zoom}']=dict(config=config,distance=pose['distance'],masks=masks,colour=colour)
        save(root/(tag+'-actors.json'),result)
        print(tag,len(samples),'Dyer’s Cut views')


def captures(root,folders,i):
    native(root,folders,i)
    dyer.encounters(root,folders,i)
    tag=BOTH[i]
    tools.invoke(sys.executable,'-B',HERE/'DyerArrivals/run.py',tag,folders[i],root/'arrivals',
                 EDITIONS[i],'--return-control',root/(tag+'-return.json'))
    if i:
        dyer.room_clocks(root,folders)


def browser(root,package,tag,url):
    prefix=str(root/tag)
    arena_shapes(root,package,tag,url)
    actors(root,tag,url)
    tools.run('frontline_audio_check',url,'--output',prefix+'-audio.json','--waiting-room')
    tools.run('station_walk_check',url,'--world',WORLD,'--channel','chrome','--evidence',prefix+'-walk')
    tools.run('ferry_banks_check',url,prefix+'-panels','--world',WORLD)
    tools.run('quill_tour_check',url,prefix+'-quill')


def gameplay(root,load,revisions,hashes,baseline):
    def pair(name):
        return [load(tag+'-'+name) for tag in BOTH]

    nav=pair('nav')
    live={}
    for i,data in enumerate(nav):
        live[BOTH[i]]=len(tools.active_rooms(data))
        assert not data['errors'] and len(data['results'])==24
        for row in data['results']:
            assert row['geometryRevision']==revisions[row['world']][i]
            assert row['reachableCover'] and row['deckTraces']==4 and row['stalledRouteReplans']
            assert row['alternateLaneCells'] and all(v['arrived'] for v in row['visits'])
    assert nav[0]['pulseGeometry']==nav[1]['pulseGeometry']
    for a,b in zip(*(v['results'] for v in nav),strict=True):
        assert a['world']==b['world'] and a['visits']==b['visits']
    routes,new=pair('routes')
    assert new==routes and len(routes['worlds'])==24
    assert all(s['spawnSlots']==8 for v in routes['worlds'] for s in v['teams'])
    assert sum(v['coverCount'] for v in routes['worlds'])==150
    balance=load('balance')
    assert len(balance)==24 and all(v['baseLines']==v['sectorLines'] for v in balance)
    races={}
    nav_hash=sha256((root/'after-nav.json').read_bytes()).hexdigest()
    for suite in tools.SUITES:
        old,new=pair(suite)
        assert old['baseline']==new['baseline']
        assert [new[k]['serverSha256'] for k in ('baseline','candidate')]==hashes
        assert new['candidateBotGameplay']['navReportSha256']==nav_hash
        for a,b in zip(new['baseline']['sectors'],new['candidate']['sectors'],strict=True):
            assert [a.pop('mapRevision'),b.pop('mapRevision')] in revisions.values()
            assert a==b
            races[a['name']]=a
    assert len(races)==24 and sum(v['summary']['races'] for v in races.values())==3072
    records={}
    for key,field in [('motion','visits'),('chase','runs'),('edge','runs')]:
        a,b=pair(key)
        assert [a['assembly'],b['assembly']]==hashes and a[field]==b[field]
        records[key]=a[field]
    fixed,moving=records['motion'],records['chase']
    assert len(records['edge'])==160
    seats={(world,team,n) for world in revisions for team in ('cyan','amber') for n in range(8)}
    for rows in (fixed,moving):
        assert {(row['world'],row['team'],row['slot']) for row in rows}==seats
    visits,pursuits=tools.summarise(fixed),tools.pursuit(moving)
    assert visits==baseline['motion']['after'] and pursuits==baseline['chase']['after']
    assert all(v['plans']==1 and not v['contacts'] and v['missMetres']<=.8 for v in fixed)
    assert all(v['arrived'] and v['miss']<=1.35 and 0<=v['acquired']<=v['tick'] for v in moving)
    # Bind recordings to their own release first, then compare both raw tapes.
    logs={tag+'-directions':load(tag+'-directions') for tag in BOTH}
    for i,data in enumerate(logs.values()):
        assert not data['turns']
        for lane in data['recordings']:
            rev=revisions[lane['Key']]
            assert lane['MapRevision']==rev[i]
            lane['MapRevision']=rev[0]
    sight=tools.sight(logs.__getitem__,hashes,{k:v[0] for k,v in revisions.items()})
    assert fields(sight,'visible','samples','positions')==fields(baseline['moving'],'visible','samples','positions')
    dyer_routes=dict(cover=next(w for w in routes['worlds'] if w['world']==WORLD),
                     visits=tools.summarise([v for v in fixed if v['world']==WORLD]),
                     pursuits=tools.pursuit([v for v in moving if v['world']==WORLD]),
                     races=races['Dyer’s Cut']['summary'])
    return dict(worlds=24,starts=len(seats),cover=150,liveRooms=live,deckRays=96,
                coverChecks=len(nav[0]['pulseGeometry']),fixedLoftRuns=len(records['edge']),
                motion=visits,chase=pursuits,moving=fields(sight,'positions','samples','visible'),
                sightSha256=digest(sight),openings=3072,openingsSha256=digest(races),dyer=dyer_routes)


def local_report(load,folders,hashes,revisions):
    sight=load('sight')
    assert [sight['priorRevision'],sight['revision']]==revisions and sight['serverSha256']==hashes[1]
    assert sight['samples']==92160
    assert not any(sight[k] for k in ('screened','exposed','positionChanges','relocatedSamples'))
    reports={}
    for tag,rev,sha in zip(BOTH,revisions,hashes):
        play=load(tag+'-rooms')
        assert play['serverSha256']==sha
        runs=play['observations']
        assert len(runs)==4 and {(x['mode'],x['sample']) for x in runs}=={
            (m,n) for m in ('classic','gun-game') for n in (1,2)}
        assert all(x['MapRevision']==rev and x['elapsedSeconds']>=90 and x['snapshots']
                   and x['deviceUsers']==3 and x['botToBotImpacts'] for x in runs)
        reports[tag]=[fields(x,'mode','sample','snapshots','deviceUsers','botToBotImpacts') for x in runs]
    damage=load('damage')
    centre,=[i for i,aim in enumerate(damage['aims']) if aim['metres']==0]
    combat=dyer.combat(load,revisions,hashes)
    combat.update(centreAttempts=combat['shots']//len(damage['aims']),
                  centreHits=sum(centre in row['aimIndices'] for row in damage['after']['damage']))
    assert combat['centreHits']==0
    return dict(circuits=dyer.circuits(load,revisions,hashes),combat=combat,
                arrivals=dyer.paths(load,revisions,hashes),encounters=reports,movingSight=sight,
                clocks=dyer.clock_report(load,folders,hashes,revisions))


def public_checks(load,revs):
    audio,walks,panels={},{},{}
    for i,tag in enumerate(BOTH):
        a=load(tag+'-audio')
        assert a['defaults']==dict(bed=False,steps=False) and a['persisted'] and a['mutedMixStops']
        assert a['turnWithoutFootsteps'] and a['stepsOnlyHasNoBedSources'] and not a['pageErrors']
        assert a['hiddenOnNavigation']==dict(hidden=True,nodes=0,sources=0,footsteps=0)
        assert a['waitingRoom']['roomAfterClosingExplore']=='silent'
        audio[tag]=fields(a,'defaults','persisted','mutedMixStops','turnWithoutFootsteps','stepsOnlyHasNoBedSources',
                          'hiddenOnNavigation','waitingRoom')
        for path,mode in [('walk','keyboard'),('portrait/walk','touch')]:
            s=load(tag+'-walk/'+path)
            assert s['world']==WORLD and s['input']==mode and not s['browserErrors']
            assert s['stops']==['Market arch','Hanging indigo','Dye vats','Service lane']
            assert all(s[k] for k in ('hiddenAndReopened','resumedFromFirstStop','reloadedCompleted','replayed',
                                      'restoredLegacyYerevanCheckpoint'))
            s.pop('feet')
            assert walks.setdefault(mode,s)==s
        for key in ('hidden-jars','census-lens'):
            rows=load(tag+'-panels/'+key)
            assert sorted(r['width'] for r in rows)==[320,1120]
            for v in rows:
                assert v['revision']==revs[i] and not v['pageErrors'] and v['scenicReturn'] and v['muted']
                assert v['directOutpostReturn'] and v['directTourExit'] and abs(v['travel']['metres']-1)<1e-6
            report=[fields(r,'width','viewpoint','destination','postcard','travel') for r in rows]
            assert panels.setdefault(key,report)==report
    tour=load('before-quill/quill')
    assert tour==load('after-quill/quill') and [r['width'] for r in tour]==[1120,320]
    assert all(not v['errors'] and len(v['visits'])==18 and v['touchEmulation']==(v['width']==320) for v in tour)
    steps=[r['step'] for r in tour[0]['visits']]
    assert steps[-5:]==['original','lens','copy','match','copy']
    return dict(audio=audio,walks=walks,panels=panels,story=dict(steps=steps,widths=[1120,320],sha256=digest(tour)))


def actor_report(load,revs):
    previous,current=[load(tag+'-actors') for tag in BOTH]
    assert [p['revision'] for p in (previous,current)]==revs
    a,b=previous['samples'],current['samples']
    assert len(a)==len(b)==30 and a.keys()==b.keys()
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
    assert {k for k in old['served'] if old['served'][k]!=new['served'][k]}=={'client.js','yard.css'}
    assert old['meshes']==new['meshes']
    meshes=new['meshes']
    totals={k:sum(s[k] for s in meshes.values()) for k in ('faces','meshes','instances')}
    assert totals==prior['geometry']['totals']
    for sector in meshes.values():
        sector.pop('details')
    result=gameplay(root,load,revisions,hashes,prior)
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
    result['rendering']=dict(submissions=totals,dyer=next(s for s in fixed if s['revision']==revisions[WORLD][1]),
                             lighting=next(s for s in lights if s['world']==WORLD))
    result.update(public_checks(load,revisions[WORLD]))
    result['dyer'].update(local_report(load,folders,hashes,revisions[WORLD]),
                          silhouettes=actor_report(load,revisions[WORLD]))
    (root/'verified').mkdir(exist_ok=True)
    save(root/'verified/regression.json',result)
    print('Passed',result['moving'],result['dyer']['silhouettes'])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('before','after','scratch'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--old',default='http://127.0.0.1:7297')
    parser.add_argument('--new',default='http://127.0.0.1:7296')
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
