"""Verify the first drawn weapons, audio and input on both sides of the promotion."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coldframe_ladder
import playagain_check as suite
import shiftfire_effects
import shiftfire_return
import shiftfire_sound
import shiftfire_sizes
import shiftfire_tabs
import shiftfire_touch
import stillaim_check as previous

ROOT = previous.ROOT.parent / 'shiftfire'
REV = '18f2386180efb2162e8519261a903601b53b5c11'
BASE = '9502132555b34407b1cc0b4e875e973cfcf1f71b'
MODULES = ('client.js', 'game-audio.js', 'yard.css')


def read(name):
    return json.loads((ROOT / (name + '.json')).read_bytes())


def promotions(stage, receipt, *, read=read, root=ROOT):
    sounds = shiftfire_sound.verify(read('burst-' + stage), receipt, stage == 'prior')
    print(stage, 'two shots delivered together', sounds)
    sizes = shiftfire_sizes.verify(read('size-' + stage), receipt)
    expected = 6 if stage == 'prior' else 0
    assert sizes == dict(canvas=expected, buttons=expected)
    print(stage, '14 viewport trials', sizes)
    tests = {'normal': coldframe_ladder, 'effects': shiftfire_effects, 'desktop': shiftfire_tabs,
             'fingers': shiftfire_touch, 'returns': shiftfire_return}
    for label, test in tests.items():
        folder = label + '/' + stage
        record = read(folder + '/summary')
        assert record['commit'] == receipt['commit'] and record['world'] == 'depot'
        assert record['archiveSha256'] == receipt['sha256']
        assert record['serverSha256'] == receipt['serverSha256']
        key = 'worldRevision' if label == 'normal' else 'revision'
        assert record[key] == receipt['worlds']['depot']
        if label != 'normal':
            assert record['inventorySha256'] == receipt['inventorySha256']
        if label in ('effects', 'desktop'):
            assert record['reference'] is (stage == 'prior')
        result = test.verify(record, root / folder)
        if label == 'returns':
            assert (result['framesWithChangedSurface'] > 0) == (stage == 'prior')
        if label == 'desktop':
            assert result['lateCues'] == (6 if stage == 'prior' else 0)
        if label == 'effects':
            assert result['canvasJumps'] == (4 if stage == 'prior' else 0)
        print(folder, result)


def check(port=None):
    release, old = read('release'), previous.read('release')
    assert release['previousCommit'] == BASE and release['serverChanges'] == {}
    pins = release['changedFiles']
    assert pins.keys() == old['changedFiles'].keys() and len(pins) == 67
    assert {k for k in pins if pins[k] != old['changedFiles'][k]} == set(MODULES)
    player, internal = read('player'), read('internal-server')
    assert release['worlds'] == old['worlds'] == player['worlds']
    suite.client.check_client(port, release)
    promotions('prior', previous.read('player'))
    promotions('current', player)
    previous.controls(player, pins, read=read, root=ROOT)
    suite.gameplay(player, internal, read=read, root=ROOT, previous=previous, revision=REV, modules=MODULES)
    print('Verified Gun Game promotions, delayed sound, both control schemes and both packages.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int)
    args = parser.parse_args()
    if not __debug__ or args.port is not None and not 0 < args.port < 65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
