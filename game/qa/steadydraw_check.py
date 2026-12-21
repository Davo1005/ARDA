"""Verify the Steadydraw package, touch layouts and reload traces offline or on loopback."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GAME/'qa'))
import foyer_check as checks

ROOT = GAME/'verification/arda-worlds/steadydraw'
REV = 'b85355b59d151242d0f97f91dfe5db9f034dd105'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def previous(name):
    return read('../foyer/'+name)


def picture(folder, name, digest):
    assert Path(name).name == name
    assert sha256((ROOT/folder/name).read_bytes()).hexdigest() == digest, name


def reloads(player):
    old, new = read('before/delays'), read('after/delays')
    for side, data, package in [('before',old,previous('player')), ('after',new,player)]:
        baseline = side == 'before'
        assert data['commit']==package['commit'] and data['archiveSha256']==package['sha256']
        assert data['world']=='harbor' and data['delayMs']==160 and data['baseline']==baseline
        assert [r['label'] for r in data['rows']]==['cyan-19','amber-19','cyan-33','amber-33']
        for row, ref in zip(data['rows'],old['rows'],strict=True):
            assert row['sameSeatRound'] and row['proofRotated'] and not row['invalid']
            assert row['extraMs']==840 and row['minLag']>=158 and row['maxLag']>=998
            assert row['held']['remaining']>row['cut']>=row['delivered']['remaining']>0
            assert row['held']['ids']==[0] and row['delivered']['ids']==([1,2,3] if baseline else [0])
            expected = [[0],[1,2,3],[0]] + ([[1,2,3],[0]] if baseline else [])
            assert [r['ids'] for r in row['transitions']]==expected
            assert [r['ids'] for r in row['draws']]==expected and row['hashes']==ref['hashes']
            assert not row['traces'] and row['ammo']==[[11,24,0],[12,23,1]]
            end=['long-reload-complete',row['slot'],1]
            assert row['cues']==[end] and row['observerCues']==[['pulse',row['slot'],1],end]
            for step in ('held','delivered'):
                name=f"{row['label']}-{step}.webp"
                picture(side,name,row['images'][name])
        trace=read(side+'/timing')
        assert trace['reference']==baseline and trace['server']==package['serverSha256']
        pins=previous('release') if baseline else read('release')
        assert trace['client']==pins['changedFiles']['loadout-view.js']
        assert len(trace['rows'])==16
        assert len({(r['slot'],r['team'],r['reduced'],r['jitter']) for r in trace['rows']})==16
        for row,ref in zip(trace['rows'],read('before/timing')['rows'],strict=True):
            assert row['resets']==['sequence','slot','spawn','player','cancel','disconnect']
            assert [[r['slot'],r['ids']] for r in row['changes']]==row['expected']
            if row['jitter'] and not row['reduced']:
                assert row['midHeld']==row['tailHeld']==(not baseline)
                assert len(row['changes'])==(8 if baseline else 6)
            else:
                assert row==ref
    print('Verified ordered network delays for both rifles, two teams and 96 reset checks per build.')


def touch(player):
    old=read('before/touch')
    after=read('after/touch')
    assert after['beforeCommit']==old['commit'] and after['pixelMatches']==8
    picture('after','comparison.webp',after['comparison'])
    for side, data in [('before',old), ('after',after), ('compact',read('compact'))]:
        before=side=='before'
        build=previous('player') if before else player
        assert data['commit']==build['commit'] and data['archiveSha256']==build['sha256']
        assert data['world']=='harbor' and data['sameSeatRoundAndMatch'] and data['sound']==[65,False,False,False]
        assert len(data['rows'])==8
        portrait=[320,568] if side=='compact' else [360,780]
        for index,(a,b) in enumerate(zip(data['rows'],old['rows'],strict=True)):
            label=a['label']
            stage=index//2
            v=a['initial']
            assert label==b['label'] and a['hash']==b['hash']==a['expected']!=a['other']
            assert not a['stale'] and a['submitted'] and a['visible'] and not a['cues']
            assert a['team']==v['team']==('cyan' if index%2==0 else 'amber')
            assert a['hint']['scale']==(720 if stage==0 else 512)
            assert (a['hint']['skin']!=v['skin'])==a['changed']==(stage==1)
            assert a['scale']==(720 if stage==3 else 512)
            assert v['touch'] and v['viewport']==[portrait,portrait[::-1],portrait,[1360,900]][stage]
            controls=a['controls']
            assert a['first']['ammo']==[12,24-stage,stage]
            assert controls['ammoAfter']==[12,23-stage,stage+1]
            assert controls['observerCues']==['pulse','long-reload-complete']
            if before:
                assert bool(controls['outside'])==(stage<3)
                assert bool(controls['scrollFallback'])==(stage==1)
            else:
                assert not any(controls[key] for key in ('outside','blocked','scrollFallback'))
                w,h=v['viewport']
                for key,(x,y,right,bottom) in controls['boxes'].items():
                    assert 0<=x<right<=w and 0<=y<bottom<=h, (key,label)
                    if stage<3 and key in ('#use-device','#reload-device'):
                        assert bottom-y>=48
            if side!='compact':
                picture(side,label+'-viewport.png',a['view'])
                picture(side,label+'.webp',a['image'])
            elif index in (0,2):
                picture('after','compact-'+label+'-viewport.png',a['view'])
    print('Verified touch returns, visible scores, loadouts, fire and reload across five viewport sizes.')


def release(port):
    player,server=read('player'),read('internal-server')
    release=read('release')
    assert release['previousCommit']=='76ce3c144ee7bf42fd528df19c190d1bc9a8a36a'
    assert player['commit']==server['commit']==REV
    assert player['serverSha256']==server['serverSha256']
    assert release['worlds']==player['worlds']==server['worlds']==previous('release')['worlds']
    assert len(player['worlds'])==24 and player['files']==3153 and player['compressedPairs']==946
    assert player['servedAssets']==1253 and server['servedAssets']==1248
    assert server['files']==3141 and server['internalOnly'] and server['installationUnchanged']
    media=read('media')
    assert all(media[k]==previous('media')[k] for k in ('art','audio'))
    assert media['recheck']['sha256']==server['sha256']
    assert sorted(media['recheck']['changedWebFiles'])==['client.js','loadout-view.js','yard.css']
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
    reloads(player)
    touch(player)
    # Run the existing regression suite on this pair in the isolated CLI.
    checks.ROOT,checks.REV,checks.previous=ROOT,REV,previous
    checks.check_scope(player,server)
    checks.check_reload(player)
    checks.check_rejoin(player,'rejoin')
    checks.phases(server)
    checks.transport(server,'wss')
    checks.regressions(player)
