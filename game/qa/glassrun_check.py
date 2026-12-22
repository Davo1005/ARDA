"""Verify AWP rendering, scope recovery, movement and both local packages."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glassrun_brake
import glassrun_mouse
import glassrun_sizes
import glassrun_touch
import marchline_check as previous
import mixedfire_art as art
import mixedfire_check as mixed
import playagain_check as suite

ROOT = previous.ROOT.parent / 'glassrun'
REV = '49f80679db2501881589623b16d8251e50a8dd50'
BASE = '812a4f336f4ae3e80287fb30860fe3509ec8d60a'
MODULES = ('assets/arda/devices/bases/awp.js', 'client.js', 'long-emitter-view.js', 'yard.css')


def read(name):
    return json.loads((ROOT / (name + '.json')).read_bytes())


def scope(stage, receipt, internal, pins, *, read=read, root=ROOT):
    reference = stage == 'prior'
    path = 'scope/' + stage + '/'
    product = read(path + 'art/summary')
    assert product['model'] == pins[MODULES[0]]
    print(stage, 'AWP', art.verify(product, root / path / 'art', receipt, slot=27,
                                   weapon='awp', magazine=0 if reference else 24))
    print(stage, 'layout', glassrun_sizes.verify(read(path + 'sizes/summary'), root / path / 'sizes',
                                                 receipt, reference))
    for name, test in [('mouse', glassrun_mouse), ('touch', glassrun_touch)]:
        folder = path + name
        record = read(folder + '/summary')
        assert record['revision'] == receipt['worlds'][record['world']]
        for field in ('commit', 'inventorySha256', 'serverSha256'):
            assert record[field] == receipt[field]
        assert record['archiveSha256'] == receipt['sha256']
        assert record['reference'] is reference
        opts = {'reference': reference} if name == 'touch' else {}
        print(stage, name, test.verify(record, root / folder, **opts))
    brake = read(path + 'brake')
    assert brake['count'] == 6 and brake['checkpoint'] == receipt['checkpoint']
    print(stage, 'cover', glassrun_brake.verify(brake, internal))
    return product


def compare(prior, current):
    # The area of the cheek rest covered by each finish varies.
    delta = (389, 626, 517, 479, 671, 603, 479, 533, 586, 615, 577)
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
    prior = scope('prior', previous.read('player'), previous.read('internal-server'), old['changedFiles'])
    current = scope('current', player, internal, pins)
    compare(prior, current)
    m4 = previous.handling('current', player, pins, read=read, root=ROOT)
    assert m4['looks'] == previous.read('carbine/current/summary')['looks']
    ak = mixed.effects('current', player, pins, read=read, root=ROOT)
    assert ak['looks'] == previous.read('art/current/summary')['looks']
    mixed.previous.endgames('current', player, read=read, root=ROOT)
    mixed.promotions.promotions('current', player, read=read, root=ROOT)
    mixed.controls.controls(player, pins, read=read, root=ROOT)
    suite.gameplay(player, internal, read=read, root=ROOT, previous=previous, revision=REV, modules=MODULES)
    print('Verified AWP rendering, delayed scope recovery, rifle controls and local packages.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int)
    args = parser.parse_args()
    if not __debug__ or args.port is not None and not 0 < args.port < 65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
