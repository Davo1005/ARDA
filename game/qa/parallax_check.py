"""Verify ARDA's paired scope and reload captures and check the optional live player."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GAME/'qa'))
import carryover_scope

ROOT = GAME/'verification/arda-worlds/parallax'
WEB = GAME/'work/full-game/PrismYard.Server/wwwroot'
REV = '51bc0ed869284712f6d17413d3520dab6602338d'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def previous(name):
    return read('../breech/'+name)


def check_file(path, digest):
    assert sha256((ROOT/path).read_bytes()).hexdigest() == digest, path


def check_scope(player, server):
    carryover_scope.REFERENCE = ROOT/'internal-server.json'
    for renderer in ('webgl','software'):
        carryover_scope.verify(ROOT/'scope'/renderer, renderer)
    for suffix,renderer,reduced in [('', 'webgl', False), ('-software', 'software', True),
                                     ('-extra-software', 'software', False), ('-extra-reduced', 'webgl', True)]:
        for side,build in [('before',previous('player')), ('after',player)]:
            data = read(side+'/room'+suffix)
            before = side == 'before'
            assert data['before'] == before and data['commit'] == build['commit']
            assert data['archiveSha256'] == build['sha256'] and data['world'] == 'harbor'
            assert data['invalid'] == 0 and data['frames'] > 0 and data['received'] > 0
            assert data['ammo'] == [5,3] and data['events'] == read('before/room'+suffix)['events']
            assert ['mouseup',2,1] in data['events'] and ['mousedown',2,3] in data['events']
            samples = data['samples']
            assert len(samples) == 12 and samples['sprint']['sprint']
            assert samples['open']['peerZ'] > samples['sprint']['peerZ']
            assert samples['sprint']['z'] > samples['open']['z']
            assert samples['knife']['slot'] == 35 and samples['rifle']['slot'] == 19
            zoomed = {'aim','shot','beforeSwap'}
            zoomed.update(('released','sprint','bothUp') if before else ('reverse','rightOnly'))
            for name,row in samples.items():
                assert row['renderer'] == renderer and row['reduced'] == reduced
                assert row['mag'] == (3 if name in zoomed else 1)
                assert row['draws'] == int(name not in zoomed)
                # Hiding ammunition increases the canvas height for the knife.
                base = read('before/room'+suffix)['samples']['knife']['focal'] if name=='knife' else samples['open']['focal']
                assert row['focal'] == row['mag']*base
            for name,digest in data['images'].items():
                assert Path(name).name == name
                if not suffix or name == 'comparison.webp':
                    check_file(side+'/'+Path(name).stem+suffix+'.webp',digest)
    ui = read('https')
    assert ui['commit'] == REV and ui['sha256'] == server['sha256']
    assert ui['loopbackOnly'] and ui['https'] == 'h2' and ui['localSmtp'] == ui['freshSignIns'] == 2
    assert ui['codeVerified'] and ui['linkVerified'] and ui['secureHttpOnly']
    match = ui['match']
    assert match['worldRevision'] == player['worlds']['yerevan'] and match['sameSeats'] and match['sameRound']
    assert match['wssConnections'] == 4 and match['acceptedShots'] == match['rotatedReturnProofs'] == 2
    assert not match['duplicateCues'] and not match['staleCrouch'] and match['soundDefaultsPreserved']
    print('Verified both button orders and moving players with all four renderer and motion settings.')


def check_latency(player):
    pins = read('release')['changedFiles']
    for side,build,assets in [('before',previous('player'),previous('release')['changedFiles']),
                               ('after',player,pins)]:
        profile = read(side+'/equip')
        assert profile['server'] == build['serverSha256'] and profile['equipCount'] == 24
        assert len(profile['trials']) == 3 and profile['intervalUs'] == 250
        assert profile['total'] == sum((Counter(row) for row in profile['trials']), Counter())
        assert profile['total']['raster'] and profile['total']['finish']
        data = read(side+'/latency')
        assert data['server'] == build['serverSha256'] and data['client'] == assets['loadout-view.js']
        assert data['firearm'] == assets['assets/arda/devices/held-firearm.js']
        assert data['waitMs'] == 1000 and data['reference'] == (side=='before')
        assert len(data['trials']) == 3
        for trial in data['trials']+[data['reduced']]:
            assert len(trial) == 8
            assert {(r['slot'],r['painted'],r['scale']) for r in trial} == {
                (s,p,w) for s in (19,33) for p in (False,True) for w in (512,720)}
            for row in trial:
                worker = row['worker']
                if side=='after' and not row['reduced']:
                    assert not worker['errors'] and worker['sent'] == worker['received'] == 1
                else:
                    assert not any(worker.values())
        for scale in (512,720):
            rows = [r for trial in data['trials'] for r in trial if r['scale']==scale]
            stats = data['median'][str(scale)]
            assert stats['samples'] == len(rows) == 12
            for phase in ('equip','first','warm'):
                assert abs(stats[phase]['totalMs']-median(r[phase]['totalMs'] for r in rows)) < .001
            if side=='after':
                assert stats['first']['totalMs'] < read('before/latency')['median'][str(scale)]['first']['totalMs']
        if side=='before':
            original = data
    for a,b in zip(original['trials'][0]+original['reduced'],data['trials'][0]+data['reduced'],strict=True):
        assert a['id'] == b['id'] and a['scale'] == b['scale'] and a['reduced'] == b['reduced']
        assert a['pixels'] == b['pixels'] and len(b['pixels']) == 7
    cache = read('cache')
    expected = {r['id']:r['hashes'][2] for r in previous('finishes')['no-preference']}
    assert cache['server'] == player['serverSha256'] and dict(cache['async']['rows']) == expected
    assert cache['swap']['calls'] == ['m4a4','ak-47-soundings','ak-47']
    for mode,count in [('async',22),('swap',3),('blocked',0),('offline',0)]:
        test = cache[mode]
        assert test['created'] == 1 and test['failures'] == int(mode=='offline') and test['responses'] == count
        assert len(test['rows']) == (22 if count==22 else 4)
        assert all(expected[key]==value for key,value in test['rows'])
    print('Verified 112 paired hashes, 22 finishes, late worker replies and both fallback paths.')


def regressions(player):
    pins = read('release')['changedFiles']
    client = pins['loadout-view.js']
    for key in ('motion','actions'):
        assert read(key) == dict(previous(key),server=player['serverSha256'],client=client)
    assert read('edges') == dict(previous('after/checks'),server=player['serverSha256'],client=client,
                                 **{'held-firearm.js':pins['assets/arda/devices/held-firearm.js']})
    assert read('finishes') == dict(previous('finishes'),client=client)
    room = read('paired')
    assert room['commit'] == REV and room['archiveSha256'] == player['sha256']
    assert room['actor']['failed'] == room['observer']['failed'] == 0
    for k in ('states','audio','traces','paintCounts'):
        assert room['actor'][k] == previous('after/room')['actor'][k]
    check_file('after/paired.webp',room['images']['comparison.webp'])
    assert read('traces')['commit'] == REV and read('traces')['cases'] == previous('traces')['cases']
    for k in ('matches','rig','weapon-feedback'):
        assert read(k) == previous(k)
    effects = previous('ordinary')
    effects['matches'] = {k:[v[1],v[1]] for k,v in effects['matches'].items()}
    assert read('ordinary') == effects
    weapons = read('weapons')
    assert weapons['room']['profiles'] == 17 and weapons['room']['paired'] == 34
    for k in ('normal','reduced'):
        assert weapons[k] == previous('weapons')[k]
    assert read('cover') == dict(previous('cover'),server=player['serverSha256'])
    worlds = read('worlds')
    r = worlds['result']
    assert r['archive'] == player['sha256'] and r['server'] == player['serverSha256']
    assert worlds['extractedFilesMatched'] == player['files'] and worlds['spawnSeatsExposed'] == 0
    assert {row[0] for row in worlds['perWorld']} == set(player['worlds'])
    assert r['starts'] == r['botPursuits'] == 384 and r['cover'] == 150 and r['rooms'] == 30
    assert r['races'] == 3072 and worlds['movingSight'] == previous('worlds')['movingSight']
    assert r['paces'] == previous('worlds')['result']['paces'] and len(read('cover')['views']) == 364
    print('Verified both teams, all 24 maps, cover, visibility, pace, bots, sound and weapon handling.')


def transport(server):
    report=read('wss')
    assert sha256((WEB.parent/'Program.cs').read_bytes()).hexdigest()==report['programSha256']
    assert len(report['reload'])==4 and len(report['controls'])==2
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


def packages(port):
    release=read('release')
    player,server=read('player'),read('internal-server')
    assert player['commit']==server['commit']==REV
    assert release['previousCommit']=='be4dd53bc46cc5c9234d4b3003ba94b1f62d1621'
    assert player['files']==3150 and player['compressedPairs']==945
    assert server['files']==3138 and server['sourceAssets']==1252
    assert player['worlds']==server['worlds']==release['worlds'] and len(release['worlds'])==24
    assert player['serverSha256']==server['serverSha256'] and server['internalOnly']
    assert player['servedAssets']==1252 and server['servedAssets']==1247 and server['installationUnchanged']
    media=read('media')
    assert media['recheck']['sha256']==server['sha256']
    changes=["assets/arda/devices/firearm-studio.js", "assets/arda/devices/held-firearm.js", "assets/arda/devices/reload-worker.js", "client.js", "loadout-view.js"]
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
    assert len(release['changedFiles'])==56
    for name,digest in release['changedFiles'].items():
        assert (WEB/name).resolve().is_relative_to(WEB.resolve())
        assert sha256((WEB/name).read_bytes()).hexdigest()==digest,name
        if port:
            assert sha256(get(name)).hexdigest()==digest,name
    print('Verified both package receipts and 56 client assets.')
    return player,server


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid loopback port.')
    player,server=packages(args.port)
    check_scope(player,server)
    check_latency(player)
    transport(server)
    regressions(player)
