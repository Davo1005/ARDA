"""Verify delayed shots, empty trigger motion, the AK-47 and both release packages."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lastshot_check as previous
import mixedfire_art
import mixedfire_dry
import mixedfire_reload
import mixedfire_tabs
import mixedfire_touch
import playagain_check as suite
import shiftfire_check as promotions
import stillaim_check as controls

ROOT = previous.ROOT.parent / 'mixedfire'
REV = '165bee1ceda50acd537d8c7cf4f780adf42c00d3'
BASE = '765cb1868370922d639404c8fa0f7a4c988094b1'
MODULES = (mixedfire_art.MODEL, 'client.js')


def read(name):
    return json.loads((ROOT / (name + '.json')).read_bytes())


def effects(stage, receipt, pins, *, read=read, root=ROOT):
    art = read('art/' + stage + '/summary')
    assert art['model'] == pins[mixedfire_art.MODEL]
    print(stage, 'AK-47', mixedfire_art.verify(art, root / 'art' / stage, receipt))
    folder = 'magazine/' + stage
    data = read(folder + '/dry/summary')
    print(stage, 'no reserve', mixedfire_dry.verify(data, root / folder / 'dry', receipt, stage == 'prior'))
    for name, test in [('tabs', mixedfire_tabs), ('touch', mixedfire_touch), ('reload', mixedfire_reload)]:
        path = folder + '/' + name
        record = read(path + '/summary')
        assert record['commit'] == receipt['commit']
        assert record['revision'] == receipt['worlds'][record['world']]
        assert record['archiveSha256'] == receipt['sha256']
        assert record['serverSha256'] == receipt['serverSha256']
        assert record['inventorySha256'] == receipt['inventorySha256']
        print(stage, name, test.verify(record, root / path))
    return art


def check(port=None):
    release, old = read('release'), previous.read('release')
    assert release['previousCommit'] == BASE and release['serverChanges'] == {}
    pins = release['changedFiles']
    assert pins.keys() == old['changedFiles'].keys() and len(pins) == 67
    assert {k for k in pins if pins[k] != old['changedFiles'][k]} == set(MODULES)
    player, internal = read('player'), read('internal-server')
    assert release['worlds'] == old['worlds'] == player['worlds']
    suite.client.check_client(port, release)
    prior = effects('prior', previous.read('player'), old['changedFiles'])
    updated = effects('current', player, pins)
    print('Model comparison', mixedfire_art.compare(prior, updated))
    previous.endgames('current', player, read=read, root=ROOT)
    promotions.promotions('current', player, read=read, root=ROOT)
    controls.controls(player, pins, read=read, root=ROOT)
    suite.gameplay(player, internal, read=read, root=ROOT, previous=previous, revision=REV, modules=MODULES)
    print('Verified AK-47 finishes and hands, delayed fire, dry presses, interrupted reloads and both packages.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int)
    args = parser.parse_args()
    if not __debug__ or args.port is not None and not 0 < args.port < 65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
