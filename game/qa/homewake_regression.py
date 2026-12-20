"""Verify Homewake replay and traversal outputs from the two published builds."""
import json
import re
from hashlib import sha256
from pathlib import Path
from sys import argv

from drawell_regression import package
from underleaf_regression import compare_orchard
from moonwake_regression import SUITES, digest, fields

WORLD = 'saffron-tideworks'


def positions(read, info):
    a, b = (read(e+'-views') for e in info)
    assert len(a) == len(b) == 24 and a.keys() == b.keys()
    per_map = {}
    for world, prior in a.items():
        final = b[world]
        if world == WORLD:
            assert prior['revision'] == info['before']['revision']
            assert final['revision'] == info['after']['revision']
        else:
            assert prior['revision'] == final['revision']
        matched = fields(final, 'crew', 'cover', 'machine', 'actor', 'samples')
        assert fields(prior, *matched) == matched, world
        for name in ('crew', 'cover', 'machine'):
            stop = final[name]
            assert stop['clearance'] > .45 and stop['moved'] >= .75 and len(stop['hashes']) == 2
        probes = final['samples']
        assert len(probes) == 6 and all(x['visible'] for x in probes)
        per_map[world] = dict(actorPixels=[t['visible'] for t in probes], sha256=digest(matched))
    return dict(views=len(a)*3, unchangedRgba=len(a)*6, actorProbes=len(a)*6,
                worlds=per_map, saffronAfter=b[WORLD])


def compare_bed(root, read):
    """Recheck the six original Rain Gardens puzzle paths and the exact downloads."""
    runs = []
    before, after = [read(e+'-bed/tour') for e in ('before', 'after')]
    assert len(before) == len(after) == 6
    for a, b in zip(before, after, strict=True):
        names = ('mode', 'width', 'motion', 'pose', 'unzoomed', 'keys')
        assert fields(a, *names) == fields(b, *names)
        assert a['bed']['steps'] == b['bed']['steps']
        steps = a['bed']['steps']
        assert len(steps) == 12 and steps[-1]['stage'] == 'open'
        assert {tuple(v['order']) for v in steps} == {(4, 2, 0), (2, 0, 4)}
        captures = {}
        for stage, r in [('before', a), ('after', b)]:
            assert [v['slot'] for v in r['taps']] == [2, 0, 4]
            image = r['bed']['postcard']
            if image:
                assert image['caption'] == 'Ninth bed' and image['exactFrame']
                captures[stage] = sha256((root/(stage+'-bed')/image['file']).read_bytes()).hexdigest()
                assert captures[stage] == image['sha256']
        assert not captures or len(captures) == 2
        runs.append(dict(**fields(a, *names), steps=len(steps), stepsSha256=digest(steps),
                         exactDownloads=captures))
    assert sum(bool(r['exactDownloads']) for r in runs) == 3
    return runs


def verify(root, routes, before, after):
    def read(name, folder=root):
        return json.loads((folder / (name + '.json')).read_bytes())

    native, sight = read('comparison', routes), read('sight')
    publications = native['publications']
    assert len(publications) == 2 and publications[0]['mapRevision'] != publications[1]['mapRevision']
    packages = package(before, publications[0])
    assert packages == package(after, publications[1])
    info = {e:dict(revision=p['mapRevision'], serverSha256=p['serverSha256'])
            for e,p in zip(('before','after'),publications, strict=True)}
    stops = positions(read, info)
    damage = read('damage')
    baseline, final = damage['before'], damage['after']
    assert damage['comparison']['passed'] and damage['world'] == WORLD
    assert fields(baseline, 'damage', 'focal', 'uniformSweep') == fields(final, 'damage', 'focal', 'uniformSweep')
    for edition, row in info.items():
        result = damage[edition]
        assert row['revision'] == result['revision']
        assert row['serverSha256'] == result['serverSha256']
        assert result['focalShots'] == 72 and result['sweepShots'] == 26112
        assert result['acceptedShots'] == 26184 and result['interceptions'] == 0
        assert not any(result['centreHitsByDirection'].values())
        assert {t['model'] for t in result['uniformSweep']} == {'signal', 'wayfinder', 'fitter'}
        assert all(t['shots'] == 8704 and t['centreHits'] == 0 and t['intendedHits'] == 112
                   for t in result['uniformSweep'])
    assert native['samples'] == 30438 and native['splitWindows'] == 100 and native['oneTickOpenings'] == 2
    assert not any(sight[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    assert [info[e]['revision'] for e in info] == [sight['priorRevision'], sight['revision']]
    assert sight['samples'] == 92160 and sight['serverSha256'] == info['after']['serverSha256']
    assert native['arrivalFirsts']['races'] == 128
    route = read('after-routes')
    assert packages['layoutSha256'] == route['layoutSha256']
    assert read('before-routes') == route and len(route['worlds']) == 24
    assert all([t['spawnSlots'] for t in w['teams']] == [8, 8] for w in route['worlds'])
    assert len(read('balance')) == 24 and all(r['baseLines'] == r['sectorLines'] for r in read('balance'))
    rooms, audio, nav, tours, walks = {}, {}, {}, {}, {}
    for e, pub in zip(('before', 'after'), publications, strict=True):
        bots = read(e+'-nav')
        assert not bots['errors'] and bots['worldCount'] == len(bots['results']) == 24
        nav[e] = {r['world']: r for r in bots['results']}
        assert set(nav[e]) == {r['world'] for r in bots['liveRooms']}
        assert nav[e][WORLD]['geometryRevision'] == pub['mapRevision']
        for r in nav[e].values():
            assert r['reachableCover'] and r['deckTraces'] and all(v['arrived'] for v in r['visits'])
        battles = read(e+'-rooms')
        assert battles['serverSha256'] == pub['serverSha256'] and len(battles['observations']) == 4
        rooms[e] = []
        for row in battles['observations']:
            assert row['MapRevision'] == pub['mapRevision'] and row['deviceUsers'] == 3 and row['botToBotImpacts']
            assert row['elapsedSeconds'] >= 90 and row['snapshots'] > 0
            rooms[e].append(fields(row, 'mode', 'sample', 'elapsedSeconds', 'snapshots',
                                   'deviceUsers', 'botToBotImpacts', 'firstObservedSeconds'))
        audio[e] = read(e+'-audio')
        assert audio[e]['defaults'] == dict(bed=False, steps=False)
        assert audio[e]['persisted'] and audio[e]['mutedMixStops'] and not audio[e]['pageErrors']
        assert audio[e]['stepsOnlyHasNoBedSources'] and not audio[e]['hiddenOnNavigation']['sources']
        for panel in ('open-latch', 'missing-vane'):
            cards = read(e+'-panels/'+panel)
            assert len(cards) == 2 and {c['width'] for c in cards} == {320, 1120}
            assert all(c['revision'] == pub['mapRevision'] and c['scenicReturn'] and c['directOutpostReturn']
                       and c['directTourExit'] and c['muted'] and not c['pageErrors'] for c in cards)
        tours[e] = read(e+'-tour/tideprint')
        walks[e] = []
        for path in ('walk', 'portrait/walk'):
            walk = read(e+'-walk/'+path)
            assert not walk['browserErrors'] and walk['resumedFromFirstStop']
            assert walk['restoredLegacyYerevanCheckpoint']
            assert walk['replayed'] and walk['reloadedCompleted'] and walk['hiddenAndReopened']
            walks[e].append(fields(walk, 'input', 'stops', 'finishClue'))
            assert walk['scenicDetours'] and all(v['turnedOnReturn'] for v in walk['scenicDetours'])
    # Keep the original under-load observation if we also ran a quieter repeat.
    busy = []
    if (root / 'after-busy-rooms.json').is_file():
        stress = read('after-busy-rooms')
        assert stress['serverSha256'] == info['after']['serverSha256']
        assert len(stress['observations']) == 4
        for room in stress['observations']:
            assert room['MapRevision'] == info['after']['revision']
            assert room['elapsedSeconds'] >= 90 and room['deviceUsers'] and room['botToBotImpacts']
            busy.append(fields(room, *rooms['after'][0]))
    assert walks['before'] == walks['after'] and all(len(x['stops']) == 4 for x in walks['after'])
    direct = read('after-direct')
    assert direct == read('before-direct')
    assert len(direct) == 24 and {v['key'] for v in direct} == set(nav['after'])
    assert all(r['restored']['world'] == r['key'] and r['clue'] for r in direct)
    orchard = compare_orchard(root, read)
    nursery = compare_bed(root, read)
    returns = [read(e+'-saffron-returns', routes) for e in ('before', 'after')]
    links = ('mapSha256', 'archiveSha256', 'protections', 'doorReturns', 'trips', 'bots', 'views', 'contacts')
    assert fields(returns[0], *links) == fields(returns[1], *links)
    for row, edition in zip(returns, ('before', 'after')):
        assert row['revision'] == info[edition]['revision'] and row['serverSha256'] == info[edition]['serverSha256']
    row = returns[1]
    for trip in row['trips']:
        assert {r['id'] for r in trip['rooms']} == {
            'gauge-hall', 'tidal-apron', 'salt-pan-footbridge', 'salt-grading-shed'}
        assert len(trip['sight']) == 50
    contacts = [fields(r, 'route', 'crouch', 'firstSight', 'cyanHit', 'amberHit') for r in row['contacts']]
    assert len(contacts) == 4
    for r in contacts:
        assert r['firstSight'] == r['cyanHit'] == r['amberHit'] == (36 if r['crouch'] else 23)
    assert len(row['views']) == 4 and all(len(t['views']) == 2 for t in row['views'])
    circuits = dict(contactTests=contacts, doors=sum(len(r['doors']) for r in row['doorReturns']),
                    shelters=sum(len(r['shelterReturns']) for r in row['doorReturns']),
                    patrolLegs={r['team']: len(r['turns']) for r in row['bots']},
                    circuits=[fields(r, 'team', 'crouch', 'totalTicks', 'totalMetres', 'spawnError')
                              for r in row['trips']], sha256=digest(fields(row, *links)))
    assert circuits['doors'] == 128 and circuits['shelters'] == 96
    assert circuits['patrolLegs'] == {'cyan':41, 'amber':41}
    pulse = read('before-nav')['pulseGeometry']
    assert pulse == read('after-nav')['pulseGeometry']
    assert {v['width'] for v in tours['before']} == {320, 1120}
    retained = []
    for a, b in zip(tours['before'], tours['after'], strict=True):
        assert not a['errors'] and not b['errors'] and a['width'] == b['width']
        delta, turns = [], []
        for v, u in zip(a['visits'], b['visits'], strict=True):
            assert fields(v, 'step', 'text') == fields(u, 'step', 'text')
            left, right = dict(v['camera']), dict(u['camera'])
            # Permit sub-picoradian rounding in the final eased clinic heading.
            turns.append(abs(left.pop('yaw') - right.pop('yaw')))
            assert left == right and turns[-1] < 1e-13
            delta.append(round(u['sceneHeight'] - v['sceneHeight'], 4))
        assert len(delta) == 35 and not any(delta)
        retained.append(dict(width=a['width'], visits=len(delta), maxYawDeltaRadians=max(turns),
                             sceneHeightDeltaPx={v: delta.count(v) for v in sorted(set(delta))}))
    visits = {}
    for w, a in sorted(nav['before'].items()):
        b = nav['after'][w]
        assert a['visits'] == b['visits']
        visits[w] = len(a['visits'])
    sectors = {}
    for suite in SUITES:
        report = read('after-'+suite)
        assert read('before-'+suite)['baseline'] == report['baseline']
        for e, source in zip(('before', 'after'), ('baseline', 'candidate')):
            assert report[source]['serverSha256'] == info[e]['serverSha256']
        for x, y in zip(report['baseline']['sectors'], report['candidate']['sectors'], strict=True):
            assert all(x[k] == y[k] for k in ('name', 'summary', 'sides', 'legs'))
            assert x['summary']['races'] == 128
            if x['name'] in sectors:
                assert sectors[x['name']] == x['summary']
            sectors[x['name']] = x['summary']
    assert len(sectors) == 24 and sum(visits.values()) == 2368
    fixture = read('fixtures/telltale')
    assert fixture['before'] == info['before']['revision'] and fixture['after'] == info['after']['revision']
    assert not fixture['issues'] and len(fixture['actorMasks']) == 36
    tiers = [t for row in fixture['actorMasks'] for t in row['tiers']]
    assert len(tiers) == 108 and not any(t['gained'] or t['lost'] for t in tiers)
    features = {}
    for mode, data in fixture['renders'].items():
        assert len(data['photos']) == 36 and not any(p['changed'] for p in data['photos'])
        assert len(data['features']) == 108 and len(data['gauge']) == 24
        features[mode] = dict(pairs=36, views=108, gaugeViews=24, sha256=digest(data))
    assert set(features) == {'WebGL','Canvas'}
    equipment = dict(views=features, actorMasks=len(tiers), actorMasksSha256=digest(fixture['actorMasks']),
                     posesSha256=digest(fixture['poses']))
    paths, static, lights = read('paths'), read('static')['sectors'], read('lighting')['worlds']
    assert len(static) == len(lights) == 24
    assert any(r['revision'] == info['after']['revision'] for r in static)
    assert all(r['differences'] == 0 for r in static)
    assert all(h['culledPixelDifferences'] == h['cachedPixelDifferences'] == 0 for r in lights for h in r['headings'])
    atlas = {}
    for e in info:
        rows = read(e+'-atlas/glint-atlas')['runs']
        assert {r['width'] for r in rows} == {320,1120} and len(rows) == 2
        assert all(not r['issues'] and len(r['checked']) == 72 for r in rows)
        atlas[e] = {r['width']: len(r['checked']) for r in rows}
    def transcript(check):
        raw = (root / ('after-'+check+'.txt')).read_bytes()
        assert raw == (root / ('before-'+check+'.txt')).read_bytes()
        return raw.decode('utf-16' if raw.startswith(b'\xff\xfe') else 'utf-8-sig')
    guides = re.search(r'(\d+) walks, (\d+) stops, (\d+) matching camera frames', transcript('walks'))
    exits = re.findall(r'Passed (\d+) checkpoint', transcript('exit'))
    assert guides and exits and len(paths) == 286
    assert tuple(map(int, guides.groups())) == (22, 76, 9002) and sum(map(int, exits)) == 9780
    replay, timing = read('replay'), read('inspection')
    pixels = replay['beforeAfterPixels']['high']
    assert replay['tape']['sha256'] == '9b3a856745310998fc4e9891892cd6b81e3ac86fcc1891500a6c4a47542174b9'
    assert replay['tape']['frames'] == 143 and replay['tape']['botSeats'] == 15
    assert pixels['actorIdsMatchEveryFrame'] and replay['layoutMatches']
    for field in ('staticAlphaMismatch', 'actorDepthMaskMismatch', 'actorUncoveredMaskMismatch'):
        assert pixels[field] == 0
    assert pixels['staticPixelsOver3'] == pixels['worldPixelsOver3'] == 0
    assert len(timing['blocks']) == 12 and len({r['stop'] for r in timing['blocks']}) == 6
    for e, d in replay['editions'].items():
        assert d['dllSha256'] == info[e]['serverSha256']
        assert timing[e] == d['mapRevision'] == info[e]['revision']
        assert d['frontlinesSha256'] == route['layoutSha256']
        assert timing['stats'][e+'Ms']['samples'] == 288
    overview = dict(
        releases=publications, browser=replay['browser'],
        access=dict(worlds=len(route['worlds']), coverPositions=sum(w['coverCount'] for w in route['worlds']),
                    teams=2, seatsEach=8, tideworks=next(
            r for r in route['worlds'] if r['world'] == WORLD), identicalRoutesSha256=digest(route),
            unchangedSpawnSight=len(read('balance'))),
        bots=dict(identicalVisits=sum(visits.values()), visitsPerWorld=visits,
                  visitsSha256=digest({k: v['visits'] for k, v in nav['after'].items()}),
                  pulseGeometryChecks=len(pulse),
                  liveRooms={e: len(read(e+'-nav')['liveRooms']) for e in info}, tideworks=rooms,
                  parallelHomewakeRooms=busy),
        openings=dict(suites=SUITES, uniqueWorlds=len(sectors), racesInMatchingSummaries=sum(s['races'] for s in sectors.values()),
                      summariesSha256=digest(sectors)),
        files=packages, stations=stops,
        tideworks=dict(returns=circuits, pairedTraceSha256=digest(native), samples=native['samples'],
                       splitWindows=native['splitWindows'], oneTickWindows=native['oneTickWindows'],
                       sight=sight, vane=equipment,
                       damage=fields(baseline, 'acceptedShots', 'interceptions', 'damagingShots',
                                     'focalShots', 'uniformSweep', 'centreHitsByDirection'),
                       matchedDamageLedgerSha256=digest(baseline['damage'])),
        retained=dict(storyReturns=len(direct), storySha256=digest(direct), directedPaths=len(paths), identicalCameraFrames=sum(p['matchingFrames'] for p in paths),
                      pathsSha256=digest(paths), walks=int(guides[1]), stops=int(guides[2]),
                      identicalGuideFrames=int(guides[3]), checkpointHeadingPairs=sum(map(int, exits)),
                      delivery=retained, orchard=orchard, nursery=nursery, footpaths=walks['after'], panels=['Open latch', 'Missing vane'], atlas=atlas),
        staticRendererComparison=dict(frames=sum(r['frames'] for r in static),
            differences=sum(r['differences'] for r in static), floorChecks=sum(r['floorSamples'] for r in static),
            cullingAndCacheHeadings=sum(len(r['headings']) for r in lights)),
        audio=audio)
    return {'regression': overview, 'inspection': timing, 'replay': replay}


if __name__ == '__main__':
    if len(argv) != 6 or not __debug__:
        raise SystemExit('python game/qa/homewake_regression.py SCRATCH NATIVE BEFORE AFTER OUTPUT')
    reports = verify(*map(Path, argv[1:5]))
    out = Path(argv[5])
    out.mkdir(parents=True, exist_ok=True)
    for name, data in reports.items():
        (out / (name+'.json')).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n',
                                          encoding='utf-8', newline='\n')
    print('Verified all 24 worlds, retained walks, delivery, orchard, nursery, audio and match replay')
