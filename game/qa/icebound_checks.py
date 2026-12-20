"""Check the 26 Frostwheel visits and retain unchanged controls against Breakwater."""
from collections import Counter
from itertools import zip_longest
from hashlib import sha256
from math import dist
import json
from pathlib import Path
from sys import argv
from urllib.request import urlopen

from drawell_regression import package
from frontline_render_check import write
from imprint_checks import active_rooms
from moonwake_regression import digest, fields, SUITES
from rimshift_checks import collect, summarise as pursuit
from sailcloth_checks import BOTH
from keelturn_checks import sight
from goldspoke_checks import stations
from station_walk_check import WALKS
from punchmark_checks import modules
from wheeltrack_checks import manifest, summarise


WORLD = 'montreal'


def encounters(read, revisions, hashes):
    result = {}
    for stage, rev, sha in zip(BOTH, revisions, hashes, strict=True):
        report = read(stage + '-rooms')
        assert report['serverSha256'] == sha
        rows = report['observations']
        assert len(rows)==4 and {(v['mode'],v['sample']) for v in rows} == {
            ('classic',1),('classic',2),('gun-game',1),('gun-game',2)}
        for r in rows:
            assert r['MapRevision'] == rev and r['Key'] == WORLD and r['elapsedSeconds'] >= 90
            assert r['snapshots'] and r['deviceUsers'] and r['botToBotImpacts']
        result[stage] = [fields(r,'mode','sample','elapsedSeconds','snapshots','deviceUsers',
            'botToBotImpacts','firstObservedSeconds') for r in rows]
    return result


def observers(read, hashes, revision, changes):
    """Compare both directions per frame, including differences in visit duration."""
    tapes = [read(stage+'-observers') for stage in BOTH]
    assert [t['assembly'] for t in tapes] == hashes and all(t['revision']==revision for t in tapes)
    assert all(len(t['observations']) == 26 for t in tapes)

    def key(t):
        return t['team'], t['slot'], t['target']

    def compress(old, new):
        spans = []
        for t,(a,b) in enumerate(zip_longest(old,new)):
            if a==b:
                continue
            if spans and spans[-1][1]+1 == t and spans[-1][2:]==[a,b]:
                spans[-1][1] = t
            else:
                spans.append([t,t,a,b])
        return spans

    def runs(row, bit):
        # Inclusive starts and exclusive ends. Clip windows to the recorded visit.
        edges = []
        active = False
        for t,v in enumerate(row['hits'] + [0]):
            seen = bool(v & (1<<bit))
            if seen != active:
                edges.append(t)
                active = seen
        return list(zip(edges[::2],edges[1::2],strict=True))

    starts, ends, widths = Counter(), Counter(), Counter()
    shortest = []
    by_key = {key(change['before']):change for change in changes}
    totals = {}
    for s,tape in zip(BOTH,tapes,strict=True):
        logs = tape['observations']
        assert set(map(key,logs)) == set(by_key)
        frames = sum(len(r['hits']) for r in logs)
        visits = {key(row):row for row in read(s+'-directions')['turns'] if row['Key']==WORLD}
        for r in logs:
            assert r['hits'] == r['rays'] and max(r['hits']) < 65536
            assert len(r['hits']) == by_key[key(r)][s]['ticks']+1
            # Cross-check the original 10 Hz mesh observations, including the final unaligned tick.
            stop, slot = len(r['hits'])-1, r['slot']
            ticks = sorted(set(range(0,stop+1,6)) | {stop})
            assert visits[key(r)]['exposed'] == [
                ((r['hits'][t]>>slot)&1) | (((r['hits'][t]>>(slot+8))&1)<<1) for t in ticks]
        totals[s] = dict(frames=frames, probesPerMethod=frames*16, sha256=digest(logs),
                        clear=sum(m.bit_count() for r in logs for m in r['hits']),
                        sameSlotClear=sum((m & (257 << r['slot'])).bit_count()
                                          for r in logs for m in r['hits']))
    opened = closed = matching_open = matching_closed = shifted = 0
    for a,b in zip(*(t['observations'] for t in tapes),strict=True):
        assert key(a)==key(b)
        same = 257 << a['slot']
        entry = by_key[key(a)]
        spans = entry['observerDelta'] = compress(a['hits'],b['hits'])
        for start,end,x,y in spans:
            if x is None or y is None:
                continue
            n = end-start+1
            opened += n*(y & ~x).bit_count()
            closed += n*(x & ~y).bit_count()
            matching_open += n*(same & y & ~x).bit_count()
            matching_closed += n*(same & x & ~y).bit_count()
        changed = []
        for bit in range(16):
            old,new = runs(a,bit),runs(b,bit)
            assert len(old)==len(new)>0, (key(a),bit,old,new)
            for (x,y),(p,q) in zip(old,new,strict=True):
                starts[p-x] += 1
                ends[q-y] += 1
                widths[(q-p)-(y-x)] += 1
                shortest.append((y-x,q-p))
            first = [old[0][0],new[0][0]]
            if first[0]!=first[1]:
                changed.append([bit,*first])
        entry['firstExposureDelta'] = changed
        shifted += len(changed)
    deltas = [new-old for change in changes for bit,old,new in change['firstExposureDelta']
              if old is not None and new is not None]
    assert len(deltas) == shifted and set(deltas)=={1,2}
    return dict(**totals, newClearAtCommonTicks=opened, lostClearAtCommonTicks=closed,
                firstExposureDelayTicks={str(i):deltas.count(i) for i in (1,2)},
                retainedDirectedPairs=26*16, windowsPerPublication=len(shortest),
                shortestWindowTicks=dict(zip(BOTH,map(min,zip(*shortest)))),
                windowStartDeltaTicks=dict(starts), windowEndDeltaTicks=dict(ends),
                windowDurationDeltaTicks=dict(widths),
                sameSlotNewAtCommonTicks=matching_open, sameSlotLostAtCommonTicks=matching_closed,
                firstExposureChanges=shifted, intervals=['first','last','before16','after16'],
                firstExposure=['directionBit','beforeTick','afterTick'])


def frostwheel(read, revision, hashes):
    trips = [read(s+'-frostwheel') for s in BOTH]
    assert [row.pop('serverSha256') for row in trips] == hashes
    patrols = [row.pop('bots') for row in trips]
    assert trips[0] == trips[1]
    assert all(len(patrol)==2 and all(len(bot['turns'])==11 for bot in patrol) for patrol in patrols)
    patrol_deltas = []
    for a,b in zip(*patrols,strict=True):
        assert a['team']==b['team']
        for index,(x,y) in enumerate(zip(a['turns'],b['turns'],strict=True)):
            if x==y:
                continue
            assert a['team']=='cyan' and index in (0,1)
            assert x['goal']==y['goal'] and x['error']==y['error'] and x['plans']==y['plans']==1
            assert y['ticks']-x['ticks']==(2 if index==0 else 0)
            separation = dist([x['origin'][k] for k in 'xz'], [y['origin'][k] for k in 'xz'])
            assert separation < 1e-10
            patrol_deltas.append(dict(team=a['team'],leg=index,originSeparationM=separation,before=x,after=y))
    assert [r['leg'] for r in patrol_deltas]==[0,1]
    trial = trips[1]
    assert trial['world']==WORLD and trial['revision']==revision and trial['tickRate']==60
    approaches = trial['trips']
    assert len(approaches)==4 and {(p['team'],p['crouch']) for p in approaches} == {
        (t,c) for t in ('amber','cyan') for c in (True,False)}
    for p in approaches:
        assert len(p['routes'])==28 and len(p['sight'])==2 and len(p['rooms'])==5
        assert len(p['crossings'])==len(p['views'])==4 and not p['replans']
        assert all(len(c['trace'])==7 for c in p['crossings'])
    trail = read('trail')
    assert trail['before']==trail['after']==revision and len(trail['trials'])==24
    assert sum(t['matchingFrames'] for t in trail['trials'])==trail['matchingFrames']
    tours = [read(s+'-medics/spokeline') for s in BOTH]
    assert tours[0] == tours[1] and len(tours[0])==2
    assert {row['width'] for row in tours[0]} == {320,1120}
    assert all(len(t['visits'])==60 and not t['errors'] for t in tours[0])
    assert {t['touchEmulation'] for t in tours[0]}=={True,False}
    checkpoints = WALKS[WORLD]['stops']
    walks = {}
    for mode,path in [('keyboard','/walk'),('touch','/portrait/walk')]:
        pair = walks[mode] = {s:read(s+'-walk'+path) for s in BOTH}
        for w in pair.values():
            assert not w['browserErrors'] and w['world']==WORLD and w['input']==mode
            assert w['stops']==[n for n,pos in checkpoints]
            assert all(w[k] for k in ('hiddenAndReopened','resumedFromFirstStop','reloadedCompleted',
                                       'replayed','resumedFromJournal','restoredLegacyYerevanCheckpoint'))
            w['maxStopErrorMetres'] = max(dist((x,z),pos)
                for (_,pos),(x,y,z) in zip(checkpoints,w['feet'],strict=True))
            assert w['maxStopErrorMetres'] < 1.7
        assert pair['before']['finishClue']==pair['after']['finishClue']
    return dict(revision=revision, playerControlsSha256=digest(trial), routes=112, sightLines=8,
                patrolSha256=dict(zip(BOTH,map(digest,patrols))), patrolChanges=patrol_deltas,
                roomEntries=20, deckCrossings=16, botLegs=22, trail=trail, walks=walks,
                medics=[dict(width=t['width'], touch=t['touchEmulation'], visits=len(t['visits']),
                             sha256=digest(t)) for t in tours[0]],
                activeRooms=encounters(read,[revision]*2,hashes))


def changed_turns(read, visits, changed):
    """Compare the path cells and equal-clock samples of all former contact visits."""
    logs = [read(s+'-directions')['turns'] for s in BOTH]
    def key(v):
        return (v.get('Key',v.get('world')),v['team'],v['slot'],v['target'])
    tested = {key(v) for v in visits['before'] if v['contacts']}
    assert len(tested) == 27 and all(len(log) == 27 and tested == set(map(key,log)) for log in logs)
    records = {k: {key(r):r for r in v} for k,v in visits.items()}
    updates = {key(v['before']):v for v in changed}
    retained = []
    for a,b in zip(*logs,strict=True):
        k = key(a)
        assert k == key(b) and a['cells'] == b['cells']
        for stage,r in zip(BOTH,(a,b),strict=True):
            v = records[stage][k]
            assert v['ticks'] + 1 == len(r['frames']) and len(r['events']) == v['contacts']
            assert len(r['exposed']) == v['sight']
            assert sum(x & 1 for x in r['exposed']) == v['seen']
            assert sum(x >> 1 for x in r['exposed']) == v['back']
        if k not in updates:
            assert a == b
            retained.append(dict(world=k[0],team=k[1],slot=k[2],target=k[3],events=a['events']))
            continue
        # Six ticks between ordinary sight samples. A final sample can fall off-grid.
        def rays(row):
            stop = len(row['frames']) - 1
            return dict(zip(sorted(set(range(0, stop+1, 6)) | {stop}), row['exposed'], strict=True))
        old, new = map(rays, (a,b))
        pairs = [(i,x,y) for i,(x,y) in enumerate(zip(a['frames'],b['frames'])) if x!=y]
        changes = [[i,old.get(i),new.get(i)] for i in sorted(old.keys()|new.keys()) if old.get(i)!=new.get(i)]
        peaks = [dist(x[:3],y[:3]) for i,x,y in pairs]
        updates[k].update(cells=len(a['cells']), identicalCellsSha256=digest(a['cells']),
            oldEvents=a['events'], newEvents=b['events'], firstChangedTick=pairs[0][0] if pairs else None,
            maxSameTickMetres=round(max(peaks,default=0),6),
            maxDeltaAt=pairs[peaks.index(max(peaks))][0] if pairs else None,
            arrivalTickDelta=len(b['frames'])-len(a['frames']), sightDelta=changes)
    return dict(matchedCellPlans=len(tested), unchangedContacts=retained)


def compare(root, before, after, urls):

    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    files = manifest(before)
    assert files == manifest(after)
    rooms, motion, data, builds, audio = {}, {}, {}, {}, {}
    for tag, folder in [('before', before), ('after', after)]:
        nav, traces = read(tag+'-nav'), read(tag+'-motion')
        builds[tag] = dict(serverSha256=traces['assembly'])
        assert sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest() == traces['assembly']
        assert nav['errors'] == [] and len(nav['pulseGeometry']) == 22
        rooms[tag] = active_rooms(nav)
        sectors = data[tag] = {r['world']:r for r in nav['results']}
        assert len(sectors) == 24 and set(sectors) == {r['world'] for r in rooms[tag]}
        motion[tag] = traces['visits']
        assert len(motion[tag]) == 2368
        for world, row in sectors.items():
            del row['meshBuildMs']
            assert row['reachableCover'] and row['deckTraces'] == 4
            assert row['alternateLaneCells'] and row['stalledRouteReplans']
            sampled = [v for v in motion[tag] if v['world'] == world]
            assert {(v['team'],v['slot']) for v in sampled} == {
                (team,seat) for team in ['cyan','amber'] for seat in range(8)}
            for v, n in zip(sampled, row['visits'], strict=True):
                assert n['arrived'] and v['plans'] == 1 and v['sight'] > 0 and len(v['sha256']) == 64
                assert all(v[key] == n[key] for key in ['team','slot','target','ticks','missMetres','plans'])
        s = audio[tag] = read(tag+'-audio')
        assert s['defaults'] == dict(bed=False,steps=False) and s['persisted'] and s['mutedMixStops']
        assert s['stepsOnlyHasNoBedSources'] and not s['hiddenOnNavigation']['sources'] and not s['pageErrors']
        assert s['turnWithoutFootsteps'] and s['waitingRoom']['roomAfterClosingExplore']=='silent'

    assert builds['before'] != builds['after']
    assets = package(before,builds['before'])
    assert assets == package(after,builds['after'])
    history = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/breakwater/checks/regression.json'
    prior = json.loads(history.read_bytes())
    hashes = [builds[s]['serverSha256'] for s in BOTH]
    assert hashes[0] == prior['files']['after']['serverSha256']
    assert digest(files) == prior['client']['sha256']
    assert read('before-nav')['pulseGeometry'] == read('after-nav')['pulseGeometry']
    assert [fields(r,'world','mode','botCount') for r in rooms['before']] == [
        fields(r,'world','mode','botCount') for r in rooms['after']]

    revision = {}
    for key, original in data['before'].items():
        latest = data['after'][key]
        assert {k:v for k,v in original.items() if k!='visits'} == {
            k:v for k,v in latest.items() if k!='visits'}
        assert digest(original['visits']) == prior['visitHashByWorld'][key]
        rev = revision[key] = original['geometryRevision']
        assert prior['stations']['revisions'][key][1] == rev
        for url in urls:
            with urlopen(url.rstrip('/') + '/api/arena?world=' + key, timeout=30) as res:
                assert json.load(res)['mapRevision'] == rev

    changed = []
    for a,b in zip(motion['before'],motion['after'],strict=True):
        if a == b:
            continue
        assert fields(a,'world','team','slot','target') == fields(b,'world','team','slot','target')
        changed.append(dict(before=a, after=b))
    assert {(x['before']['world'],x['before']['team'],x['before']['slot'],x['before']['target'])
            for x in changed} == (
            {(WORLD,'cyan',i,'transom-studio') for i in range(8)} |
            {(WORLD,'amber',i,t) for i in range(8) for t in ('green-parlour','green-kitchen')} |
            {(WORLD,t,1,'opposing-spawn') for t in ('cyan','amber')}), len(changed)
    assert len(changed) == 26 and all(x['before']['contacts'] and not x['after']['contacts'] for x in changed)
    by_world = {key: {s: summarise([v for v in motion[s] if v['world']==key]) for s in BOTH}
                for key in sorted(revision)}
    summaries = {s:summarise(motion[s]) for s in BOTH}
    assert summaries['before'] == prior['motion']
    chases = [collect(root,s,dict(publications=builds, perWorld=by_world)) for s in BOTH]
    assert pursuit(chases[0]) == prior['chase']
    chase_changes = [dict(before=a, after=b) for a,b in zip(*chases,strict=True) if a!=b]
    assert not chase_changes, chase_changes
    pursuits = dict(before=pursuit(chases[0]), after=pursuit(chases[1]), changed=chase_changes,
                    retainedTouches=[r for r in chases[1] if r['contacts']])
    directed = sight(read, hashes, revision)
    assert directed == prior['movingSight']
    lofts = [read(s+'-edge') for s in BOTH]
    assert [r['assembly'] for r in lofts] == hashes
    assert lofts[0]['revision'] == lofts[1]['revision'] == revision['cape-town']
    assert lofts[0]['runs'] == lofts[1]['runs']
    assert digest(lofts[0]['runs']) == prior['traceComparison']['edge']['afterSha256']
    assert len(lofts[0]['runs'])==160 and all(not r['contacts'] for r in lofts[0]['runs'])
    turns = changed_turns(read,motion,changed)
    traces = [digest(read(s+'-directions')['turns']) for s in BOTH]
    assert traces[0] == prior['traceComparison']['directions']['afterSha256']
    turns['traces'] = dict(zip(BOTH,traces))
    observer = observers(read,hashes,revision[WORLD],changed)
    frost = frostwheel(read,revision[WORLD],hashes)
    progress = read('progress')
    assert progress['total'] == 98 and len(progress['checkpoints']) == 22
    assert digest(progress) == prior['walkProgress']['sha256']

    race = {}
    revisions = {r['geometryRevision'] for r in data['after'].values()}
    assert len(revisions) == 24
    for suite in SUITES:
        pair = read('after-'+suite)
        assert pair['baseline'] == read('before-'+suite)['baseline']
        for tag, side in [('before','baseline'), ('after','candidate')]:
            assert pair[side]['serverSha256'] == builds[tag]['serverSha256']
        assert pair['candidateBotGameplay']['navReportSha256'] == sha256((root/'after-nav.json').read_bytes()).hexdigest()
        for k in pair['baseline']:
            if k != 'serverSha256':
                assert pair['baseline'][k] == pair['candidate'][k], (suite,k)
        for a,b in zip(pair['baseline']['sectors'],pair['candidate']['sectors'],strict=True):
            keys = ('name','summary','sides','legs','mapRevision')
            assert fields(a,*keys) == fields(b,*keys) and a['mapRevision'] in revisions
            assert a['summary']['races'] == 128
            h = digest(fields(a,*keys[:-1]))
            assert h == prior['races'][a['name']]['outcomeSha256']
            assert race.setdefault(a['name'],h) == h
    assert len(race)==24
    routes = read('after-routes')
    assert routes == read('before-routes') and len(routes['worlds']) == 24
    assert all([t['spawnSlots'] for t in w['teams']] == [8,8] for w in routes['worlds'])
    assert sum(w['coverCount'] for w in routes['worlds']) == 150
    assert len(read('balance')) == 24 and all(r['baseLines'] == r['sectorLines'] for r in read('balance'))
    paths = read('paths')
    assert len(paths) == 286 and sum(p['matchingFrames'] for p in paths) == 196788
    for key in ('exit','walks'):
        assert (root/f'before-{key}.txt').read_bytes() == (root/f'after-{key}.txt').read_bytes()
    walks = (root/'after-walks.txt').read_bytes()
    assert '22 walks, 76 stops, 9002 matching camera frames' in walks.decode(
        'utf-16' if walks.startswith(b'\xff\xfe') else 'utf-8-sig')

    assert digest(routes) == prior['routesSha256']
    masks = stations(read,data,set())
    assert masks['beforeSha256'] == masks['afterSha256'] == prior['stations']['afterSha256']
    walk_modules = modules(before,after)
    assert walk_modules == prior['walkModulesSha256']
    assert read('before-direct') == read('after-direct') and len(read('before-direct'))==24
    static, lights = read('static')['sectors'], read('lighting')['worlds']
    assert len(static)==len(lights)==24 and all(not r['differences'] for r in static)
    assert all(h['culledPixelDifferences']==h['cachedPixelDifferences']==0
               for r in lights for h in r['headings'])
    return dict(files=builds, client=dict(**assets, files=len(files), sha256=digest(files)),
                breakwaterReportSha256=sha256(history.read_bytes()).hexdigest(),
                staticFrames=sum(r['frames'] for r in static), floorChecks=sum(r['floorSamples'] for r in static),
                lightingHeadings=sum(len(r['headings']) for r in lights), stations=masks, storyExits=24,
                worlds=24, starts=384, cover=150, routesSha256=digest(routes),
                deckRays=96, pulseGeometry=22, openingRaces=3072, raceHashByWorld=race,
                directedPaths=286, pairedFrames=196788, guidedWalks=22, stops=76, guidedFrames=9002,
                walkModulesSha256=walk_modules, walkProgress=progress['total'], progressSha256=digest(progress),
                activeRooms=rooms, audio=audio, movingSight=directed,
                visits=summaries, changedVisits=changed, turns=turns, perWorld=by_world, pursuits=pursuits,
                lofts=dict(unchanged=160,sha256=digest(lofts[0]['runs'])),
                observers=observer, frostwheel=frost)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable Python assertions.')
    root, before, after = map(Path, argv[1:4])
    assert len(argv) == 6
    result = compare(root, before, after, argv[4:])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out/'regression.json', result)
    print(result['visits'], result['pursuits']['after'])
