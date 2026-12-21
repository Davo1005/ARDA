"""Verify the Shoulder peer-pose and trace evidence, optionally checking the loopback player."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import dist
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
ROOT=GAME/'verification/arda-worlds/shoulder'
REV='f7f74ce3f851f3a39a9f05f4d31210e6a8e83d87'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def check_file(name,digest):
    assert sha256((ROOT/name).read_bytes()).hexdigest()==digest,name


def launches(player):
    old=read('../sightline/player')
    before,after=[read(side+'/checks') for side in ('before','after')]
    assert before['views'].keys()==after['views'].keys() and len(after['views'])==64
    for side,data,receipt in [('before',before,old),('after',after,player)]:
        assert data['commit']==receipt['commit'] and data['archiveSha256']==receipt['sha256']
        assert data['server']==receipt['serverSha256']
        for key,r in data['views'].items():
            engine,slot,kind,action,age=key.split('-')
            assert engine==r['engine'] and int(slot)==r['slot'] and action==r['action'] and int(age)==r['age']
            assert r['outcome']==('hit' if kind=='open' else 'miss')
            assert abs(dist(r['origin'],r['tip'])-r['pixels'])<1e-8
            if 'picture' in r:
                check_file(side+'/'+key+'.webp',r['picture'])
        assert sum('picture' in r for r in data['views'].values())==4
    for key,new in after['views'].items():
        prior=before['views'][key]
        assert prior['to']==new['to'] and prior['tip']==new['tip']
        assert prior['gap']>.001 and prior['pixels']>0
        assert new['gap']==new['pixels']==0
    a,b=[read(side+'/rig') for side in ('before','after')]
    assert a['fire']['launchErrors']==612 and a['fire']['maxGapM']>1.18
    assert b['fire']['launchErrors']==b['fire']['maxGapM']==b['fire']['coalescedSlotGapM']==0
    assert set(a['jointFailures'])=={'signal/'+s+'/'+joint for s in ('21','27') for joint in ('forearmL','handL')}
    assert not b['jointFailures'] and max(b['maxJointGapM'].values())<1e-6
    for stats in (a,b):
        assert stats['slots']==21 and stats['poseSamples']==3528 and stats['gloveIntersections']==198
        assert stats['latePackets']==stats['reloadChecks']==1008 and stats['maxPalmGapM']<1e-5
        f=stats['fire']
        assert f['samples']==612 and f['fallbacks']==7 and f['interruptions']==4
    print('Verified 612 launches, 3,528 pose samples and 64 paired WebGL and Canvas views.')


def rooms(player):
    frames=0
    for label,delays in [('room-old',[0,150]),('room-new',[0,150]),('repeat',[0,75,150,240])]:
        current=label!='room-old'
        receipt=player if current else read('../sightline/player')
        report=read(label+'/summary')
        for k in ['commit','serverSha256','inventorySha256','archive']:
            assert report[k]==receipt[k]
        for filename,digest in report['images'].items():
            check_file(label+'/'+filename,digest)
        assert set(map(int,report['rooms']))==set(delays)
        for delay,row in report['rooms'].items():
            shot=row['launch']
            assert shot['ageMs']<85 and shot['liveBinding']==current
            assert row['revision']==player['worlds']['harbor']
            assert row['medianDelayMs']>=int(delay)-1 and row['received']>100
            assert not row['mismatch'] and row['shots']==[1]
            if current:
                assert shot['gapM']<1e-5
                frames+=row['frames']
            else:
                assert shot['gapM']>.1
            s=row['samples']
            assert s['sprint']['sprint'] and s['low']['crouch'] and s['reload']['reload']
            assert s['knife']['slot']==35 and not s['cancel']['reload']
            assert s['cancel']['loaded']==11 and s['done']['loaded']==12 and s['done']['reserve']==23
    assert frames==2317
    print('Verified eight two-player rooms, including',frames,'updated peer draws at four delay settings.')


def regressions(player,server):
    assert read('motion')==dict(read('../sightline/after/checks'),server=player['serverSha256'])
    assert read('cover')==dict(read('../sightline/cover'),server=player['serverSha256'])
    for key in ['ordinary','matches']:
        assert read(key)==read('../sightline/'+key)
    weapons=read('weapons')
    assert weapons['room']['paired']==34 and weapons['room']['profiles']==17
    for mode in ('normal','reduced'):
        assert weapons[mode]==read('../sightline/weapons')[mode]
    assert read('swaps')['orderedRoundTrips']==2520 and read('swaps')['maxSupportGap']<1e-5
    worlds=read('worlds')
    r=worlds['result']
    assert r['archive']==player['sha256'] and r['server']==player['serverSha256']
    assert worlds['extractedFilesMatched']==player['files'] and worlds['spawnSeatsExposed']==0
    assert {row[0] for row in worlds['perWorld']}==set(player['worlds'])
    assert r['starts']==r['botPursuits']==384 and r['cover']==150 and r['rooms']==30
    assert r['races']==3072 and worlds['movingSight']['samples']==2211840
    assert r['paces']==read('../sightline/worlds')['result']['paces']
    tls=read('wss')
    assert len(tls['trials'])==tls['initialFailure']['laterRuns']==8
    for trial in tls['trials']:
        assert trial['commit']==REV and trial['archiveSha256']==server['sha256']
        assert trial['loopbackOnly'] and trial['installationUnchanged'] and trial['returnLogins']==2
        assert trial['servedAssets']==server['servedAssets'] and trial['missingFilms']==20
        assert [m['world'] for m in trial['matches']]==['gyumri','yerevan']
        for m in trial['matches']:
            assert m['heldReturn'] and m['sameRound'] and m['crouch'] and m['knifeSprintAndStop']
            assert m['acceptedShots']==1 and m['interruptedMagazine']==[11,24] and m['freshReload']==[12,23]
        for size,room in zip([5,8],trial['fullRooms'],strict=True):
            assert room['perTeam']==size and room['matchingSnapshots']==2
            assert room['clients']==room['acceptedShots']==size*2
    print('Verified 24 maps, 364 cover views, five modes and eight local WSS reruns after one unresolved failure.')


def packages(port):
    release=read('release')
    player,server=read('player'),read('internal-server')
    assert player['commit']==server['commit']==REV
    assert player['worlds']==server['worlds']==release['worlds'] and len(release['worlds'])==24
    assert player['serverSha256']==server['serverSha256'] and server['internalOnly']
    assert player['servedAssets']==1249 and server['servedAssets']==1244 and server['installationUnchanged']
    media=read('media')
    assert media['recheck']['sha256']==server['sha256']
    changes=['client.js','long-emitter-feedback.js','long-hand-pose.js','movement-view.js']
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
    rooms(player)
    regressions(player,server)
