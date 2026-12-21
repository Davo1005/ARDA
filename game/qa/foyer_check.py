"""Verify ARDA's first draws, live returns and optional local game."""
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

ROOT = GAME/'verification/arda-worlds/foyer'
WEB = GAME/'work/full-game/PrismYard.Server/wwwroot'
REV = 'e4ff7d940d72e3a00e24073738e7c9f315f2f809'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def previous(name):
    return read('../turnstile/'+name)


def check_file(path, digest):
    assert sha256((ROOT/path).read_bytes()).hexdigest() == digest, path


def check_scope(player, server):
    carryover_scope.REFERENCE = ROOT/'internal-server.json'
    for renderer in ('webgl','software'):
        carryover_scope.verify(ROOT/'scope'/renderer, renderer)
    data=read('aim')
    assert data['commit']==REV and data['archiveSha256']==player['sha256']
    assert not data['before'] and data['invalid']==0 and data['ammo']==[5,3]
    assert data['events']==previous('aim')['events']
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
    old=previous('latency')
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


def check_rooms(player):
    before = read('before/room')
    after = read('after/room')
    blocked = read('blocked')
    assert blocked['blocked'] and after['beforeCommit'] == before['commit']
    assert after['pixelMatches'] == blocked['pixelMatches'] == 9
    assert after['beforeMedians'] == before['returnMedians']
    for record in (after, blocked):
        assert record['timings']==[dict(label=a['label'],beforeMs=a['frameMs'],afterMs=b['frameMs'],
            beforeTotalMs=a['stateToRenderMs'],afterTotalMs=b['stateToRenderMs'])
            for a,b in zip(before['rows'],record['rows'],strict=True)]
    gallery=(ROOT/'index.html').read_text('utf8')
    assert json.loads(gallery.split('const trials=',1)[1].split(';',1)[0])==after['timings']
    check_file('after/comparison.webp', after['comparison'])
    check_file('after/blocked.webp', blocked['comparison'])
    for data,build,side,hits in [(before,previous('player'),'before',0), (after,player,'after',9), (blocked,player,None,0)]:
        assert data['commit']==build['commit'] and data['archiveSha256']==build['sha256']
        assert data['world']=='harbor' and data['sameSeatRoundAndMatch'] and data['rotatedProofs']
        assert data['returns']==8 and data['earlyReplies']==hits and len(data['rows'])==9
        assert {(r['slot'],r['team']) for r in data['rows'] if r['returned']} == {
            (slot,team) for slot in (19,20,30,33) for team in ('amber','cyan')}
        assert not data['rows'][0]['returned'] and data['rows'][0]['slot']==19
        for a,b in zip(before['rows'],data['rows'],strict=True):
            assert all(a[k]==b[k] for k in ('label','hash','team','slot','first','sound','scale','returned'))
            assert b['first']['revision']==player['worlds']['harbor'] and b['visible'] and b['submitted']
            assert b['sound']==([40,False,True,True] if b['team']=='cyan' else [65,False,False,False])
            assert not b['cues'] and b['frames']>0
            t=b['times']
            assert t['welcome']<=t['state']<=t['frame']<=t['prepared']<=t['rendered']<=t['paintOpportunity']
            assert abs(b['frameMs']-(t['prepared']-t['frame'])) < .02
            assert abs(b['stateToRenderMs']-(t['rendered']-t['state'])) < .02
            early=any(w['file']=='equip-worker.js' and w['image'] and w['slot']==b['slot']
                      and w['scale']==b['scale'] and w['team']==b['team'] and w['reply']<=t['frame'] for w in b['work'])
            assert early==b['earlyReply']==bool(hits)
            if side:
                assert Path(b['label']).name==b['label']
                check_file(side+'/'+b['label']+'.webp',b['image'])
            else:
                assert not b['work']
        for key,value in data['returnMedians'].items():
            assert abs(value-median(r[key] for r in data['rows'][1:])) < .01
    for key in ('frameMs','stateToRenderMs','stateToPaintMs'):
        assert after['returnMedians'][key] < before['returnMedians'][key]
    print('Verified one direct join and eight returns per build, plus all nine with workers unavailable.')


def check_hand(player):
    pins=read('release')['changedFiles']
    hands=read('entry')
    assert hands['server']==player['serverSha256']
    assert hands['session']==dict(invalidHints=4,unknownFinish=True,leave=True,cleared=True,separateJoinFields=True)
    assert len(hands['cases'])==8 and len({(r['team'],r['scale'],r['paint']) for r in hands['cases']})==8
    painted=read('skins')
    assert painted==dict(previous('skins'),client=pins['loadout-view.js'],server=player['serverSha256'],
                         studio=pins['assets/arda/devices/studio.js'])
    assert len(painted['finishes'])==210
    known={}
    for case in hands['cases']:
        team,scale=case['team'],case['scale']
        assert team in ('amber','cyan') and scale in (512,720)
        assert case['calls']==case['finished']==len(case['samples'])==21
        assert [r['slot'] for r in case['samples']]==list(range(18,39))
        expected={r['id']:r[team+str(scale)] for r in painted['finishes']}
        for r in case['samples']:
            if case['paint']:
                assert expected[r['id']]==r['digest']
            else:
                assert r['id'].endswith('-base')
            known[team,scale,r['id']]=r['digest']
    assert len(known)==len(set(known.values()))==168
    for key in ('matrix','preload'):
        report=read(key)
        assert report['server']==player['serverSha256'] and report['client']==pins['loadout-view.js']
        assert report['studio']==pins['assets/arda/devices/studio.js'] and report['reference']==(key=='matrix')
        assert len(report['cases'])==8
        for a,b in zip(previous(key)['cases'],report['cases'],strict=True):
            assert all(a[k]==b[k] for k in ('team','width','height','scale','painted'))
            assert sorted(r['slot'] for r in b['rows'])==list(range(18,39))
            for old,new in zip(a['rows'],b['rows'],strict=True):
                assert all(old[k]==new[k] for k in ('slot','id','draw','idle'))
                assert (b['team'],b['scale'],new['id']) in known
    before,after=read('before/raster'),read('after/raster')
    for data,build,assets in [(before,previous('player'),previous('release')['changedFiles']), (after,player,pins)]:
        assert data['reference']==(data is before)
        assert data['server']==build['serverSha256'] and data['client']==assets['loadout-view.js']
        assert data['studio']==assets['assets/arda/devices/studio.js']
        assert len(data['rows'])==128 and data['chrome']==before['chrome']
        for scale in (512,720):
            for stage in ('first','later'):
                key=f'{scale}-{stage}'
                times=[r['ms'] for r in data['rows'] if r['scale']==scale and (r['position']==0)==(stage=='first')]
                stats=data['summary'][key]
                assert len(times)==stats['count']==(16 if stage=='first' else 48)
                assert max(times)==stats['maxMs'] and abs(median(times)-stats['medianMs'])<.01
                assert before['summary'][key]['medianMs']>after['summary'][key]['medianMs']
    for a,b in zip(before['rows'],after['rows'],strict=True):
        assert all(a[k]==b[k] for k in ('position','slot','skin','scale','team','tip','sprite','frame'))
        assert known[b['team'],b['scale'],b['skin']]==b['sprite']
    assert read('race')==dict(previous('race'),server=player['serverSha256'])
    print('Verified 168 transferred images, 128 timed draws, 336 poses and all 210 finishes.')


def phases(server):
    data=read('loop')
    assert data['commit']==server['commit'] and data['sha256']==server['sha256']
    assert data['timeoutSeconds']==8 and data['loopbackOnly'] and data['attemptsPerMode']==256
    r=data['modes']['asyncio']
    assert r['failure'] is None and r['successes']==len(r['samples'])==256
    for sample in r['samples']:
        c,s=sample['client'],sample['server']
        assert c['tls']<=c['write']<=c['data']<=c['upgrade']<=c['welcome']
        assert s['accepted']==0 and s['tls']<=s['endpoint']<=s['disconnect']
    print('Verified 256 HTTP upgrades and welcomes on the private server.')


def check_rejoin(player, name):
    report=read(name)
    assert report['commit']==REV and report['archiveSha256']==player['sha256']
    assert report['delayMs']==160 and len(report['rows'])==8 and report['soundSettings']==[65,False,False,False]
    check_file('after/'+name+'.webp',report['comparison'])
    for a,b in zip(report['rows'],previous('rejoin')['rows'],strict=True):
        assert all(a[k]==b[k] for k in ('label','hashes','ammo','cues','observerCues','draws','work','responses','traces'))
        assert a['sameSeat'] and a['sameRound'] and a['rotatedProof'] and not a['invalid']
        assert a['minLag']>=158 and a['frames']>0 and a['received']>0
        if a['immediate']:
            late,=a['late']
            assert late['slot']==35 and late['ms']>=500 and a['rMs']<160
        else:
            assert a['rMs']>=1000 and not a['late']


def regressions(player, *, verified_views=None):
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
    if verified_views is not None:
        # An art revision may supply the separately verified before/after
        # render digests. All sound and room observations must still match.
        assert effects['matches']['views'][1]==verified_views[0]
        effects['matches']['views']=verified_views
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
    assert worlds['pursuitContacts']==previous('worlds')['pursuitContacts']==6
    assert worlds['wallContactsOnFixedVisits']==0 and worlds['movingSight']['samples']==2211840
    assert set(worlds['teams'])=={'cyan','amber'} and worlds['seatsPerTeam']==8
    assert read('matches')['returns']==15 and len(read('matches')['rooms'])==5
    print('Verified both teams, all 24 maps, cover, visibility, pace, bots, sound and weapon handling.')


def transport(server, name):
    report=read(name)
    assert sha256((WEB.parent/'Program.cs').read_bytes()).hexdigest()==report['programSha256']
    assert len(report['browser'])==2 and len(report['reload'])==4 and len(report['controls'])==2
    def restored(row):
        assert row['heldReturn'] and row['sameRound'] and row['crouch'] and row['knifeSprintAndStop']
        assert row['acceptedShots']==1 and row['interruptedMagazine']==[11,24] and row['freshReload']==[12,23]
        assert len(row['upgradeMs'])==len(row['welcomeMs'])==3
        assert all(0<=a<=b and a<8000 for a,b in zip(row['upgradeMs'],row['welcomeMs']))
    for trial in report['controls']:
        assert trial['commit']==server['commit'] and trial['archiveSha256']==server['sha256']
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
            assert trial['sha256']==server['sha256'] and trial['commit']==server['commit']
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
    assert release['previousCommit']=='033b9e97caee4c4c73816cca9d99ea3b86828b52'
    assert player['files']==3153 and player['compressedPairs']==946
    assert server['files']==3141 and server['sourceAssets']==1253
    assert player['worlds']==server['worlds']==release['worlds'] and len(release['worlds'])==24
    assert player['serverSha256']==server['serverSha256'] and server['internalOnly']
    assert player['servedAssets']==1253 and server['servedAssets']==1248 and server['installationUnchanged']
    media=read('media')
    assert media['recheck']['sha256']==server['sha256']
    changes=["assets/arda/devices/equip-worker.js", "assets/arda/devices/studio.js", "client.js", "game-reconnect.js", "loadout-view.js"]
    assert sorted(media['recheck']['changedWebFiles'])==changes
    assert media['art']==previous('media')['art'] and media['audio']==previous('media')['audio']
    assert media['recheck']['imageManifestSha256']==media['art']['imageManifestSha256']
    assert media['recheck']['wavManifestSha256']==media['audio']['wavManifestSha256']
    def get(path):
        with urlopen(f'http://127.0.0.1:{port}/'+path,timeout=10) as response:
            return response.read()
    if port:
        assert json.loads(get('health'))['status']=='ok'
        assert {w['key']:w['mapRevision'] for w in json.loads(get('api/worlds'))['worlds']}==release['worlds']
        assert {m['key'] for m in json.loads(get('api/modes'))['modes']}==set(player['modes'])
    assert len(release['changedFiles'])==58
    for name,digest in release['changedFiles'].items():
        assert (WEB/name).resolve().is_relative_to(WEB.resolve())
        assert sha256((WEB/name).read_bytes()).hexdigest()==digest,name
        if port:
            assert sha256(get(name)).hexdigest()==digest,name
    print('Verified both package receipts and 58 client assets.')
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
    for name in ('rejoin','repeat1','repeat2','diagnostic'):
        check_rejoin(player,name)
    print('Verified 32 delayed reload and knife sequences across four completed runs.')
    check_rooms(player)
    check_hand(player)
    phases(server)
    transport(server,'wss')
    regressions(player)
