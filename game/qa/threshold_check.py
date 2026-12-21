"""Validate the Threshold comparison, distribution records and optional loopback game."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/threshold'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
REV='971f76aab44f37335836fc719cd7b9c1b4366502'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def shots():
    old,new=[read(side+'/checks') for side in ['before','after']]
    worlds=read('release')['worlds']
    assert len(worlds)==24 and worlds==old['worlds']==new['worlds']
    assert old['server']==read('../frontdoor/player')['serverSha256']
    assert new['server']==read('player')['serverSha256']
    assert old['shots']==new['shots']==130
    assert old['views'].keys()==new['views'].keys() and len(old['views'])==364
    for name,data in [('before',old),('after',new)]:
        assert len(data['pictures'])==4
        for path,digest in data['pictures'].items():
            assert sha256((ROOT/name/path).read_bytes()).hexdigest()==digest
    close=[]
    for key,row in new['views'].items():
        world,seat,slot,distance,zoom,engine=key.split(':')
        assert world in worlds and seat in ['a1','c1'] and engine in ['webgl','canvas']
        before=old['views'][key]
        depth,count,width,height,combined,marker,anchored=row
        assert not marker and not before[5] and anchored==(zoom=='1')
        if zoom=='3' or distance=='110':
            assert row==before,key
        if zoom=='1' and distance=='46':
            assert 0<depth<.46<before[0]
            assert count>0 and combined>0 and 0<max(width,height)<=18,key
            close.append((world,seat,int(slot),engine,before[1]))
    assert len(close)==252 and sum(r[-1]>0 for r in close)==32
    for world in worlds:
        slots=set(range(18,35)) if world=='yerevan' else {19,27}
        for side in ['a1','c1']:
            for mode in ['webgl','canvas']:
                assert {s for w,p,s,e,_ in close if (w,p,e)==(world,side,mode)}==slots
    print('Verified 364 paired views. At 46 cm, visible 1x contacts rose from 32 to 252 of 252.')


def regressions():
    r=read('ordinary')
    assert (r['native'],r['views'],r['listenerChecks'])==(36,68,96)
    assert set(r['matches'])=={'audio','room','views'}
    assert all(a==b and len(a)==64 for a,b in r['matches'].values())
    a=r['audio']
    assert a['defaults']==dict(bed=False,steps=False,volume=.65,muted=False,walk=[0,0])
    assert a['preferences']==dict(bed=True,steps=True,volume=.37,muted=True)
    assert not a['zero'] and not a['muted'] and a['stopped']==[0,0]
    data=read('matches')
    assert data['returns']==15
    assert data['rooms']==read('../frontdoor/new/results')['rooms']
    weapons=read('weapons')
    assert weapons['room']['paired']==34 and weapons['room']['profiles']==len(weapons['pictures'])==17
    assert weapons['room']['automatic']>=2 and weapons['room']['single']==1
    for mode in ('normal','reduced'):
        stats=weapons[mode]
        assert stats['maxTipErrorPx']<.001 and stats['knivesUnchanged']==4
        assert stats['frameInvariant']==stats['durationScaled']==17
        assert not stats['staleShots'] and not stats['staleDry']
    assert read('coalclay')['mapRevision']==read('release')['worlds']['gyumri']
    print('Verified the existing impact and sound cases, lobby returns and five active modes.')


def packages(port):
    rel=read('release')
    a,b=read('player'),read('internal-server')
    assert a['commit']==b['commit']==REV and a['worlds']==b['worlds']==rel['worlds']
    assert a['serverSha256']==b['serverSha256'] and b['internalOnly'] and b['installationUnchanged']
    assert (a['servedAssets'],b['servedAssets'],len(b['excluded']))==(1249,1244,5)
    assert b['browser']['knifeSprint'] and b['browser']['shots']==1 and b['browser']['crouch']
    media=read('media')
    assert media['recheck']['sha256']==b['sha256']
    assert media['recheck']['imageManifestSha256']==media['art']['imageManifestSha256']
    assert media['recheck']['wavManifestSha256']==media['audio']['wavManifestSha256']
    assert media['recheck']['changedWebFiles']==['long-emitter-feedback.js']
    assert len(rel['changedFiles'])==50
    def get(path):
        with urlopen(f'http://127.0.0.1:{port}/'+path,timeout=10) as response:
            return response.read()
    if port:
        assert json.loads(get('health'))['status']=='ok'
        assert {w['key']:w['mapRevision'] for w in json.loads(get('api/worlds'))['worlds']}==rel['worlds']
        assert {m['key'] for m in json.loads(get('api/modes'))['modes']}==set(a['modes'])
    for path,digest in rel['changedFiles'].items():
        assert (WEB/path).resolve().is_relative_to(WEB.resolve())
        assert sha256((WEB/path).read_bytes()).hexdigest()==digest,path
        if port:
            assert sha256(get(path)).hexdigest()==digest,path
    print('Verified both package records, 24 world revisions and 50 client files.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid loopback port.')
    shots()
    regressions()
    packages(args.port)
