"""Offline checks and summary of the Safestop 8v8 room measurements."""
import argparse
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import median

ROOT=Path('game/verification/arda-worlds/safestop/rooms')
SCRATCH=Path('.local-check/safestop-final/rooms')
MIB=2**20


def distribution(values):
    ordered=sorted(values)
    assert ordered and all(math.isfinite(v) and v>=0 for v in ordered)
    return dict(count=len(ordered),median=round(median(ordered),3),
                p95=ordered[math.ceil(len(ordered)*.95)-1],max=ordered[-1])


def check_room(room,echo):
    for key in ('states','decodedBytes','receivedBytes','commandJSONBytes','echoes','timedFrames',
                'progress','travel','sequences','stateGapsMs'):
        assert len(room[key])==16
    assert room['sequences']==[10]*16 and room['privateRecipients']==8
    assert all(s>0.02 for s in room['travel'])
    assert all(7<=n<=9 for n in room['progress'])
    assert len(bytes.fromhex(room['shotFeedHash']))==32
    assert room['echoes']==[61 if echo else 0]*16
    assert room['timedFrames']==(room['states'] if echo else [0]*16)
    assert len(room['ownMs'])==len(room['allMs'])==160
    assert all(0<=a<=b for a,b in zip(room['ownMs'],room['allMs']))
    for i,count in enumerate(room['states']):
        assert count>=192 and len(room['stateGapsMs'][i])==count-1
        decoded=room['decodedBytes'][i]
        wire=room['receivedBytes'][i]
        assert decoded>0 and room['commandJSONBytes'][i]>0 and wire>0
        assert wire<decoded/2 if i<15 else abs(wire-decoded)<.05*decoded


def group(trials,echo):
    elapsed=sum(t['elapsedMs'] for t in trials)/1000
    cpu=sum(t['serverCpuMs'] for t in trials)
    rooms=[r for t in trials for r in t['rooms']]
    for r in rooms:
        check_room(r,echo)

    def values(key):
        return [v for r in rooms for v in r[key]]

    def bounds(key):
        raw=values(key)
        return [min(raw),max(raw)]

    def rate(value):
        return round(value/elapsed/MIB,4)

    rss=[size for t in trials for size in t['workingSetSamples']]
    compressed=sum(sum(r['receivedBytes'][:15]) for r in rooms)
    plain=sum(r['receivedBytes'][15] for r in rooms)
    return dict(roomsPerWindow=len(rooms)//2,seconds=round(elapsed,3),
                elapsedMs=[t['elapsedMs'] for t in trials],
                serverCpuMsPerSecond=round(cpu/elapsed,2),
                perRunCpuMsPerSecond=[round(1000*t['serverCpuMs']/t['elapsedMs'],2) for t in trials],
                workingSetPeakMiB=round(max(rss)/MIB,2),workingSetSamples=len(rss),
                receivedMiBPerSecond=rate(compressed+plain),compressedMiBPerSecond=rate(compressed),
                plainMiBPerSecond=rate(plain),decodedMiBPerSecond=rate(sum(values('decodedBytes'))),
                commandJsonMiBPerSecond=rate(sum(values('commandJSONBytes'))),
                shots=len(values('ownMs')),echoedCommands=sum(values('echoes')),
                updatesPerSeat=bounds('states'),advancedSeconds=bounds('progress'),
                initialTravel=bounds('travel'),markerRecipientsPerRoom=[r['privateRecipients'] for r in rooms],
                shotToSelfMs=distribution(values('ownMs')),shotToAllMs=distribution(values('allMs')),
                updateGapMs=distribution([v for row in values('stateGapsMs') for v in row]),
                submitDriftMs=distribution([v for t in trials for v in t['sendDriftMs']]))


def analyze(data,echo):
    assert data['echo']==echo and len(bytes.fromhex(data['server']))==32
    trials=data['trials']
    assert [len(t['rooms']) for t in trials]==[1,2,2,1]
    for trial in trials:
        assert 7950<=trial['elapsedMs']<=8500 and trial['serverCpuMs']>0
        assert len(trial['workingSetSamples'])>40 and min(trial['workingSetSamples'])>0
        assert len(trial['sendDriftMs'])==212
        assert len({r['shotFeedHash'] for r in trial['rooms']})==len(trial['rooms'])
    return dict(assembly=data['server'],logicalProcessors=data['logicalProcessors'],
                single=group([trials[0],trials[3]],echo),
                concurrent=group(trials[1:3],echo))


def summary(out):
    raw=(out/'samples.json.gz').read_bytes()
    data=json.loads(gzip.decompress(raw))
    before=analyze(data['before'],False)
    after=analyze(data['after'],True)
    repeat=analyze(data['repeat'],True)
    assert before['assembly']!=after['assembly']
    assert before['logicalProcessors']==after['logicalProcessors']==repeat['logicalProcessors']
    return dict(before=before,after=after,repeat=repeat,samples=sha256(raw).hexdigest())


def pack(source,out):
    data={}
    for side in ('before','after','repeat'):
        data[side]=json.loads((source/side/'record.json').read_bytes())
        analyze(data[side],side!='before')
    out.mkdir(exist_ok=True,parents=True)
    raw=json.dumps(data,separators=(',',':')).encode()
    (out/'samples.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    (out/'report.json').write_bytes((json.dumps(summary(out),indent=2)+'\n').encode())


def verify(out=ROOT):
    result=summary(out)
    assert result==json.loads((out/'report.json').read_bytes())
    print('Verified one and two concurrent 8v8 rooms on three publications, 12 timed windows and 2,880 shots.')
    return result


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['pack','verify'],nargs='?',default='verify')
    parser.add_argument('--source',type=Path,default=SCRATCH)
    parser.add_argument('--archive',type=Path,default=ROOT)
    args=parser.parse_args()
    if args.action=='pack':
        pack(args.source,args.archive)
    verify(args.archive)
