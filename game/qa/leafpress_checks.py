"""Compare the Nightferry and Leafpress publications on the same paths and firing angles."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from sys import argv
import json

from brassline_checks_platform import EXTRA
from brassline_checks import platform_results
from nutfall_checks import delta
from larkstamp_checks import tours
from claywing_checks import fields, native, outcomes, PAIRS, write, local
from claywing_checks import summarise, pursuit, digest, manifest



from detent_checks import RIVALS
from drawell_regression import package
from imprint_checks import active_rooms
from moonwake_regression import SUITES
from punchmark_checks import modules
from nightferry_checks_masks import compare as compare_shelf
WORLD='salt-archive'
SITES={WORLD,'yerevan'}


def world_checks(root, before, after, read):
    """Check play in 24 rooms, route choices and visible station samples."""
    nav={}
    rooms={}
    files={}
    for stage, folder in [('before',before),('after',after)]:
        data=read(stage+'-nav')
        stations=nav[stage]={r['world']:r for r in data['results']}
        assert len(stations)==24 and set(stations)=={r['world'] for r in data['liveRooms']} and not data['errors']
        assert all(r['reachableCover'] and r['stalledRouteReplans'] and r['alternateLaneCells']
                   and r['deckTraces']==4 for r in stations.values())
        assert len(data['pulseGeometry'])==22 and data['pulseGeometry']==read('before-nav')['pulseGeometry']
        rooms[stage]=active_rooms(data)
        stamp={'serverSha256':sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest()}
        files[stage]=dict(**package(folder,stamp),**stamp)
    assert all(files['before'][k]==files['after'][k] for k in ('layoutSha256','mapManifestSha256'))
    assert [fields(r,'world','mode','botCount') for r in rooms['before']]==[
        fields(r,'world','mode','botCount') for r in rooms['after']]
    worlds=nav['before'].keys()
    assert worlds==nav['after'].keys()
    def equal(key):
        a,b=(read(stage+'-'+key) for stage in nav)
        assert a==b,key
        return b
    visits={w:nav['after'][w]['visits'] for w in worlds}
    for w,t in visits.items():
        assert t==nav['before'][w]['visits'] and all(v['arrived'] for v in t)
        assert {v['team'] for v in t}=={'cyan','amber'} and len({(v['team'],v['slot']) for v in t})==16
    assert sum(map(len,visits.values()))==2368
    revisions={w:[stage[w]['geometryRevision'] for stage in nav.values()] for w in worlds}
    assert {key for key,(old,new) in revisions.items() if old!=new} == SITES
    races={}
    for suite in SUITES:
        pair=read('after-'+suite)
        assert pair['baseline']==read('before-'+suite)['baseline']
        for stage,side in zip(nav,['baseline','candidate']):
            assert pair[side]['serverSha256']==files[stage]['serverSha256']
        assert pair['candidateBotGameplay']['navReportSha256']==sha256((root/'after-nav.json').read_bytes()).hexdigest()
        for a,b in zip(pair['baseline']['sectors'],pair['candidate']['sectors'],strict=True):
            assert all(a[k]==b[k] for k in ('name','summary','sides','legs'))
            assert [a['mapRevision'],b['mapRevision']] in revisions.values()
            row=dict(**fields(a['summary'],'races','cyanFirstEntries','amberFirstEntries','tiedEntries'),
                     fingerprint=digest(fields(a,'name','summary','sides','legs')))
            assert races.setdefault(a['name'],row)==row
    assert len(races)==24 and sum(s['races'] for s in races.values())==3072
    paths=read('paths')
    route=equal('routes')
    assert len(route['worlds'])==24 and sum(w['coverCount'] for w in route['worlds'])==150
    assert all([t['spawnSlots'] for t in w['teams']]==[8,8] for w in route['worlds'])
    assert len(read('balance'))==24 and all(r['baseLines']==r['sectorLines'] for r in read('balance'))
    assert len(paths)==286 and sum(p['matchingFrames'] for p in paths)==196788
    for k in ('exit','walks'):
        assert (root/f'before-{k}.txt').read_bytes()==(root/f'after-{k}.txt').read_bytes()
    txt=(root/'after-walks.txt').read_bytes()
    assert '22 walks, 76 stops, 9002 matching camera frames' in txt.decode('utf-16' if txt.startswith(bytes([255,254])) else 'utf-8-sig')
    assert len(equal('direct'))==24
    audio={stage:read(stage+'-audio') for stage in nav}
    for a in audio.values():
        assert a['defaults']==dict(bed=False,steps=False) and a['persisted'] and a['mutedMixStops']
        assert a['stepsOnlyHasNoBedSources'] and not a['hiddenOnNavigation']['sources'] and not a['pageErrors']
        assert a['waitingRoom']['roomAfterClosingExplore']=='silent'
    static=read('static')['sectors']
    lights=read('lighting')['worlds']
    assert len(static)==len(lights)==24 and not any(r['differences'] for r in static)
    assert all(h['culledPixelDifferences']==h['cachedPixelDifferences']==0 for r in lights for h in r['headings'])

    shots=[read(stage+'-views') for stage in nav]
    assert shots[0].keys()==shots[1].keys()==worlds
    changed=[]
    for world in worlds:
        a,b=[v[world] for v in shots]
        assert [a['revision'],b['revision']]==revisions[world]
        assert a['actor']==b['actor'] and a['rigs']==b['rigs']
        if world not in SITES:
            assert a==b,world
        for key in ('cover','crew','machine'):
            old,new=a[key],b[key]
            assert new['clearance']>.45 and new['moved']>=.75 and len(new['hashes'])==2
            assert fields(old,'clearance','moved','x','z','yaw','name')==fields(new,'clearance','moved','x','z','yaw','name')
            changed.extend(f'{world}/{key}/{i}' for i,(x,y) in enumerate(zip(old['hashes'],new['hashes'],strict=True)) if x!=y)
        for rig,choice in zip(b['rigs'],RIVALS,strict=True):
            assert (rig['team'],rig['model'],rig['slot'])==choice
            assert len(rig['samples'])==6 and all(s['visible']>0 for s in rig['samples'])
        assert fields(a['color'],'model','slot','targetTeam','crouching')==fields(b['color'],'model','slot','targetTeam','crouching')
        assert set(a['color']['frames'])==set(b['color']['frames'])=={'WebGL','Canvas'}
        assert all(len(set(v))==2 for v in b['color']['frames'].values())
        assert all(len(set(v))==2 for v in a['color']['frames'].values())
    assert not changed,changed
    assert all(shots[0][w]['color']==shots[1][w]['color'] for w in SITES)
    station=dict(revisions=revisions,actorMasks=720,reference=720,staticRgba=144,matchedStatic=144-len(changed),
                 changedStatic=changed,viewHashes=[digest(v) for v in shots],
                 sites={w:[fields(v[w],'crew','cover','machine','color') for v in shots] for w in sorted(SITES)})
    return dict(worlds=24,starts=384,cover=150,visits=2368,races=races,files=files,liveRooms=rooms,
                coverChecks=data['pulseGeometry'],routesSha256=digest(route),visitsSha256=digest(visits),
                guidedWalks=22,stops=76,guidedFrames=9002,directedPaths=286,pairedFrames=196788,
                storyExits=24,stations=station,audio=audio,walkModulesSha256=modules(before,after),
                floorChecks=sum(v['floorSamples'] for v in static),staticFrames=sum(v['frames'] for v in static),
                lightingHeadings=sum(len(r['headings']) for r in lights))


def salt_changes(root,read,report,prior):
    revisions=report['stations']['revisions'][WORLD]
    damage=read('salt-damage')
    assert damage['comparison']['passed']
    assert damage['before']['fixtures']==damage['after']['fixtures']
    assert damage['before']['damage']==damage['after']['damage']
    assert digest(damage['after']['damage'])==prior['salt']['damageSha256']
    for side,rev in zip(('before','after'),revisions,strict=True):
        assert damage[side]['serverSha256']==report['files'][side]['serverSha256']
        assert damage[side]['mapRevision']==rev and damage[side]['acceptedShots']==124696
    sight=read('salt-sight')
    assert [sight['priorRevision'],sight['revision']]==revisions and sight['samples']==92160
    assert sight['serverSha256']==report['files']['after']['serverSha256']
    assert not any(sight[k] for k in ('screened','exposed','positionChanges','relocatedSamples'))
    masks=compare_shelf(root,revisions)
    assert masks==prior['salt']['masks']
    shots=[fields(r,'fixture','acceptedShots','damagingShots','interveningHits')
           for r in damage['after']['fixtures']]
    assert shots==prior['salt']['shots']
    return dict(masks=masks,sight=sight,damageSha256=digest(damage['after']['damage']),shots=shots)


def salt_walk(root):
    walks={}
    for stage in ('before','after'):
        for file,device in (('walk','keyboard'),('portrait/walk','touch')):
            row=json.loads((root/f'{stage}-salt/{file}.json').read_bytes())
            assert row['world']=='salt-archive' and row['input']==device and not row['browserErrors']
            assert len(row['stops'])==5 and all(row[k] for k in (
                'hiddenAndReopened','resumedFromFirstStop','resumedFromJournal','reloadedCompleted','replayed'))
            selection=fields(row,'input','stops','finishClue')
            assert walks.setdefault(device,selection)==selection
    return walks


def verify(root,before,after):
    def read(name):
        return json.loads((root/(name+'.json')).read_bytes())
    report=world_checks(root,before,after,read)
    old,new=manifest(before),manifest(after)
    changes=sorted(k for k in old.keys()|new.keys() if old.get(k)!=new.get(k))
    modules=('yerevan/station-panorama','salt-archive/nightferry')
    changed={f'assets/worlds/{name}.js{suffix}' for suffix in ('','.br','.gz') for name in modules}
    assert set(changes)==changed,changes
    assert report['files']['before']['plateManifestSha256']==report['files']['after']['plateManifestSha256']
    reference=Path(__file__).resolve().parents[1]/'verification/arda-worlds/nightferry/checks/regression.json'
    prior=json.loads(reference.read_bytes())
    assert digest(old)==prior['client']['after']
    assert report['files']['before']['serverSha256']==prior['files']['after']['serverSha256']
    assert report['routesSha256']==prior['routesSha256'] and report['visitsSha256']==prior['visitsSha256']
    assert all(rev[0]==prior['stations']['revisions'][key][1]
               for key,rev in report['stations']['revisions'].items())
    report['baselineReportSha256']=sha256(reference.read_bytes()).hexdigest()
    report['client']=dict(changes=changes,before=digest(old),after=digest(new),changedPhotos=[])
    report['tours']=tours(root,read)
    report['tours']['salt']=salt_walk(root)
    report['salt']=salt_changes(root,read,report,prior)
    revisions=report['stations']['revisions']['yerevan']
    assert report['stations']['viewHashes'][0]==prior['stations']['viewHashes'][1]
    assert report['races']==prior['races']
    assert report['tours']['salt']=={r['input']:r for r in prior['salt']['controls']['walks']}
    assert read('pairs')==json.loads(json.dumps(PAIRS|EXTRA))
    rooms={}
    actors=[]
    for side,label,revision in zip(['before','after'],['Nightferry','Leafpress'],revisions,strict=True):
        shots,masks,battles,motion,chase=[read(side+'-'+suffix) for suffix in ('damage','local','rooms','motion','chase')]
        assert shots['mapRevision']==masks['revision']==revision
        assert shots['serverSha256']==battles['serverSha256']==motion['assembly']==chase['assembly']==report['files'][side]['serverSha256']
        assert len(battles['observations'])==4
        rooms[side]=[]
        for row in battles['observations']:
            assert row['MapRevision']==revision and row['deviceUsers']==3 and row['botToBotImpacts']>0
            assert row['elapsedSeconds']>=90 and row['snapshots']>0
            rooms[side].append(fields(row,'mode','sample','elapsedSeconds','snapshots','deviceUsers','botToBotImpacts','firstObservedSeconds'))
        platform=read(side+'-platform')
        assert platform['revision']==revision
        case=native(root,side,label,shots['serverSha256'],revision)
        actors.append(masks['results']|platform['results'])
        data=(case,fields(shots,'local','spawn','offsets'),masks['floor'],motion['visits'],chase['runs'],fields(platform,'floor','results'))
        if side=='before':
            reference=data
        else:
            assert reference==data
    assert len(masks['floor'])==102 and len(masks['results'])==528
    report['comparison']=delta(*actors)
    report['comparison']['floorChecks']=len(masks['floor'])+len(platform['floor'])
    assert report['comparison']['counts']['webgl']==4608 and report['comparison']['counts']['canvas']==1536
    report['platform']=platform_results(platform,shots['local'])
    assert all(r.get('arrived',True) for r in motion['visits']+chase['runs'])
    report['motion']=summarise(motion['visits'])
    report['chase']=pursuit(chase['runs'])
    assert report['motion']==prior['motion'] and report['chase']==prior['chase']
    sight=read('sight')
    assert [sight['priorRevision'],sight['revision']]==revisions and sight['samples']==92160
    assert sight['serverSha256']==shots['serverSha256']
    assert not any(sight[k] for k in ('screened','exposed','positionChanges','relocatedSamples'))
    assert len(shots['offsets'])==109 and shots['offsets'][8]==0
    assert len(shots['local'])==116*8*3 and len(shots['spawn'])==1536
    assert all(len(seq)==109 for group in ('local','spawn') for seq in shots[group].values())
    assert Counter(v[8] for v in shots['spawn'].values())=={'.':1512,'3':24}
    assert all(v[8]=='*' for k,v in shots['local'].items() if '/walk/' in k)
    assert Counter(v[8] for v in shots['local'].values())=={'*':1872,'.':912}
    for k,v in shots['local'].items():
        assert shots['local']['wayfinder/'+k.split('/',1)[1]]==v
    case.update(activeRooms=rooms,movingSight=sight,pairs=PAIRS,floorPoints=len(masks['floor']),floorHash=digest(masks['floor']),
                masks=local(masks['results'],shots['local']))
    case['shots']=dict(sha256=digest(data[1]))
    for group in ('local','spawn'):
        rows=shots[group]
        case['shots'][group]=dict(centre=outcomes(v[8] for v in rows.values()),
            all=outcomes(''.join(rows.values())),
            recipientsByPair=Counter({pair:sum(v.count('*') for k,v in rows.items() if '/'.join(k.split('/')[1:3])==pair)
                       for pair in sorted({'/'.join(k.split('/')[1:3]) for k,v in rows.items() if '*' in v})}))
    edges=[read(stage+'-edges') for stage in ('before','after')]
    assert [e['revision'] for e in edges]==revisions
    off=delta(*[e['rows'] for e in edges])
    samples=edges[1]['rows']
    assert len(samples)==120 and off['counts']['webglBefore']==288 and off['counts']['canvasBefore']==96
    angles={}
    for key,row in samples.items():
        name,num,team,stance,idx=key.split('/')
        assert shots['local'][f'wayfinder/{name}/{num}/{team[0]}/{stance}'][int(idx)]=='*'
        assert len(row['webgl'])==3 and len(row['canvas'])==1
        angles[key]=[row['webgl'][0]['visible'],row['canvas'][0]['visible']]
    blocked={}
    for key in angles:
        site,num,team,stance,idx=key.split('/')
        pose=f'{site}/{num}'
        source,dest=PAIRS[pose][::1 if team=='amber' else -1]
        indices=[i for i,v in enumerate(shots['local'][f'wayfinder/{pose}/{team[0]}/{stance}']) if v=='*']
        block=dict(observer=source,target=dest,accepted=indices)
        assert blocked.setdefault(pose+'/'+team,block)==block
    assert len(blocked)==10
    case['offCentre']=dict(comparison=off,samples=len(samples), angles=angles, sha256=digest(samples),
        offsets=shots['offsets'],originalBlindDirections=blocked,
        webglVisible=sum(bool(v[0]) for v in angles.values()),softwareVisible=sum(bool(v[1]) for v in angles.values()))
    spawnKeys={k for k,v in shots['spawn'].items() if v[8]!='.'}
    assert {k.split('/')[1] for k in spawnKeys}=={'c1','c5'} and all('/a7/' in k for k in spawnKeys)
    for k,s in shots['local'].items():
        if k.startswith('wayfinder/') and '/'.join(k.split('/')[1:3]) in PAIRS and '7' in s:
            assert k.startswith('wayfinder/walk/approach/a/')
    case['shots']['approach']=outcomes(shots['local']['wayfinder/walk/approach/a/SS'])
    for view in [report['comparison'],off]:
        assert not view['changes'], list(view['changes'])[:10]
    assert case['offCentre']['webglVisible']==case['offCentre']['softwareVisible']==96
    assert all(bool(web)==bool(canvas) for web,canvas in angles.values())
    report['rosevault']=case
    return report


if __name__=='__main__':
    root,before,after=(Path(s).resolve() for s in argv[1:4])
    report=verify(root,before,after)
    out=root/'verified'
    out.mkdir(exist_ok=True,parents=True)
    write(out/'regression.json',report)
    print(report['rosevault']['masks']['groups'])
