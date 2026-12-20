"""Verify Pinion replay and traversal outputs from the two published builds."""
import json
import re
from hashlib import sha256
from pathlib import Path
from sys import argv

from drawell_regression import package
from underleaf_regression import compare_orchard
from homewake_regression import compare_bed
from moonwake_regression import SUITES, digest, fields

WORLD = 'yerevan'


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
                worlds=per_map, rosevaultAfter=b[WORLD])


def market_lane(read, info):
    a, b = (read(e+'-lane') for e in info)
    assert [a['revision'], b['revision']] == [p['revision'] for p in info.values()]
    assert a['floor'] == b['floor'] and a['results'] == b['results']
    samples = [s for r in b['results'] for s in r['samples']]
    assert len(samples) == 360 and all(s['visibleHash'] and s['fullHash'] for s in samples)
    hidden = sum(s['visible'] == 0 for s in samples)
    full = sum(s['visible'] == s['silhouette'] for s in samples)
    unoccluded = sum(s['visibleHash'] == s['fullHash'] for s in samples)
    assert (hidden, full, unoccluded) == (66, 57, 24)
    return dict(floor=b['floor'], hash=digest(b['results']), pairs=15, directions=2,
                resolution=[480, 270], tiers=3, eyeHeightAboveGround=[1.33, .95], targetStances=2,
                samples=len(samples), hidden=hidden, fullPixelCount=full, unoccludedAlpha=unoccluded,
                partialPixelCount=len(samples)-hidden-full)


def train_windows(root, read, info):
    rows = {}
    for stage in info:
        seq = read(stage+'-window/window')
        assert seq['revision'] == info[stage]['revision']
        rows[stage] = seq['frames']
        assert set(seq['frames']) == {'WebGL', 'Canvas'}
        for mode, images in rows[stage].items():
            assert len(images) == 15 and len({x['sha256'] for x in images}) >= 11
            for x in images:
                assert x['sha256'] == sha256((root/(stage+'-window')/x['file']).read_bytes()).hexdigest()
    assert rows['before'] == rows['after']
    return {k:dict(frames=len(v), unique=len({x['sha256'] for x in v}), sha256=digest(v))
            for k, v in rows['after'].items()}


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
    damage, west = read('damage'), read('west')
    # Preserve both verdicts. The strict test rejects the old C1/C5 interception too.
    assert damage['world'] == west['world'] == WORLD
    assert damage['criterion'] == 'all-centres' and west['criterion'] == 'west-approach'
    archive = Path(__file__).resolve().parents[1]/'verification/arda-worlds/fourfold'
    shots = ('uniform', 'damage', 'centreTrials', 'focalRecipients', 'positionsXZ')
    baseline, final = damage['before'], damage['after']
    assert fields(baseline, *shots) == fields(final, *shots)
    assert baseline == west['before'] and final == west['after']
    strict, accepted = damage['comparison'], west['comparison']
    assert not strict['passed'] and accepted['passed']
    assert strict['remainingCentreHits'] == strict['disallowedCentreHits'] == 456
    assert strict['c1CentreInterceptions'] == strict['c5CentreInterceptions'] == 228
    assert accepted['disallowedCentreHits'] == accepted['westHitsAfter'] == 0
    assert strict['newOrTransferredSamples'] == accepted['newOrTransferredSamples'] == 0
    assert strict == read('damage', archive)['comparison']
    assert accepted == read('west', archive)['comparison']
    for edition, pub in info.items():
        result = damage[edition]
        assert pub['revision'] == result['mapRevision'] and pub['serverSha256'] == result['serverSha256']
        assert result['focalShots'] == 720 and result['uniformShots'] == 32256
        assert result['acceptedShots'] == 32976
    assert native['samples'] == 12354 and native['routeCount'] == 32
    exposure = native['exposure']
    assert exposure['trials'] == 128
    assert exposure['roomShots'] == read('comparison', archive)['exposure']['roomShots']
    assert sum(v['accepted'] for v in exposure['roomShots'].values()) == 1952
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
        assert audio[e]['waitingRoom']['roomAfterClosingExplore'] == 'silent'
        for panel in ('radio-link', 'sorter-pause'):
            cards = read(e+'-panels/'+panel)
            assert len(cards) == 2 and {c['width'] for c in cards} == {320, 1120}
            assert all(c['revision'] == pub['mapRevision'] and c['scenicReturn'] and c['directOutpostReturn']
                       and c['directTourExit'] and c['muted'] and not c['pageErrors'] for c in cards)
        tours[e] = read(e+'-train/bellflower')
        walks[e] = []
        for path in ('walk', 'portrait/walk'):
            walk = read(e+'-walk/'+path)
            assert not walk['browserErrors'] and walk['resumedFromFirstStop']
            assert walk['replayed'] and walk['reloadedCompleted'] and walk['hiddenAndReopened']
            walks[e].append(fields(walk, 'input', 'stops', 'finishClue'))
            assert walk['scenicDetours'] and all(v['turnedOnReturn'] for v in walk['scenicDetours'])
    assert walks['before'] == walks['after'] and all(len(x['stops']) == 3 for x in walks['after'])
    direct = read('after-direct')
    assert direct == read('before-direct')
    assert len(direct) == 24 and {v['key'] for v in direct} == set(nav['after'])
    assert all(r['restored']['world'] == r['key'] and r['clue'] for r in direct)
    orchard = compare_orchard(root, read)
    nursery = compare_bed(root, read)
    returns = [read(e+'-rosevault-returns', routes) for e in ('before', 'after')]
    links = ('mapSha256', 'archiveSha256', 'protections', 'doorReturns', 'trips', 'bots', 'views', 'contacts')
    assert fields(returns[0], *links) == fields(returns[1], *links)
    for row, edition in zip(returns, ('before', 'after')):
        assert read(edition+'-return') == row
        assert row['revision'] == info[edition]['revision'] and row['serverSha256'] == info[edition]['serverSha256']
    row = returns[1]
    for trip in row['trips']:
        assert {r['id'] for r in trip['rooms']} == {
            'station-waiting-room', 'station-clockmakers-room', 'karas-jar-yard'}
        assert len(trip['sight']) == 72
    contacts = [fields(r, 'route', 'crouch', 'firstSight', 'cyanHit', 'amberHit') for r in row['contacts']]
    assert len(contacts) == 4
    for r in contacts:
        assert r['firstSight'] == r['cyanHit'] == r['amberHit'] == {
            'platform lane': (20, 32), 'carriage lane': (17, 24)}[r['route']][r['crouch']]
    assert len(row['views']) == 4 and all(len(t['views']) == 2 for t in row['views'])
    circuits = dict(contactTests=contacts, doors=sum(len(r['doors']) for r in row['doorReturns']),
                    shelters=sum(len(r['shelterReturns']) for r in row['doorReturns']),
                    patrolLegs={r['team']: len(r['turns']) for r in row['bots']},
                    circuits=[fields(r, 'team', 'crouch', 'totalTicks', 'totalMetres', 'spawnError')
                              for r in row['trips']], sha256=digest(fields(row, *links)))
    assert circuits['doors'] == 416 and circuits['shelters'] == 96
    assert circuits['patrolLegs'] == {'cyan':53, 'amber':53}
    pulse = read('before-nav')['pulseGeometry']
    assert pulse == read('after-nav')['pulseGeometry']
    assert {v['width'] for v in tours['before']} == {320, 1120}
    retained = []
    for a, b in zip(tours['before'], tours['after'], strict=True):
        assert not a['errors'] and not b['errors'] and a['width'] == b['width']
        delta, turns = [], []
        for v, u in zip(a['visits'], b['visits'], strict=True):
            assert fields(v, 'step', 'text', 'choices', 'stage', 'still') == fields(u, 'step', 'text', 'choices', 'stage', 'still')
            left, right = dict(v['camera']), dict(u['camera'])
            # Permit sub-picoradian rounding in the final eased heading.
            turns.append(abs(left.pop('yaw') - right.pop('yaw')))
            assert left == right and turns[-1] < 1e-13
            delta.append(round(u['sceneHeight'] - v['sceneHeight'], 4))
        assert a['edges'] == b['edges'] == 30 and len(delta) == 50 and not any(delta)
        retained.append(dict(width=a['width'], visits=len(delta), edges=b['edges'], maxYawDeltaRadians=max(turns),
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
    fixture = read('fixtures/bobbin')
    assert fixture['before'] == info['before']['revision'] and fixture['after'] == info['after']['revision']
    assert not fixture['issues'] and len(fixture['actorMasks']) == 72
    tiers = [t for row in fixture['actorMasks'] for t in row['tiers']]
    assert len(tiers) == 216 and not any(t['gained'] or t['lost'] for t in tiers)
    features = {}
    for mode, data in fixture['renders'].items():
        assert len(data['photos']) == 56 and not any(p['changed'] for p in data['photos'])
        counts = {k:len(data[k]) for k in ('features', 'cabinet', 'waybill', 'bobbin')}
        assert counts == dict(features=168, cabinet=24, waybill=24, bobbin=12)
        features[mode] = dict(pairs=56, **counts, sha256=digest(data))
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
    market, windows = market_lane(read, info), train_windows(root, read, info)
    replay, timing = read('replay'), read('inspection')
    pixels = replay['beforeAfterPixels']['high']
    assert replay['tape']['sha256'] == 'b79b9b541f04ca8c6f9def9e067ca1f6e1bcd636fd6d40a7751144e9aa69d5c4'
    assert replay['tape']['frames'] == 144 and replay['tape']['botSeats'] == 15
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
                    teams=2, seatsEach=8, rosevault=next(
            r for r in route['worlds'] if r['world'] == WORLD), identicalRoutesSha256=digest(route),
            unchangedSpawnSight=len(read('balance'))),
        bots=dict(identicalVisits=sum(visits.values()), visitsPerWorld=visits,
                  visitsSha256=digest({k: v['visits'] for k, v in nav['after'].items()}),
                  pulseGeometryChecks=len(pulse),
                  liveRooms={e: len(read(e+'-nav')['liveRooms']) for e in info}, rosevault=rooms),
        openings=dict(suites=SUITES, uniqueWorlds=len(sectors), racesInMatchingSummaries=sum(s['races'] for s in sectors.values()),
                      summariesSha256=digest(sectors)),
        files=packages, stations=stops,
        rosevault=dict(returns=circuits, pairedTraceSha256=digest(native), samples=native['samples'],
                       focusedRoomShots=exposure['roomShots'], sight=sight, station=equipment, market=market,
                       damage=dict(acceptedShots=baseline['acceptedShots'], uniform=baseline['uniform'],
                                   focalShots=baseline['focalShots'],
                                   strict=fields(strict, 'passed', 'newOrTransferredSamples', 'remainingCentreHits',
                                                 'disallowedCentreHits', 'c1CentreInterceptions', 'c5CentreInterceptions'),
                                   west=fields(accepted, 'passed', 'westHitsBefore', 'westHitsAfter', 'newOrTransferredSamples'),
                                   historicalCentreDamageSha256=digest(strict['centreDamage']),
                                   matchedLedgerSha256=digest(fields(final, *shots)))),
        retained=dict(storyReturns=len(direct), storySha256=digest(direct), directedPaths=len(paths), identicalCameraFrames=sum(p['matchingFrames'] for p in paths),
                      pathsSha256=digest(paths), walks=int(guides[1]), stops=int(guides[2]),
                      identicalGuideFrames=int(guides[3]), checkpointHeadingPairs=sum(map(int, exits)),
                      callTrain=retained, window=windows, orchard=orchard, nursery=nursery, footpaths=walks['after'], panels=['Radio link', 'Sorter pause'], atlas=atlas),
        staticRendererComparison=dict(frames=sum(r['frames'] for r in static),
            differences=sum(r['differences'] for r in static), floorChecks=sum(r['floorSamples'] for r in static),
            cullingAndCacheHeadings=sum(len(r['headings']) for r in lights)),
        audio=audio)
    return {'regression': overview, 'inspection': timing, 'replay': replay}


if __name__ == '__main__':
    if len(argv) != 6 or not __debug__:
        raise SystemExit('python game/qa/pinion_regression.py SCRATCH NATIVE BEFORE AFTER OUTPUT')
    reports = verify(*map(Path, argv[1:5]))
    out = Path(argv[5])
    out.mkdir(parents=True, exist_ok=True)
    for name, data in reports.items():
        (out / (name+'.json')).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n',
                                          encoding='utf-8', newline='\n')
    print('Verified all 24 worlds, retained walks, station, orchard, nursery, audio and match replay')
