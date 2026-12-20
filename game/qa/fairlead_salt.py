"""A widening check for a single lateral input. No change to lobby steering."""
from argparse import ArgumentParser
import gzip
import json
from pathlib import Path

import undertow_routes as bench

HERE = bench.ARCHIVE / 'fairlead/salt'
QA = Path(__file__).resolve().parent


def capture(pub, scratch):
    pub, scratch = pub.resolve(), scratch.resolve()
    exe = bench.build(pub, scratch)
    run = bench.original.run
    run('dotnet', exe, pub, scratch/'wide.json', 'wide')
    # Extend the same private test executable. Preserve its planner and forecast.
    replay = scratch/'Replay.cs'
    source = bench.replace(replay.read_text(encoding='utf8'), 'Matrix.Run(', 'SaltClock.Run(')
    replay.write_bytes(source.encode())
    exe = bench.original.tw.build(scratch, pub, [scratch/'TrialRoute.cs', replay,
                                  QA/'undertow_forecast.cs', QA/'fairlead_salt.cs'])
    run('dotnet', exe, pub, scratch/'clock.json', 'wide')
    assert bench.load(scratch/'wide.json') == bench.load(bench.OUTPUT/'wide.json.gz')
    print('All 5,608 current-entry controls match Undertow.')


def analyze(rows):
    assert len(rows) == 1736
    choices = {0:[0],168:range(1,34),**{i:range(1,101) for i in range(169,173)}}
    headings = ('free','east','west','northEast')
    assert {(r['gaze'],r['step'],r['ms']) for r in rows} == {
        (g,s,m) for g in headings for s,times in choices.items() for m in times}
    table = {}
    for r in rows:
        s, ms = r['step'], r['ms']
        samples = [r[k] for k in ('original','brake','side')]
        a,b,c = samples
        assert [p['response'] for p in samples] == [0,169,169]
        assert a['restoredYaw'] == b['restoredYaw'] == c['restoredYaw']
        assert len(a['hits']) == 2 and c['hits'] == [47] and b['hits'][0] == 47
        assert len(a['plans']) == 5 and len(c['plans']) == 4
        assert all(v['firstCells'][:4] == a['firstCells'][:4] and v['plans'][:4] == [0,107,135,168]
                   for v in samples)
        assert c['thirds'] < a['thirds'] and b['thirds'] <= a['thirds']
        for v in samples:
            assert v['thirds'] == 50*v['steps'] + (3*ms-50 if s >= 169 else 0)
        assert len(b['hits']) == (1 if s == 169 and ms >= 36 else 2)
        pair = [[v['thirds'],v['hits'][1:],v['plans'][4:]] for v in samples]
        assert table.setdefault(s, {}).setdefault(ms, pair) == pair
    report = dict(schedules=len(rows), headings=list(headings), baselineUpdates=sum(r['original']['steps'] for r in rows))
    for k in ('brake','side'):
        savings = [r['original']['thirds'] - r[k]['thirds'] for r in rows]
        report[k] = dict(earlier=sum(dt > 0 for dt in savings), later=sum(dt < 0 for dt in savings),
                         avoided=sum(len(r[k]['hits']) == 1 for r in rows),
                         plansSaved=sum(5-len(r[k]['plans']) for r in rows),
                         rangeThirds=[min(savings),max(savings)])
    assert report['brake']['avoided'] == 260 and report['side']['avoided'] == 1736
    assert report['brake']['earlier'] == 400 and report['side']['earlier'] == 1736
    js = 'const shelfTrials = ' + json.dumps(table, separators=(',',':')) + ';\n'
    return report, js.encode()


def seal(previous, current, dest):
    ref = bench.load(bench.OUTPUT/'wide.json.gz')
    assert bench.load(previous/'wide.json') == bench.load(current/'wide.json') == ref
    rows = bench.load(previous/'clock.json')
    assert rows == bench.load(current/'clock.json')
    report, table = analyze(rows)
    dest.mkdir(parents=True, exist_ok=True)
    (dest/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    (dest/'clock.json.gz').write_bytes(gzip.compress((current/'clock.json').read_bytes(),mtime=0))
    (dest/'clock.js').write_bytes(table)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','seal','verify'))
    parser.add_argument('paths',type=Path,nargs='*')
    parser.add_argument('--out',type=Path,default=HERE)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Run with assertions enabled')
    if args.action == 'capture':
        capture(*args.paths)
    elif args.action == 'seal':
        seal(*args.paths,args.out)
    else:
        report, table = analyze(bench.load(args.out/'clock.json.gz'))
        assert report == bench.load(args.out/'comparison.json')
        assert table == (args.out/'clock.js').read_bytes()
        print('Verified',report)
