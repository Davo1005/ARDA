"""Check the two published bot engines against Tideguard and one another."""
from base64 import b64decode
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
from sailcloth_checks import WORLD, BOTH, encounters, circuits
from wheeltrack_checks import manifest, summarise


def sight(read, hashes, revisions):
    """Compare two independent server runs, including every sampled position."""
    responses = [read(s + '-directions') for s in BOTH]
    assert [r['assembly'] for r in responses] == hashes
    samples = {}
    for a,b in zip(*(p['recordings'] for p in responses), strict=True):
        world = a['Key']
        assert world == b['Key'] and revisions[world] == a['MapRevision'] == b['MapRevision']
        assert a['cyanAtA'] == b['cyanAtA']
        key = world + ('/AB' if a['cyanAtA'] else '/BA')
        assert key not in samples
        xyz, rays = b64decode(a['xyz']), b64decode(a['rays'])
        assert len(xyz) == 360 * 16 * 3 * 8 and len(rays) == 360 * 8 * 8
        assert max(rays) <= 3 and a == b, key
        samples[key] = dict(sha256=sha256(xyz + rays).hexdigest(), visible=sum(x.bit_count() for x in rays))
    assert len(samples) == 48
    return dict(samples=48*360*64*2, positions=48*360*16,
                visible=sum(s['visible'] for s in samples.values()), byLane=samples)


def changed_turns(read, visits, changed):
    """Compare the path cells and equal-clock samples of all former contact visits."""
    logs = [read(s+'-directions')['turns'] for s in BOTH]
    def key(v):
        return (v.get('Key',v.get('world')),v['team'],v['slot'],v['target'])
    tested = {key(v) for v in visits['before'] if v['contacts']}
    assert len(tested) == 46 and all(len(log) == 46 and tested == set(map(key,log)) for log in logs)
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
            oldEvents=a['events'], newEvents=b['events'], firstChangedTick=pairs[0][0],
            maxSameTickMetres=round(max(peaks),6), maxDeltaAt=pairs[peaks.index(max(peaks))][0],
            arrivalTickDelta=len(b['frames'])-len(a['frames']), sightDelta=changes)
    return dict(matchedCellPlans=len(tested), unchangedContacts=retained)


def edges(read, hashes, revision, visits, reference):
    before, after = [read(stage + '-edge') for stage in BOTH]
    assert [before['assembly'], after['assembly']] == hashes
    assert before['revision'] == after['revision'] == revision
    assert reference['fullTraceSetSha256'] == digest(before['runs'])
    assert len(before['runs']) == len(after['runs']) == 160
    traces = {s:{(r['target'],r['team'],r['slot']):r for r in visits[s] if r['world'] == WORLD}
              for s in BOTH}
    rates = {}
    for a,b in zip(before['runs'], after['runs'], strict=True):
        assert fields(a,'hz','target','team','slot') == fields(b,'hz','target','team','slot')
        hz, key = a['hz'], (a['target'], a['team'], a['slot'])
        group = 'west' if a['target'] == 'harbour-sail-repair-loft' else 'east'
        assert group == 'west' or a['target'] == 'sailmakers-loft'
        for s,r in zip(BOTH,(a,b)):
            assert r['plans'] == 1 and 0 <= r['miss'] < .8
            if hz == 60:
                e = traces[s][key]
                assert e['sha256'] == r['traceSha256'] and e['ticks'] == r['tick']
                assert len(r['contacts']) == e['contacts']
        row = rates.setdefault(hz, dict(west=[], east=[], beforeContacts=0, afterContacts=0))
        row['beforeContacts'] += len(a['contacts'])
        row['afterContacts'] += len(b['contacts'])
        if group == 'west':
            assert a == b and not b['contacts']
        row[group].append([a['team'],a['slot'],a['tick'],b['tick'],a['miss'],b['miss'],
                           [event['walls'] for event in a['contacts']], b['contacts']])
    assert sorted(rates) == [20,30,40,50,60]
    for hz,r in rates.items():
        assert r['beforeContacts'] == 29 and r['afterContacts'] == 0, hz
        for zone in ('east','west'):
            assert len(r[zone]) == 16
            assert {(e[0],e[1]) for e in r[zone]} == {(t,i) for t in ('cyan','amber') for i in range(8)}
        delta = [e[3]-e[2] for e in r['east']]
        r['eastDeltaTicks'] = dict(min=min(delta), max=max(delta), mean=sum(delta)/16)
    return dict(beforeSha256=digest(before['runs']), afterSha256=digest(after['runs']),
                columns=['team','slot','oldTick','newTick','oldMissM','newMissM','oldBlocks','newContacts'],
                trials=160, wheeltrackMatchesPerBuild=32, hz=rates)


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
    history = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/tideguard/checks/regression.json'
    prior = json.loads(history.read_bytes())
    hashes = [builds[s]['serverSha256'] for s in BOTH]
    assert hashes[0] == prior['files']['after']['serverSha256']
    assert digest(files) == prior['client']['after']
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
            for x in changed} == ({(WORLD,t,i,'sailmakers-loft') for t in ('cyan','amber') for i in range(8)}
            | {('yerevan','cyan',i,'station-waiting-room') for i in (1,5)}
            | {('marrakesh','amber',5,'opposing-spawn')}), len(changed)
    assert len(changed) == 19 and all(x['before']['contacts'] and not x['after']['contacts'] for x in changed)
    by_world = {key: {s: summarise([v for v in motion[s] if v['world']==key]) for s in BOTH}
                for key in sorted(revision)}
    summaries = {s:summarise(motion[s]) for s in BOTH}
    assert summaries['before'] == prior['motion']
    chases = [collect(root,s,dict(publications=builds, perWorld=by_world)) for s in BOTH]
    assert pursuit(chases[0]) == prior['chase']
    chase_changes = [dict(before=a, after=b) for a,b in zip(*chases,strict=True) if a!=b]
    changed_chase, = chase_changes
    for idx,s in enumerate(BOTH):
        v = changed_chase[s]
        assert (v['world'],v['team'],v['slot']) == ('cinder-library','cyan',3)
        assert v['contacts'] == 1-idx and v['tick'] == 826 + idx*3
        assert v['acquired'] == 154 and v['calls'] == 14 and v['emptyPlans'] == 0
    pursuits = dict(before=pursuit(chases[0]), after=pursuit(chases[1]), changed=chase_changes,
                    retainedTouches=[r for r in chases[1] if r['contacts']])
    directed = sight(read, hashes, revision)
    lifts = edges(read, hashes, revision[WORLD], motion, prior['spindle']['cadence'])
    turns = changed_turns(read, motion, changed)
    common = [(row['before']['world'],row['before']['slot'],tick,old,new)
              for row in changed for tick,old,new in row['sightDelta'] if None not in (old,new)]
    assert common == [('yerevan',1,342,3,0),('yerevan',1,354,0,3),('yerevan',5,468,3,0)]
    native = circuits(read, [revision[WORLD]]*2, hashes)
    assert native == prior['spindle']['native']
    extras = encounters(read, [revision[WORLD]]*2, hashes)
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
            h = digest(fields(a,*keys))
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
    return dict(publications=builds, identicalClient=dict(**assets, files=len(files), sha256=digest(files)),
                tideguardReportSha256=sha256(history.read_bytes()).hexdigest(),
                retainedViews=fields(prior['stations'], 'actorMasks','clearDepthMasks','staticRgba','afterSha256'),
                worlds=24, starts=384, cover=150, routesSha256=digest(routes), revisions=revision,
                deckRays=96, pulseGeometry=22, openingRaces=3072, raceHashByWorld=race,
                directedPaths=286, pairedFrames=196788, guidedWalks=22, stops=76, guidedFrames=9002,
                walkProgress=prior['walkProgress'], activeRooms=rooms, audio=audio, movingSight=directed,
                visits=summaries, changedVisits=changed, turns=turns, perWorld=by_world, pursuits=pursuits,
                spindle=dict(native=native, cadence=lifts, rooms=extras))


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
