"""Check serial and simultaneous room traces against the verified Map retry pair."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import exitclock_gap as gap
import exitclock_joint as joint
import exitclock_leave as leave
import exitclock_pair as pair
import exitclock_scope as scope
import exitclock_swap as swap
import mapretry_check as package
import relaykeys_check as suite

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/exitclock'
GAME=Path(__file__).resolve().parents[1]/'work/full-game/PrismYard.Server'
REV='fefb406afd9c8c851a7f50d53cf88542a7260e94'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def charts():
    # Only the relative touch, network, ammo and exit observations enter the viewer.
    rows=[]
    for lane in ('serial','joint'):
        for row in read(lane+'/leave/summary')['rows']:
            a=row['actor']
            rows.append(dict(lane=lane,side=row['team'],mode=row['mode'],
                             commands=[x[0] for x in a['sent']],shots=[x[0] for x in a['wire']],
                             ammo=a['seen'][-1][3],leave=row['peer']['leave'][0],
                             arrival=a['arrival'],waiting=a['delivered']))
    return rows


def check(port=None):
    package.run(port)
    player,server=package.read('player'),package.read('internal-server')
    assert player['commit']==server['commit']==REV
    sources=read('sources')
    assert sources['commit']==REV
    assert set(sources['files'])=={'GameRoom.cs','wwwroot/client.js','wwwroot/held-trigger.js'}
    for key,digest in sources['files'].items():
        assert sha256((GAME/key).read_bytes()).hexdigest()==digest
    assert suite.world_results(read('worlds'),player)==suite.world_results(package.read('worlds'),player)
    browsers=set()
    for lane in ('serial','joint'):
        for name,module in [('leave',leave),('scope',scope),('swap',swap)]:
            folder=ROOT/lane/name
            data=read(lane+'/'+name+'/summary')
            package.match(data,player)
            browsers.add(data['chrome'])
            print(lane,name,module.verify(data,folder))
    isolated=read('gap')
    package.match(isolated,player)
    assert browsers=={isolated['chrome']}
    print('delivery controls',gap.verify(isolated,ROOT))
    print('process overlap ms',joint.verify(read('joint/intervals')))
    full=read('joint/handoff')
    assert full['sha256']==server['sha256'] and full['commit']==REV
    print('room intervals at prior timeout steps',pair.verify(read('serial/handoff'),full))
    html=(ROOT/'index.html').read_text('utf8')
    payload=re.search(r'<script id="samples" type="application/json">([^<]+)</script>',html)
    assert payload and json.loads(payload[1])==charts()
    print('Verified 12 peer exits and 24 captures. No command after the client entered waiting.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
