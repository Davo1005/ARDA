"""Verify the Handback weapon and secure room evidence, optionally checking the loopback player."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import dist
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
ROOT=GAME/'verification/arda-worlds/handback'
REV='a84f1bb0001ba6c850af4e933653cccd9bfdd398'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def check_file(name,digest):
    assert sha256((ROOT/name).read_bytes()).hexdigest()==digest,name


def launches(player):
    reports=[]
    for side,receipt in [('before',read('../shoulder/player')),('after',player)]:
        fixed=side=='after'
        matrix=read(side+'/weapons')
        assert matrix['mode']=='--'+side and (matrix['guns'],matrix['knives'])==(17,4)
        assert matrix['ordered']==matrix['merged']==1088 and matrix['knifeUses']==2176
        assert matrix['gunGame']==16 and matrix['suppressedRepeats']==2192
        assert matrix['invalid']==50 and matrix['invalidTraces']==(0 if fixed else 20)
        assert matrix['missingTraces']==(0 if fixed else 1088)
        assert matrix['knifeInsteadOfMiss']==matrix['genericInsteadOfHit']==(0 if fixed else 544)
        assert matrix['wrongGunCues']==(0 if fixed else 32)
        data=read(side+'/summary')
        for field in ('commit','inventorySha256','serverSha256','archive'):
            assert data[field]==receipt[field]
        assert data['mapRevision']==player['worlds']['yerevan']
        assert data['observations']==40 and len(data['cases'])==len(data['images'])==10
        for name,digest in data['images'].items():
            assert Path(name).name==name
            check_file(side+'/'+name,digest)
        reports.append(data)
    before,after=reports
    assert before['cases'].keys()==after['cases'].keys()
    for key,case in after['cases'].items():
        old=before['cases'][key]
        assert case['identity']==old['identity'] and case['endpoint']==old['endpoint']
        assert case['trace'] and case['trace']['born']==(-8 if key.endswith('/separate') else 0)
        cues=[e for e in case['events'] if e[0]!='swap']
        assert [e[0] for e in cues]==(['pulse','long-hit'] if case['outcome']=='hit' else ['pulse'])
        assert all(e[1:]==case['identity'] for e in cues)
        if key.endswith('/combined'):
            separate=after['cases'][key.replace('/combined','/separate')]
            assert not old['trace'] and separate['endpoint']==case['endpoint']
            gap=dist(separate['trace']['from'],case['trace']['from'])
            assert gap==case['originGapM'] and gap<.001
        elif key.endswith('/promotion'):
            assert old['fired']!=old['equipped']
            assert all(e[1]==old['equipped'] for e in old['events'])
    print('Verified 1,088 combined shots, 1,088 controls, 16 promotions and 40 paired observations.')


def transport(server):
    report=read('wss')
    assert sha256((WEB.parent/'Program.cs').read_bytes()).hexdigest()==report['programSha256']
    assert report['earlier']['chromeStatus']==405
    def restored(row):
        assert row['heldReturn'] and row['sameRound'] and row['crouch'] and row['knifeSprintAndStop']
        assert row['acceptedShots']==1 and row['interruptedMagazine']==[11,24] and row['freshReload']==[12,23]
        assert len(row['upgradeMs'])==3
    for trial in report['controls']:
        assert trial['commit']==REV and trial['archiveSha256']==server['sha256']
        assert trial['loopbackOnly'] and trial['installationUnchanged'] and trial['returnLogins']==2
        assert trial['servedAssets']==server['servedAssets'] and trial['missingFilms']==20
        assert [m['world'] for m in trial['matches']]==['gyumri','yerevan']
        for m in trial['matches']:
            restored(m)
        for size,room in zip([5,8],trial['fullRooms'],strict=True):
            assert room['perTeam']==size and room['matchingSnapshots']==2
            assert room['clients']==room['acceptedShots']==size*2
    for kind in ['browser','reload']:
        assert report[kind] and report['controls']
        for trial in report[kind]:
            assert trial['sha256']==server['sha256'] and trial['commit']==REV
            assert trial['verifiedProfiles']==18 and trial['restart'] and trial['loopbackOnly']
            assert trial['room']['clients']==16 and trial['shots']==16*trial['volleys']
            restored(trial['initial'])
            rows=trial['returns']
            assert all(r['world']=='yerevan' and r['endVolley']>r['startVolley'] for r in rows)
            if kind=='browser':
                row,=rows
                assert row['https']=='h2' and row['queuedPair'] and row['proofRotation'] and row['roundStable']
                assert row['returns']==64 and row['upgrade']['count']==row['welcome']['count']==66
            else:
                assert [m['holdMs'] for m in rows]==[0,50,150,400]
                for m in rows:
                    restored(m)
    print('Verified Chrome room and queue, seat rotation, interrupted reloads and full rooms.')


def regressions(player,server):
    assert read('motion')==dict(read('../shoulder/motion'),server=player['serverSha256'])
    assert read('cover')==dict(read('../shoulder/cover'),server=player['serverSha256'])
    for key in ['ordinary','matches']:
        assert read(key)==read('../shoulder/'+key)
    weapons=read('weapons')
    assert weapons['room']['paired']==34 and weapons['room']['profiles']==17
    for mode in ('normal','reduced'):
        assert weapons[mode]==read('../shoulder/weapons')[mode]
    assert read('rig')==read('../shoulder/after/rig')
    worlds=read('worlds')
    r=worlds['result']
    assert r['archive']==player['sha256'] and r['server']==player['serverSha256']
    assert worlds['extractedFilesMatched']==player['files'] and worlds['spawnSeatsExposed']==0
    assert {row[0] for row in worlds['perWorld']}==set(player['worlds'])
    assert r['starts']==r['botPursuits']==384 and r['cover']==150 and r['rooms']==30
    assert r['races']==3072 and worlds['movingSight']['samples']==2211840
    assert r['paces']==read('../shoulder/worlds')['result']['paces']
    assert len(read('cover')['views'])==364
    print('Verified 24 maps, 364 cover views and five modes.')


def packages(port):
    release=read('release')
    player,server=read('player'),read('internal-server')
    assert player['commit']==server['commit']==REV
    assert player['worlds']==server['worlds']==release['worlds'] and len(release['worlds'])==24
    assert player['serverSha256']==server['serverSha256'] and server['internalOnly']
    assert player['servedAssets']==1249 and server['servedAssets']==1244 and server['installationUnchanged']
    media=read('media')
    assert media['recheck']['sha256']==server['sha256']
    changes=['long-emitter-feedback.js']
    assert sorted(media['recheck']['changedWebFiles'])==changes
    assert media['recheck']['imageManifestSha256']==media['art']['imageManifestSha256']
    assert media['recheck']['wavManifestSha256']==media['audio']['wavManifestSha256']
    def get(path):
        with urlopen(f'http://127.0.0.1:{port}/'+path,timeout=10) as response:
            return response.read()
    if port:
        assert json.loads(get('health'))['status']=='ok'
        assert {w['key']:w['mapRevision'] for w in json.loads(get('api/worlds'))['worlds']}==release['worlds']
        assert {m['key'] for m in json.loads(get('api/modes'))['modes']}==set(player['modes'])
    assert len(release['changedFiles'])==52
    for name,digest in release['changedFiles'].items():
        assert (WEB/name).resolve().is_relative_to(WEB.resolve())
        assert sha256((WEB/name).read_bytes()).hexdigest()==digest,name
        if port:
            assert sha256(get(name)).hexdigest()==digest,name
    print('Verified both package receipts and 52 client assets.')
    return player,server


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid loopback port.')
    player,server=packages(args.port)
    launches(player)
    transport(server)
    regressions(player,server)
