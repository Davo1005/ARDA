"""Compare all sectors in Quilltip and Nightpost, with Coil Market room and route controls."""
import gzip
import json
import sys
from unittest.mock import patch

import quilltip_checks as controls
from quilltip_checks import ARCHIVE, BOTH, WORLD, digest, suite


BASELINE = ARCHIVE / 'quilltip/checks/regression.json'
SCRIPTS = {'assets/worlds/tokyo/shelter.js': '17a7b4400b6a9b3244665791ad650938d13d669bab0b8d0919f6c72c40313efe'}
FACES = 396
LABELS = ('Quilltip', 'Nightpost')


def approaches(root, package, tag):
    label = LABELS[BOTH.index(tag)]
    output = root / 'arrivals'
    output.mkdir(parents=True, exist_ok=True)
    binary = output / (tag + '-bin')
    project = suite.QA / 'ParallaxArrivals/Parallax.csproj'
    suite.invoke('dotnet', 'build', project, '-c', 'Release', '--artifacts-path', output / (tag + '-obj'),
                 '-o', binary, '-p:GameDir=' + str(package), '-v:q')
    bot = binary / 'BotNavigationChecks.dll'
    suite.invoke('dotnet', bot, package, output / tag, label, 'coil')
    suite.invoke('dotnet', bot, '--coil-walk', package, output / (tag + '-walk.json'))
    suite.invoke('dotnet', bot, '--coil-couriers', package, output / (tag + '-coil'), label)
    for flags in ([], ['--east-pair']):
        suite.invoke(sys.executable, '-B', suite.QA / 'CoilFoot/run.py', tag, package, root / 'locker', label, *flags)


def geometry_report(read, revisions, recorded):
    old, new = (read(tag + '-geometry') for tag in BOTH)
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair
        reference = recorded['after'] if world == WORLD else recorded['unchanged'][world]
        assert dict(a, details=None) == dict(reference, details=None)
        if world != WORLD:
            assert a == b and a.pop('details') is None
    a = old.pop(WORLD)
    b = new.pop(WORLD)
    changed, = [[x, y] for x, y in zip(a.pop('details'), b.pop('details'), strict=True) if x != y]
    assert changed[0][:2] == ['goldfold-shelter', 260] and changed[1][:2] == ['goldfold-shelter', FACES]
    assert changed[0] == recorded['changedMesh'][1]
    assert a == dict(b, faces=a['faces'], data=a['data'])
    assert b['faces'] - a['faces'] == changed[1][1] - changed[0][1]
    return dict(unchanged=old, changedMesh=changed, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})


def circuits(root, read, revisions, hashes):
    # The Quilltip digest covers every record, including its clock, after removing
    # only the release-specific identifiers. Check those fields separately.
    expected = json.loads(BASELINE.read_bytes())['coil']['circuits']
    for name, checksum in expected['sha256'].items():
        for tag, rev, sha, label in zip(BOTH, revisions, hashes, LABELS, strict=True):
            if name == 'tracks':
                path = root / 'arrivals' / (tag + '-coil-tracks.json.gz')
                row = json.loads(gzip.decompress(path.read_bytes()))
            elif name in ('rays', 'return'):
                row = read(tag + '-coil-' + name)
            else:
                row = read('arrivals/' + tag + ('-' if name == 'walk' else '-coil-') + name)
            assert row.pop('revision' if 'revision' in row else 'mapRevision') == rev
            if name not in ('contact', 'parked'):
                assert row.pop('serverSha256') == sha
            if name in ('contact', 'parked', 'openings', 'seats', 'tracks'):
                assert row.pop('release') == label
            if name == 'openings':
                assert row['race'].pop('mapRevision') == rev
            assert digest(row) == checksum, (name, label)
    return expected


if __name__ == '__main__':
    with patch.multiple(controls, BASELINE=BASELINE, SCRIPTS=SCRIPTS, approaches=approaches,
                        geometry_report=geometry_report, circuits=circuits):
        controls.main()
