"""Verify the Deckview package, five modes, live phone rotations and equipment offline or on loopback."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GAME/'qa'))
import foyer_check as checks

ROOT = GAME/'verification/arda-worlds/deckview'
REV = 'eef320bff482b0d9a44955dfa6b36cf011a81148'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def previous(name):
    return read('../steadydraw/'+name)


def picture(folder, name, digest):
    assert Path(name).name == name
    assert sha256((ROOT/folder/name).read_bytes()).hexdigest() == digest, name


def proof(data, build):
    assert data['commit']==build['commit']
    assert data.get('archiveSha256',data.get('archive'))==build['sha256']


def modes(side, build):
    data=read(side+'/modes')
    proof(data,build)
    before=side=='before'
    rows=data['rows']
    assert data['reference']==before and len(rows)==84
    assert data['failures']==sum(bool(r['bad']) for r in rows)==(52 if before else 0)
    assert sum(any(' / ' in issue for issue in r['bad']) for r in rows)==(40 if before else 0)
    assert sum('short rack' in r['bad'] for r in rows)==(6 if before else 0)
    assert {r['mode'] for r in rows}==set(build['modes'])-{'ranked'}
    assert len({r['label'] for r in rows})==84
    for row in rows:
        assert row['team'] in ('cyan','amber') and row['active']==2
        assert row['score']==['0','0']
        assert bool(row['objective'])==(row['mode'] in ('zone-control','relay-run'))
        assert bool(row['ladder'])==(row['mode']=='gun-game')
        if row['open'] and not before:
            assert sorted(row['seats'])==list(range(18,39))
        if 'image' in row:
            picture(side,row['label']+'.png',row['image'])
    assert sum(r['open'] for r in rows)==36
    assert sum('image' in r for r in rows)==14

    ranked=read(side+'/ranked')
    proof(ranked,build)
    assert ranked['reference']==before and ranked['server']==build['serverSha256']
    samples=ranked['samples']
    assert len(samples)==12 and len({tuple(r['size']) for r in samples})==6
    assert sum(bool(r['collisions']) for r in samples)==(7 if before else 0)
    assert sum(bool(r['open']) for r in samples)==6
    for r in samples:
        assert r['mode']=='ranked' and r['phase']=='playing'
        assert r['teams']==[5,5] and r['activeCount']==10 and r['round']==1
        assert r['shown']==r['score']==[1,0] and r['displayed']==r['standings']==[1,0,0]
        assert r['modeLabel']=='Ranked 5v5' and r['clock']
        picture(side,r['image'],r['sha256'])
        if not before:
            assert not r['horizontal'] and not r['outside']
            if r['open']:
                assert r['swaps']==[33,19] and r['options']==r['access']['count']==21
                assert not r['access']['blocked'] and min(r['access']['minimum'])>=40


def turns(side, build):
    data=read(side+'/rotate')
    before=side=='before'
    proof(data,build)
    assert data['sameSeatRoundAndMatch'] and data['world']=='harbor' and data['liveRooms']==2
    assert data['sound']==[65,False,False,False]
    assert len(data['rows'])==data['acceptedShots']==data['reloads']==8
    assert data['orientationChanges']==24 and data['selectedTaps']==(6 if before else 8)
    assert data['clipped']==(20 if before else 0) and data['noVisibleTile']==(4 if before else 0)
    assert not data['obscuredSight'] and not data['scrollFallbacks']
    for r in data['rows']:
        assert r['before'][0]==r['after'][0]==12
        assert r['before'][1]==r['after'][1]+1 and r['before'][2]==r['after'][2]-1
        shot,reload,rack=r['turns']
        assert shot['fired'] and reload['reload'] and rack['rack']
        assert len(r['steps'])==6
        for name,digest in r['images'].items():
            if name.startswith('cyan-320-'):
                picture(side,name,digest)
        if not before:
            assert r['selectedTap'] and r['trusted'].count('tile-19')==1
            for step in r['steps'].values():
                assert not step['outside'] and not step['blocked']
                if step['options']:
                    assert step['selected'] and step['whole']
    if not before:
        picture(side,'comparison.webp',data['comparison'])


def equipment(player):
    data=read('equipment')
    proof(data,player)
    rows=data['rows']
    assert len(rows)==42 and len({r['digest'] for r in rows})==42
    for team,size in [('cyan',[568,320]),('amber',[320,568])]:
        samples=[r for r in rows if r['team']==team]
        assert [r['slot'] for r in samples]==list(range(18,39))
        for r in samples:
            slot=r['slot']
            assert r['viewport']==size and r['picture']==f'{team}-{slot}.jpg'
            if slot<35:
                assert r['observed']==[slot,slot-17,r['loaded']-1]
            else:
                assert r['loaded'] is None and r['observed']==[slot,17,None]
            picture('equipment',r['picture'],r['digest'])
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


def release(port):
    player,server=read('player'),read('internal-server')
    release=read('release')
    assert release['previousCommit']=='00118999c0f36b4f45df3267e981d976890e7771'
    assert player['commit']==server['commit']==REV
    assert player['serverSha256']==server['serverSha256']
    assert release['worlds']==player['worlds']==server['worlds']==previous('release')['worlds']
    assert len(player['worlds'])==24 and player['files']==3153 and player['compressedPairs']==946
    assert player['servedAssets']==1253 and server['servedAssets']==1248
    assert server['files']==3141 and server['internalOnly'] and server['installationUnchanged']
    media=read('media')
    assert all(media[k]==previous('media')[k] for k in ('art','audio'))
    assert media['recheck']['sha256']==server['sha256']
    assert sorted(media['recheck']['changedWebFiles'])==['client.js','yard.css']
    pins=release['changedFiles']
    assert len(pins)==59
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
    assert read('skins')==dict(previous('skins'),server=player['serverSha256'],client=pins['loadout-view.js'])
    assert len(read('skins')['finishes'])==210
    for key in ('entry','race'):
        assert read(key)==dict(previous(key),server=player['serverSha256'])
    for key in ('matrix','preload'):
        report=read(key)
        assert report['server']==player['serverSha256'] and report['client']==pins['loadout-view.js']
        assert len(report['cases'])==8
        for a,b in zip(previous(key)['cases'],report['cases'],strict=True):
            assert all(a[k]==b[k] for k in ('team','width','height','scale','painted'))
            assert len(b['rows'])==21
            for src,dst in zip(a['rows'],b['rows'],strict=True):
                assert all(src[k]==dst[k] for k in ('slot','id','draw','idle'))
    print('Verified both package receipts, 59 files, weapon poses and 210 finishes.')
    return player,server


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Use assertions and a valid loopback port.')
    player,server=release(args.port)
    for side,build in [('before',previous('player')),('after',player)]:
        modes(side,build)
        turns(side,build)
    print('Verified 96 layouts across five modes, ranked standings and 24 live rotations per build.')
    equipment(player)
    print('Verified 42 selections, 34 shots, eight out-of-range knife taps and 16 returns.')
    # Run the existing regression suite on this pair in the isolated CLI.
    checks.ROOT,checks.REV,checks.previous=ROOT,REV,previous
    checks.check_scope(player,server)
    checks.check_reload(player)
    checks.check_rejoin(player,'rejoin')
    checks.phases(server)
    checks.transport(server,'wss')
    checks.regressions(player)
