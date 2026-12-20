"""Bind the paired Wheeltrack regression to both moving-target replays."""
import json
from pathlib import Path
from sys import argv

from frontline_render_check import write
from moonwake_regression import digest


def collect(root, stage, results):
    replay = json.loads((root / f'{stage}-chase.json').read_bytes())
    assert replay['assembly'] == results['publications'][stage]['serverSha256']
    runs = replay['runs']
    sector_seats = {(world, team, i) for world in results['perWorld'] for team in ('cyan','amber') for i in range(8)}
    assert len(runs) == 384 and sector_seats == {(v['world'],v['team'],v['slot']) for v in runs}
    assert all(v['arrived'] and v['calls'] > 1 and v['miss'] <= 1.35 and 0 <= v['acquired'] <= v['tick']
               and len(v['sha256']) == 64 for v in runs)
    return runs


def summarise(runs):
    return dict(arrived=len(runs), checks=sum(r['tick']+1 for r in runs), sha256=digest(runs),
                pursuitPlans=sum(r['calls'] for r in runs), emptyPlans=sum(r['emptyPlans'] for r in runs),
                pursuitContacts=sum(r['contacts'] for r in runs),
                firstSightTicks=[min(r['acquired'] for r in runs), max(r['acquired'] for r in runs)],
                maxSeparationM=max(r['miss'] for r in runs))


if __name__ == '__main__':
    root = Path(argv[1])
    report = root/'verified/regression.json'
    data = json.loads(report.read_bytes())
    # Confirm the baseline was reproduced from scratch, even on later republished builds.
    ref = Path(__file__).resolve().parents[1]/'verification/arda-worlds/wheeltrack/checks/regression.json'
    prior = json.loads(ref.read_bytes())
    for key in ('identicalClient','identicalVisits','routesSha256','navigationSha256','raceHashByWorld','perWorld'):
        assert prior[key] == data[key], key
    before, after = (collect(root, e, data) for e in ('before','after'))
    for a,b in zip(before,after,strict=True):
        assert a == b, (a,b)
    data['identicalPursuits'] = summarise(after)
    data['pursuitHashByWorld'] = {world:digest([r for r in after if r['world']==world])
                                 for world in data['perWorld']}
    print(data['identicalPursuits'])
    write(report,data)
