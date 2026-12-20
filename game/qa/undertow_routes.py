"""Run Undertow's private return-order study against a local server publication."""
from argparse import ArgumentParser
from pathlib import Path
import gzip
import json

import leafpress_routes as original

QA = Path(__file__).resolve().parent
ROOT = QA.parents[1]
ARCHIVE = ROOT / 'game/verification/arda-worlds'
OUTPUT = ARCHIVE / 'undertow/routes'


def replace(text, anchor, replacement):
    if text.count(anchor) != 1:
        raise ValueError('Expected one occurrence of ' + anchor)
    return text.replace(anchor, replacement)


def build(pub, work):
    work.mkdir(parents=True, exist_ok=True)
    original.wf.WORK = work / 'held'
    source = replace(original.wf.steering(), 'class BotRoute', 'class TrialRoute')
    if 'active=destination==null || destination==goal;' not in source:
        raise ValueError('Expected held-order pilot')
    anchor = 'Cells = mesh.Plan(position, goal, busy, avoid);'
    source = replace(source, anchor, anchor + '\n        Probe.Return(mesh,position,Cells,busy,avoid);')
    anchor = '        var movementYaw = Math.Atan2(waypoint.X - bot.X, waypoint.Z - bot.Z);'
    source = replace(source, anchor, '        Probe.Waypoint = waypoint;\n' + anchor)
    anchor = '        bot.SetInput(speed * Math.Cos'
    source = replace(source, anchor, '''        Forecast.Test(bot, mesh, waypoint, ref movementYaw, ref speed, Cursor, firstRun,
            Cursor > 0 && Math.Abs(Cells[Cursor] - Cells[Cursor-1]) == 1);
''' + anchor)
    # Reuse every original clock, policy, guard, movement check and full trace digest.
    main = (QA / 'leafpress_routes.cs').read_text(encoding='utf8')
    main = replace(main, 'var cases=', '''if (args[2] == "wide") {
    Matrix.Run(world, mesh, args[1]);
    return;
}
Forecast.Mode = args[2];
var cases=''')
    main = replace(main, '        int i=0;', '''        Forecast.Result = null;
        bool restored = false;
        int i=0;''')
    main = replace(main, 'if(route.NeedsPlan(now,target)){', '''Forecast.Step = 0;
            if(route.NeedsPlan(now,target)){
                if(!restored && i >= back && records.Count != 0){
                    Forecast.Step = i+1;
                    restored = true;
                }''')
    main = replace(main, 'return new{held,rule,expire,arrived=', 'return new{forecast=Forecast.Result,held,rule,expire,arrived=')
    files = [work / 'TrialRoute.cs', work / 'Replay.cs', QA / 'undertow_forecast.cs', QA / 'undertow_matrix.cs']
    for path, body in zip(files[:2], (source, main)):
        path.write_bytes(body.encode())
    return original.tw.build(work, pub, files)


def trial(pub, work):
    exe = build(pub, work)
    for label, mode in [('before', 'observe'), ('after', 'brake'), ('side', 'side'), ('wide', 'wide')]:
        original.run('dotnet', exe, pub, work / (label + '.json'), mode)


def load(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix == '.gz' else data)


def keys(row):
    return tuple(row[k] for k in ('hz', 'gaze', 'ms', 'gap'))


def outcome(pairs, field):
    def change(a, b, name):
        return len(a[name]) - len(b[name])
    return dict(cases=len(pairs),
                earlier=sum(a[field] > b[field] for a, b in pairs),
                later=sum(a[field] < b[field] for a, b in pairs),
                removed=sum(max(0,change(a,b,'hits')) for a,b in pairs),
                added=sum(max(0,-change(a,b,'hits')) for a,b in pairs),
                plansSaved=sum(max(0,change(a,b,'plans')) for a,b in pairs),
                plansAdded=sum(max(0,-change(a,b,'plans')) for a,b in pairs))


def audit(data):
    ref = load(ARCHIVE / 'leafpress/routes/anchor.json.gz')
    base, brake, side, wide = [data[k] for k in LABELS]
    assert len(base['cases']) == len(brake['cases']) == len(side['cases']) == 640
    assert len(base['guards']) == 21 and sum(g['clear'] for g in base['guards']) == 15
    for group in (brake, side, ref):
        assert all(group[k] == base[k] for k in ('west', 'east', 'guards'))
    assert base['traces'] == ref['traces'] and len(base['traces']) == 60
    assert base['mapRevision'] == brake['mapRevision'] == side['mapRevision']
    visits = []
    drift, skipped = 0, 0
    index = {}
    for row, slow, shift, archived in zip(base['cases'],brake['cases'],side['cases'],ref['cases'],strict=True):
        assert keys(row) == keys(slow) == keys(shift) == keys(archived)
        assert keys(row) not in index
        index[keys(row)] = (row, slow, shift)
        for a, b, c, old in zip(row['runs'],slow['runs'],shift['runs'],archived['runs'],strict=True):
            assert all(r['arrived'] and (r['feet']['x']-30.5)**2 + (r['feet']['z']+2.85)**2 < .25 for r in (a,b,c))
            if any(a[k] != old[k] for k in old):
                # The tangent change predates the private experiment.
                assert row['ms'] == 1450 and row['gap'] == 1200 and a['held'] and a['rule'] != 'corridor'
                assert old['hits'][:-1] == a['hits'] and a['ticks'] == old['ticks']
                assert all(a[k] == old[k] for k in old if k not in ('hits','feet','routeHash'))
                drift += 1
            f = a['forecast']
            assert all(a[k] == b[k] == c[k] for k in ('forecast','held','rule','expire','departure','records'))
            if f is None:
                assert not a['records']
                skipped += 1
            else:
                step = next(p for p in a['plans'] if p*1000 >= (row['ms']+row['gap'])*row['hz'])
                assert f['step'] == step + 1 and a['records']
                if f['danger']:
                    assert f['clear'] and f['approach'] and not f['exit'] and f['reversing']
                    assert f['cursor'] == f['firstRun'] > 1
                    assert 0 < f['wish'] <= 6
                    for changed in (b,c):
                        assert [p for p in a['plans'] if p <= step] == [p for p in changed['plans'] if p <= step]
                        assert [t for t in a['hits'] if t <= step] == [t for t in changed['hits'] if t <= step]
            if not f or not f['danger']:
                assert a == b == c
            visits.append((a,b,c))
    assert len(visits) == 4032 and drift == 16 and skipped == 48
    flags = sum(bool(a['forecast'] and a['forecast']['danger']) for a,b,c in visits)
    assert flags == 228
    results = {}
    for i, name in enumerate(('brake','side'),1):
        totals = outcome([(v[0],v[i]) for v in visits],'ticks')
        assert not totals['later'] and not totals['added'] and not totals['plansAdded']
        results[name] = totals
    assert (results['brake']['earlier'],results['brake']['removed']) == (224,144)
    assert (results['side']['earlier'],results['side']['removed']) == (228,228)
    assert len(wide) == len(set(map(keys,wide))) == 5608
    assert sum(r['ms']==0 for r in wide) == 8
    assert len(set(index) & set(map(keys,wide))) == 640
    for row in wide:
        for i, mode in enumerate(('original','brake','side')):
            sample = row[mode]
            if not sample['response']:
                assert sample == row['original']
            if keys(row) in index:
                expected = index[keys(row)][i]['runs'][0]
                assert expected['ticks'] == sample['steps']
                assert all(sample[k] == expected[k] for k in ('plans','hits'))
    matrix = {name:outcome([(r['original'],r[name]) for r in wide],'steps') for name in ('brake','side')}
    assert (matrix['brake']['earlier'],matrix['side']['earlier']) == (100,104)
    assert all(not r['later'] and not r['added'] and not r['plansAdded'] for r in matrix.values())
    witnesses = {}
    for hz in (60,20):
        paths = [row['runs'][4] for row in index[hz,'east',1300,50]]
        assert [r['ticks'] for r in paths] == ([593,572,574] if hz == 60 else [141]*3)
        assert paths[0]['forecast']['step'] == (103 if hz==60 else 35)
        assert paths[0]['forecast']['danger'] == (hz==60)
        witnesses[str(hz)] = dict(first=paths[0]['forecast'],
                                  arrivals=[p['ticks'] for p in paths],
                                  hits=[p['hits'] for p in paths], plans=[p['plans'] for p in paths])
    return dict(revision=base['mapRevision'], schedules=len(index), runs=len(visits), flags=flags,
                skipped=skipped, guards=len(base['guards']), priorChanges=drift, effects=results,
                currentEntry=matrix, publishedUpdates=sum(r['original']['steps'] for r in wide),
                examples=witnesses)


LABELS = ('before','after','side','wide')


def seal(left, right, dest):
    dest.mkdir(parents=True, exist_ok=True)
    records = {name:load(left/(name+'.json')) for name in LABELS}
    result = audit(records)
    for name, obj in records.items():
        assert obj == load(right/(name+'.json')), name
        raw = json.dumps(obj, ensure_ascii=False, separators=(',',':')).encode()
        (dest/(name+'.json.gz')).write_bytes(gzip.compress(raw, compresslevel=9, mtime=0))
    (dest/'comparison.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('trial','seal','verify'))
    parser.add_argument('paths', type=Path, nargs='*')
    parser.add_argument('--out', type=Path, default=OUTPUT)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions to run the checks')
    if args.action == 'trial':
        publication, folder = args.paths
        trial(publication.resolve(), folder.resolve())
    elif args.action == 'seal':
        left, right = args.paths
        seal(left, right, args.out)
    else:
        proof = {name:load(args.out/(name+'.json.gz')) for name in LABELS}
        assert audit(proof) == load(args.out/'comparison.json')
        print('Verified 4,032 paired runs, 21 placements and 5,608 current-entry schedules.')
