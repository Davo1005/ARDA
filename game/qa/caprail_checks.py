"""Replay Caprail against two isolated game servers and archived timing controls."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import freewheel_smoke
import sailframe_checks as suite
import typebar_smoke
from frontline_render_check import write
from goldspoke_checks import stations
from moonwake_regression import digest
from punchmark_checks import modules
from sailcloth_checks import BOTH, walk
from typebar_trace import load_visit

ARCHIVE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds'
BASELINE = ARCHIVE / 'sailframe/checks/regression.json'
CONTROLS = (
    ('typebar', 'melbourne', 'rates', 1184),
    ('typebar', 'melbourne', 'offsets', 444),
    ('freewheel', 'montreal', 'rates', 4736),
    ('freewheel', 'montreal', 'stress', 2992),
)


def intervals(root, folder, tag):
    for name, tool in [('typebar', typebar_smoke), ('freewheel', freewheel_smoke)]:
        work = root / (tag + '-' + name)
        work.mkdir(exist_ok=True)
        tool.check(folder, work)


def verify_intervals(read, hashes, revisions):
    result = {}
    for name, world, mode, count in CONTROLS:
        reference = load_visit(ARCHIVE / name / 'traces' / f'after-{mode}.json.gz')
        rows = reference['trials']
        assert len(rows) == count
        for i, tag in enumerate(BOTH):
            replay = read(f'{tag}-{name}/{mode}')
            assert replay['server'] == hashes[i] and replay['mapRevision'] == revisions[world][i]
            # The map revisions changed in Sailframe. Preserve every schedule,
            # plan hash, position digest, contact, arrival and clock reading.
            for key in reference.keys() - {'server', 'mapRevision'}:
                assert replay[key] == reference[key], (name, mode, tag, key)
        visits = [row.get('trial', row) for row in rows]
        assert all(v['arrived'] and not v['contacts'] and not v['footing'] for v in visits)
        assert all(not v['counts'][k] for v in visits for k in ('wallX', 'wallZ', 'floorX', 'floorZ'))
        result[f'{name}-{mode}'] = dict(visits=count, steps=sum(v['tick'] + 1 for v in visits),
                                        sha256=digest(rows))
    return result


def check_clients(folders, urls, baseline, prior):
    files = suite.manifest(folders[0])
    assert files == suite.manifest(folders[1]) and digest(files) == baseline['client']['after']
    revisions = {}
    for key, recorded in prior['servedLayouts'].items():
        pair = []
        for url in urls:
            payload = json.loads(suite.served(url, 'api/arena?world=' + key))
            pair.append(payload.pop('mapRevision'))
            assert payload['world'] == key and digest(payload) == recorded
        assert pair[0] == pair[1] == baseline['stations']['revisions'][key][1]
        revisions[key] = pair
    assert len(revisions) == 24
    for url in urls:
        for key, value in baseline['client']['served']['after'].items():
            assert sha256(suite.served(url, key)).hexdigest() == value == files[key]
    return dict(files=len(files), sha256=digest(files), layouts=digest(prior['servedLayouts'])), revisions


def display(read, root, folders, nav, prior):
    poses = stations(read, nav, set())
    assert poses['beforeSha256'] == poses['afterSha256']
    audio = {tag: read(tag + '-audio') for tag in BOTH}
    for row in audio.values():
        assert row['defaults'] == dict(bed=False, steps=False)
        assert row['persisted'] and row['mutedMixStops'] and row['stepsOnlyHasNoBedSources']
        assert row['turnWithoutFootsteps'] and not row['hiddenOnNavigation']['sources'] and not row['pageErrors']
        assert row['waitingRoom']['roomAfterClosingExplore'] == 'silent'
    before, after = [(root / (tag + '-walks.txt')).read_bytes() for tag in BOTH]
    assert before == after and '22 walks, 76 stops, 9002 matching camera frames' in after.decode('utf-8-sig')
    paths = read('paths')
    assert len(paths) == 286 and sum(v['matchingFrames'] for v in paths) == 196788
    assert modules(*folders) == prior['walkModulesSha256']
    progress = read('progress')
    assert digest(progress) == prior['progressSha256']
    assert len(progress['checkpoints']) == 22 and progress['total'] == 98
    direct = read('after-direct')
    assert len(direct) == 24 and direct == read('before-direct')
    static = read('static')['sectors']
    lights = read('lighting')['worlds']
    assert len(lights) == len(static) == 24 and not any(v['differences'] for v in static)
    assert all(h['culledPixelDifferences'] == h['cachedPixelDifferences'] == 0
               for v in lights for h in v['headings'])
    return dict(stations=poses, audio=audio, harbour=walk(read), storyExits=len(direct),
                guidedWalks=22, stops=76, guidedFrames=9002, walkProgress=progress['total'],
                directedPaths=len(paths), pairedFrames=196788, staticFrames=sum(v['frames'] for v in static),
                floorChecks=sum(v['floorSamples'] for v in static),
                lightingHeadings=sum(len(v['headings']) for v in lights))


def sensitive_routes(read):
    # An early lateral brake interrupted these two unrelated turns at 60 Hz.
    # Capture the complete visit and pursuit hashes for future tuning.
    cases = {}
    for tag in BOTH:
        visit, = (v for v in read(tag + '-motion')['visits']
                  if (v['world'], v['team'], v['slot'], v['target']) == ('marrakesh', 'amber', 7, 'opposing-spawn'))
        chase, = (v for v in read(tag + '-chase')['runs']
                  if (v['world'], v['team'], v['slot']) == ('depot', 'amber', 4))
        assert visit['ticks'] == 1036 and not visit['contacts']
        assert chase['tick'] == 728 and chase['acquired'] == 652 and not chase['contacts']
        cases[tag] = dict(visit=visit, pursuit=chase)
    assert cases['before'] == cases['after']
    return cases['after']


def verify(root, folders, urls):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    baseline = json.loads(BASELINE.read_bytes())
    prior = json.loads(suite.REFERENCE.read_bytes())
    assert sha256(suite.REFERENCE.read_bytes()).hexdigest() == baseline['referenceSha256']
    hashes = [sha256((folder / 'PrismYard.Server.dll').read_bytes()).hexdigest() for folder in folders]
    assert hashes[0] == baseline['assemblies']['after'] and hashes[1] != hashes[0]
    client, revisions = check_clients(folders, urls, baseline, prior)
    result, nav = suite.gameplay(read, root, hashes, revisions, prior)
    result.update(display(read, root, folders, nav, prior))
    assert result['stations']['beforeSha256'] == baseline['stations']['afterSha256']
    for key in result.keys() - {'audio', 'stations', 'harbour'}:
        assert result[key] == baseline[key], key
    result.update(assemblies=dict(zip(BOTH, hashes)), client=client,
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(),
                  sensitiveRoutes=sensitive_routes(read),
                  intervals=verify_intervals(read, hashes, revisions))
    output = root / 'verified'
    output.mkdir(exist_ok=True)
    write(output / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['intervals'])


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('--suite', choices=('all', 'native', 'browser', 'intervals', 'verify'), default='all')
    parser.add_argument('--stage', choices=BOTH)
    args = parser.parse_args()
    root = args.scratch.resolve()
    root.mkdir(parents=True, exist_ok=True)
    folders = args.before.resolve(), args.after.resolve()
    for tag, folder, port in zip(BOTH, folders, (7256, 7259), strict=True):
        if args.stage and tag != args.stage:
            continue
        if args.suite in ('all', 'native'):
            suite.native(root, folders[0], folder, tag)
        if args.suite in ('all', 'intervals'):
            intervals(root, folder, tag)
        if args.suite in ('all', 'browser'):
            with suite.serve(folder, root, port) as url:
                suite.chrome(url, root, tag)
                if tag == 'after':
                    with suite.serve(folders[0], root, 7256) as old:
                        suite.run('frontline_static_check', url, old, root / 'static.json')
                    suite.run('frontline_lighting_check', url, '--output', root / 'lighting.json')
    if args.suite == 'verify' or (args.suite == 'all' and args.stage != 'before'):
        with suite.serve(folders[0], root, 7256) as old, suite.serve(folders[1], root, 7259) as new:
            verify(root, folders, (old, new))


if __name__ == '__main__':
    main()
