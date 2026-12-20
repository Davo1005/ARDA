"""Verify cross-map navigation and two focused controls for Clasp and Imprint."""
from hashlib import sha256
import json
from pathlib import Path
from sys import argv

from frontline_render_check import write
from moonwake_regression import digest, fields
import sunplume_checks as prior


def active_rooms(data):
    assert data['worldCount']==24 and data['seatsPerTeam']==8 and data['teams']==2 and data['physicsHz']==60
    assert len(data['liveRooms'])==31
    result=[]
    for r in sorted(data['liveRooms'],key=lambda v:(v['world'],v['mode'],v['botCount'])):
        travel=r['travelMetres']
        assert len(travel)==r['botCount'] and min(travel.values())>1 and r['snapshots']
        if r['mode']=='zone-control':
            assert r['botsEnteringZone']>0
        if r['mode']=='relay-run':
            assert r['relayCarrierTeams']
        if r['botCount']==1:
            assert r['highestScore']>0
        result.append(dict(**fields(r,'world','mode','botCount','snapshots','botsEnteringZone','botsUsingDevice',
                                    'relayCarrierTeams','highestScore'), minTravelM=round(min(travel.values()),3)))
    return result


def stations(read, nav):
    before, after = [read(e+'-views') for e in nav]
    assert set(before)==set(after)==set(nav['after'])==set(nav['before']) and len(before)==24
    assert {key for key in before if before[key]['revision']!=after[key]['revision']} == {'melbourne'}
    for world, entry in after.items():
        for e, views in zip(nav,(before,after)):
            assert views[world]['revision']==nav[e][world]['geometryRevision']
        keys=['crew','cover','machine','actor','rigs','color']
        assert fields(entry,*keys)==fields(before[world],*keys),world
        for stop in keys[:3]:
            assert entry[stop]['clearance']>.45 and entry[stop]['moved']>=.75 and len(entry[stop]['hashes'])==2
        for rig,choice in zip(entry['rigs'],prior.RIVALS,strict=True):
            assert (rig['team'],rig['model'],rig['slot'])==choice
            assert len(rig['samples'])==6
            assert {(s['tier'],s['crouching']) for s in rig['samples']}=={
                (tier,low) for tier in (0,.5,1) for low in (False,True)}
            assert all(0<s['visible']<=s['silhouette'] and len(s['visibleHash'])==len(s['fullHash'])==64
                       for s in rig['samples'])
        images = entry['color']['frames']
        assert set(images)=={'WebGL','Canvas'} and all(len(set(v))==len(v)==2 for v in images.values())
    return dict(rigs=prior.RIVALS,actorMasks=720,clearDepthMasks=720,staticRgba=144,colourPerRenderer=48,
                beforeSha256=digest(before),afterSha256=digest(after))


def ink_checks(read, info):
    sights=read('ink-sight')
    damage=read('ink-damage')
    routes=read('ink/sealed/comparison')
    targets=read('ink-samples')
    assert damage['before']['acceptedShots']==damage['after']['acceptedShots']==115976
    assert damage['before']['fixtures']==damage['after']['fixtures']
    assert damage['comparison']['passed'] and damage['before']['damage']==damage['after']['damage']
    assert targets['before']==targets['after'] and len(targets['after'])==25
    assert all(all(row) for row in targets['after'].values())
    assert [sights['priorRevision'],sights['revision']]==[r['revision'] for r in info.values()]
    assert sights['samples']==92160 and not any(sights[k] for k in ('screened','exposed','positionChanges','relocatedSamples'))
    assert routes['samples']==17468 and len(routes['patrols'])==2 and routes['routeCount']==32
    assert all(r['legs']==10 and not r['wallContacts'] for r in routes['patrols'].values())
    assert routes['exposure']['trials']==128
    assert all(v['accepted']==244 for v in routes['exposure']['roomShots'].values())
    rooms={}
    for e,p in zip(info,routes['publications'],strict=True):
        target=info[e]
        rr=read(e+'-ink-rooms')
        assert p['serverSha256']==target['serverSha256']==damage[e]['serverSha256']==rr['serverSha256']
        assert p['mapRevision']==target['revision']==damage[e]['mapRevision']
        assert read('ink/sealed/'+e+'-ink')['equalities']==routes['equalities']
        assert len(rr['observations'])==4
        rooms[e]=[]
        for row in rr['observations']:
            assert row['MapRevision']==target['revision'] and row['elapsedSeconds']>=90
            assert row['snapshots'] and row['deviceUsers'] and row['botToBotImpacts']
            rooms[e].append(fields(row,'mode','sample','snapshots','elapsedSeconds','deviceUsers','botToBotImpacts'))
        for stop in ('on-air','delivery-lane'):
            panels=read(e+'-panels/'+stop)
            assert {v['width'] for v in panels}=={320,1120}
            assert all(v['revision']==target['revision'] and v['scenicReturn'] and v['directOutpostReturn']
                       and v['directTourExit'] and not v['pageErrors'] for v in panels)
    return dict(**fields(routes,'publications','routeCount','samples','patrols','signedPhysical','equalities'),
                movingShots=routes['exposure']['roomShots'], sight=sights,
                stationary=fields(damage['after'],'acceptedShots','fixtures'),damageSha256=digest(damage['after']['damage']),
                occupiedPixels=targets['after'],rooms=rooms)


def verify(root, before, after, out):
    def read(key):
        return json.loads((root/(key+'.json')).read_bytes())

    nav, builds, stages, rooms = {}, {}, {}, {}
    for edition, folder in [('before', before), ('after', after)]:
        data=read(edition+'-nav')
        rows=nav[edition]={r['world']:r for r in data['results']}
        assert not data['errors'] and len(rows)==24 and set(rows)=={r['world'] for r in data['liveRooms']}
        assert all(r['reachableCover'] and r['deckTraces'] and all(v['arrived'] for v in r['visits']) for r in rows.values())
        assert all(r['stalledRouteReplans'] and r['alternateLaneCells'] and r['deckTraces']==4 for r in rows.values())
        assert len(data['pulseGeometry'])==22 and data['pulseGeometry']==read('before-nav')['pulseGeometry']
        rooms[edition]=active_rooms(data)
        builds[edition]=dict(revision=rows["gyumri"]['geometryRevision'],
            serverSha256=sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest(),
            rendererSha256=sha256((folder/'wwwroot/world-renderer.js').read_bytes()).hexdigest())
        stages[edition]=prior.package(folder, builds[edition])
    assert stages['before']['layoutSha256']==stages['after']['layoutSha256']
    assert stages['before']['mapManifestSha256']==stages['after']['mapManifestSha256']
    assert builds['before']['rendererSha256']==builds['after']['rendererSha256']
    assert stages['before']['plateManifestSha256']==stages['after']['plateManifestSha256']
    assert [fields(r,'world','mode','botCount') for r in rooms['before']]==[
        fields(r,'world','mode','botCount') for r in rooms['after']]
    race={}
    for suite in prior.SUITES:
        paired = read('after-'+suite)
        assert paired['baseline']==read('before-'+suite)['baseline']
        for stage, side in zip(nav,['baseline','candidate']):
            assert paired[side]['serverSha256'] == builds[stage]['serverSha256']
        assert paired['candidateBotGameplay']['navReportSha256']==sha256((root/'after-nav.json').read_bytes()).hexdigest()
        for a,b in zip(paired['baseline']['sectors'],paired['candidate']['sectors'],strict=True):
            assert all(a[k]==b[k] for k in ('name','summary','sides','legs'))
            name=a['name']
            row=dict(**fields(a['summary'],'races','cyanFirstEntries','amberFirstEntries','tiedEntries',
                              'medianFirstContactSeconds','medianFirstDeckSeconds'),
                     outcomeSha256=digest(fields(a,'name','summary','sides','legs')))
            assert race.setdefault(name,row)==row
    assert len(race)==24 and sum(r['races'] for r in race.values())==3072
    def match(key):
        a,b = [read(e+'-'+key) for e in nav]
        assert a==b,key
        return b
    def both(label):
        return [read(e+'-'+label) for e in nav]
    visits = {k:r['visits'] for k,r in nav['after'].items()}
    assert visits == {k:r['visits'] for k,r in nav['before'].items()}
    assert sum(map(len,visits.values()))==2368
    assert set(v['team'] for rows in visits.values() for v in rows)=={'cyan','amber'}
    assert all(len({(r['team'],r['slot']) for r in rows})==16 for rows in visits.values())
    route = match('routes')
    assert all([t['spawnSlots'] for t in w['teams']]==[8,8] for w in route['worlds'])
    assert len(route['worlds'])==24 and sum(w['coverCount'] for w in route['worlds'])==150
    assert len(read('balance'))==24 and all(r['baseLines']==r['sectorLines'] for r in read('balance'))
    paths = read('paths')
    assert len(paths)==286 and sum(p['matchingFrames'] for p in paths)==196788
    for key in ('exit','walks'):
        assert (root/f'before-{key}.txt').read_bytes() == (root/f'after-{key}.txt').read_bytes()
    walks = (root/'after-walks.txt').read_bytes()
    assert '22 walks, 76 stops, 9002 matching camera frames' in walks.decode('utf-16' if walks.startswith(b'\\xff\\xfe') else 'utf-8-sig')
    assert len(match('direct'))==24
    turn=match('bend')
    assert [row['hz'] for row in turn['trials']]==[30,60]
    for row in turn['trials']:
        assert (row['starts'],row['blocked'],row['withSideStepBlocked'],row['projectedBlocked'])==(55,10,0,0)
        assert row['sample']==dict(x=-14.045,z=18.95,reached=False)
    walksInk={}
    for a in ('walk/walk','walk/portrait/walk'):
        walksInk[a]=both(a)
        for v in both(a):
            assert v['resumedFromFirstStop'] and v['replayed'] and v['reloadedCompleted'] and not v['browserErrors']
        assert both(a)[0]['stops']==both(a)[1]['stops']
        assert all(len(v['feet'])==3 and v['restoredLegacyYerevanCheckpoint'] for v in both(a))
    audio = dict(zip(nav,both('audio')))
    for stage, v in audio.items():
        assert v['defaults']==dict(bed=False,steps=False) and v['persisted'] and v['mutedMixStops']
        assert v['stepsOnlyHasNoBedSources'] and not v['hiddenOnNavigation']['sources'] and not v['pageErrors']
        assert v['waitingRoom']['roomAfterClosingExplore']=='silent'
    gates=both('gate')
    assert gates[0]['signs']==gates[1]['signs'] and gates[0]['results']==gates[1]['results']
    gateMasks=sum(len(r['masks']) for r in gates[1]['results'])
    assert gateMasks==720
    sight=read('sight')
    assert sight['samples']==92160 and not any(sight[k] for k in ('screened','exposed','positionChanges','relocatedSamples'))
    assert [sight['priorRevision'],sight['revision']] == [e['revision'] for e in builds.values()]
    fixed=read('static')['sectors']
    lights=read('lighting')['worlds']
    assert len(lights)==len(fixed)==24 and not any(r['differences'] for r in fixed)
    assert all(h['culledPixelDifferences']==h['cachedPixelDifferences']==0 for r in lights for h in r['headings'])
    ink={e:dict(revision=items['melbourne']['geometryRevision'],serverSha256=builds[e]['serverSha256'])
         for e,items in nav.items()}
    routes=prior.routes(root,read,builds)
    report=dict(worlds=24, starts=384, routesSha256=digest(route), cover=150, visits=2368,
                visitHashByWorld={k:digest(v) for k,v in visits.items()}, races=race,
                maximumOffsetM=max(v['missMetres'] for rows in visits.values() for v in rows),
                liveRooms=rooms, files=stages, audio=audio, staticFrames=sum(r['frames'] for r in fixed),
                floorChecks=sum(r['floorSamples'] for r in fixed), lightingHeadings=sum(len(r['headings']) for r in lights),
                guidedWalks=22, stops=76, guidedFrames=9002, directedPaths=286, pairedFrames=196788,
                storyExits=24, stations=stations(read,nav),
                deckRays=sum(v['deckTraces'] for v in nav['after'].values()),
                coverChecks=read('after-nav')['pulseGeometry'],
                coalclay=dict(releases=builds, sight=sight, routes=routes,
                              gateMasks=gateMasks, gateSha256=digest(gates[1]['results'])),
                ink=ink_checks(read,ink), walks=walksInk, turn=turn)
    out.mkdir(parents=True, exist_ok=True)
    write(out/'regression.json',report)
    print('Verified 24 worlds and the two native controls.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled')
    if len(argv)!=5:
        raise SystemExit('Expected SCRATCH BEFORE AFTER OUTPUT')
    verify(*map(Path,argv[1:]))
