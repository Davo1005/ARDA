"""Verify Wayfern replay and traversal outputs from the two published builds."""
import json
import re
from pathlib import Path
from sys import argv

from moonwake_regression import SUITES, digest, fields

WORLD = 'cloudbell-conservatory'


def actor_checks(read, motion):
    shifts, details, risks = {}, [], []
    for mode in motion['totals']:
        for group in ('equipment', 'contact', 'parked'):
            a, b = (read(f'motion/{e}/{mode}/{group}') for e in ('before', 'after'))
            assert a['labels'] == b['labels'] and a['observations'].keys() == b['observations'].keys()
            pairs = [(x, b['observations'][k]) for k, x in a['observations'].items()]
            counts = {}
            for field in ('body', 'alpha', 'onBody'):
                delta = [y[field]-x[field] for x, y in pairs]
                states = sum(bool(x[field]) != bool(y[field]) for x, y in pairs)
                assert states == 0
                counts[field] = dict(fewer=sum(t < 0 for t in delta), more=sum(t > 0 for t in delta),
                                     min=min(delta), max=max(delta), visibilityChanges=states)
            shifts[mode+'/'+group] = dict(pairs=len(pairs), **counts)
            for key, x in a['observations'].items():
                y = b['observations'][key]
                assert x['unobstructed'] == y['unobstructed']
                if x['bodyHash'] != y['bodyHash']:
                    risks.append([mode,key])
                    assert group=='equipment' and abs(x['body']-y['body']) <= 1 and abs(x['alpha']-y['alpha']) <= 64
                    detail = ('body', 'alpha', 'onBody', 'bodyHash')
                    details.append(dict(mode=mode, key=key, pulse=a['labels'][key]['pulse'],
                                        before=fields(x,*detail), after=fields(y,*detail)))
    assert sorted(risks) == sorted(motion['alphaOrLostPlayer'])
    pixels = {(row['mode'],row['key']):row for row in read('motion/pixels')}
    assert sorted(pixels) == sorted(map(tuple,risks))
    for item in details:
        sample = pixels[item['mode'],item['key']]
        item.update(fields(sample,'attribution','xyBeforeAfterAlpha'))
        a, b = item['before'], item['after']
        points = item['xyBeforeAfterAlpha']
        assert sum(y-x for _,_,x,y in points) == b['alpha']-a['alpha']
        assert sum(bool(y)-bool(x) for _,_,x,y in points) == b['body']-a['body']
    return dict(strictAlphaPassed=not risks, changedAlphaMasks=len(risks), deltas=shifts, detail=details)


def verify(root):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    motion, native = read('motion/sealed/wayfern-sight'), read('native/sealed/comparison')
    info, sight = motion['builds'], read('sight')
    assert motion['nativeMatched'] and all(not row['failures'] for row in motion['background'].values())
    masks = actor_checks(read, motion)
    assert motion['pairedComparisons'] == 17712
    assert not any(motion['floorLookup'][k] for k in ('heightChanges', 'materialChanges'))
    assert not any(sight[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    assert [info[e]['revision'] for e in info] == [sight['priorRevision'], sight['revision']]
    assert native['arrivalFirsts']['races'] == 128
    route = read('after-routes')
    assert read('before-routes') == route and len(route['worlds']) == 24
    assert all([t['spawnSlots'] for t in w['teams']] == [8, 8] for w in route['worlds'])
    assert len(read('balance')) == 24 and all(r['baseLines'] == r['sectorLines'] for r in read('balance'))
    rooms, audio, nav, tours, walks = {}, {}, {}, {}, {}
    for e, pub in zip(('before', 'after'), native['publications'], strict=True):
        assert pub['mapRevision'] == info[e]['revision'] and pub['serverSha256'] == info[e]['serverSha256']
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
            assert row['MapRevision'] == pub['mapRevision'] and row['deviceUsers'] and row['botToBotImpacts']
            rooms[e].append(fields(row, 'mode', 'sample', 'elapsedSeconds', 'snapshots',
                                   'deviceUsers', 'botToBotImpacts', 'firstObservedSeconds'))
        audio[e] = read(e+'-audio')
        assert audio[e]['defaults'] == dict(bed=False, steps=False)
        assert audio[e]['persisted'] and audio[e]['mutedMixStops'] and not audio[e]['pageErrors']
        assert audio[e]['stepsOnlyHasNoBedSources'] and not audio[e]['hiddenOnNavigation']['sources']
        for panel in ('twin-gauges', 'roof-vent'):
            cards = read(e+'-panels/'+panel)
            assert len(cards) == 2 and {c['width'] for c in cards} == {320, 1120}
            assert all(c['revision'] == pub['mapRevision'] and c['scenicReturn'] and c['directOutpostReturn']
                       and c['directTourExit'] and c['muted'] and not c['pageErrors'] for c in cards)
        tours[e] = read(e+'-tour/petal')
        walks[e] = []
        for path in ('walk', 'portrait/walk'):
            walk = read(e+'-walk/'+path)
            assert not walk['browserErrors'] and walk['resumedFromFirstStop']
            assert walk['replayed'] and walk['reloadedCompleted'] and walk['hiddenAndReopened']
            walks[e].append(fields(walk, 'input', 'stops', 'finishClue'))
    assert walks['before'] == walks['after']
    returns = [read('native/sealed/'+e+'-cloudbell-returns') for e in ('before', 'after')]
    links = ('mapSha256', 'archiveSha256', 'protections', 'doorReturns', 'trips', 'bots')
    assert fields(returns[0], *links) == fields(returns[1], *links)
    for row, edition in zip(returns, ('before', 'after')):
        assert row['revision'] == info[edition]['revision'] and row['serverSha256'] == info[edition]['serverSha256']
    row = returns[1]
    for trip in row['trips']:
        assert {r['id'] for r in trip['rooms']} == {'fern-nursery', 'seed-hall', 'rain-chain-court'}
    circuits = dict(doors=sum(len(r['doors']) for r in row['doorReturns']),
                    shelters=sum(len(r['shelterReturns']) for r in row['doorReturns']),
                    patrolLegs={r['team']: len(r['turns']) for r in row['bots']},
                    circuits=[fields(r, 'team', 'crouch', 'totalTicks', 'totalMetres', 'spawnError')
                              for r in row['trips']], sha256=digest(fields(row, *links)))
    cards = {}
    for mode in ('normal', 'software'):
        shots = [read(f'{e}-postcards/{mode}/results') for e in ('before', 'after')]
        for r in shots:
            assert r['mode'] == mode and r['rainMotionAndReducedMotion'] and not r['errors']
            assert [x['direction'] for x in r['bypass']] == ['east', 'west', 'west']
            assert 'blocked' in r['direct'] or 'reached' in r['direct']
            assert sum('specimen' in photo for photo in r['nursery']) == 4
            assert any(x.get('courtPavingVesselsAndArchiveChecks') for x in r['court'])
        for path in ('court', 'nursery'):
            assert all(x['exactFrame'] for row in shots for x in row[path])
            assert [x['caption'] for x in shots[0][path]] == [x['caption'] for x in shots[1][path]]
        cards[mode] = dict(rainCourt=len(shots[0]['court']), fernNursery=len(shots[0]['nursery']),
                           exactCaptures=True, sameCaptions=True, reducedMotionStable=True,
                           waypoint=[8, 3], tests={e: fields(r, 'direct', 'bypass')
                                                  for e, r in zip(('before', 'after'), shots)})
    pulse = read('before-nav')['pulseGeometry']
    assert pulse == read('after-nav')['pulseGeometry']
    retained = []
    for a, b in zip(tours['before'], tours['after'], strict=True):
        assert not a['errors'] and not b['errors'] and a['width'] == b['width']
        delta = []
        for v, u in zip(a['visits'], b['visits'], strict=True):
            assert fields(v, 'step', 'text', 'camera') == fields(u, 'step', 'text', 'camera')
            delta.append(round(u['sceneHeight'] - v['sceneHeight'], 4))
        retained.append(dict(width=a['width'], visits=len(delta), sceneHeightDeltaPx={v: delta.count(v) for v in sorted(set(delta))}))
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
    assert len(sectors) == 24
    paths, static, lights, cover = read('paths'), read('static')['sectors'], read('lighting')['worlds'], read('cover/cover')
    assert len(cover) == len(static) == len(lights) == 24
    painted = {WORLD, 'saffron-tideworks'}
    assert {c['key'] for c in cover if c['before'] != c['after']} == painted
    assert not any(row['pictureChanged'] for row in cover if row['key'] not in painted)
    surface = {e: read(f'motion/{e}-surface') for e in info}
    assert all(r['samples'] == 29161 and r['revision'] == info[e]['revision'] for e,r in surface.items())
    assert surface['before']['sha256'] == surface['after']['sha256']
    assert all(r['differences'] == 0 for r in static)
    assert all(h['culledPixelDifferences'] == h['cachedPixelDifferences'] == 0 for r in lights for h in r['headings'])
    view_rows = read('views')['sectors']
    assert len(view_rows) == 24 and all(r['beforeCameras'] == r['afterCameras'] for r in view_rows)
    assert all(r['previousAtPrevious'] == r['finalAtFinal'] for r in view_rows if r['before'] == r['after'])
    atlas = read('atlas/glint-atlas')['runs']
    assert len(atlas) == 2 and all(not r['issues'] and len(r['checked']) == 72 for r in atlas)
    sweep = read('sweep')
    assert len(sweep) == 6 and all(r['facingGoalPassed'] and r['blockedVia'] == 0 for r in sweep)
    assert sum(r['blockedDirect'] for r in sweep) > 0
    def transcript(check):
        raw = (root / ('after-'+check+'.txt')).read_bytes()
        assert raw == (root / ('before-'+check+'.txt')).read_bytes()
        return raw.decode('utf-16' if raw.startswith(b'\xff\xfe') else 'utf-8-sig')
    guides = re.search(r'(\d+) walks, (\d+) stops, (\d+) matching camera frames', transcript('walks'))
    exits = re.findall(r'Passed (\d+) checkpoint', transcript('exit'))
    assert guides and exits and len(paths) == 286
    replay, timing = read('replay'), read('inspection')
    pixels = replay['beforeAfterPixels']['high']
    assert pixels['actorIdsMatchEveryFrame'] and replay['layoutMatches']
    for field in ('staticAlphaMismatch', 'actorDepthMaskMismatch', 'actorUncoveredMaskMismatch'):
        assert pixels[field] == 0
    for e, d in replay['editions'].items():
        assert d['dllSha256'] == info[e]['serverSha256']
        assert timing[e] == d['mapRevision'] == info[e]['revision']
        assert d['frontlinesSha256'] == route['layoutSha256']
    overview = dict(
        releases=native['publications'], browser=replay['browser'],
        access=dict(worlds=len(route['worlds']), teams=2, seatsEach=8, cloudbell=next(
            r for r in route['worlds'] if r['world'] == WORLD), identicalRoutesSha256=digest(route),
            unchangedSpawnSight=len(read('balance'))),
        bots=dict(identicalVisits=sum(visits.values()), visitsPerWorld=visits,
                  visitsSha256=digest({k: v['visits'] for k, v in nav['after'].items()}),
                  pulseGeometryChecks=len(pulse),
                  liveRooms={e: len(read(e+'-nav')['liveRooms']) for e in info}, cloudbell=rooms),
        openings=dict(suites=SUITES, uniqueWorlds=len(sectors), racesInMatchingSummaries=sum(s['races'] for s in sectors.values()),
                      summariesSha256=digest(sectors)),
        eastFloor=surface, revisedCover={r['key']: fields(r, 'before', 'after', 'pictureChanged') for r in cover if r['key'] in painted},
        revisedGeometry={r['name']: fields(r, 'previousAtPrevious', 'finalAtFinal') for r in view_rows if r['before']!=r['after']},
        cloudbell=dict(masks=masks, returns=circuits, postcards=cards, sight=sight, changedColourPairs=len(motion['changes']), **fields(motion, 'nativeMatched', 'nativeWalks', 'floorLookup', 'floorGrid',
                                           'pairedComparisons', 'totals', 'laneExposure',
                                           'alphaOrLostPlayer', 'background')),
        retained=dict(directedPaths=len(paths), identicalCameraFrames=sum(p['matchingFrames'] for p in paths),
                      pathsSha256=digest(paths), walks=int(guides[1]), stops=int(guides[2]),
                      identicalGuideFrames=int(guides[3]), checkpointHeadingPairs=sum(map(int, exits)),
                      vent=retained, footpaths=walks['after'], panels=['Twin gauges', 'Roof vent'],
                      atlas={r['width']: len(r['checked']) for r in atlas}),
        retainedCoverFrames=sum(not row['pictureChanged'] for row in cover), staticRendererComparison=dict(frames=sum(r['frames'] for r in static),
            differences=sum(r['differences'] for r in static), cullingAndCacheHeadings=sum(len(r['headings']) for r in lights)),
        audio=audio)
    return {'regression': overview, 'cloudbell': native, 'inspection': timing, 'replay': replay,
            'steering': sweep}


if __name__ == '__main__':
    if len(argv) != 3 or not __debug__:
        raise SystemExit('python game/qa/wayfern_regression.py SCRATCH OUTPUT')
    reports = verify(Path(argv[1]))
    out = Path(argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for name, data in reports.items():
        (out / (name+'.json')).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n',
                                          encoding='utf-8', newline='\n')
    print('Strict actor mask equality:', reports['regression']['cloudbell']['masks']['strictAlphaPassed'])
    print('Verified all 24 worlds, retained routes, Cloudbell motion, audio and replay')
