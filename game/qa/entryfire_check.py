"""Verify first-hand rendering, MP5-SD art and ordered room entry in the local build."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import drawclock_check as previous
import entryfire_order
import entryfire_pending
import entryfire_start
import entryfire_touch
import firstdraw_check as opening_checks
import glassrun_brake as brake
import glassrun_check as scope_checks
import lockstep_check as reload_checks
import lockstep_inputs
import marchline_check as handling_checks
import mixedfire_art as art
import mixedfire_check as mixed
import playagain_check as suite

ROOT = previous.ROOT.parent / 'entryfire'
REV = '07f96022763a20d69c7c50718adfe0cff4a9165f'
BASE = 'c30a620c54204f07d4958f0b967e6c9800900656'
MODULES = ('assets/arda/devices/bases/mp5-sd.js', 'loadout-view.js')


def read(name):
    return json.loads((ROOT / (name + '.json')).read_bytes())


def entry(stage, receipt, pins, *, read=read, root=ROOT):
    path = 'entry/' + stage + '/'
    mp5 = read(path + 'art/summary')
    assert mp5['model'] == pins[MODULES[0]]
    print(stage, 'MP5-SD', art.verify(mp5, root / path / 'art', receipt, slot=24,
                                     weapon='mp5-sd', magazine=70 if stage == 'prior' else 98))
    print(stage, 'pending', entryfire_pending.verify(read(path + 'pending'), receipt, stage == 'prior'))
    for name, test in [('order', entryfire_order), ('start', entryfire_start), ('touch', entryfire_touch)]:
        folder = path + name
        data = read(folder + '/summary')
        assert data['revision'] == receipt['worlds'][data['world']]
        assert data['archiveSha256'] == receipt['sha256']
        for field in ('commit', 'inventorySha256', 'serverSha256'):
            assert data[field] == receipt[field]
        print(stage, name, test.verify(data, root / folder))
    return mp5


def compare(prior, current):
    assert prior['model'] != current['model']
    for old, new in zip(prior['looks'], current['looks'], strict=True):
        for key in ('id', 'name', 'index', 'grip', 'tip'):
            assert old[key] == new[key]
        assert old['side'] != new['side'] and new['faces'] - old['faces'] == 252
        for a, b in zip(old['hands'], new['hands'], strict=True):
            assert a['tip'] == b['tip'] and a['actual'] != b['actual']


def compare_touch():
    before = read('entry/prior/touch/summary')['rows']
    after = read('entry/current/touch/summary')['rows']
    for old, new in zip(before, after, strict=True):
        assert old['team'] == new['team']
        for a, b in zip(old['actor']['surfaces'], new['actor']['surfaces'], strict=True):
            assert a['slot'] == b['slot'] and a['scale'] == b['scale'] == 512
            assert (a['actual'] != b['actual']) == (a['slot'] == 24)


def gallery_data():
    names = [r['name'] for r in read('entry/current/art/summary')['looks']]
    pending, maps = [], []
    for stage in ('prior', 'current'):
        pending.append([round(r['elapsed'], 2) for r in read(f'entry/{stage}/pending')['rows']
                        if r['scenario'] in ('wait', 'return')])
    for stage in ('prior', 'current', 'quiet'):
        rows = read(f'entry/{stage}/start/summary')['rows']
        metrics = {}
        for r in rows:
            m = r['marks']
            metrics[r['mode'] + '-' + r['team']] = [
                round((m[b]-m[a])/1000, 1) for a, b in (
                    ('join', 'mapReady'), ('lighting', 'renderer'), ('key1', 'visible1'),
                    ('select', 'ready27'), ('key2', 'visible2'))]
        maps.append(metrics)
    return [json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in (names, pending, maps)]


def verify_short_stop(receipt):
    # Preserve the first failed run. The normal strict test must still reject
    # the missing contact. The independent repeat is evaluated by scope().
    data = read('brake-loaded')
    assert data['checkpoint'] == ROOT.name and len(data['rows']) == 18
    try:
        brake.verify(data, receipt)
    except AssertionError as error:
        issue = error.args[0]
        assert issue[:2] == ('normal', 'required wall contact missing')
        assert issue[2] == data['rows'][3]['measurement']
    else:
        raise AssertionError('Expected the recorded short stop')
    for index, row in enumerate(data['rows']):
        if index != 3:
            brake.check_row(row, receipt['worlds']['melbourne'])
    row = data['rows'][3]
    m = brake.measure(row)
    assert m == row['measurement'] and m['gapUm'] == 188875
    assert m['freeHoldEstimateUs'] < brake.THRESHOLD * 1e6 < m['sentHoldUs']
    lo, hi = m['startWindowMs']
    left, right = m['stopWindowMs']
    assert left-hi <= m['freeHoldEstimateUs']/1000 <= right-lo
    assert all(f[5] < brake.WALL_Z and not f[6] for f in row['frames'])


def verify_repeat(receipt):
    for name, run in [('order', entryfire_order), ('start', entryfire_start)]:
        folder = ROOT / 'entry' / 'quiet' / name
        data = read('entry/quiet/' + name + '/summary')
        assert data['archiveSha256'] == receipt['sha256']
        assert data['revision'] == receipt['worlds'][data['world']]
        for field in ('commit', 'inventorySha256', 'serverSha256'):
            assert data[field] == receipt[field]
        run.verify(data, folder)
        if name == 'start':
            assert all('setScene' in row['marks'] for row in data['rows'])


def verify_profiles():
    for stage, receipt in [('prior', previous.read('player')), ('current', read('player'))]:
        path = f'entry/{stage}/profile'
        data = read(path + '/summary')
        assert data['archiveSha256'] == receipt['sha256']
        assert data['revision'] == receipt['worlds']['yerevan']
        for key in ('commit', 'inventorySha256', 'serverSha256'):
            assert data[key] == receipt[key]
        entryfire_start.verify(data, ROOT / path)
        assert all('setScene' in row['marks'] for row in data['rows'])


def check(port=None):
    release, old = read('release'), previous.read('release')
    assert release['previousCommit'] == BASE and release['serverChanges'] == {}
    pins = release['changedFiles']
    assert pins.keys() == old['changedFiles'].keys() and len(pins) == 67
    assert {k for k in pins if pins[k] != old['changedFiles'][k]} == set(MODULES)
    player, internal = read('player'), read('internal-server')
    assert release['worlds'] == old['worlds'] == player['worlds']
    suite.client.check_client(port, release)
    verify_short_stop(internal)
    verify_profiles()
    verify_repeat(player)
    prior = entry('prior', previous.read('player'), old['changedFiles'])
    current = entry('current', player, pins)
    compare(prior, current)
    compare_touch()
    names, pending, maps = gallery_data()
    assert f'const names={names}, pending={pending}, maps={maps};' in (ROOT / 'index.html').read_text('utf8')
    print('Gesture and edge checks', lockstep_inputs.verify(read('actions'), player,
                                                           include_famas=True, include_galil=True, include_mp5=True))
    galil = previous.timing('current', player, pins, root=ROOT, read=read)
    assert galil['looks'] == previous.read('timing/current/art/summary')['looks']
    famas = opening_checks.opening('current', player, pins, root=ROOT, read=read)
    assert famas['looks'] == previous.read('opening/current/art/summary')['looks']
    awp = scope_checks.scope('current', player, internal, pins, read=read, root=ROOT)
    assert awp['looks'] == previous.read('scope/current/art/summary')['looks']
    aug = reload_checks.reloading('current', player, pins, awp, read=read, root=ROOT,
                                      famas=famas, galil=galil, mp5=current)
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
    print('Verified the MP5-SD, pending entry renders, startup and first shots and both local packages.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int)
    args = parser.parse_args()
    if not __debug__ or args.port is not None and not 0 < args.port < 65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
