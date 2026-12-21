"""Compare a published Stride build against Foldsignal using each native server separately."""
import argparse
from hashlib import sha256
import json
from math import isclose
from pathlib import Path

import goldrim_checks
import sailframe_checks as routes

ROOT = Path(__file__).resolve().parent
PRIOR = ROOT.parent / 'verification/arda-worlds/foldsignal/checks/regression.json'
BOTH = ('before', 'after')


def read(path):
    return json.loads(path.read_bytes())


def exercise(scratch, package, tag):
    output = scratch / (tag + '-exercise')
    routes.invoke('dotnet', 'build', ROOT / 'StrideMovement', '-c', 'Release',
                  '--artifacts-path', scratch / (tag + '-exercise-obj'),
                  '-p:GameDir=' + str(package), '-o', output, '-v:q')
    routes.invoke('dotnet', output / 'BotNavigationChecks.dll', package,
                  scratch / (tag + '-exercise.json'))


def close(label, observed, expected):
    assert isclose(observed, expected, abs_tol=1e-7, rel_tol=0), (label, observed, expected)


def player_checks(before, after):
    rates = ['10', '20', '30', '45', '60', '90', '120', '144', '240', 'mixed']
    assert list(before) == list(after) == rates
    drops = {}
    for rate in rates:
        old, new = before[rate], after[rate]
        assert old['paces'] == new['paces'] and old['impact'] == new['impact'], rate
        # The two launches start at 6 m/s. On the way down, split the last
        # interval at 500 ms and apply ground braking or steering from there.
        for case, expected in (
            ('coast', [1.152, 5.52, 2.892, 0]),
            ('reverse', [1.68, 2.4, 1.7625, -3]),
            ('toKnife', [3, .708]),
            ('fromKnife', [3.54, .6]),
        ):
            fields = ('distance', 'grounded') if 'Knife' in case else ('distance', 'speed', 'at650', 'endSpeed')
            for field, value in zip(fields, expected, strict=True):
                close((rate, case, field), new['air'][case][field], value)
        # Constant velocity at the lip. Account for 0.6 m lost during acceleration.
        departure = (2.39 + .6) / 6
        step = new['lip']['step']
        close((rate, 'ledge'), new['lip']['height'], 1.10 - 6 * (.7 - departure) ** 2)
        close((rate, 'step'), step['y'], 1.10 - 6 * (.6 - departure) ** 2)
        assert not step['grounded'] and step['landingSequence'] == 0
        for barrier, z, contacts in [('lowBarrier', 6.9, 0), ('highBarrier', 4.025, 1)]:
            row = new[barrier]
            close((rate, barrier), row['z'], z)
            assert row['grounded'] and row['y'] == 0 and row['landingSequence'] == 1
            assert row['contacts'] == contacts, (rate, barrier, row)
        drops[rate] = {tag: dict(lip=row['lip'], hurdle=row['lowBarrier'])
                       for tag, row in zip(BOTH, (old, new))}
    # The reference must reproduce the premature step landing and hurdle contact.
    assert before['10']['lip']['step']['grounded'] and not before['240']['lip']['step']['grounded']
    assert before['10']['lowBarrier']['landingSequence'] == 2
    values = [r['lip']['height'] for r in before.values()]
    assert max(values) - min(values) > .28
    return dict(schedules=rates, slots=list(range(18, 39)), paces=after['60']['paces'],
                contact=after['60']['impact'], jumps={tag: data['60']['air']
                for tag, data in zip(BOTH, (before, after))}, edges=drops, tallBarrier=after['60']['highBarrier'])


def verify(root, packages, candidate_versions=None):
    def load(name):
        data = read(root / (name + '.json'))
        if name in ('before-nav', 'after-nav'):
            data['results'].sort(key=lambda item: item['world'])
        return data

    previous = read(PRIOR)
    hashes = [sha256((p / 'PrismYard.Server.dll').read_bytes()).hexdigest() for p in packages]
    assert hashes[0] == previous['assemblies']['after'] and hashes[0] != hashes[1]
    old, new = [load(tag + '-exercise') for tag in BOTH]
    assert [old['server'], new['server']] == hashes
    sectors = new['sectors']
    versions = {world: pair[1] for world, pair in previous['revisions'].items()}
    expected = versions if candidate_versions is None else candidate_versions
    assert versions.keys() == expected.keys() and len(versions) == len(sectors) == 24
    assert {row['key'] for row in sectors} == versions.keys()
    revisions = {key: [v, expected[key]] for key, v in versions.items()}
    for before, after in zip(old['sectors'], sectors, strict=True):
        # Engine visuals can change a city revision independently of its routes.
        key = before['key']
        assert before['mapRevision'] == versions[key]
        assert after == dict(before, mapRevision=expected[key])
        assert after['starts'] == 160 and after['traversals'] == 80

    movement = player_checks(old['results'], new['results'])
    result = goldrim_checks.gameplay(root, load, revisions, hashes, dict(previous,
        motion={'after': previous['motion']}, chase={'after': previous['chase']}))
    for key in ('sightSha256', 'openingsSha256', 'moving', 'worlds', 'starts', 'cover', 'openings'):
        assert result[key] == previous[key], key
    paths = load('paths')
    frames = sum(item['matchingFrames'] for item in paths)
    assert len(paths) == 286 and frames == 196788 and load('progress')['total'] == 98
    walks = [(root / (tag + '-walks.txt')).read_bytes() for tag in BOTH]
    assert walks[0] == walks[1] and b'22 walks, 76 stops, 9002 matching camera frames' in walks[1]
    result.update(assemblies=dict(zip(BOTH, hashes)), sectors=sectors, player=movement,
                  spawnJumps=sum(r['starts'] for r in sectors), rampCrossings=sum(r['traversals'] for r in sectors),
                  paths=len(paths), sampledFrames=frames, walks=22, stops=76, saved=98)
    output = root / 'verified'
    output.mkdir(exist_ok=True)
    (output / 'movement.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n',
                                          encoding='utf8', newline='\n')
    print(f"PASS {result['spawnJumps']} spawn jumps, {result['rampCrossings']} ramps, "
          f"{result['motion']['visits']} bot visits and {result['openings']} races.")


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('before', 'after', 'scratch'):
        parser.add_argument(arg, type=Path)
    parser.add_argument('--suite', choices=('all', 'players', 'routes', 'verify'), default='all')
    parser.add_argument('--candidate-release', type=Path,
                        help='Check changed map versions against this release manifest')
    args = parser.parse_args()
    scratch = args.scratch.resolve()
    scratch.mkdir(parents=True, exist_ok=True)
    packages = [args.before.resolve(), args.after.resolve()]
    for tag, package in zip(BOTH, packages):
        if args.suite in ('players', 'all'):
            exercise(scratch, package, tag)
        if args.suite in ('routes', 'all'):
            routes.native(scratch, packages[0], package, tag)
    if args.suite in ('verify', 'all'):
        versions = read(args.candidate_release)['worlds'] if args.candidate_release else None
        verify(scratch, packages, versions)
