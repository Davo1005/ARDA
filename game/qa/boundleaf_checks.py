"""Run the Airwave controls with the Boundleaf release files and mesh counts."""
import json
from unittest.mock import patch

import airwave_checks as suite
from airwave_checks import BOTH, WORLD, library_report as paired_library


BASELINE = suite.ARCHIVE / 'airwave/checks/regression.json'
LABELS = ('Airwave', 'Boundleaf')
SCRIPTS = {suite.SCRIPT: '668232ace08be4ea9a940e3389c41936e79277063d8c7e4dacfef0c43845d1e3'}
PLATES = {}


def geometry_report(read, revisions, previous):
    old, new = (read(tag + '-geometry') for tag in BOTH)
    assert old.keys() == new.keys() == revisions.keys()
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair
        if world != WORLD:
            assert a == b and a.pop('details') is None
    assert old.keys() - {WORLD} == previous['unchanged'].keys()
    a, b = old.pop(WORLD), new.pop(WORLD)
    one, two = a.pop('details'), b.pop('details')
    assert a == previous['after'] and old == previous['unchanged']
    changed, = [[x, y] for x, y in zip(one, two, strict=True) if x != y]
    assert changed[0][:3] == previous['changedMesh'][1]
    assert all(r[0] == 'cinder-endpaper-marbling' for r in changed)
    assert [(r[1], r[3]) for r in changed] == [(15822, 19022), (16300, 19762)]
    assert a == dict(b, faces=a['faces'], data=a['data'])
    assert b['faces'] - a['faces'] == changed[1][1] - changed[0][1]
    vertices = dict(mesh=[r[3] for r in changed], sector=[sum(r[3] for r in rows) for rows in (one, two)])
    assert all(counts[0] == previous['vertices'][k][1] for k, counts in vertices.items())
    return dict(unchanged=old, changedMesh=[r[:3] for r in changed], vertices=vertices, before=a, after=b,
                totals={k: b[k] + sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})


def library_report(read, revisions, hashes):
    report = paired_library(read, revisions, hashes)
    reference = json.loads(BASELINE.read_bytes())['cinder']
    for key in ('cover', 'visits', 'pursuits', 'openings', 'circuits', 'controls'):
        assert report[key] == reference[key], key
    assert report['movingSight']['unchangedVisible'] == reference['movingSight']['unchangedVisible']
    return report


if __name__ == '__main__':
    with patch.multiple(suite, BASELINE=BASELINE, SCRIPTS=SCRIPTS, PLATES=PLATES, LABELS=LABELS,
                        geometry_report=geometry_report, library_report=library_report):
        suite.main()
