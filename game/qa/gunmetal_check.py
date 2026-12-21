"""Verify the firearm gallery and the local artwork currently served by ARDA."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.request import urlopen

QA=Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
from carryover_scope import verify as verify_scope
import carryover_scope

ROOT=QA.parent/'verification/arda-worlds/gunmetal'
WEB=QA.parent/'work/full-game/PrismYard.Server/wwwroot'


def read(path):
    return json.loads((ROOT/path).read_bytes())


def check(port=None):
    player=read('player.json')
    server=read('internal-server.json')
    assert player['commit']==server['commit']=='b485f705bfde9ded8716b3d3f5a60f968f8f5621'
    assert player['worlds']==server['worlds']==read('../safestop/release.json')['worlds']
    assert player['serverSha256']==server['serverSha256']
    assert len(player['worlds'])==24 and len(player['modes'])==5
    assert server['internalOnly'] and server['installationUnchanged']
    assert player['servedAssets']==server['servedAssets']+len(server['excluded'])
    assert not player['legacyTitlePages'] and not server['legacyTitlePages']
    report=read('new/checks.json')
    old=read('old/checks.json')['pictures']
    slots={str(i) for i in range(18,35)}
    assert old.keys()==report['pictures'].keys()==slots
    for key in slots:
        for side,shots in [('old',old),('new',report['pictures'])]:
            assert sha256((ROOT/side/(key+'.webp')).read_bytes()).hexdigest()==shots[key]
        assert old[key]!=report['pictures'][key]
        assert (ROOT/'models'/(key+'.webp')).read_bytes()[8:12]==b'WEBP'
    assert report['room']['paired']==34 and report['room']['profiles']==17
    assert report['room']['automatic']>=2 and report['room']['single']==1
    for mode in ('normal','reduced'):
        stats=report[mode]
        assert stats['maxTipErrorPx']<.001
        assert stats['durationScaled']==stats['frameInvariant']==17
        assert stats['knivesUnchanged']==4
        assert set(stats['poseChanges'].values())=={17 if mode=='normal' else 0}
    checks=read('finishes.json')
    assert [r['key'] for r in checks]==report['normal']['inventory'][:17]
    for row in checks:
        assert row['portraits']==11 and dict(row['teams'])=={'cyan':11,'amber':11}
    carryover_scope.REFERENCE=ROOT/'internal-server.json'
    for renderer in ('webgl','software'):
        verify_scope(ROOT/'scope'/renderer,renderer)
    inventory=read('assets.json')
    for name,expected in inventory.items():
        path=(WEB/name).resolve()
        assert path.is_relative_to(WEB.resolve()) and sha256(path.read_bytes()).hexdigest()==expected,name
        if port:
            with urlopen('http://127.0.0.1:'+str(port)+'/'+name,timeout=10) as response:
                assert sha256(response.read()).hexdigest()==expected,name
    print('Verified',len(inventory),'art assets, 17 firearm pairs, 170 finishes and 34 room samples.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,help='Also compare to the running game on loopback')
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and supply a valid port')
    check(args.port)
