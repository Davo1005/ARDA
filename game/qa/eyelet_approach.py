"""Compare the recorded C5 stair approach with a fresh Eyelet replay."""
from argparse import ArgumentParser
from gzip import decompress
import json
from math import dist
from pathlib import Path
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parents[1]/'verification/arda-worlds/eyelet'


def read(path):
    data=path.read_bytes()
    return json.loads(decompress(data) if path.suffix=='.gz' else data)


def split(current):
    early,tiller=[read(HERE.parent/'tiller/traces'/(k+'.json.gz')) for k in ('early','after')]
    assert early['plan']==current['plan']==tiller['plan']
    assert early['cells']==current['cells']==tiller['cells']
    assert early['intervals']==current['intervals']==tiller['intervals']
    assert current['frames']==tiller['frames']
    a,b=early['frames'],current['frames']
    assert a[-1]['contacts']==2 and b[-1]['contacts']==0
    def position(frame):
        return frame['x'],frame['z']
    first=next(i for i,(u,v) in enumerate(zip(a,b)) if position(u)!=position(v))
    assert first==204
    def mark(f):
        return dict(tick=f['tick'],beginMs=f['ms']-f['dt'],endMs=f['ms'],
                    cursor=f['cursor'],x=f['x'],y=f['y'],z=f['z'],contacts=f['contacts'])
    def checkpoint(name,find):
        old,new=[mark(find(row)) for row in (a,b)]
        return dict(name=name,early=old,eyelet=new,beginDeltaMs=new['beginMs']-old['beginMs'],
                    endDeltaMs=new['endMs']-old['endMs'])
    cuts=[]
    for cursor in (75,76,77,135,138,142,152):
        cuts.append(checkpoint('target-'+str(cursor),lambda frames:next(f for f in frames if f['cursor']==cursor)))
    cuts.append(checkpoint('above-3.2',lambda frames:next(f for f in frames if f['y']>3.201)))
    cuts.append(checkpoint('arrival',lambda frames:frames[-1]))
    assert [m['endDeltaMs'] for m in cuts[-3:]]==[350,481,540]
    return dict(plan=current['plan'],intervals=current['intervals'],tick=first,
                initialGapMm=round(1000*dist(position(a[first]),position(b[first])),6),
                checkpoints=cuts)


def verify():
    record=read(HERE/'approach.json')
    assert split(read(HERE.parent/'tiller/traces/after.json.gz'))==record
    return record


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('--build',type=Path)
    cli.add_argument('--write',action='store_true')
    args=cli.parse_args()
    if args.write and not args.build:
        cli.error('Writing a reference requires a published build')
    if args.build:
        import tiller_trace
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/'visit.json'
            tiller_trace.capture(args.build.resolve(),path,False)
            current=read(path)
            assert current['mapRevision']==read(HERE/'atlas.json')['sectors']['cape-town']['after']
            result=split(current)
            if args.write:
                (HERE/'approach.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
            assert result==verify()
    print([(r['name'],r['beginDeltaMs'],r['endDeltaMs']) for r in verify()['checkpoints']])
