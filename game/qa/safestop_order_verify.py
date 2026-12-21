"""Check the interleaved Safestop R4 and Continuity R3 measurements offline."""
from argparse import ArgumentParser
import gzip
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from statistics import median

# The adjacent verifier has only standard-library dependencies. Load it by
# its own path so the offline check can also run under isolated Python (-I).
_shared=run_path(str(Path(__file__).with_name('safestop_rooms_verify.py')))
check_room=_shared['check_room']
distribution=_shared['distribution']

ROOT=Path('game/verification/arda-worlds/safestop/rooms/order')
SCRATCH=Path('.local-check/safestop-final/rooms/order')
MIB=2**20


def metrics(windows):
    rooms=[room for window in windows for room in window['rooms']]
    elapsed=sum(window['elapsedMs'] for window in windows)/1000
    cpu=sum(window['serverCpuMs'] for window in windows)
    def flat(key):
        return [v for room in rooms for v in room[key]]
    def rate(key):
        return round(sum(flat(key))/elapsed/MIB,4)
    return dict(seconds=round(elapsed,3),cpuMsPerSecond=round(cpu/elapsed,2),
                peakMiB=round(max(max(window['workingSetSamples']) for window in windows)/MIB,2),
                incomingMiBPerSecond=rate('receivedBytes'),decodedMiBPerSecond=rate('decodedBytes'),
                commandJSONMiBPerSecond=rate('commandJSONBytes'),echoes=sum(flat('echoes')),
                shots=len(flat('allMs')),statesPerSeat=[min(flat('states')),max(flat('states'))],
                progress=[min(flat('progress')),max(flat('progress'))],
                movement=[min(flat('travel')),max(flat('travel'))],
                privateRecipients=sum(r['privateRecipients'] for r in rooms),
                gapMs=distribution([v for times in flat('stateGapsMs') for v in times]),
                toShooterMs=distribution(flat('ownMs')),toAllMs=distribution(flat('allMs')),
                driftMs=distribution([v for window in windows for v in window['sendDriftMs']]))


def summary(out):
    raw=(out/'samples.json.gz').read_bytes()
    data=json.loads(gzip.decompress(raw))
    a,b='candidate','baseline'
    windows=data['windows']
    assert [w['build'] for w in windows]==[a,b,b,a,b,a,a,b]
    assert len(set(data['assembly'].values()))==2
    assert all(len(bytes.fromhex(h))==32 for h in data['assembly'].values())
    for w in windows:
        assert len(w['rooms'])==2 and len(w['sendDriftMs'])==212
        assert 7950<=w['elapsedMs']<=8500 and w['serverCpuMs']>0
        assert len(w['workingSetSamples'])>40 and min(w['workingSetSamples'])>0
        for r in w['rooms']:
            check_room(r,w['build']==a)
    assert len({r['shotFeedHash'] for w in windows for r in w['rooms']})==16
    result=dict(samples=sha256(raw).hexdigest(),logicalProcessors=data['logicalProcessors'],
                assembly=data['assembly'],windows=[])
    for w in windows:
        row=metrics([w])
        result['windows'].append(dict(build=w['build'],cpuMsPerSecond=row['cpuMsPerSecond'],
            peakMiB=row['peakMiB'],incomingMiBPerSecond=row['incomingMiBPerSecond'],
            shotP95Ms=row['toAllMs']['p95'],updateP95Ms=row['gapMs']['p95'],driftMaxMs=row['driftMs']['max']))
    for name in (a,b):
        result[name]=metrics([w for w in windows if w['build']==name])
        result[name]['windowMedianCpuMsPerSecond']=round(median(w['cpuMsPerSecond'] for w in result['windows']
                                                               if w['build']==name),2)
    return result


def pack(source,out):
    raw=json.loads((source/'capture.json').read_bytes())
    out.mkdir(exist_ok=True,parents=True)
    body=json.dumps(raw,separators=(',',':')).encode()
    (out/'samples.json.gz').write_bytes(gzip.compress(body,mtime=0))
    (out/'report.json').write_bytes((json.dumps(summary(out),indent=2)+'\n').encode())


def verify(out=ROOT):
    result=summary(out)
    assert result==json.loads((out/'report.json').read_bytes())
    print('Verified eight non-overlapping two-room windows and 2,560 accepted shots.')
    return result


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('pack','verify'),nargs='?',default='verify')
    parser.add_argument('--source',type=Path,default=SCRATCH)
    parser.add_argument('--archive',type=Path,default=ROOT)
    args=parser.parse_args()
    if args.action=='pack':
        pack(args.source,args.archive)
    verify(args.archive)
