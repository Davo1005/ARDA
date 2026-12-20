"""Seal or verify the two comparison orders and independent cold rig diagnostics."""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import median

ARCHIVE=Path(__file__).resolve().parents[1]/'verification/arda-worlds'
ROOT=ARCHIVE/'detent'
TARGETS=(58,78,83)
WINDOWS=[t+d for t in TARGETS for d in (-1,0,1)]
ARMS=('before','after')


def load(file):
    data=file.read_bytes()
    return json.loads(gzip.decompress(data) if file.suffix=='.gz' else data)


def encode(data):
    return json.dumps(data,sort_keys=True,separators=(',',':')).encode()


def stats(values):
    values=sorted(values)
    assert all(math.isfinite(v) and v>=0 for v in values)
    x=.95*(len(values)-1)
    lo=math.floor(x)
    return dict(median=round(median(values),3),p95=round(values[lo]+(values[math.ceil(x)]-values[lo])*(x-lo),3))


def pack(path,raw):
    for name in ('forward','reverse'):
        runs=[load(raw/name/f'paired-high-{n}.json') for n in range(1,7)]
        (path/f'{name}.json.gz').write_bytes(gzip.compress(encode(runs),mtime=0))
        (path/f'{name}.json').write_bytes((raw/f'{name}.json').read_bytes())


def summarize(path):
    ref=load(ARCHIVE/'homewake/timing/forward.json')
    tape=ARCHIVE/'wellmark/salt-archive.json.gz'
    assert hashlib.sha256(gzip.decompress(tape.read_bytes())).hexdigest()==ref['tape']['sha256']
    prior=ref['editions']['before']['tiers']['high']
    captured=load(tape)['capture']
    frames=captured['frames']
    assert len(frames)==106 and all(f['bots']==15 and f['count']==16 for f in frames)
    assert all(abs(f['now']-frames[0]['now']-sum(captured['intervals'][:5*i]))<.001 for i,f in enumerate(frames))
    series={i:dict(now=frames[i]['now'],liveCpuMs=round(captured['cpu'][5*i],3)) for i in range(106)}
    order_stats={}
    versions={}
    for name in ('forward','reverse'):
        data=load(path/f'{name}.json')
        runs=load(path/f'{name}.json.gz')
        assert data['tape']['sha256']==ref['tape']['sha256'] and data['layoutMatches']
        assert data['pairedBlockFrames']==12 and len(runs)==6
        assert all(len(run['frames'])==106 and len(run['control'])==10 for run in runs)
        assert all(run['frames'][i]['now']==f['now'] for run in runs for i,f in enumerate(frames))
        check=data['beforeAfterPixels']['high']
        assert check['actorIdsMatchEveryFrame']
        for key in ('worldMaxChannelDelta','staticMaxChannelDelta','staticAlphaMismatch',
                    'actorDepthMaskMismatch','actorUncoveredMaskMismatch'):
            assert check[key]==0,(name,key)
        order_stats[name]={}
        for arm,label in zip(ARMS,ARMS if name=='forward' else ARMS[::-1]):
            edition=data['editions'][arm]
            tier=edition['tiers']['high']
            assert tier['actorIdsEveryFrameSha256']==prior['actorIdsEveryFrameSha256']
            assert tier['sampleIndices']==sorted(set(WINDOWS+prior['sampleIndices']))
            fingerprint=[edition[k] for k in ('mapRevision','dllSha256','rendererSha256','layoutSha256')]
            assert versions.setdefault(label,fingerprint)==fingerprint
            values=[]
            for i in range(106):
                samples=[run['frames'][i][arm] for run in runs]
                series[i].setdefault(label,[]).extend(samples)
                if i>=12:
                    values.append(median(samples))
            assert len(values)==94
            order_stats[name][label]=stats(values)
    assert versions['before'][0]==versions['after'][0]
    assert versions['before'][2]['world-renderer.js']!=versions['after'][2]['world-renderer.js']
    for arm in ARMS:
        for row in series.values():
            row[arm]=round(median(row[arm]),3)
        order_stats.setdefault('combined',{})[arm]=stats(series[i][arm] for i in range(12,106))
        detail=load(path/f'{arm}.json.gz')
        assert detail['tape']==ref['tape']['sha256'] and len(detail['trials'])==8
        for trial in detail['trials']:
            assert trial['renderer']==versions[arm][2]['world-renderer.js']
            assert trial['actors']==prior['actorIdsEveryFrameSha256']
        for i in WINDOWS:
            phases={}
            for warm in (False,True):
                group=[r['windows'][str(i)] for r in detail['trials'] if r['warm']==warm]
                assert len(group)==4
                if i in TARGETS:
                    assert all(len(f['builds'])==int(not warm) and len(f['uploads'])==1 for f in group)
                    for f in group:
                        assert series[i].setdefault('bytes',f['uploads'][0]['bytes'])==f['uploads'][0]['bytes']
                        if not warm:
                            assert series[i].setdefault('key',f['builds'][0]['key'])==f['builds'][0]['key']
                else:
                    assert all(not f['builds'] and not f['uploads'] for f in group)
                def typical(pick):
                    return round(median(pick(f) for f in group),3)
                phases['warm' if warm else 'cold']=dict(
                    static=typical(lambda f:f['static']['cpuMs']),
                    gpu=typical(lambda f:f['static']['gpuMs']),
                    actors=typical(lambda f:f['actors']['cpuMs']),
                    effects=typical(lambda f:f['effects']['cpuMs']),
                    compile=typical(lambda f:sum(b['compile'] for b in f['builds'])),
                    upload=typical(lambda f:sum(b['ms'] for b in f['uploads'])),
                    finish=typical(lambda f:f['finish']))
            series[i][arm+'Probe']=phases
    return dict(stats=order_stats,frames=series)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--raw',type=Path,help='Package both new replay folders before checking')
    cli.add_argument('--timing',type=Path,default=ROOT/'timing')
    opts=cli.parse_args()
    if opts.raw:
        pack(opts.timing,opts.raw)
    summary=summarize(opts.timing)
    script=b'const replay='+encode(summary)+b';\n'
    file=opts.timing/'frames.js'
    if opts.raw:
        file.write_bytes(script)
    assert file.read_bytes()==script
    for i in WINDOWS:
        print(i,*[summary['frames'][i][k] for k in ARMS])
    print(summary['stats'])
