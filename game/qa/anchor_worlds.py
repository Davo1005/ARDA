"""Compare routes, movement and pursuit across all ARDA maps from unpacked player builds."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import shutil
import time
import zipfile

from moonwake_regression import SUITES
from relaybench_release import routes
import stride_movement as test
import roundtrip_chase as pursuit


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify_player(game,folder,record):
    archive=folder/record['archive']
    assert archive.stat().st_size==record['bytes'] and digest(archive)==record['sha256']
    assert digest(game/'PrismYard.Server.dll')==record['serverSha256']
    assert digest(game/'SHA256SUMS')==record['inventorySha256']
    with zipfile.ZipFile(archive) as data:
        files=data.namelist()
        assert len(set(files))==len(files)==record['files']
        assert set(files)=={p.relative_to(game).as_posix() for p in game.rglob('*') if p.is_file()}
        for name in files:
            assert (game/name).resolve().is_relative_to(game)
            assert (game/name).read_bytes()==data.read(name)


def moves(fold,game,rig,reference):
    t=time.monotonic()
    rig.mkdir()
    if reference:
        for file in reference.glob('before-*'):
            if file.is_file() and file.suffix in ('.json','.txt'):
                shutil.copyfile(file,rig/file.name)
    else:
        test.exercise(rig,fold,'before')
        test.routes.native(rig,fold,fold,'before')
    test.exercise(rig,game,'after')
    test.routes.native(rig,fold,game,'after')
    return round(time.monotonic()-t,3)


def bots(safestop,game,out,versions):
    t=time.monotonic()
    prior=pursuit.check(safestop,out/'before')
    current=pursuit.check(game,out/'after')
    # Shared rendering changes can update every map revision. Check both
    # identities against their own records and compare all other fields.
    reference=read(Path(__file__).resolve().parents[1]/'verification/arda-worlds/safestop/distribution/verification.json')
    assert prior['assembly']==reference['serverSha256']
    assert all(row['mapRevision']==reference['worlds'][row['world']] for row in prior['rows'])
    revised=[dict(row,mapRevision=versions[row['world']]) for row in prior['rows']]
    assert revised==current['rows']
    pursuit.compare(dict(prior,rows=revised),current,out)
    return round(time.monotonic()-t,3)


def evidence(rig,summary,record):
    movement=read(rig/'verified/movement.json')
    nav=read(rig/'after-nav.json')
    assert not nav['errors'] and (nav['teams'],nav['seatsPerTeam'],nav['physicsHz'])==(2,8,60)
    labels={v:k for k,v in record['worlds'].items()}
    openings={}
    for suite in SUITES:
        for sector in read(rig/('after-'+suite+'.json'))['candidate']['sectors']:
            world=labels[sector['mapRevision']]
            row=sector['summary']
            assert row['races']==128 and row['pairedRounds']==64
            assert all(seat['opponentsWithSight']==0 for seat in row['worstExposedSeats'])
            assert row['seatsTiedAtMaximumExposure']==16
            timings=[sector['name'],row['medianFirstContactSeconds'],row['medianFirstDeckSeconds'],
                     row['cyanFirstEntries'],row['amberFirstEntries'],row['tiedEntries']]
            assert openings.setdefault(world,timings)==timings
    assert len(openings)==24
    by_world={r['world']:r for r in nav['results']}
    rows=[]
    for data in read(rig/'after-routes.json')['worlds']:
        world=data['world']
        n=by_world[world]
        assert {(r['team'],r['slot']) for r in n['visits']}=={(team,i) for team in ['cyan','amber'] for i in range(8)}
        assert n['reachableCover'] and all(r['arrived'] for r in n['visits'])
        rows.append([world,*openings[world],data['coverCount'],len(n['visits']),n['meshBuildMs']])
    assert len(rows)==len(set(r[0] for r in rows))==24
    contacts=summary['contacts']
    assert len(contacts)==4 and max(r['progress']/r['hz'] for r in contacts)<=.5
    return dict(
        command='game/qa/anchor_worlds.py',
        baseline='Foldsignal for movement and Safestop for pursuits.',
        archive=record['archive'],extractedFilesMatched=record['files'],worlds=24,teams=['cyan','amber'],seatsPerTeam=8,
        nativeHz=60,spawnSeatsExposed=0,paceUnits='metres travelled in first second from rest',
        movingSight=movement['moving'],wallContactsOnFixedVisits=movement['motion']['wallContacts'],
        pursuitContacts=movement['chase']['pursuitContacts'],deckRays=movement['deckRays'],coverChecks=movement['coverChecks'],
        medianFirstSightSecondsRange=[min(r[2] for r in rows),max(r[2] for r in rows)],
        medianFirstDeckSecondsRange=[min(r[3] for r in rows),max(r[3] for r in rows)],
        firstDeckEntries={key:sum(r[col] for r in rows) for col,key in enumerate(('cyan','amber','ties'),4)},
        maxRoomContactSeconds=max(r['progress']/r['hz'] for r in contacts),
        schedules=movement['player']['schedules'],result=summary,
        columns=['world','sector','medianFirstSightSeconds','medianFirstDeckSeconds','cyanFirst','amberFirst','ties','cover','visits','meshBuildMs'],
        perWorld=rows)


def run(args):
    game,folder,fold,prior,out=[getattr(args,k).resolve() for k in ('game','folder','foldsignal','safestop','out')]
    record=read(folder/'verification.json')
    verify_player(game,folder,record)
    assert all(not out.is_relative_to(p) for p in (game,folder,fold,prior))
    rig=out/'moves'
    runs=out/'pursuits'
    out.mkdir(parents=True,exist_ok=False)
    start=time.monotonic()
    with ThreadPoolExecutor(2) as pool:
        m=pool.submit(moves,fold,game,rig,args.reference)
        b=pool.submit(bots,prior,game,runs,record['worlds'])
        timings=dict(movement=m.result(),bots=b.result(),total=round(time.monotonic()-start,3))
    test.verify(rig,[fold,game],record['worlds'])
    summary=routes(record,dict(serverSha256=digest(prior/'PrismYard.Server.dll')),rig/'verified/movement.json',runs/'chase.json')
    summary.update(commit=record['commit'],runtimeSeconds=timings)
    result=evidence(rig,summary,record)
    (out/'evidence.json').write_bytes((json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode())
    print('Verified',len(result['perWorld']),'worlds',timings)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','folder','foldsignal','safestop','out'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--reference',type=Path,help='Reuse completed Foldsignal movement and route outputs.')
    if not __debug__:
        parser.error('Enable assertions')
    run(parser.parse_args())
