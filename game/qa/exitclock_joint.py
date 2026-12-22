"""Run three browser checks and the authenticated WSS return matrix concurrently."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
from time import monotonic_ns

QA=Path(__file__).resolve().parent
NAMES=('handoff','leave','scope','swap')


def verify(data):
    assert set(data)==set(NAMES)
    assert all(0<=start<stop for start,stop in data.values())
    overlap=min(stop for _,stop in data.values())-max(start for start,_ in data.values())
    assert overlap>0
    return overlap


def run(player,receipt,internal,out):
    out.mkdir(parents=True,exist_ok=False)
    start=monotonic_ns()

    def elapsed():
        return (monotonic_ns()-start)//1_000_000

    def lane(name):
        if name=='handoff':
            args=[QA/'remainder_handoff.py',internal,out/'handoff.json','--checkpoint','mapretry']
        else:
            args=[QA/f'exitclock_{name}.py',player,receipt,out/name]
        with (out/(name+'.log')).open('xb') as log:
            begin=elapsed()
            result=subprocess.run([sys.executable,'-u','-B',*args],stdout=log,stderr=subprocess.STDOUT)
            end=elapsed()
        print(name,begin,end,'exit',result.returncode,flush=True)
        result.check_returncode()
        return [begin,end]

    with ThreadPoolExecutor(max_workers=len(NAMES)) as workers:
        data=dict(zip(NAMES,workers.map(lane,NAMES),strict=True))
    print('All four processes overlapped for',verify(data),'ms.')
    (out/'intervals.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('player','receipt','internal','out'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    if not __debug__ or any(args.out.resolve().is_relative_to(path.resolve())
                            for path in (args.player,args.internal)):
        parser.error('Enable assertions and use a new folder outside both packages.')
    run(args.player,args.receipt,args.internal,args.out)
