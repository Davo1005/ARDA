"""Verify the UMP-45, static lighting and current multiplayer evidence."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import drawclock_check as clock_checks
import entryfire_check as previous
import lightpass_start
import lightpass_brake
import lightpass_mesh
import lightpass_touch
import firstdraw_check as opening_checks
import glassrun_brake
import glassrun_check as scope_checks
import lockstep_check as reload_checks
import lockstep_inputs
import marchline_check as handling_checks
import mixedfire_art as art
import mixedfire_check as mixed
import playagain_check as suite

ROOT = previous.ROOT.parent / 'lightpass'
REV = '16d06c8c4d63620dbd191f007eea4e48d88cd9d4'
BASE = 'b3b6d3b17b3c5e3efec280041a280524efc8e372'
MODULES = ('assets/arda/devices/bases/ump-45.js', 'depot-renderer.js', 'world-surfaces.js')


def read(name):
    return json.loads((ROOT / (name + '.json')).read_bytes())


def capture_check(test, path, receipt, *, root=ROOT, read=read):
    data = read(path + '/summary')
    assert data['revision'] == receipt['worlds'][data['world']]
    assert data['archiveSha256'] == receipt['sha256']
    for field in ('commit', 'inventorySha256', 'serverSha256'):
        assert data[field] == receipt[field]
    print(path, test.verify(data, root / path))
    return data


def visuals(stage, receipt, pins, *, read=read, root=ROOT):
    path = 'light/' + stage + '/'
    ump = read(path + 'art/summary')
    assert ump['model'] == pins[MODULES[0]]
    print(stage, 'UMP-45', art.verify(ump, root / path / 'art', receipt, slot=26,
                                     weapon='ump-45', magazine=50 if stage == 'prior' else 112))
    for name, test in [('start', lightpass_start), ('brake', lightpass_brake), ('touch', lightpass_touch)]:
        data = capture_check(test, path + name, receipt, root=root, read=read)
        if name=='start':
            assert data['moduleSha256']==pins[MODULES[1]]
    return ump


def compare(prior, current):
    assert prior['model'] != current['model']
    for old, new in zip(prior['looks'], current['looks'], strict=True):
        for key in ('id', 'name', 'index', 'grip', 'tip'):
            assert old[key] == new[key]
        assert old['side'] != new['side'] and new['faces'] - old['faces'] == 393
        for a, b in zip(old['hands'], new['hands'], strict=True):
            assert a['tip'] == b['tip'] and a['actual'] != b['actual']


def check_loaded_brake(receipt):
    # This first attempt missed an exact boundary sample. Retain the full
    # failing evidence independently of the mandatory strict second run.
    raw = (ROOT / 'brake-loaded.json').read_bytes()
    assert sha256(raw).hexdigest() == 'b5196000821b9905db92788bc465eecddcafc66e6b0c1c9ab65809ea0adfcb59'
    data = json.loads(raw)
    assert data['archiveSha256'] == receipt['sha256'] and data['commit'] == receipt['commit']
    assert data['revision'] == receipt['worlds']['melbourne']
    for n, row in enumerate(data['rows']):
        if n != 11:
            glassrun_brake.check_row(row, data['revision'])
            continue
        try:
            glassrun_brake.check_row(row, data['revision'])
        except AssertionError:
            pass
        else:
            raise AssertionError('The first capture missed the exact wall coordinate')
        a,b = row['frames'][5:7]
        assert b[0] - a[0] == 92 and not a[6] and b[6] == 1
        assert b[4] == 7335483 and b[5] == glassrun_brake.WALL_Z + 377
        assert all(not (7350000 < f[4] < 9400000 and glassrun_brake.WALL_Z < f[5] < -21315000)
                   for f in row['frames'])


def verify_rendering(old, player, pins):
    baseline = {**old['changedFiles'], MODULES[2]:lightpass_mesh.PRIOR_SURFACES}
    print('Triangle buffers', lightpass_mesh.verify(read('mesh'), previous.read('player'), player, [baseline, pins]))
    quiet = capture_check(lightpass_start, 'light/quiet/start', player)
    assert quiet['moduleSha256'] == pins[MODULES[1]]
    profile = [read(f'light/{s}/start/summary') for s in ('prior','current')] + [quiet]
    assert profile[1]['replay']['rays'] == quiet['replay']['rays'] < profile[0]['replay']['rays']
    assert profile[0]['replay']['capture'] == profile[1]['replay']['capture'] == quiet['replay']['capture']
    old_touch, new_touch = [read(f'light/{s}/touch/summary')['rows'] for s in ('prior','current')]
    for a,b in zip(old_touch,new_touch,strict=True):
        assert a['team'] == b['team']
        assert a['actor']['hands'][0][2] != b['actor']['hands'][0][2]


def gallery_data():
    names = [r['name'] for r in read('light/current/art/summary')['looks']]
    timings = []
    for r in read('mesh')['rows']:
        timings.append([r['world'], *[round(sum(t)/2000, 2) for t in r['times']]])
    maps = []
    for stage in ('prior', 'current', 'quiet'):
        rows = read(f'light/{stage}/start/summary')['rows']
        metrics = {}
        for r in rows:
            m, light = r['marks'], r['light']['marks']
            values = [(m['mapReady']-m['join'])/1000]
            values.extend((light[b]-light[a])/1000 for a,b in
                          [('scene','geometryEnd'),('cameraStart','cameraEnd'),('normalsBound','bake')])
            values.append((m['visible1']-m['key1'])/1000)
            metrics[r['mode'] + '-' + r['team']] = [round(x,1) for x in values]
        maps.append(metrics)
    return [json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in (names, timings, maps)]


def check(port=None):
    release, old = read('release'), previous.read('release')
    assert release['previousCommit'] == BASE and release['serverChanges'] == {}
    pins = release['changedFiles']
    assert set(pins) == set(old['changedFiles']) | {MODULES[2]} and len(pins)==68
    assert {k for k in pins if pins[k] != old['changedFiles'].get(k)} == set(MODULES)
    player, internal = read('player'), read('internal-server')
    assert release['worlds'] == player['worlds'] == internal['worlds']
    suite.client.check_client(port, release)
    prior = visuals('prior', previous.read('player'), old['changedFiles'])
    current = visuals('current', player, pins)
    compare(prior, current)
    check_loaded_brake(player)
    verify_rendering(old,player,pins)
    names, timings, maps = gallery_data()
    assert f'const names={names}, timings={timings}, maps={maps};' in (ROOT / 'index.html').read_text('utf8')
    print('Gesture and edge checks', lockstep_inputs.verify(read('actions'), player, include_famas=True,
                                                           include_galil=True, include_mp5=True, include_ump=True))
    mp5 = previous.entry('current', player, pins, root=ROOT, read=read)
    assert mp5['looks'] == previous.read('entry/current/art/summary')['looks']
    galil = clock_checks.timing('current', player, pins, root=ROOT, read=read)
    assert galil['looks'] == previous.read('timing/current/art/summary')['looks']
    famas = opening_checks.opening('current', player, pins, root=ROOT, read=read)
    assert famas['looks'] == previous.read('opening/current/art/summary')['looks']
    awp = scope_checks.scope('current', player, internal, pins, read=read, root=ROOT)
    assert awp['looks'] == previous.read('scope/current/art/summary')['looks']
    aug = reload_checks.reloading('current', player, pins, awp, read=read, root=ROOT,
                                      famas=famas, galil=galil, mp5=mp5, ump=current)
    assert aug['looks'] == previous.read('reload/current/art/summary')['looks']
    m4 = handling_checks.handling('current', player, pins, read=read, root=ROOT)
    assert m4['looks'] == previous.read('carbine/current/summary')['looks']
    ak = mixed.effects('current', player, pins, read=read, root=ROOT)
    assert ak['looks'] == previous.read('art/current/summary')['looks']
    assert all(r['motion']['boundary'] == [[229.75, 8], [230, 0], [230.25, 0]]
               for r in read('ending/current/motion/summary')['rows'])
    mixed.previous.endgames('current', player, read=read, root=ROOT)
    mixed.promotions.promotions('current', player, read=read, root=ROOT)
    mixed.controls.controls(player, pins, read=read, root=ROOT)
    suite.gameplay(player, internal, read=read, root=ROOT, previous=previous, revision=REV, modules=MODULES)
    suite.order.ordered('orders-repeat', internal, checkpoint=ROOT.name, reader=read)
    print('Verified the UMP-45, lighting on all 24 maps and both local packages.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int)
    args = parser.parse_args()
    if not __debug__ or args.port is not None and not 0 < args.port < 65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
