"""Verify ARDA's weapon draws, transfers, room returns and check the optional live player."""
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

ROOT = GAME/'verification/arda-worlds/quickdraw'
WEB = GAME/'work/full-game/PrismYard.Server/wwwroot'
REV = '6dead67f26f24d71c833ed20d7376485d3d2e66f'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def previous(name):
    return read('../parallax/'+name)


def check_file(path, digest):
    assert sha256((ROOT/path).read_bytes()).hexdigest() == digest, path


def check_scope(player, server):
    carryover_scope.REFERENCE = ROOT/'internal-server.json'
    for renderer in ('webgl','software'):
        carryover_scope.verify(ROOT/'scope'/renderer, renderer)
    data=read('aim')
    assert data['commit']==REV and data['archiveSha256']==player['sha256']
    assert not data['before'] and data['invalid']==0 and data['ammo']==[5,3]
    assert data['events']==previous('after/room')['events']
    check_file('after/aim.webp',data['images']['comparison.webp'])
    assert len(data['samples'])==12
    for name,row in data['samples'].items():
        assert row['mag']==(3 if name in ('aim','shot','reverse','rightOnly','beforeSwap') else 1)
        assert row['draws']==int(row['mag']==1)
    ui = read('https')
    assert ui['commit'] == REV and ui['sha256'] == server['sha256']
    assert ui['loopbackOnly'] and ui['https'] == 'h2' and ui['localSmtp'] == ui['freshSignIns'] == 2
    assert ui['codeVerified'] and ui['linkVerified'] and ui['secureHttpOnly']
    match = ui['match']
    assert match['worldRevision'] == player['worlds']['yerevan'] and match['sameSeats'] and match['sameRound']
    assert match['wssConnections'] == 4 and match['acceptedShots'] == match['rotatedReturnProofs'] == 2
    assert not match['duplicateCues'] and not match['staleCrouch'] and match['soundDefaultsPreserved']
    print('Verified the AWP buttons, view restoration, motion settings and private HTTPS logins.')


def check_reload(player):
    lat=read('latency')
    pins=read('release')['changedFiles']
    assert lat['server']==player['serverSha256'] and lat['client']==pins['loadout-view.js']
    assert lat['firearm']==pins['assets/arda/devices/held-firearm.js'] and lat['waitMs']==1000
    old=previous('after/latency')
    assert len(lat['trials'])==3 and len(lat['reduced'])==8
    for a,b in zip(lat['trials'][0]+lat['reduced'],old['trials'][0]+old['reduced'],strict=True):
        assert a['id']==b['id'] and a['scale']==b['scale'] and a['reduced']==b['reduced']
        assert a['pixels']==b['pixels'] and len(a['pixels'])==7
    for trial in lat['trials']:
        assert len(trial)==8
        for a in trial:
            assert a['worker']['sent']==a['worker']['received']==1 and not a['worker']['errors']
    assert all(not any(a['worker'].values()) for a in lat['reduced'])
    cache = read('cache')
    expected = {r['id']:r['hashes'][2] for r in previous('finishes')['no-preference']}
    assert cache['server'] == player['serverSha256'] and dict(cache['async']['rows']) == expected
    assert cache['swap']['calls'] == ['m4a4','ak-47-soundings','ak-47']
    for mode,count in [('async',22),('swap',3),('blocked',0),('offline',0)]:
        test = cache[mode]
        assert test['created'] == 1 and test['failures'] == int(mode=='offline') and test['responses'] == count
        assert len(test['rows']) == (22 if count==22 else 4)
        assert all(expected[key]==value for key,value in test['rows'])
    print('Verified 112 reload images, 22 finishes, late worker replies and both fallback paths.')


def check_matrix(player):
    common = {19, 35, 18, 33, 27}
    reference = read('before/matrix')
    for side, build, pins in [('before', previous('player'), previous('release')['changedFiles']),
                              ('after', player, read('release')['changedFiles'])]:
        painted = read(side+'/skins')
        matrix = read(side+'/matrix')
        for report in [matrix, painted] + ([read('preload')] if side=='after' else []):
            assert report['reference'] == (side=='before')
            assert report['client'] == pins['loadout-view.js']
            assert report['studio'] == pins['assets/arda/devices/studio.js']
            assert report['server'] == build['serverSha256']
            assert report['chrome'] == reference['chrome']
        skins = painted['finishes']
        assert skins == read('before/skins')['finishes'] and len(skins) == 210
        for field in ('id','portrait','cyan512','amber512','cyan720','amber720'):
            assert len({r[field] for r in skins}) == 210
        assert Counter(r['slot'] for r in skins) == {s:10 for s in range(18,39)}
    for report in (reference, read('after/matrix'), read('preload')):
        assert {(c['scale'],c['team'],c['painted']) for c in report['cases']} == {
            (s,t,p) for s in (512,720) for t in ('cyan','amber') for p in (True,False)}
        for case,old in zip(report['cases'], reference['cases'], strict=True):
            assert all(case[k]==old[k] for k in ('scale','team','width','height','painted'))
            assert sorted(r['slot'] for r in case['rows']) == list(range(18,39))
            for a,b in zip(case['rows'],old['rows'],strict=True):
                assert all(a[k]==b[k] for k in ('slot','id','draw','idle'))
                assert a['draw']['hash'] != a['idle']['hash']
                assert min(a[pose]['clear'] for pose in ('draw','idle')) >= 10
        for scale in (512,720):
            samples = [r for c in report['cases'] if c['scale']==scale for r in c['rows']]
            for key in ('median','preloaded'):
                if key not in report:
                    continue
                rows = [r for r in samples if key=='median' or r['slot'] in common]
                stats = report[key][str(scale)]
                assert len(rows)==stats['samples']==(84 if key=='median' else 20)
                for phase in ('first','warm'):
                    assert abs(stats[phase]['totalMs']-median(r[phase]['totalMs'] for r in rows)) < .001
                if key=='preloaded':
                    assert stats['first']['totalMs'] < read('after/matrix')['median'][str(scale)]['first']['totalMs']
            assert read('after/matrix')['median'][str(scale)]['first']['totalMs'] < reference['median'][str(scale)]['first']['totalMs']
    race=read('race')
    assert race['server']==player['serverSha256']
    for key, counts in {'baseline':(0,0,0,0),'late':(2,2,0,4),'racing':(1,1,0,5),
                        'blocked':(1,0,0,0),'missing':(1,1,1,0)}.items():
        r=race[key]
        assert tuple(r[k] for k in ('created','closed','failures','prepared'))==counts
        assert r['hashes']==race['baseline']['hashes'] and len(set(r['hashes']))==r['writes']==5
    assert [slot for _,_,slot,_ in race['late']['calls']]==[19,19,18,33,27]
    print('Matched 1,050 finish images, 336 pose images and 5 worker scenarios.')


def check_rejoin(player):
    for side,build in [('before',previous('player')),('after',player),('repeat',player)]:
        report=read('after/repeat' if side=='repeat' else side+'/rejoin')
        assert report['commit']==build['commit'] and report['archiveSha256']==build['sha256']
        assert report['world']=='harbor' and report['soundSettings']==[65,False,False,False]
        assert report['delayMs']==160 and len(report['rows'])==8
        assert {(r['team'],r['slot'],r['immediate']) for r in report['rows']} == {
            (t,s,i) for t in ('cyan','amber') for s in (19,33) for i in (False,True)}
        check_file('after/repeat.webp' if side=='repeat' else side+'/comparison.webp',report['comparison'])
        for a,b in zip(report['rows'],read('before/rejoin')['rows'],strict=True):
            for name,digest in a['images'].items():
                if side!='repeat' and name.endswith(('immediate-reload.webp','immediate-lateBlade.webp','delayed-reload.webp','immediate-loaded.webp')):
                    assert Path(name).name==name
                    check_file(side+'/'+name,digest)
            slot=a['slot']
            assert a['label']==b['label'] and a['hashes']==b['hashes'] and len(a['hashes'])==5
            assert a['minLag']>=159 and a['frames']>0 and a['received']>0 and a['invalid']==0
            assert a['sameSeat'] and a['sameRound'] and a['rotatedProof']
            prev=int(not a['immediate'])
            seq=1+prev+2*int(slot==33)
            assert a['ammo']==[[11,24-prev,prev],[12,23-prev,prev+1]] and not a['traces']
            assert a['cues']==[['long-reload-complete',slot,seq]]
            assert a['observerCues']==[['pulse',slot,seq],*a['cues']]
            assert a['work']==[slot] and a['responses']==1 and a['split']>0
            assert a['draws']==b['draws']
            if a['immediate']:
                late,=a['late']
                assert late['slot']==35 and late['ms']>=500 and a['rMs']<160
            else:
                assert a['rMs']>=1000 and not a['late']
    print('Verified both teams on both rifles with a 160 ms incoming delay.')


def regressions(player):
    pins = read('release')['changedFiles']
    client = pins['loadout-view.js']
    for key in ('motion','actions'):
        assert read(key) == dict(previous(key),server=player['serverSha256'],client=client)
    assert read('edges') == dict(previous('edges'),server=player['serverSha256'],client=client,
                                 **{'held-firearm.js':pins['assets/arda/devices/held-firearm.js']})
    assert read('finishes') == dict(previous('finishes'),client=client)
    room = read('paired')
    assert room['commit'] == REV and room['archiveSha256'] == player['sha256']
    assert room['actor']['failed'] == room['observer']['failed'] == 0
    for k in ('states','audio','traces','paintCounts'):
        assert room['actor'][k] == previous('paired')['actor'][k]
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
    assert release['previousCommit']=='51dca9475c6f7dddaa0ac6e57f714038fff96c1f'
    assert player['files']==3153 and player['compressedPairs']==946
    assert server['files']==3141 and server['sourceAssets']==1253
    assert player['worlds']==server['worlds']==release['worlds'] and len(release['worlds'])==24
    assert player['serverSha256']==server['serverSha256'] and server['internalOnly']
    assert player['servedAssets']==1253 and server['servedAssets']==1248 and server['installationUnchanged']
    media=read('media')
    assert media['recheck']['sha256']==server['sha256']
    changes=["assets/arda/devices/equip-worker.js", "assets/arda/devices/held-blade.js", "assets/arda/devices/held-firearm.js", "assets/arda/devices/studio.js", "client.js", "loadout-view.js"]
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
    assert len(release['changedFiles'])==57
    for name,digest in release['changedFiles'].items():
        assert (WEB/name).resolve().is_relative_to(WEB.resolve())
        assert sha256((WEB/name).read_bytes()).hexdigest()==digest,name
        if port:
            assert sha256(get(name)).hexdigest()==digest,name
    print('Verified both package receipts and 57 client assets.')
    return player,server


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid loopback port.')
    player,server=packages(args.port)
    check_scope(player,server)
    check_reload(player)
    check_rejoin(player)
    check_matrix(player)
    transport(server)
    regressions(player)
