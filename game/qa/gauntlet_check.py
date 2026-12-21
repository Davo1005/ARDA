"""Verify the Gauntlet grip and secure room evidence, optionally checking the loopback player."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
ROOT=GAME/'verification/arda-worlds/gauntlet'
REV='074d2be3c5f1847688c1bea824ae586415da8ac1'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def check_file(name,digest):
    assert sha256((ROOT/name).read_bytes()).hexdigest()==digest,name


def foreground(player,server):
    for side,base in [('before','../handback/'),('after','')]:
        fixed=side=='after'
        data=read(side+'/checks')
        pulses=read(side+'/actions')
        assert data['reference']!=fixed and data['samples']==384
        assert data['mapRevision']==player['worlds']['gyumri']
        assert data['server']==pulses['server']==read(base+'player')['serverSha256']
        assert data['client']==pulses['client']==read(base+'release')['changedFiles']['loadout-view.js']
        for name,digest in data['captures'].items():
            assert Path(name).name==name
            check_file(side+'/'+name+'.webp',digest)
        for mode in ['no-preference','reduce']:
            rows=data[mode]['rows']
            sizes=data[mode]['sizes']
            assert len(rows)==8 and sum(s['samples'] for s in sizes)==192
            assert {(r['team'],r['slot']) for r in rows}=={(t,s) for t in ['cyan','amber'] for s in range(35,39)}
            assert len({r['idle']['hash'] for r in rows})==(8 if fixed else 4)
            for s in sizes:
                assert s['minConnected']>.995 and s['edge']==s['samples']
                assert s['gripSamples']==(s['samples'] if fixed else 0)
            tests=pulses[mode]
            assert tests['pairs']==tests['swings']==272 and tests['phantom']==(0 if fixed else 272)
            if fixed:
                assert tests['cache']==42 and len(set(h for name,h in tests['samples']))==44
                assert len({r['idle']['outline'] for r in rows})==4
                for r in rows:
                    still=mode=='reduce'
                    assert (r['drawStart']['hash']==r['idle']['hash'])==still
                    assert r['poses']==(1 if still else 6)
        if fixed:
            check_file('after/finishes.webp',pulses['sheet'])
            assert pulses['no-preference']['samples']==pulses['reduce']['samples']
        ui=read(side+'/https')
        assert ui['sha256']==read(base+'internal-server')['sha256'] and ui['commit']==read(base+'player')['commit']
        assert ui['https']=='h2' and ui['loopbackOnly'] and ui['localSmtp']==ui['freshSignIns']==2
        assert ui['codeVerified'] and ui['linkVerified'] and ui['secureHttpOnly']
        match=ui['match']
        assert match['worldRevision']==server['worlds']['yerevan'] and match['sameRound'] and match['sameSeats']
        assert match['wssConnections']==4 and match['rotatedReturnProofs']==match['acceptedShots']==2
        assert not match['duplicateCues'] and not match['staleCrouch'] and match['soundDefaultsPreserved']
        assert {r['team'] for r in match['returns']}=={'cyan','amber'}
        for row in match['returns']:
            assert row['interrupted']==[11,24,0] and row['completed']==[12,23,1]
    old,new=[read(s+'/actions')['rest'] for s in ('before','after')]
    assert set(new)==set(old)=={str(i) for i in range(18,39)}
    assert {int(i) for i in new if new[i]!=old[i]}=={35,36,37,38}
    print('Verified 384 paired samples, 40 finishes, 544 quick changes and both HTTPS seat returns.')


def transport(server):
    report=read('wss')
    assert sha256((WEB.parent/'Program.cs').read_bytes()).hexdigest()==report['programSha256']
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
    motion=read('motion')
    old=read('../handback/motion')
    assert motion['server']==player['serverSha256'] and motion['client']==read('after/checks')['client']
    assert [k for k in motion['captures'] if motion['captures'][k]!=old['captures'][k]]==['35-run']
    for k in ('room','reduce','no-preference'):
        assert motion[k]==old[k]
    assert read('weapon-feedback')==read('../handback/after/weapons')
    assert read('traces')['commit']==REV and read('traces')['cases']==read('../handback/after/summary')['cases']
    assert read('cover')==dict(read('../handback/cover'),server=player['serverSha256'])
    for key in ['ordinary','matches']:
        assert read(key)==read('../handback/'+key)
    weapons=read('weapons')
    assert set(weapons['pictures'])=={str(i) for i in range(18,35)}
    for slot,digest in weapons['pictures'].items():
        check_file('arms/'+slot+'.webp',digest)
    assert weapons['room']['paired']==34 and weapons['room']['profiles']==17
    for mode in ('normal','reduced'):
        assert weapons[mode]==dict(read('../handback/weapons')[mode],rest=weapons['normal']['rest'])
    assert read('rig')==read('../handback/rig')
    worlds=read('worlds')
    r=worlds['result']
    assert r['archive']==player['sha256'] and r['server']==player['serverSha256']
    assert worlds['extractedFilesMatched']==player['files'] and worlds['spawnSeatsExposed']==0
    assert {row[0] for row in worlds['perWorld']}==set(player['worlds'])
    assert r['starts']==r['botPursuits']==384 and r['cover']==150 and r['rooms']==30
    assert r['races']==3072 and worlds['movingSight']['samples']==2211840
    assert r['paces']==read('../handback/worlds')['result']['paces']
    assert len(read('cover')['views'])==364
    print('Verified 24 maps, 364 cover views and five modes.')


def packages(port):
    release=read('release')
    player,server=read('player'),read('internal-server')
    assert player['commit']==server['commit']==REV
    assert player['worlds']==server['worlds']==release['worlds'] and len(release['worlds'])==24
    assert player['serverSha256']==server['serverSha256'] and server['internalOnly']
    assert player['servedAssets']==1250 and server['servedAssets']==1245 and server['installationUnchanged']
    media=read('media')
    assert media['recheck']['sha256']==server['sha256']
    changes=["assets/arda/devices/gloves.js","assets/arda/devices/held-blade.js","loadout-view.js"]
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
    assert len(release['changedFiles'])==53
    for name,digest in release['changedFiles'].items():
        assert (WEB/name).resolve().is_relative_to(WEB.resolve())
        assert sha256((WEB/name).read_bytes()).hexdigest()==digest,name
        if port:
            assert sha256(get(name)).hexdigest()==digest,name
    print('Verified both package receipts and 53 client assets.')
    return player,server


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid loopback port.')
    player,server=packages(args.port)
    foreground(player,server)
    transport(server)
    regressions(player,server)
