"""Verify the Relaybench evidence offline with Python 3.10 or newer."""
from argparse import ArgumentParser
import gzip
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import relaybench_matches_verify as matches
import relaybench_pair_verify as pairs
import safestop_smoke as preview

BASE = matches.BASE
ROOT = BASE/'relaybench'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def routes(manifest, release, movement_path, pursuit_path):
    # Compare every field, retaining the identifiers of the actual assemblies and art.
    movement = read(movement_path)
    baseline = read(BASE/'stride/movement/movement.json')
    sectors = [dict(item,mapRevision=manifest['worlds'][item['key']]) for item in baseline['sectors']]
    prior = read(BASE/'foldsignal/release.json')['serverSha256']
    assert movement==dict(baseline,sectors=sectors,assemblies=dict(before=prior,after=manifest['serverSha256']))
    chase = read(pursuit_path)
    prior = read(BASE/'roundtrip/chase/chase.json')
    rows = [dict(item,mapRevision=manifest['worlds'][item['world']]) for item in prior['rows']]
    live = release['serverSha256']
    assert chase==dict(prior,rows=rows,assemblies=dict(before=live,after=manifest['serverSha256']))
    assert len(chase['rooms'])==30 and chase['pursuit']['arrived']==384
    assert movement['spawnJumps']==3840 and movement['rampCrossings']==1920
    return dict(archive=manifest['sha256'],server=manifest['serverSha256'],
                movement=digest(movement_path.read_bytes()),pursuits=digest(pursuit_path.read_bytes()),
                starts=movement['starts'],spawnJumps=movement['spawnJumps'],ramps=movement['rampCrossings'],
                races=movement['openings'],botVisits=movement['motion']['visits'],cover=movement['cover'],
                routes=movement['paths'],sampledFrames=movement['sampledFrames'],paces=movement['player']['paces'],
                saved=movement['saved'],walks=movement['walks'],rooms=len(chase['rooms']),
                botPursuits=chase['pursuit']['arrived'],contacts=[
                    dict(world=game['world'],seat=e['seat'],progress=e['progress'],hz=game['hz'])
                    for game in chase['rooms'] for e in game['events']])


def outbox(release):
    data = read(ROOT/'queue/report.json')
    assert data['assembly']==release['serverSha256'] and data['capacity']==32
    assert data['room']['fastPackets']==12
    assert data['room']['returnedWithFreshQueue'] and data['room']['welcomeBeforeState']
    assert [(p['ms'],p['sequence']) for p in data['room']['slowPackets']]==[
        (150,0),(150,1),(400,1),(400,2),(500,2)]
    assert data['boundaries']['overflowDrained']==32 and all(data['boundaries'].values())
    assert data['stalled']['unaffectedDeliveries']==2232 and data['stalled']['drainedAfterStall']==32
    assert data['memory']['overwrittenAndDrainedPayloadsReleased']==3
    for row in data['samples']['scenarios']:
        assert row['delivered']+row['coalesced']==row['offered']
        assert row['bytes']==[row['delivered']*row['bytesPerDelivered']]*3
        assert row['peakDepth']<=32


def browser():
    for name, checkpoint in [('before','continuity'),('after','safestop')]:
        path = ROOT/'browser'/name
        record = read(path/'record.json')
        manifest = read(BASE/checkpoint/'distribution/verification.json')
        assert record['assembly']==manifest['serverSha256'] and record['archive']==manifest['sha256']
        assert record['queued']>=10 and record['compressed']==16
        assert record['orderedObservers']==record['heldObservers']==14
        assert record['paused']['sprinting']==(name=='before')
        growth = record['resumed']['pulseSequence']-record['paused']['pulseSequence']
        assert growth==0 if name=='after' else growth>0
        assert record['reloading']['reloading']
        assert record['returned']==dict(record['reloading'],reloading=False)
        fresh = record['restored']
        assert fresh==dict(record['returned'],loaded=12,reserve=24-fresh['pulseSequence'])
        assert set(record['photos'])=={'pause','resumed','restored'}
        for label, expected in record['photos'].items():
            assert digest((path/(label+'.jpg')).read_bytes())==expected


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--archive',type=Path)
    parser.add_argument('--url')
    parser.add_argument('--recheck',type=Path,help='Compare fresh native movement and pursuit results')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions.')
    preview.check(args.url,args.archive)
    release=read(BASE/'safestop/release.json')
    manifest=read(BASE/'safestop/distribution/verification.json')
    outbox(release)
    pairs.verify(pairs.ROOT)
    raw=(ROOT/'matches/samples.json.gz').read_bytes()
    checks=matches.summarize(json.loads(gzip.decompress(raw)))
    assert dict(checks,sampleSha256=digest(raw))==read(ROOT/'matches/report.json')
    summary=read(ROOT/'routes.json')
    assert summary['server']==manifest['serverSha256'] and summary['archive']==manifest['sha256']
    assert len(summary['contacts'])==4 and max(c['progress']/c['hz'] for c in summary['contacts'])<=.5
    assert summary['starts']==384 and summary['botPursuits']==384 and summary['races']==3072
    if args.recheck:
        rebuilt=routes(manifest,release,args.recheck/'moves/verified/movement.json',
                       args.recheck/'pursuits/chase.json')
        assert rebuilt==summary
    browser()
    print('Matched queue boundaries, eight full rounds, 24 maps and both browser replays.')


if __name__=='__main__':
    main()
