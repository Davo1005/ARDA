"""Verify M4A4 rendering, AK movement, weapon swaps and both local packages."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import marchline_pace
import marchline_peer
import marchline_sizes
import marchline_swap
import mixedfire_art as art
import mixedfire_check as previous
import playagain_check as suite

ROOT = previous.ROOT.parent / 'marchline'
REV = 'a52b0945287a5b5097368ffa0b180135204a23a9'
BASE = '41458a322bd2b4710ad2eb44e58019a8eafd70d4'
MODULES = ('assets/arda/devices/bases/m4a4.js', 'client.js', 'index.html', 'yard.css')


def read(name):
    return json.loads((ROOT / (name + '.json')).read_bytes())


def handling(stage, receipt, pins, *, read=read, root=ROOT):
    reference = stage == 'prior'
    path = 'carbine/' + stage
    product = read(path + '/summary')
    assert product['model'] == pins[MODULES[0]]
    print(stage, 'M4A4', art.verify(product, root / path, receipt, **art.M4_CHECK))
    print(stage, 'layout', marchline_sizes.verify(read('swaps/' + stage + '/sizes'), receipt, reference))
    for name, test in [('swap', marchline_swap), ('pace', marchline_pace), ('peer', marchline_peer)]:
        folder = 'swaps/' + stage + '/' + name
        record = read(folder + '/summary')
        assert record['revision'] == receipt['worlds'][record['world']]
        for field in ('commit', 'inventorySha256', 'serverSha256'):
            assert record[field] == receipt[field]
        assert record['archiveSha256'] == receipt['sha256']
        opts = {'reference': reference} if name == 'swap' else {}
        print(stage, name, test.verify(record, root / folder, **opts))
    return product


def check(port=None):
    release, old = read('release'), previous.read('release')
    assert release['previousCommit'] == BASE and release['serverChanges'] == {}
    pins = release['changedFiles']
    assert pins.keys() == old['changedFiles'].keys() and len(pins) == 67
    assert {k for k in pins if pins[k] != old['changedFiles'][k]} == set(MODULES)
    player, internal = read('player'), read('internal-server')
    assert release['worlds'] == old['worlds'] == player['worlds']
    suite.client.check_client(port, release)
    prior = handling('prior', previous.read('player'), old['changedFiles'])
    current = handling('current', player, pins)
    print('Model comparison', art.compare(prior, current, face_deltas=art.M4_DELTAS))
    ak = previous.effects('current', player, pins, read=read, root=ROOT)
    assert ak['looks'] == previous.read('art/current/summary')['looks']
    previous.previous.endgames('current', player, read=read, root=ROOT)
    previous.promotions.promotions('current', player, read=read, root=ROOT)
    previous.controls.controls(player, pins, read=read, root=ROOT)
    suite.gameplay(player, internal, read=read, root=ROOT, previous=previous, revision=REV, modules=MODULES)
    print('Verified both rifles, moving reloads, stable weapon changes and local packages.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int)
    args = parser.parse_args()
    if not __debug__ or args.port is not None and not 0 < args.port < 65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
