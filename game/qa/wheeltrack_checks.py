"""Compare Ferrule and Wheeltrack byte-level visit traces and standard acceptance suites."""
from hashlib import sha256
import json
from pathlib import Path
from sys import argv

from drawell_regression import package
from frontline_render_check import write
from imprint_checks import active_rooms
from moonwake_regression import digest, fields, SUITES


def manifest(directory):
    root = directory / 'wwwroot'
    files = {p.relative_to(root).as_posix(): sha256(p.read_bytes()).hexdigest()
             for p in root.rglob('*') if p.is_file()}
    assert len(files) > 3000
    return files


def summarise(visits):
    return dict(sha256=digest(visits), visits=len(visits), ticks=sum(v['ticks'] + 1 for v in visits),
                sightProbes=sum(v['sight'] for v in visits) * 2,
                visible=sum(v['seen'] + v['back'] for v in visits),
                visitsWithContact=sum(bool(v['contacts']) for v in visits),
                wallContacts=sum(v['contacts'] for v in visits))


def compare(root, before, after):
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
    assert data['before'] == data['after']
    assert read('before-nav')['pulseGeometry'] == read('after-nav')['pulseGeometry']
    assert [fields(r,'world','mode','botCount') for r in rooms['before']] == [
        fields(r,'world','mode','botCount') for r in rooms['after']]
    for a,b in zip(motion['before'],motion['after'],strict=True):
        assert a == b, (a,b)
    cpu = []
    for idx, stage in enumerate(('before','after','after','before')):
        replay = read('cost-'+str(idx))
        assert replay['assembly'] == builds[stage]['serverSha256']
        assert replay['visits'] == motion[stage] and len(replay['times']) == 24
        totals = {k:round(sum(t[k] for t in replay['times']),3) for k in ('wallMs','cpuMs')}
        cpu.append(dict(stage=stage, **totals))
    visits = motion['after']
    by_world = {key:summarise([v for v in visits if v['world']==key]) for key in sorted(data['after'])}

    race = {}
    revisions = {r['geometryRevision'] for r in data['after'].values()}
    assert len(revisions) == 24
    for suite in SUITES:
        pair = read('after-'+suite)
        assert pair['baseline'] == read('before-'+suite)['baseline']
        for tag, side in [('before','baseline'), ('after','candidate')]:
            assert pair[side]['serverSha256'] == builds[tag]['serverSha256']
        assert pair['candidateBotGameplay']['navReportSha256'] == sha256((root/'after-nav.json').read_bytes()).hexdigest()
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

    return dict(publications=builds, identicalClient=dict(**assets, files=len(files), sha256=digest(files)),
                worlds=24, starts=384, cover=150, routesSha256=digest(routes),
                deckRays=96, pulseGeometry=22, navigationSha256=digest(data['after']),
                identicalVisits=summarise(visits), perWorld=by_world, visitorReplay=cpu,
                openingRaces=3072, raceHashByWorld=race, directedPaths=286, pairedFrames=196788,
                guidedWalks=22, stops=76, guidedFrames=9002, activeRooms=rooms, audio=audio)


if __name__=='__main__':
    root, before, after = map(Path, argv[1:])
    result = compare(root, before, after)
    out = root/'verified'
    out.mkdir(parents=True, exist_ok=True)
    write(out/'regression.json', result)
    print(result['identicalVisits'], result['visitorReplay'])
