"""Verify the packaged ARDA opening experiment and local TLS rehearsal."""
from argparse import ArgumentParser
from collections import Counter
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

QA=Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
import threshold_check
from CoalclayOpenings import run as native

ROOT=QA.parent/'verification/arda-worlds/crossing'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def packed(name,digest,player):
    raw=gzip.decompress((ROOT/(name+'.json.gz')).read_bytes())
    assert sha256(raw).hexdigest()==digest
    data=json.loads(raw)
    assert data['mapRevision']==player['worlds']['gyumri']
    assert data['serverSha256']==player['serverSha256']
    for row in data['results']:
        native.validate(row)
    return data['results']


def openings(player):
    summary,rotation=read('summary'),read('rotation')
    assert summary['archiveSha256']==player['sha256']
    assert summary['commit']==rotation['commit']==player['commit']
    rows=packed('rooms',summary['sha256']['rooms.json'],player)
    flags=(True,False)
    keys=('size','hz','tactic','cyanA','cyanLead','mixed')
    assert len(rows)==summary['rooms']==summary['exactReplays']==128
    assert {tuple(row[k] for k in keys) for row in rows}==set(product(
        (5,8),(20,60),native.TACTICS,flags,flags,flags))
    assert sum(row['size']*2 for row in rows)==summary['seatStarts']==1664
    assert summary['exposed']==rotation['exposed']==0
    assert len(summary['groups'])==8
    for group in summary['groups']:
        items=[r for r in rows if r['size']==group['size'] and r['tactic']==group['tactic']]
        assert len(items)==16
        for metric in ('firstDamage','firstScore','win',0,1,2):
            result=group[metric] if isinstance(metric,str) else group['deck'][metric]
            assert Counter(native.compare(r,metric) for r in items)==result
    controls=packed('rotated',rotation['evidenceSha256'],player)
    assert len(controls)==rotation['scenarios']==rotation['replayed']==32
    assert {(r['offset'],r['cyanA'],r['cyanLead']) for r in controls}==set(product(range(8),flags,flags))
    assert Counter(native.compare(r,'win') for r in controls)==rotation['win']=={'cyan':16,'amber':16}
    assert Counter(native.compare(r,'firstDamage') for r in controls)==rotation['firstDamage']=={'amber':32}
    for row in controls:
        if row['offset']==0:
            assert row==dict(next(r for r in rows if r['scenario']==row['scenario']),offset=0)
    views=read('views/summary')
    assert views['tapeSha256']==summary['sha256']['camera.json']
    assert views['separateDrill']['tapeSha256']==summary['sha256']['wave.json']
    sheets={**views['views'],**views['separateDrill']['views']}
    assert len(sheets)==6
    for name,info in sheets.items():
        assert sha256((ROOT/'views'/name).read_bytes()).hexdigest()==info['sha256']
    groups=json.dumps(summary['groups'],separators=(',',':'))
    assert 'const groups='+groups+';' in (ROOT/'index.html').read_text('utf8')
    print('Verified 128 opening scenarios, 32 seat rotations and six replay sheets.')


def network(server):
    trials=read('wss')['trials']
    assert len(trials)==2
    for trial in trials:
        assert trial['commit']==server['commit'] and trial['archiveSha256']==server['sha256']
        assert trial['loopbackOnly'] and trial['installationUnchanged']
        assert trial['mail']=='local SMTP test double'
        assert trial['servedAssets']==server['servedAssets'] and trial['missingFilms']==20
        assert trial['returnLogins']==2 and trial['verifiedVia']==['code','link']
        assert [row['world'] for row in trial['matches']]==['gyumri','yerevan']
        for match in trial['matches']:
            assert match['sameRound'] and match['heldReturn'] and match['crouch']
            assert match['interruptedMagazine']==[11,24] and match['freshReload']==[12,23]
            assert match['knifeSprintAndStop'] and match['acceptedShots']==1
        for room,size in zip(trial['fullRooms'],(5,8),strict=True):
            assert room['world']=='gyumri' and room['perTeam']==size
            assert room['acceptedShots']==room['clients']==size*2
            assert room['deflate']==size*2-1 and room['matchingSnapshots']==2
    print('Verified two private HTTPS and WSS trials with restarts and full 5v5 and 8v8 rooms.')


def movement(player):
    data=read('worlds')
    result=data['result']
    assert result['archive']==player['sha256'] and result['server']==player['serverSha256']
    assert data['extractedFilesMatched']==player['files']
    assert {r[0] for r in data['perWorld']}==set(player['worlds']) and len(data['schedules'])==10
    assert result['starts']==result['botPursuits']==384 and not data['spawnSeatsExposed']
    assert result['races']==3072 and result['rooms']==30 and result['cover']==150
    assert data['movingSight']['samples']==2211840 and data['maxRoomContactSeconds']<=.45
    assert result['paces']==read('../frontdoor/baseline/worlds')['result']['paces']
    print('Verified the 24-map movement and bot report.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid loopback port.')
    player=read('../threshold/player')
    threshold_check.packages(args.port)
    movement(player)
    openings(player)
    network(read('../threshold/internal-server'))
