"""Check the AWP art, live touch scope, rapid switches and release evidence."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GAME/'qa'))
import foyer_check as checks

ROOT = GAME/'verification/arda-worlds/eyepiece'
REV = '349c090e930c190c775b8ee3a4553929a71559b4'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def previous(name):
    return read('../deckview/'+name)


def picture(folder, name, digest):
    assert Path(name).name == name
    assert sha256((ROOT/folder/name).read_bytes()).hexdigest() == digest, name


def proof(data, build):
    assert data['commit']==build['commit']
    assert data.get('archiveSha256',data.get('archive'))==build['sha256']


def touch(player):
    for side,build in [('before',previous('player')),('after',player)]:
        old=side=='before'
        data=read(side+'/touch')
        proof(data,build)
        assert data['reference']==old and data['sound']==[65,False,False,False]
        assert sorted(r['team'] for r in data['rows'])==['amber','cyan']
        for r in data['rows']:
            for name,digest in r['images'].items():
                picture(side,name,digest)
            assert r['sameSeat'] and r['sameRound'] and r['leftUnscoped']
            assert r['ammo']==[[5,10,0],[4,10,1],[5,9,1]]
            assert r['observerCues']==['pulse','long-reload-complete']
            steps=r['steps']
            assert (steps['ready-320']['overlap']>0)==old
            assert r['scopedAfterFire']==(not old)
            if old:
                assert not any(s['enabled'] for s in steps.values())
                continue
            drags=r['swipes']
            assert drags['rifle']==drags['normal'] and len(r['peerErrorRad'])==6
            assert max(r['peerErrorRad'])<.0001
            for a,b in zip(drags['normal'],drags['scope'],strict=True):
                assert abs(a)>0.2 and abs(a-3*b)<.002
            for key,s in steps.items():
                assert not any(s[n] for n in ('outside','blocked','cover','overlap'))
                assert s['projection'] and s['reticle'] and s['draws']==int(not s['stage'])
                assert s['enabled']==(s['slot']==27)
                if s['enabled']:
                    assert s['pressed']==str(s['stage']).lower()
                    assert min(s['fit']['touch-scope'][2:])>=44
            for key in ('lens-320','lens-568','fired','reloading','before-leave'):
                assert steps[key]['mag']==3 and steps[key]['stage']
            for key in ('resume','switched','returned'):
                assert steps[key]['mag']==1 and not steps[key]['stage']
        if not old:
            picture(side,'scope.webp',data['comparison'])
        rapid=read(side+'/rapid')
        proof(rapid,build)
        assert rapid['reference']==old and rapid['cpuThrottle']==4
        rows=rapid['rows']
        assert len(rows)==24 and sum(r['automatic'] for r in rows)==18
        assert sum(r['failed'] for r in rows)==(20 if old else 0)
        for r in rows:
            assert not r['moves'] and not r['duplicates']
            assert r['pulseAfter']==r['peerPulse']==r['pulse']+1
            assert r['closed'] and r['resumed']
            if r['failed']:
                assert r['commands']==['pulse'] and r['prematureFocus']
            else:
                assert r['touches']==['use-device','loadout-toggle',f"tile-{r['target']}"]
                assert r['commands']==['pulse',f"equip-{r['target']}"]
                assert not r['prematureFocus']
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



def art(player):
    for folder,report in [('before',previous),('after',read)]:
        picture(folder,'27-run.webp',report('motion')['captures']['27-run'])
        picture(folder,'27.webp',report('weapons')['pictures']['27'])
    for key in ('matrix','preload','skins','entry','race'):
        a,b=read(key),previous(key)
        b['server']=player['serverSha256']
        assert a['server']==b['server']
        if key=='race':
            for mode in ('baseline','racing','late','blocked','missing'):
                assert a[mode]['hashes']==a['baseline']['hashes']
                assert a[mode]['hashes'][:4]==b[mode]['hashes'][:4]
                b[mode]['hashes']=a[mode]['hashes']
            assert a==b
            continue
        if key=='skins':
            assert len(a['finishes'])==210
            for left,right in zip(a['finishes'],b['finishes'],strict=True):
                assert left['slot']==right['slot'] and left['id']==right['id']
                for field in ('portrait','cyan720','amber720','cyan512','amber512'):
                    assert (left[field]!=right[field])==(left['slot']==27)
            continue
        assert len(a['cases'])==8
        for c,d in zip(a['cases'],b['cases'],strict=True):
            assert c['team']==d['team'] and c['scale']==d['scale']
            rows='samples' if key=='entry' else 'rows'
            assert len(c[rows])==21
            for left,right in zip(c[rows],d[rows],strict=True):
                assert left['slot']==right['slot'] and left['id']==right['id']
                for field in (['digest'] if key=='entry' else ['draw','idle']):
                    assert (left[field]!=right[field])==(left['slot']==27)
    print('Verified all 210 finishes and AWP changes isolated to slot 27.')


def expected_art(key):
    # Check exactly which prior image fields changed before comparing the
    # rest of each report with the shared multiplayer regression suite.
    prior=previous(key)
    if key not in ('motion','actions','edges','weapons'):
        return prior
    now=read(key)
    if key in ('motion','actions'):
        table,item=('captures','27-run') if key=='motion' else ('rest','27')
        assert prior[table][item]!=now[table][item]
        prior[table][item]=now[table][item]
    if key=='edges':
        for row,old in zip(now['rows'],prior['rows'],strict=True):
            if old['slot']==27:
                assert old['hip']!=row['hip']
                old['hip']=row['hip']
        for size,old in zip(now['sizes'],prior['sizes'],strict=True):
            assert abs(size['maxArea']-old['maxArea'])<old['maxArea']*.001
            old['maxArea']=size['maxArea']
    if key=='weapons':
        for mode in ('normal','reduced'):
            assert prior[mode]['rest']!=now[mode]['rest']
            prior[mode]['rest']=now[mode]['rest']
    return prior


def release(port):
    player,server=read('player'),read('internal-server')
    release=read('release')
    assert release['previousCommit']=='0da3407ff1fe7b1b2daeb2d93f58a9be28b05eb9'
    assert player['commit']==server['commit']==REV
    assert player['serverSha256']==server['serverSha256']
    assert release['worlds']==player['worlds']==server['worlds']==previous('release')['worlds']
    assert len(player['worlds'])==24 and player['files']==3153 and player['compressedPairs']==946
    assert player['servedAssets']==1253 and server['servedAssets']==1248
    assert server['files']==3141 and server['internalOnly'] and server['installationUnchanged']
    media=read('media')
    old=previous('media')
    assert media['audio']==old['audio']
    art=media['art']
    icon='assets/loadout/ui/awp.png'
    assert art['previousImageManifestSha256']==old['art']['imageManifestSha256']
    assert art['updatedHudIcons']=={icon:release['changedFiles'][icon]}
    assert art['imageManifestSha256']==media['recheck']['imageManifestSha256']
    assert art['images']==old['art']['images']==320
    assert server['sourceLobby']==release['changedFiles']['index.html']
    assert server['lobbySha256']=='d83d2f840a076942fcc5ec444b9b40c9a3a55a36d86663dfd4c559f393870ea4'
    assert media['recheck']['sha256']==server['sha256']
    assert sorted(media['recheck']['changedWebFiles'])==['assets/arda/devices/bases/awp.js', 'assets/loadout/ui/awp.png', 'client.js', 'index.html', 'loadout-hud.js', 'long-emitter-feedback.js', 'yard.css']
    pins=release['changedFiles']
    assert len(pins)==61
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
    print('Verified both receipts, 24 map revisions and 61 pinned files.')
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
    touch(player)
    art(player)
    print('Verified 96 layouts, 24 rotations, both teams at 3x and 24 rapid changes.')
    # Run the existing regression suite on this pair in the isolated CLI.
    checks.ROOT,checks.REV,checks.previous=ROOT,REV,previous
    checks.check_scope(player,server)
    checks.check_reload(player)
    checks.check_rejoin(player,'rejoin')
    checks.phases(server)
    checks.transport(server,'wss')
    checks.previous=expected_art
    checks.regressions(player)
