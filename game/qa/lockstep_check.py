"""Verify AUG rendering, reload gestures, worker output and both local packages."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lockstep_aug
import lockstep_inputs
import lockstep_peer
import lockstep_retry
import lockstep_touch
import lockstep_worker
import glassrun_check as previous
import mixedfire_art as art
import mixedfire_check as mixed
import playagain_check as suite

ROOT = previous.ROOT.parent / 'lockstep'
REV = 'a31ef522edcc3dce70f9e5b118ad591fdccd3930'
BASE = 'af51ae4952258c9172fe3b5d6fc141168fdc6714'
MODULES = ('assets/arda/devices/bases/aug.js', 'assets/arda/devices/firearm-studio.js',
           'assets/arda/devices/reload-worker.js', 'client.js', 'long-emitter-view.js', 'movement-stance.js')


def read(name):
    return json.loads((ROOT / (name + '.json')).read_bytes())


def reloading(stage, receipt, pins, awp, *, read=read, root=ROOT, famas=None, galil=None, mp5=None, ump=None, mp7=None):
    reference = stage == 'prior'
    path = 'reload/' + stage + '/'
    aug = read(path + 'art/summary')
    assert aug['model'] == pins[MODULES[0]]
    print(stage, 'AUG', art.verify(aug, root / path / 'art', receipt, slot=22,
                                   weapon='aug', magazine=0 if reference else 174))
    print(stage, 'queue', lockstep_worker.verify(read(path + 'worker'), receipt, awp, aug, famas, galil, mp5, ump, mp7))
    for name, test in [('aug', lockstep_aug), ('peer', lockstep_peer),
                       ('retry', lockstep_retry), ('touch', lockstep_touch)]:
        folder = path + name
        record = read(folder + '/summary')
        assert record['revision'] == receipt['worlds'][record['world']]
        for field in ('commit', 'inventorySha256', 'serverSha256'):
            assert record[field] == receipt[field]
        assert record['archiveSha256'] == receipt['sha256']
        opts = {'reference': reference} if name == 'touch' else {}
        print(stage, name, test.verify(record, root / folder, **opts))
    return aug


def compare(prior, current):
    # The printed area on the curved stock varies by finish.
    delta = (383, 476, 449, 444, 450, 509, 450, 472, 429, 429, 516)
    assert prior['model'] != current['model']
    for old, new, change in zip(prior['looks'], current['looks'], delta, strict=True):
        for key in ('id', 'name', 'index', 'grip', 'tip'):
            assert old[key] == new[key]
        assert old['side'] != new['side'] and new['faces'] - old['faces'] == change
        for a, b in zip(old['hands'], new['hands'], strict=True):
            assert a['tip'] == b['tip'] and a['actual'] != b['actual']


def check(port=None):
    release, old = read('release'), previous.read('release')
    assert release['previousCommit'] == BASE and release['serverChanges'] == {}
    pins = release['changedFiles']
    assert pins.keys() == old['changedFiles'].keys() and len(pins) == 67
    assert {k for k in pins if pins[k] != old['changedFiles'][k]} == set(MODULES)
    player, internal = read('player'), read('internal-server')
    assert release['worlds'] == old['worlds'] == player['worlds']
    suite.client.check_client(port, release)
    before = previous.read('scope/current/art/summary')
    after = previous.scope('current', player, internal, pins, read=read, root=ROOT)
    assert before['looks'] == after['looks']
    prior = reloading('prior', previous.read('player'), old['changedFiles'], before)
    current = reloading('current', player, pins, after)
    compare(prior, current)
    # The AWP itself did not change. Its worker should now return the
    # same three images the previous build generated on the main thread.
    old_rows = read('reload/prior/worker')['rows']
    new_rows = read('reload/current/worker')['rows']
    for a, b in zip(old_rows, new_rows, strict=True):
        if a['slot'] == 27:
            assert a['expected'] == b['received']
    print('Gesture and edge checks', lockstep_inputs.verify(read('actions'), player))
    m4 = previous.previous.handling('current', player, pins, read=read, root=ROOT)
    assert m4['looks'] == previous.read('carbine/current/summary')['looks']
    ak = mixed.effects('current', player, pins, read=read, root=ROOT)
    assert ak['looks'] == previous.read('art/current/summary')['looks']
    mixed.previous.endgames('current', player, read=read, root=ROOT)
    mixed.promotions.promotions('current', player, read=read, root=ROOT)
    mixed.controls.controls(player, pins, read=read, root=ROOT)
    suite.gameplay(player, internal, read=read, root=ROOT, previous=previous, revision=REV, modules=MODULES)
    for name in ('leave-repeat', 'hold-repeat'):
        suite.order.corners(name, internal, checkpoint=ROOT.name, reader=read)
    print('Verified reload controls, AUG and AWP rendering, worker layers and local packages.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int)
    args = parser.parse_args()
    if not __debug__ or args.port is not None and not 0 < args.port < 65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
