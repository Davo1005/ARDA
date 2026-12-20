"""Verify Haulback replay and traversal outputs from the two published builds."""
import json
import re
from hashlib import sha256
from pathlib import Path
from sys import argv

from moonwake_regression import SUITES, digest, fields

WORLD = 'kestrel-cableway'


def verify_masks(root, read):
    from highbeam_visibility import compare_builds, MODES

    info, inputs = compare_builds(root / 'motion')
    assert len(inputs['routes']) == 24 and len(inputs['assignments']) == 2
    modes, total = {}, 0
    for mode in MODES:
        snapshots, labels, counts = {}, {}, {}
        for family, size in (('samples',1748), ('held',488)):
            a, b = (read(f'motion/{edition}/{mode}/{family}') for edition in info)
            assert a['revision'] == info['before']['revision'] and b['revision'] == info['after']['revision']
            assert a['labels'] == b['labels'] and len(a['observations']) == size
            assert a['observations'] == b['observations'], (mode, family, 'mask or colour changed')
            assert a['observations'].keys() == a['labels'].keys()
            snapshots.update(a['observations'])
            labels.update(a['labels'])
        assert len(snapshots) == 2236
        total += len(snapshots)
        for key, row in snapshots.items():
            site = labels[key]['site']
            group = counts.setdefault(site, dict(outside=0, clear=0, covered=0, partial=0))
            if not row['unobstructed']:
                group['outside'] += 1
            elif not row['body']:
                group['covered'] += 1
            elif row['body'] == row['unobstructed']:
                group['clear'] += 1
            else:
                group['partial'] += 1
        files = {}
        for edition in info:
            folder = root / 'motion' / edition / mode
            files[edition] = {p.name:sha256(p.read_bytes()).hexdigest() for p in folder.glob('*.png')}
        assert files['before'] == files['after'], (mode,'check individual motion frames')
        assert len(files['after']) == {'360-on':124,'360-off':0,'800-off':45}[mode]
        first = {}
        for path in sorted({key.rsplit('/',1)[0] for key in labels if labels[key]['site'] in ('held','race')}):
            seq = [path+'/'+str(t) for t in range(61)]
            first[path] = dict(sight=next((i for i,k in enumerate(seq) if labels[k]['sight']), None),
                               colour=next((i for i,k in enumerate(seq) if snapshots[k]['onBody']), None))
        modes[mode] = dict(samples=len(snapshots), matchedObservationsSha256=digest(snapshots),
                           labelsSha256=digest(labels), counts=counts, first=first,
                           identicalPngs=len(files['after']), pngManifestSha256=digest(files['after']))
    points = read('motion/before/800-off/pixels')
    assert points == read('motion/after/800-off/pixels') and len(points) == 6
    for label, tick in (('aim',3), ('only-a6',45)):
        row = points[f'c7A-a6B/c7/{label}/20Hz/{tick}']
        assert len(row['pixels']) == 1 and row['pixels'][0]['delta'] > 0 and row['nativeColourCount'] == 0
    return info, dict(controls=total, nativeWalks=len(inputs['routes']), routesAndPosesSha256=digest(inputs),
                      modes=modes, pixelControls=points)


def positions(read, info):
    a, b = (read(e+'-views') for e in info)
    assert len(a)==len(b)==24 and a.keys()==b.keys()
    rows = {}
    for world in a:
        assert all(a[world][k]==b[world][k] for k in ('cover','crew','machine','actor','samples')), world
        if world==WORLD:
            assert a[world]['revision']==info['before']['revision'] and b[world]['revision']==info['after']['revision']
        else:
            assert a[world]['revision']==b[world]['revision']
        probes = a[world]['samples']
        assert len(probes)==6 and all(x['visible'] for x in probes)
        stops = [a[world][k] for k in ('cover','crew','machine')]
        assert all(r['clearance']>.45 and r['moved']>=.75 and len(r['hashes'])==2 for r in stops)
        rows[world]=dict(minClearance=min(r['clearance'] for r in stops), minTravel=min(r['moved'] for r in stops),
                         visiblePixels=[t['visible'] for t in probes], matchedPosesAndImagesSha256=digest(stops))
    return dict(views=len(rows)*3, identicalRawFrames=len(rows)*6, actorProbes=len(rows)*6,
                worlds=rows, kestrel=a[WORLD])


def verify(root):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    native, sight = read('native/sealed/comparison'), read('sight')
    info, motion = verify_masks(root, read)
    stops = positions(read, info)
    damage = read('damage')
    baseline, comparison = damage['before'], damage['after']
    assert damage['comparison']['passed'] and baseline['acceptedShots'] == comparison['acceptedShots'] == 55808
    assert baseline['damage'] == comparison['damage'] and baseline['damagingShots'] == comparison['damagingShots']
    for edition, row in info.items():
        assert row['revision'] == damage[edition]['mapRevision']
        assert row['serverSha256'] == damage[edition]['serverSha256']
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
            assert row['elapsedSeconds'] >= 90 and row['snapshots'] > 0
            rooms[e].append(fields(row, 'mode', 'sample', 'elapsedSeconds', 'snapshots',
                                   'deviceUsers', 'botToBotImpacts', 'firstObservedSeconds'))
        audio[e] = read(e+'-audio')
        assert audio[e]['defaults'] == dict(bed=False, steps=False)
        assert audio[e]['persisted'] and audio[e]['mutedMixStops'] and not audio[e]['pageErrors']
        assert audio[e]['stepsOnlyHasNoBedSources'] and not audio[e]['hiddenOnNavigation']['sources']
        for panel in ('rescue-watch', 'return-flash'):
            cards = read(e+'-panels/'+panel)
            assert len(cards) == 2 and {c['width'] for c in cards} == {320, 1120}
            assert all(c['revision'] == pub['mapRevision'] and c['scenicReturn'] and c['directOutpostReturn']
                       and c['directTourExit'] and not c['pageErrors'] for c in cards)
        tours[e] = read(e+'-tour/highbeam')
        walks[e] = []
        for path in ('walk', 'portrait/walk'):
            walk = read(e+'-walk/'+path)
            assert not walk['browserErrors'] and walk['resumedFromFirstStop']
            assert walk['replayed'] and walk['reloadedCompleted'] and walk['hiddenAndReopened']
            walks[e].append(fields(walk, 'input', 'stops', 'finishClue'))
    assert walks['before'] == walks['after']
    returns = [read('native/sealed/'+e+'-kestrel-returns') for e in ('before', 'after')]
    links = ('mapSha256', 'archiveSha256', 'protections', 'doorReturns', 'trips', 'bots')
    assert fields(returns[0], *links) == fields(returns[1], *links)
    for row, edition in zip(returns, ('before', 'after')):
        assert row['revision'] == info[edition]['revision'] and row['serverSha256'] == info[edition]['serverSha256']
    row = returns[1]
    for trip in row['trips']:
        assert {r['id'] for r in trip['rooms']} == {'winch-hall', 'parked-inspection-carrier', 'cableway-dispatch-office'}
    circuits = dict(doors=sum(len(r['doors']) for r in row['doorReturns']),
                    crossings=sum(len(r['crossings']) for r in row['trips']),
                    patrolLegs={r['team']: len(r['turns']) for r in row['bots']},
                    circuits=[fields(r, 'team', 'crouch', 'totalTicks', 'totalMetres', 'spawnError')
                              for r in row['trips']], sha256=digest(fields(row, *links)))
    lamps = [read(e+'-lamp/lamp') for e in info]
    assert [v['revision'] for v in lamps] == [r['revision'] for r in info.values()]
    assert fields(lamps[0], 'geometry','samples') == fields(lamps[1], 'geometry','samples')
    images = {}
    for sample in lamps[0]['samples']:
        for name in sample['files']:
            a, b = ((root / (e+'-lamp') / name).read_bytes() for e in info)
            assert a==b, name
            images[name] = sha256(a).hexdigest()
    assert len(images) == 40
    pulse = read('before-nav')['pulseGeometry']
    assert pulse == read('after-nav')['pulseGeometry']
    retained = []
    for a, b in zip(tours['before'], tours['after'], strict=True):
        assert not a['errors'] and not b['errors'] and a['width'] == b['width']
        delta = []
        for v, u in zip(a['visits'], b['visits'], strict=True):
            assert fields(v, 'step', 'text', 'camera', 'stage') == fields(u, 'step', 'text', 'camera', 'stage')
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
    paths, static, lights = read('paths'), read('static')['sectors'], read('lighting')['worlds']
    assert len(static) == len(lights) == 24
    assert all(r['differences'] == 0 for r in static)
    assert all(h['culledPixelDifferences'] == h['cachedPixelDifferences'] == 0 for r in lights for h in r['headings'])
    atlas = {}
    for e in info:
        rows = read(e+'-atlas/glint-atlas')['runs']
        assert len(rows)==2 and all(not r['issues'] and len(r['checked'])==72 for r in rows)
        atlas[e] = {r['width']: len(r['checked']) for r in rows}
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
    for field in ('staticAlphaMismatch', 'actorDepthMaskMismatch', 'actorUncoveredMaskMismatch','worldMaxChannelDelta','staticMaxChannelDelta'):
        assert pixels[field] == 0
    for e, d in replay['editions'].items():
        assert d['dllSha256'] == info[e]['serverSha256']
        assert timing[e] == d['mapRevision'] == info[e]['revision']
        assert d['frontlinesSha256'] == route['layoutSha256']
    overview = dict(
        releases=native['publications'], browser=replay['browser'],
        access=dict(worlds=len(route['worlds']), teams=2, seatsEach=8, kestrel=next(
            r for r in route['worlds'] if r['world'] == WORLD), identicalRoutesSha256=digest(route),
            unchangedSpawnSight=len(read('balance'))),
        bots=dict(identicalVisits=sum(visits.values()), visitsPerWorld=visits,
                  visitsSha256=digest({k: v['visits'] for k, v in nav['after'].items()}),
                  pulseGeometryChecks=len(pulse),
                  liveRooms={e: len(read(e+'-nav')['liveRooms']) for e in info}, kestrel=rooms),
        openings=dict(suites=SUITES, uniqueWorlds=len(sectors), racesInMatchingSummaries=sum(s['races'] for s in sectors.values()),
                      summariesSha256=digest(sectors)),
        retainedViews=stops,
        kestrel=dict(returns=circuits, sight=sight, visibility=motion, lampGeometry=lamps[0]['geometry'],
                     lampImageHashes=images, damage=fields(baseline,'acceptedShots','damagingShots','interveningHits',
                                                         'byShooterAndVictim','originalLeadDamage'),
                     matchedDamageLedgerSha256=digest(baseline['damage'])),
        retained=dict(directedPaths=len(paths), identicalCameraFrames=sum(p['matchingFrames'] for p in paths),
                      pathsSha256=digest(paths), walks=int(guides[1]), stops=int(guides[2]),
                      identicalGuideFrames=int(guides[3]), checkpointHeadingPairs=sum(map(int, exits)),
                      signalCar=retained, footpaths=walks['after'], panels=['Rescue watch','Return flash'],
                      atlas=atlas),
        staticRendererComparison=dict(frames=sum(r['frames'] for r in static),
            differences=sum(r['differences'] for r in static), cullingAndCacheHeadings=sum(len(r['headings']) for r in lights)),
        audio=audio)
    return {'regression':overview, 'kestrel':native, 'inspection':timing, 'replay':replay}


if __name__ == '__main__':
    if argv[1:2] == ['--capture']:
        from highbeam_visibility import record, record_holds, pixel_checks
        url, pub, folder, e = argv[2:]
        assert e in ('before','after') and __debug__
        root = Path(folder).resolve()
        work = root / 'motion'
        work.mkdir(parents=True, exist_ok=True)
        record(url, Path(pub).resolve(), root/'native/sealed', work, e)
        record_holds(url, work, e)
        pixel_checks(url, work, e)
    else:
        if len(argv)!=3 or not __debug__:
            raise SystemExit('python game/qa/haulback_regression.py SCRATCH OUTPUT')
        reports = verify(Path(argv[1]))
        out = Path(argv[2])
        out.mkdir(parents=True, exist_ok=True)
        for name, data in reports.items():
            (out / (name+'.json')).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n',
                                              encoding='utf-8', newline='\n')
        print('Matched all 24 worlds, retained walks, Kestrel motion, audio and match replay')
