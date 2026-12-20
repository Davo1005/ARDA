"""Repeat the local Quay CPU measurements for the 97 ms approach."""
from argparse import ArgumentParser
from pathlib import Path
from statistics import median
from unittest.mock import patch
import gzip
import json

import keelson_sweep as sweep

HERE = sweep.ARCH / 'fairlead'
CLOCKS = (0,71,90,100,138,163)


def visitor():
    text = sweep.benchmark_driver()
    for old, new in [
        ('new[]{0,71,90,100,199,209}', 'new[]{0,71,90,100,138,163}'),
        ('int phase=cadence==209 ? 2 : 0;', 'int phase=focus ? 2 : 0;'),
        ('dt=focus?(cadence==209 ? 99 : 100):cadence;', 'dt=focus ? 97 : cadence;'),
        ('if(focus && tick==cadence-phase)dt=cadence==209?70:16;', 'if(focus && tick==198-phase)dt=cadence-100;')]:
        assert text.count(old) == 1
        text = text.replace(old,new)
    return text


def summarize(runs):
    assert len(runs) == 16
    baseline = {}
    for r in runs:
        assert len(r['batches']) == 130
        for v in r['batches']:
            key = (v['east'],v['cadence'])
            assert baseline.setdefault(key,v['n']) == v['n']
            assert v['allocated'] == 0
            if key[1] > 100:
                assert key[0] and v['hits'] == (16 if r['label']=='before' else 0)
    result = {}
    for clock in CLOCKS:
        for label in ('before','after'):
            costs = []
            for r in runs:
                if r['label'] != label:
                    continue
                rows = [x for x in r['batches'] if x['cadence']==clock and x['east']]
                assert [x['round'] for x in rows] == list(range(13))
                costs.append(median(x['steer'] * 1e9 / r['frequency'] / x['n'] for x in rows))
            assert len(costs) == 8
            result.setdefault(str(clock),{})[label] = round(median(costs),3)
    return result


def record(before, after, scratch, core):
    sweep.WORK = scratch.resolve()
    with patch.object(sweep, 'benchmark_driver', return_value=visitor()):
        for tag, folder in [('before',before),('after',after)]:
            sweep.compile_timer(tag,folder.resolve())
    runs = []
    for i in range(4):
        order = ['before','after','after','before'] if i%2==0 else ['after','before','before','after']
        with patch.object(sweep.cap.k,'ORDER',order):
            sweep.bench(before,after,str(core))
        record = sweep.read(sweep.WORK/'timing/bench.json')
        assert record['order'] == order
        runs.extend(record['runs'])
    document = dict(core=core,ns=summarize(runs),runs=runs)
    (scratch/'timing.json.gz').write_bytes(gzip.compress(json.dumps(document,separators=(',',':')).encode(),mtime=0))
    print(document['ns'])


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('folders',type=Path,nargs='*')
    parser.add_argument('--core',type=int,default=4)
    args = parser.parse_args()
    if args.folders:
        record(*args.folders,args.core)
    else:
        data = sweep.gz(HERE/'timing.json.gz')
        builds = sweep.read(HERE/'sweep/comparison.json')['builds']
        assert all(r['server']==builds[r['label']]['server'] for r in data['runs'])
        assert data['ns'] == summarize(data['runs'])
        print(data['ns'])
