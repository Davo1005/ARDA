"""Verify the Breech reload and secure room evidence, optionally checking the loopback player."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
ROOT=GAME/'verification/arda-worlds/breech'
REV='56f3baa47ddf108f2e323b5074105bfd9dc2bac0'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def check_file(name,digest):
    assert sha256((ROOT/name).read_bytes()).hexdigest()==digest,name


def foreground(player,server):
    for side,base in [('before','../gauntlet/'),('after','')]:
        fixed=side=='after'
        player_build=read(base+'player')
        data=read(side+'/checks')
        assert data['reference']!=fixed and data['samples']==1122
        assert data['mapRevision']==player['worlds']['gyumri']
        assert data['server']==player_build['serverSha256']
        asset=read(base+'release')['changedFiles']
        assert data['client']==asset['loadout-view.js']
        for module in ('held-firearm.js','gloves.js'):
            assert data[module]==asset['assets/arda/devices/'+module]
        for name,digest in data['captures'].items():
            assert Path(name).name==name
            check_file(side+'/'+name+'.webp',digest)
        assert len(data['cuts'])==(0 if fixed else 124)
        assert [s['croppedFrames'] for s in data['sizes']]==([0,0,0] if fixed else [40,32,52])
        for size in data['sizes']:
            assert size['samples']==size['edgeContact']==374 and size['minClear']>=12
        assert len(data['rows'])==102
        expected={(s,t,w) for s in range(18,35) for t in ['cyan','amber'] for w in [640,960,1280]}
        assert {(r['slot'],r['team'],r['w']) for r in data['rows']}==expected
        for r in data['rows']:
            if r['slot'] in (19,33) and r['w']==960:
                poses=r['poses']
                assert len(poses)==11 and poses['hip']['hash']==poses['cancelled']['hash']
                for tag in ('reload','runningReload','seat','runningSeat'):
                    assert ('magazineY' in poses[tag])==fixed
                    assert ('supportY' in poses[tag])==fixed

        room=read(side+'/room')
        assert room['world']=='harbor' and room['commit']==player_build['commit']
        assert room['archiveSha256']==player_build['sha256']
        check_file(side+'/live.webp',room['images']['comparison.webp'])
        actor=room['actor']
        assert actor['revision']==player['worlds']['harbor']
        assert actor['failed']==room['observer']['failed']==0
        assert len(actor['states'])==29
        for k in ('traces','audio','states'):
            assert actor[k]==read('before/room')['actor'][k]
        assert len(actor['traces'])==4 and len(actor['audio'])==8
        assert len(actor['paintCounts'])==14 and len(actor['reloadPercent'])==6
        for key,count in actor['paintCounts'].items():
            assert count==(3 if fixed and key in actor['reloadPercent'] else 1)
        for m,slot in zip(room['checks'],[19,33],strict=True):
            assert m['slot']==slot and m['sprintMetres']>0
            assert m['cancelled']==[11,24] and m['recovered']==[12,23] and m['final']==[12,22]
    finishes=read('finishes')
    check_file('handoff.webp',finishes['capture'])
    assert finishes['client']==data['client']
    for mode in ('reduce','no-preference'):
        rows=finishes[mode]
        assert len(rows)==len({r['id'] for r in rows})==22
        for slot in (19,33):
            assert len({r['hashes'][0] for r in rows if r['slot']==slot})==11
        assert all(len(set(r['hashes']))==(1 if mode=='reduce' else 4) for r in rows)
    assert [r['hashes'][0] for r in finishes['reduce']]==[r['hashes'][0] for r in finishes['no-preference']]
    ui=read('https')
    assert ui['sha256']==read('internal-server')['sha256'] and ui['commit']==read('player')['commit']
    assert ui['https']=='h2' and ui['loopbackOnly'] and ui['localSmtp']==ui['freshSignIns']==2
    assert ui['codeVerified'] and ui['linkVerified'] and ui['secureHttpOnly']
    match=ui['match']
    assert match['worldRevision']==server['worlds']['yerevan'] and match['sameRound'] and match['sameSeats']
    assert match['wssConnections']==4 and match['rotatedReturnProofs']==match['acceptedShots']==2
    assert not match['duplicateCues'] and not match['staleCrouch'] and match['soundDefaultsPreserved']
    assert {r['team'] for r in match['returns']}=={'cyan','amber'}
    for row in match['returns']:
        assert row['interrupted']==[11,24,0] and row['completed']==[12,23,1]
    print('Verified 1,122 poses per build, 124 fixed edge cuts, two live rifles and 20 finishes.')


def effects():
    old,now=read('../gauntlet/ordinary'),read('ordinary')
    for key in ['audio','room']:
        assert now['matches'][key]==old['matches'][key]
    assert now['audio']==old['audio'] and now['listenerChecks']==96
    assert not any(now['audio']['defaults'][k] for k in ('bed','steps'))
    a,b=read('before/effects'),read('after/effects')
    assert len(a)==68 and a.keys()==b.keys()
    def fingerprint(v):
        return sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    assert [fingerprint(a),fingerprint(b)]==now['matches']['views']
    assert fingerprint(a)==old['matches']['views'][1]
    changed=[]
    for name in a:
        before,after=a[name],b[name]
        for field in ('ring','marker','source','target','carrier'):
            assert before[field]==after[field],(name,field)
        if before['all']!=after['all']:
            assert after['all']==[before['all'][0]+1,*before['all'][1:]]
            changed.append(name)
    assert sorted(changed)==['salt-idle-hit-3x/local/canvas','salt-idle-hit-3x/local/webgl',
                            'salt-walk-hit-3x/local/canvas']
    assert sum(a[k]['digest']!=b[k]['digest'] for k in a)==54
    print('Verified 68 shot comparisons and 96 audio observations.')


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
    old=read('../gauntlet/motion')
    assert motion['server']==player['serverSha256'] and motion['client']==read('after/checks')['client']
    assert [k for k in motion['captures'] if motion['captures'][k]!=old['captures'][k]]==[
        '19-idle','19-run','19-low','19-air','19-land','19-settled','27-run','33-run']
    for k in ('room','reduce','no-preference'):
        assert motion[k]==old[k]
    assert read('weapon-feedback')==read('../gauntlet/weapon-feedback')
    assert read('traces')['commit']==REV and read('traces')['cases']==read('../gauntlet/traces')['cases']
    cover=read('cover')
    prior=read('../gauntlet/cover')
    assert cover==dict(prior,server=player['serverSha256'],pictures=cover['pictures'])
    assert {k for k,v in prior['pictures'].items() if cover['pictures'][k]!=v}=={'webgl-1x.jpg','canvas-1x.jpg'}
    assert read('matches')==read('../gauntlet/matches')
    assert read('knife')==dict(read('../gauntlet/after/checks'),server=player['serverSha256'],client=motion['client'])
    actions=read('actions')
    prior=read('../gauntlet/after/actions')
    assert actions==dict(prior,server=player['serverSha256'],client=motion['client'],rest=actions['rest'])
    for slot in range(18,39):
        assert (actions['rest'][str(slot)]!=prior['rest'][str(slot)])==(slot<35)
    weapons=read('weapons')
    assert weapons['room']['paired']==34 and weapons['room']['profiles']==17
    for mode in ('normal','reduced'):
        assert weapons[mode]==dict(read('../gauntlet/weapons')[mode],rest=weapons['normal']['rest'])
    for name,digest in weapons['pictures'].items():
        assert name.isdigit() and 18<=int(name)<=34
        check_file('arms/'+name+'.webp',digest)
    assert read('rig')==read('../gauntlet/rig')
    worlds=read('worlds')
    r=worlds['result']
    assert r['archive']==player['sha256'] and r['server']==player['serverSha256']
    assert worlds['extractedFilesMatched']==player['files'] and worlds['spawnSeatsExposed']==0
    assert {row[0] for row in worlds['perWorld']}==set(player['worlds'])
    assert r['starts']==r['botPursuits']==384 and r['cover']==150 and r['rooms']==30
    assert r['races']==3072 and worlds['movingSight']['samples']==2211840
    assert r['paces']==read('../gauntlet/worlds')['result']['paces']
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
    changes=["assets/arda/devices/bases/ak-47.js","assets/arda/devices/bases/m4a4.js","assets/arda/devices/gloves.js","assets/arda/devices/held-firearm.js","loadout-view.js","long-emitter-view.js"]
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
    assert len(release['changedFiles'])==54
    for name,digest in release['changedFiles'].items():
        assert (WEB/name).resolve().is_relative_to(WEB.resolve())
        assert sha256((WEB/name).read_bytes()).hexdigest()==digest,name
        if port:
            assert sha256(get(name)).hexdigest()==digest,name
    print('Verified both package receipts and 54 client assets.')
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
    effects()
    regressions(player,server)
