"""Reverse the 8v8 comparison with two private servers and one active load at a time."""
from argparse import ArgumentParser
import asyncio
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import time

from safestop_rooms import player_sessions,private_build,psutil,trial

SCRATCH=Path('.local-check/safestop-final/rooms/order').resolve()
ORDER=('candidate','baseline','baseline','candidate','baseline','candidate','candidate','baseline')


def run(candidate,baseline,out):
    out.mkdir(parents=True,exist_ok=True)
    record=dict(logicalProcessors=psutil.cpu_count(),assembly={},windows=[])
    with ExitStack() as stack:
        urls={}
        processes={}
        sessions={}
        earliest={}
        for name,package in [('candidate',candidate),('baseline',baseline)]:
            url=stack.enter_context(private_build(package,out/name))
            urls[name]=url
            processes[name],=[p for p in psutil.Process().children()
                              if p.name()=='PrismYard.Server.exe' and p.cmdline()[-1]==url]
            record['assembly'][name]=sha256((package/'PrismYard.Server.dll').read_bytes()).hexdigest()
            sessions[name]=[]
            for session in player_sessions(url):
                if not sessions[name]:
                    earliest[name]=time.perf_counter()+62
                sessions[name].append(session)
            print(name,'first 16 profiles ready',flush=True)
        for name in urls:
            time.sleep(max(0,earliest[name]-time.perf_counter()))
            sessions[name].extend(player_sessions(urls[name]))
            assert len(set(sessions[name]))==32
            print(name,'32 profiles ready',flush=True)
        print('Sampling starts in 3 seconds',flush=True)
        time.sleep(3)
        for number,name in enumerate(ORDER,1):
            sample=asyncio.run(trial(urls[name],sessions[name],processes[name],number,2,name=='candidate'))
            record['windows'].append(dict(build=name,**sample))
            print(number,name,round(sample['serverCpuMs']*1000/sample['elapsedMs'],1),'CPU ms/s',
                  max(sample['sendDriftMs']),'ms max drift',flush=True)
            (out/'capture.json').write_text(json.dumps(record),encoding='utf8')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('candidate',type=Path)
    parser.add_argument('baseline',type=Path)
    parser.add_argument('--out',type=Path,default=SCRATCH)
    args=parser.parse_args()
    run(args.candidate,args.baseline,args.out.resolve())
