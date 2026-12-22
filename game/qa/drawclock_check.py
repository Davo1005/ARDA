"""Verify the Galil AR, observer clocks and measured switches in the local build."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import drawclock_swap
import drawclock_tabs
import drawclock_touch
import firstdraw_check as previous
import glassrun_check as scope_checks
import lockstep_check as reload_checks
import lockstep_inputs
import marchline_check as handling_checks
import mixedfire_art as art
import mixedfire_check as mixed
import playagain_check as suite

ROOT = previous.ROOT.parent / 'drawclock'
REV = 'b795192420ac6d4b48e8f691b1d636451e4521ad'
BASE = '9397a658ca7ce9bf143e7fa0ae5de60c5bb10b31'
MODULES = ('assets/arda/devices/bases/galil-ar.js', 'client.js')


def read(name):
    return json.loads((ROOT / (name + '.json')).read_bytes())


def timing(stage, receipt, pins, *, root=ROOT, read=read):
    path = 'timing/' + stage + '/'
    galil = read(path + 'art/summary')
    assert galil['model'] == pins[MODULES[0]]
    print(stage, 'Galil AR', art.verify(galil, root / path / 'art', receipt, slot=30,
                                       weapon='galil-ar', magazine=124 if stage == 'prior' else 174))
    for name, test in [('swap', drawclock_swap), ('tabs', drawclock_tabs), ('touch', drawclock_touch)]:
        folder = path + name
        data = read(folder + '/summary')
        assert data['revision'] == receipt['worlds'][data['world']]
        assert data['archiveSha256'] == receipt['sha256']
        for field in ('commit', 'inventorySha256', 'serverSha256'):
            assert data[field] == receipt[field]
        print(stage, name, test.verify(data, root / folder))
    return galil


def compare(prior, current):
    assert prior['model'] != current['model']
    for old, new in zip(prior['looks'], current['looks'], strict=True):
        for key in ('id', 'name', 'index', 'grip', 'tip'):
            assert old[key] == new[key]
        assert old['side'] != new['side'] and new['faces'] - old['faces'] == 678
        for a, b in zip(old['hands'], new['hands'], strict=True):
            assert a['tip'] == b['tip'] and a['actual'] != b['actual']


def compare_touch():
    before = read('timing/prior/touch/summary')['rows']
    after = read('timing/current/touch/summary')['rows']
    for old, new in zip(before, after, strict=True):
        assert old['team'] == new['team']
        for a, b in zip(old['actor']['surfaces'], new['actor']['surfaces'], strict=True):
            assert a['slot'] == b['slot'] and a['scale'] == b['scale'] == 512
            assert (a['actual'] != b['actual']) == (a['slot'] == 30)
        # Keep the side-by-side fire comparison at the same moment after receipt.
        times = [row['actor']['photos']['fire-3'][3] for row in (old, new)]
        assert abs(times[0] - times[1]) <= 5


def phase_means(bursts, rate, mode, repeat):
    samples = [b['durationsUs'] for b in bursts if b['cpu'] == rate
               and b['mode'] == mode and b['repeat'] is repeat]
    assert len(samples) == 2
    phases = ('clickToSend', 'sendToReceipt', 'receiptToPaint')
    for row in samples:
        for i in range(4):
            assert sum(row[k][i] for k in phases) == row['clickToPaint'][i]
    return [[sum(row[key][i] for row in samples) / 2000 for key in phases] for i in range(4)]


def gallery_data():
    names = [r['name'] for r in read('timing/current/art/summary')['looks']]
    ages = [[r['observer']['clock']['peer'][0][7] for r in read(f'timing/{stage}/tabs/summary')['rows']]
            for stage in ('prior', 'current')]
    bursts = read('timing/current/swap/summary')['timing']['bursts']
    times = [[[phase_means(bursts, rate, mode, repeat) for repeat in (False, True)]
              for mode in ('prepared', 'fallback')] for rate in (1, 2)]
    return [json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in (names, times, ages)]


def check(port=None):
    release, old = read('release'), previous.read('release')
    assert release['previousCommit'] == BASE and release['serverChanges'] == {}
    pins = release['changedFiles']
    assert pins.keys() == old['changedFiles'].keys() and len(pins) == 67
    assert {k for k in pins if pins[k] != old['changedFiles'][k]} == set(MODULES)
    player, internal = read('player'), read('internal-server')
    assert release['worlds'] == old['worlds'] == player['worlds']
    suite.client.check_client(port, release)
    prior = timing('prior', previous.read('player'), old['changedFiles'])
    current = timing('current', player, pins)
    compare(prior, current)
    compare_touch()
    names, times, ages = gallery_data()
    assert f'const names={names}, times={times}, ages={ages};' in (ROOT / 'index.html').read_text('utf8')
    print('Gesture and edge checks', lockstep_inputs.verify(read('actions'), player,
                                                           include_famas=True, include_galil=True))
    famas = previous.opening('current', player, pins, root=ROOT, read=read)
    assert famas['looks'] == previous.read('opening/current/art/summary')['looks']
    awp = scope_checks.scope('current', player, internal, pins, read=read, root=ROOT)
    assert awp['looks'] == previous.read('scope/current/art/summary')['looks']
    aug = reload_checks.reloading('current', player, pins, awp, read=read, root=ROOT,
                                      famas=famas, galil=current)
    assert aug['looks'] == previous.read('reload/current/art/summary')['looks']
    m4 = handling_checks.handling('current', player, pins, read=read, root=ROOT)
    assert m4['looks'] == previous.read('carbine/current/summary')['looks']
    ak = mixed.effects('current', player, pins, read=read, root=ROOT)
    assert ak['looks'] == previous.read('art/current/summary')['looks']
    mixed.previous.endgames('current', player, read=read, root=ROOT)
    mixed.promotions.promotions('current', player, read=read, root=ROOT)
    mixed.controls.controls(player, pins, read=read, root=ROOT)
    suite.gameplay(player, internal, read=read, root=ROOT, previous=previous, revision=REV, modules=MODULES)
    suite.order.ordered('orders-repeat', internal, checkpoint=ROOT.name, reader=read)
    print('Verified the Galil AR, observer clocks, timed swaps and both local packages.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int)
    args = parser.parse_args()
    if not __debug__ or args.port is not None and not 0 < args.port < 65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
