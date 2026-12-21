"""Check ARDA rifle surfaces and simultaneous touch controls on the recorded packages."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GAME/'qa'))
import foyer_check as checks

ROOT = GAME/'verification/arda-worlds/sidestep'
REV = '80b61a2702a2e4ee2bcdad918332dfd06085a8a7'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def previous(name):
    return read('../eyepiece/'+name)


def picture(folder, name, digest):
    assert Path(name).name == name
    assert sha256((ROOT/folder/name).read_bytes()).hexdigest() == digest, name


def proof(data, build):
    assert data['commit']==build['commit']
    assert data.get('archiveSha256',data.get('archive'))==build['sha256']


def movement(player, *, compare=True):
    runs=[('after',player)]
    if compare:
        runs.insert(0,('before',previous('player')))
    for folder,build in runs:
        old=folder=='before'
        motion=read(folder+'/motion')
        fire=read(folder+'/fire')
        score=read(folder+'/score')
        for record in [motion,fire,score]:
            proof(record,build)
            assert record['reference']==old
        assert motion['sound']==score['sound']==[65,False,False,False]
        assert sorted(r['label'] for r in motion['rows'])==['amber-320','amber-568','cyan-320','cyan-568']
        for row in motion['rows']:
            for file,digest in row['images'].items():
                picture(folder,file,digest)
            states=row['states']
            for s in states.values():
                assert not s['blocked'] and not s['outside']
                assert ('touch-stick' in s['boxes'])!=old
            if old:
                continue
            assert row['sameSeat'] and row['sameRound'] and row['shot']==1 and row['peerCues']==['pulse']
            assert not states['jump']['grounded'] and states['crouch']['crouch']
            assert not states['walk']['sprint'] and states['sprint']['sprint']
            assert states['fired']['ammo']==[11,24,1] and states['rotated']['ammo']==[5,10,1]
            assert not states['rotated']['crouch'] and not states['rotated']['sprint']
            assert set(row['stops'])=={'deadZone','release','cancel','duringRotation','rotate'}
            for name in ['scope','rotated']:
                s=states[name]
                assert s['scope'] and min(s['clearance'].values())>0
            for s in states.values():
                assert not s['overlap'] and not s['released']
            turns=row['turns']
            assert abs(3*turns['scope']['yaw']-turns['rifle']['yaw'])<.002
            assert all(t['peerError']<.0001 and t['dx']==48 for t in turns.values())
        assert {r['team'] for r in score['teams']}=={'cyan','amber'}
        for team in score['teams']:
            assert team['left'] and len(team['rows'])==4
            for r in team['rows']+([team['opening']] if team['opening'] else []):
                picture(folder,r['image'],r['sha256'])
                assert r['mag']==3 and r['phase']=='playing' and r['activeCount']==2
                assert list(map(int,r['shown']))==r['score']
                assert (r['gaps']['.scoreboard']<0)==old
                if not old:
                    assert not any(r[k] for k in ['hidden','clipped','overlap','blocked','outside','cover'])
                    assert min(r['gaps'].values())>0
        assert not fire['errors'] and len(fire['rows'])==8
        expected=[1,1,1,1,0,0,0,0] if old else [1,2,1,1,2,0,2,2]
        for r,count in zip(fire['rows'],expected,strict=True):
            assert r['accepted']==count and not r['pressed']
            assert r['whileHeld']==(0 if old else count)
            if r['phase']=='playing':
                assert r['pulseAfter']==r['peerPulse']==r['pulse']+count
                assert r['loadedAfter']==r['loaded']-count
            else:
                assert r['phase']=='waiting' and r['action']=='exit'
    if compare:
        picture('after','movement.webp',motion['comparison'])
    rapid=read('rapid')
    proof(rapid,player)
    assert rapid['totals']==dict(attempts=24,automatic=18,failed=0,lostFocus=0,duplicates=0,taps=72)
    for row in rapid['rows']:
        assert row['commands']==['pulse',f"equip-{row['target']}"]
        assert row['pulseAfter']==row['peerPulse']==row['pulse']+1
    touch=read('touch')
    proof(touch,player)
    picture('after','scope.webp',touch['comparison'])
    for row in touch['rows']:
        for name,digest in row['images'].items():
            picture('after','aim-'+name,digest)
        assert row['ammo']==[[5,10,0],[4,10,1],[5,9,1]] and row['leftUnscoped']
        assert row['scopedAfterFire'] and max(row['peerErrorRad'])<.0001
    for name in ('phone','compact'):
        data=read(name)
        proof(data,player)
        assert data['sameSeatRoundAndMatch'] and data['sound']==[65,False,False,False]
        assert len(data['rows'])==8
        for r in data['rows']:
            assert not r['cues'] and not r['stale'] and r['hash']==r['expected']!=r['other']
            c=r['controls']
            assert not c['outside'] and not c['blocked'] and not c['scrollFallback']
            assert c['observerCues']==['pulse','long-reload-complete']
    data=read('delays')
    proof(data,player)
    assert data['delayMs']==160 and len(data['rows'])==4
    for r in data['rows']:
        assert r['extraMs']==840 and r['maxLag']>=998 and r['sameSeatRound'] and r['proofRotated']
        assert [x['ids'] for x in r['draws']]==[[0],[1,2,3],[0]]
        assert not r['invalid'] and not r['traces'] and r['ammo']==[[11,24,0],[12,23,1]]



def art(player, *, slots=(19,33), race_changes=(0,3)):
    old,new=read('before/rifles'),read('after/rifles')
    for folder,report,build in [('before',old,previous('player')),('after',new,player)]:
        proof(report,build)
        assert report['revision']==build['worlds']['gyumri']
        assert len(report['images'])==6
        for name,digest in report['images'].items():
            picture(folder,name,digest)
        evidence=previous if folder=='before' else read
        for slot in map(str,slots):
            picture(folder,slot+'.webp',evidence('weapons')['pictures'][slot])
        for name,digest in evidence('cover')['pictures'].items():
            picture(folder,name,digest)
    assert all(old['images'][name]!=value for name,value in new['images'].items())
    for key,model in new['art'].items():
        assert old['art'][key]['tip']==model['tip']
        if key.startswith('base'):
            assert model['faces']<=1400
    finish_views(player,slots=slots,race_changes=race_changes)


def finish_views(player, *, slots, race_changes):
    for key in ('matrix','preload','skins','entry','race'):
        a,b=read(key),previous(key)
        b['server']=player['serverSha256']
        assert a['server']==b['server']
        if key=='race':
            for mode in ('baseline','racing','late','blocked','missing'):
                assert a[mode]['hashes']==a['baseline']['hashes']
                assert [i for i,(x,y) in enumerate(zip(a[mode]['hashes'],b[mode]['hashes'],strict=True)) if x!=y]==list(race_changes)
                b[mode]['hashes']=a[mode]['hashes']
            assert a==b
            continue
        if key=='skins':
            assert len(a['finishes'])==210
            for left,right in zip(a['finishes'],b['finishes'],strict=True):
                assert left['slot']==right['slot'] and left['id']==right['id']
                for field in ('portrait','cyan720','amber720','cyan512','amber512'):
                    assert (left[field]!=right[field])==(left['slot'] in slots)
            continue
        assert len(a['cases'])==8
        for c,d in zip(a['cases'],b['cases'],strict=True):
            assert c['team']==d['team'] and c['scale']==d['scale']
            rows='samples' if key=='entry' else 'rows'
            assert len(c[rows])==21
            for left,right in zip(c[rows],d[rows],strict=True):
                assert left['slot']==right['slot'] and left['id']==right['id']
                for field in (['digest'] if key=='entry' else ['draw','idle']):
                    assert (left[field]!=right[field])==(left['slot'] in slots)
    if slots:
        print('Verified 210 finishes with rifle changes limited to slots', *slots)
    else:
        print('Verified all 210 finishes match the previous build.')


def expected_art(key):
    # Validate the new artwork against its own synchronous reference.
    # Carry only those image fields forward in the legacy regression checks.
    old=previous(key)
    if key not in ('latency','finishes','motion','actions','edges','weapons','cover','rejoin'):
        return old
    now=read(key)
    if key=='latency':
        still=read('still')
        assert still['mainThread'] and still['reference']
        for field in ('server','client','firearm','chrome','waitMs'):
            assert still[field]==now[field]
        assert not any(any(row['worker'].values()) for row in still['trials'][0])
        return still
    if key=='finishes':
        for mode in ('no-preference','reduce'):
            values=now[mode]
            assert len(values)==22
            for left,right in zip(old[mode],values,strict=True):
                assert left['slot']==right['slot'] and left['id']==right['id']
                assert len(right['hashes'])==4 and all(x!=y for x,y in zip(left['hashes'],right['hashes'],strict=True))
        assert old['capture']!=now['capture']
        old.update({k:now[k] for k in ['capture','no-preference','reduce']})
    if key=='rejoin':
        for x,y in zip(old['rows'],now['rows'],strict=True):
            assert [i for i,(a,b) in enumerate(zip(x['hashes'],y['hashes'],strict=True)) if a!=b]==[0,1,2]
            x['hashes']=y['hashes']
        for i in range(0,8,2):
            assert now['rows'][i]['hashes']==now['rows'][i+1]['hashes']
    if key in ('motion','actions'):
        name='captures' if key=='motion' else 'rest'
        for item in old[name]:
            if int(item.split('-')[0]) in (19,33):
                assert now[name][item]!=old[name][item]
                old[name][item]=now[name][item]
    if key=='edges':
        for row,source in zip(now['rows'],old['rows'],strict=True):
            if source['slot'] not in (19,33):
                continue
            assert source['hip']!=row['hip']
            source['hip']=row['hip']
            for name,pose in (source['poses'] or {}).items():
                current=row['poses'][name]
                assert pose['hash']!=current['hash'] and current['cuts']==0
                assert abs(pose['area']-current['area'])<pose['area']*.02
                pose.update(hash=current['hash'],area=current['area'])
        for size,source in zip(now['sizes'],old['sizes'],strict=True):
            assert abs(size['maxArea']-source['maxArea'])<source['maxArea']*.01
            source['maxArea']=size['maxArea']
        assert now['captures'].keys()==old['captures'].keys()
        old['captures']=now['captures']
    if key=='weapons':
        for mode in ('normal','reduced'):
            assert old[mode]['rest']!=now[mode]['rest']
            old[mode]['rest']=now[mode]['rest']
    if key=='cover':
        for name,x in old['pictures'].items():
            assert (x!=now['pictures'][name])==('1x' in name)
        old['pictures']=now['pictures']
    return old


def effect_views():
    old,now=previous('ordinary'),read('ordinary')
    left,right=read('before/effects'),read('after/effects')
    assert len(left)==len(right)==68 and left.keys()==right.keys()
    def fingerprint(data):
        return sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    assert now['matches']['views']==[fingerprint(left),fingerprint(right)]
    assert old['matches']['views'][1]==fingerprint(left)
    for tag,frame in left.items():
        current=right[tag]
        for attr in ('source','target','carrier','ring','marker'):
            assert frame[attr]==current[attr]
        assert frame['all'][1:]==current['all'][1:]
        assert abs(frame['all'][0]-current['all'][0])<=1
    return [fingerprint(left),fingerprint(right)]



def release(port, *, predecessor='551e2f973db1e499022ab6807a1cd25fa2410e3f', models=('ak-47','m4a4'),
            controls=('client.js','movement-stance.js','yard.css'), expected_pins=62, renderer_update=False):
    player,server=read('player'),read('internal-server')
    release=read('release')
    assert release['previousCommit']==predecessor
    assert player['commit']==server['commit']==REV
    assert player['serverSha256']==server['serverSha256']
    assert release['worlds']==player['worlds']==server['worlds']
    earlier=previous('release')['worlds']
    if renderer_update:
        # depot-renderer.js contributes to the revision of every map.
        assert 'depot-renderer.js' in controls and earlier.keys()==release['worlds'].keys()
        assert len(set(earlier.values())|set(release['worlds'].values()))==48
    else:
        assert release['worlds']==earlier
    assert len(player['worlds'])==24 and player['files']==3153 and player['compressedPairs']==946
    assert player['servedAssets']==1253 and server['servedAssets']==1248
    assert server['files']==3141 and server['internalOnly'] and server['installationUnchanged']
    media=read('media')
    old=previous('media')
    assert media['audio']==old['audio']
    art=media['art']
    icons=[f'assets/loadout/ui/{name}.png' for name in models]
    assert art['previousImageManifestSha256']==old['art']['imageManifestSha256']
    assert art['updatedHudIcons']=={icon:release['changedFiles'][icon] for icon in icons}
    assert art['imageManifestSha256']==media['recheck']['imageManifestSha256']
    assert art['images']==old['art']['images']==320
    assert server['sourceLobby']==release['changedFiles']['index.html']
    assert server['lobbySha256']=='d83d2f840a076942fcc5ec444b9b40c9a3a55a36d86663dfd4c559f393870ea4'
    assert media['recheck']['sha256']==server['sha256']
    bases=[f'assets/arda/devices/bases/{name}.js' for name in models]
    assert sorted(media['recheck']['changedWebFiles'])==sorted(bases+icons+list(controls))
    pins=release['changedFiles']
    assert len(pins)==expected_pins
    def get(path):
        with urlopen(f'http://127.0.0.1:{port}/'+path,timeout=10) as response:
            return response.read()
    if port:
        assert json.loads(get('health'))['status']=='ok'
        assert {w['key']:w['mapRevision'] for w in json.loads(get('api/worlds'))['worlds']}==player['worlds']
        assert {m['key'] for m in json.loads(get('api/modes'))['modes']}==set(player['modes'])
    for name,digest in pins.items():
        assert (checks.WEB/name).resolve().is_relative_to(checks.WEB.resolve())
        assert sha256((checks.WEB/name).read_bytes()).hexdigest()==digest,name
        if port:
            assert sha256(get(name)).hexdigest()==digest,name
    print(f'Verified both receipts, 24 map revisions and {expected_pins} pinned files.')
    return player,server


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Use assertions and a valid loopback port.')
    player,server=release(args.port)
    import deckview_check as deck
    deck.ROOT=ROOT
    deck.modes('after',player)
    deck.turns('after',player)
    deck.equipment(player)
    print('Verified all 21 slots per team, 34 firearm taps and eight out-of-range strikes.')
    movement(player)
    art(player)
    print('Verified 96 layouts, 24 rotations, 24 rapid changes, both teams moving, aiming and firing.')
    # Run the existing regression suite on this pair in the isolated CLI.
    checks.ROOT,checks.REV,checks.previous=ROOT,REV,previous
    checks.check_scope(player,server)
    checks.previous=expected_art
    checks.check_reload(player)
    checks.check_rejoin(player,'rejoin')
    checks.phases(server)
    checks.transport(server,'wss')
    checks.regressions(player,verified_views=effect_views())
