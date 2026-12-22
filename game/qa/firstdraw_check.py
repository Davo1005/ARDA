"""Verify the FAMAS, rapid swaps, opening shots and reloads on the two local packages."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import firstdraw_famas
import firstdraw_mouse
import firstdraw_swap
import firstdraw_touch
import lockstep_check as previous
import lockstep_inputs
import mixedfire_art as art
import mixedfire_check as mixed
import playagain_check as suite

ROOT = previous.ROOT.parent / 'firstdraw'
REV = 'ea4a13c7266b9e54e49469f329186aecb48e0800'
BASE = 'feff1ae9c4f43292f76aa344132dd058b86ba110'
MODULES = ('assets/arda/devices/bases/famas.js', 'assets/arda/devices/firearm-studio.js',
           'assets/arda/devices/reload-worker.js', 'client.js', 'long-emitter-view.js')


def read(name):
    return json.loads((ROOT / (name + '.json')).read_bytes())


def opening(stage, receipt, pins, *, read=read, root=ROOT):
    path = 'opening/' + stage + '/'
    famas = read(path + 'art/summary')
    assert famas['model'] == pins[MODULES[0]]
    print(stage, 'FAMAS', art.verify(famas, root / path / 'art', receipt, slot=29,
                                     weapon='famas', magazine=0 if stage == 'prior' else 74))
    for name, test in [('famas', firstdraw_famas), ('swap', firstdraw_swap),
                       ('mouse', firstdraw_mouse), ('touch', firstdraw_touch)]:
        folder = path + name
        data = read(folder + '/summary')
        assert data['revision'] == receipt['worlds'][data['world']]
        assert data['archiveSha256'] == receipt['sha256']
        for field in ('commit', 'inventorySha256', 'serverSha256'):
            assert data[field] == receipt[field]
        print(stage, name, test.verify(data, root / folder))
    return famas


def compare(prior, current):
    assert prior['model'] != current['model']
    for old, new in zip(prior['looks'], current['looks'], strict=True):
        for key in ('id', 'name', 'index', 'grip', 'tip'):
            assert old[key] == new[key]
        assert old['side'] != new['side'] and new['faces'] - old['faces'] == 329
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
    prior = opening('prior', previous.read('player'), old['changedFiles'])
    current = opening('current', player, pins)
    compare(prior, current)
    print('Gesture and edge checks', lockstep_inputs.verify(read('actions'), player, include_famas=True))
    awp = previous.previous.scope('current', player, internal, pins, read=read, root=ROOT)
    assert awp['looks'] == previous.read('scope/current/art/summary')['looks']
    aug = previous.reloading('current', player, pins, awp, read=read, root=ROOT, famas=current)
    assert aug['looks'] == previous.read('reload/current/art/summary')['looks']
    m4 = previous.previous.previous.handling('current', player, pins, read=read, root=ROOT)
    assert m4['looks'] == previous.read('carbine/current/summary')['looks']
    ak = mixed.effects('current', player, pins, read=read, root=ROOT)
    assert ak['looks'] == previous.read('art/current/summary')['looks']
    mixed.previous.endgames('current', player, read=read, root=ROOT)
    mixed.promotions.promotions('current', player, read=read, root=ROOT)
    mixed.controls.controls(player, pins, read=read, root=ROOT)
    suite.gameplay(player, internal, read=read, root=ROOT, previous=previous, revision=REV, modules=MODULES)
    print('Verified the FAMAS, rapid swaps, desktop and touch reloads and both local packages.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int)
    args = parser.parse_args()
    if not __debug__ or args.port is not None and not 0 < args.port < 65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
