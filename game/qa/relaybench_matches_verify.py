"""Recompute the 32-seat full-round report from counts and timing data with standard Python."""
import argparse
from hashlib import sha256
import gzip
import json
import math
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]/'verification/arda-worlds'
TARGET = BASE/'relaybench/matches'
MIB = 2**20


def read(path):
    return json.loads(path.read_bytes())


def distribution(values):
    ordered = sorted(values)
    assert all(math.isfinite(v) and v>=0 for v in ordered)
    return dict(count=len(values),p50=ordered[(len(values)-1)//2],
                p95=ordered[math.ceil(.95*len(values))-1],max=ordered[-1])


def check(window):
    t = window['elapsedMs']/1000
    assert 88<t<94 and window['serverCpuMs']>0 and window['rematch']
    assert len(window['drift'])==540 and len(window['workingSet'])>=75
    assert len(window['rooms'])==2 and len({room['orderedShots'] for room in window['rooms']})==2
    mixed = window['compressedSeats']==15
    for room in window['rooms']:
        assert room['jumpsPerSeat']==room['reloadsPerSeat']==3
        assert len(bytes.fromhex(room['orderedShots']))==32
        assert len(room['lastObserver'])==384 and min(room['lastObserver'])>=0
        assert all(len(room[key])==16 for key in ['wire','decoded','frames','maxGap'])
        assert min(room['frames'])>=1600 and min(room['maxGap'])>0
        for i,(wire,raw) in enumerate(zip(room['wire'],room['decoded'],strict=True)):
            ratio = wire/raw
            assert 0<ratio<.5 if mixed and i<15 else .95<ratio<1.05

    samples = window['runtime']
    assert len(samples)>300 and all(len(row)==10 and min(row)>=0 for row in samples)
    assert samples[0][0]==0 and abs(samples[-1][0]/1000-t)<1
    for a,b in zip(samples,samples[1:]):
        assert all(a[k]<=b[k] for k in [0,1,2,3,4,5,8,9])
    elapsed,allocated,young,middle,full,pause,_,_,done,locks = [
        b-a for a,b in zip(samples[0],samples[-1])]
    assert allocated>0 and done>0 and elapsed>0
    return dict(compressedSeatsPerRoom=window['compressedSeats'],seconds=round(t,3),
                serverCores=round(window['serverCpuMs']/1000/t,3),
                peakWorkingSetMiB=round(max(window['workingSet'])/MIB,2),
                runtimeSeconds=round(elapsed/1000,3),allocationMiBps=round(allocated*1000/MIB/elapsed,3),
                collections=[young,middle,full],gcPauseMs=round(pause/10000,3),
                poolThreads=max(row[6] for row in samples),pending=distribution([row[7] for row in samples]),
                completed=done,contendedMonitorEntries=locks,
                largestSampleGapMs=max(b[0]-a[0] for a,b in zip(samples,samples[1:])))


def summarize(data):
    manifest = read(BASE/'safestop/distribution/verification.json')
    assert data['assembly']==manifest['serverSha256']
    assert data['commit']==manifest['commit'] and data['archive']==manifest['sha256']
    assert data['installationUnchanged']
    assert [w['compressedSeats'] for w in data['windows']]==[15,0,0,15]
    def stats(windows):
        reports = [check(w) for w in windows]
        rooms = [room for w in windows for room in w['rooms']]
        t = sum(w['elapsedMs'] for w in windows)/1000
        def combined(field):
            return [v for room in rooms for v in room[field]]
        secs = sum(s['runtimeSeconds'] for s in reports)
        return dict(secs=round(t,3),shots=distribution(combined('lastObserver')),
                    cores=round(sum(w['serverCpuMs'] for w in windows)/1000/t,3),
                    allocatedMiBps=round(sum(r['runtimeSeconds']*r['allocationMiBps'] for r in reports)/secs,3),
                    peakMiB=max(s['peakWorkingSetMiB'] for s in reports),
                    frames=[min(combined('frames')),max(combined('frames'))],
                    receivedMiBps=round(sum(combined('wire'))/MIB/t,3),
                    decodedMiBps=round(sum(combined('decoded'))/MIB/t,3),
                    worstUpdateMs=max(combined('maxGap')),
                    drift=distribution([v for w in windows for v in w['drift']]))
    windows = data['windows']
    return dict(commit=data['commit'],archive=data['archive'],processors=data['processors'],
                trials=[dict(**check(w),delivery=stats([w])) for w in windows],
                mixed=stats([windows[0],windows[3]]),plain=stats(windows[1:3]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pack',type=Path,help='Local full-round samples to import')
    parser.add_argument('--folder',type=Path,default=TARGET)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions.')
    archive = args.folder/'samples.json.gz'
    report = args.folder/'report.json'
    if args.pack:
        raw = args.pack.read_bytes()
        summarize(json.loads(raw))
        args.folder.mkdir(exist_ok=True,parents=True)
        archive.write_bytes(gzip.compress(raw,mtime=0))
    blob = archive.read_bytes()
    results = summarize(json.loads(gzip.decompress(blob)))
    results['sampleSha256'] = sha256(blob).hexdigest()
    if args.pack:
        report.write_bytes((json.dumps(results,indent=2)+'\n').encode())
    assert read(report)==results
    assert results['mixed']['shots']['count']==results['plain']['shots']['count']==1536
    print('Verified eight full 8v8 rounds, 3,072 shots, both rosters and every rematch.')


if __name__=='__main__':
    main()
