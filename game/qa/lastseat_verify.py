"""Verify the Lastseat reports and their reference manifests without starting a server."""
from argparse import ArgumentParser
import json
from pathlib import Path
import subprocess
import sys

QA = Path(__file__).resolve().parent
BASE = QA.parent/'verification/arda-worlds'
PROOF = BASE/'lastseat'


def read(path):
    return json.loads(path.read_bytes())


def check_room(room, world, source):
    assert room['world']==world and room['mapRevision']==source['worlds'][world]
    assert len(room['frames'])==len(room['framesWithMarks'])==16
    assert all(0<marked<frames for marked,frames in zip(room['framesWithMarks'],room['frames']))
    waves = room['waves']
    assert len(waves)==4 and sum(row['plain'] for row in waves)==2
    assert [w['drop'] for w in waves]==['transport','tab']*2
    for row in waves:
        assert 0<=row['plain']<=2 and row['seats']==4
        assert row['heldUpdatesMin']>=7 and 0<row['returnMs']<30000
        assert row['reloadAndShotSeenBy']==16
        assert all(row[key] is True for key in ('sameTeamAndRound','fullRefused',
                                                'heldReloadCancelled','expiredMarksCleared'))
    assert room['replacement']==dict(removed=2,immediateReplacements=2,freshSeries=True,accepted=16)
    late = room['expiry']
    assert late['expired']==2 and late['accepted']==16
    assert 30000<=late['observedMs']<36000 and late['updatesMin']>300
    assert late['newSeats'] and late['teamRestored'] and late['freshSeries']


def check_rooms(folder):
    for label,filename in [('player','portable.json'),('server','verification.json')]:
        source = read(BASE/'dispatchcheck/package'/filename)
        report = read(folder/(label+'.json'))
        assert report['archive']==source['sha256'] and report['assembly']==source['serverSha256']
        assert report['installationUnchanged'] and report['profiles']==36
        for room,world in zip(report['rooms'],('yerevan','tokyo'),strict=True):
            check_room(room,world,source)
        print(label,'two simultaneous 8v8 rooms, 32 held returns, four replacements and four late joins.')


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--rooms',type=Path,default=PROOF/'rooms')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    check_rooms(args.rooms)
    for case in ('lastseat_browser','lastseat_modes','lastseat_fire','dispatch_verify'):
        subprocess.run([sys.executable,'-I','-B',str(QA/(case+'.py'))],check=True)
