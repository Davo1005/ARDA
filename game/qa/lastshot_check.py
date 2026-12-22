"""Check late shots, victory, reconnects, match rewards and the two packaged builds."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lastshot_motion
import lastshot_return
import lastshot_reward
import lastshot_tabs
import lastshot_touch
import playagain_check as suite
import shiftfire_check as previous
import stillaim_check as controls

ROOT = previous.ROOT.parent / 'lastshot'
REV = 'ffaa6249d13665f2de6cb28a7a40541199222574'
BASE = '4b60e23b5bdc08da12e3ea7bc86eb2ffab9ec154'
MODULES = ('client.js', 'loadout-view.js', 'long-emitter-feedback.js')


def read(name):
    return json.loads((ROOT / (name + '.json')).read_bytes())


def endgames(stage, receipt, *, read=read, root=ROOT):
    folder = 'ending/' + stage
    data = read(folder + '/motion/summary')
    print(stage, 'Yerevan', lastshot_motion.verify(data, root / folder / 'motion', receipt, stage == 'prior'))
    tests = {'tabs': lastshot_tabs, 'touch': lastshot_touch, 'reward': lastshot_reward, 'return': lastshot_return}
    for name, test in tests.items():
        path = folder + '/' + name
        record = read(path + '/summary')
        assert record['commit'] == receipt['commit'] and record['world'] == 'depot'
        assert record['revision'] == receipt['worlds']['depot']
        assert record['archiveSha256'] == receipt['sha256']
        assert record['serverSha256'] == receipt['serverSha256']
        assert record['inventorySha256'] == receipt['inventorySha256']
        print(stage, name, test.verify(record, root / path))


def check(port=None):
    release, old = read('release'), previous.read('release')
    assert release['previousCommit'] == BASE and release['serverChanges'] == {}
    pins = release['changedFiles']
    assert pins.keys() == old['changedFiles'].keys() and len(pins) == 67
    assert {k for k in pins if pins[k] != old['changedFiles'][k]} == set(MODULES)
    player, internal = read('player'), read('internal-server')
    assert release['worlds'] == old['worlds'] == player['worlds']
    suite.client.check_client(port, release)
    endgames('prior', previous.read('player'))
    endgames('current', player)
    previous.promotions('current', player, read=read, root=ROOT)
    controls.controls(player, pins, read=read, root=ROOT)
    suite.gameplay(player, internal, read=read, root=ROOT, previous=previous, revision=REV, modules=MODULES)
    print('Verified old and fresh shots, both winners, delayed results, match rewards and replay on both packages.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int)
    args = parser.parse_args()
    if not __debug__ or args.port is not None and not 0 < args.port < 65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
