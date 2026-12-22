"""Verify both browser outcomes and the local player and private server evidence."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cornerrun_check as client
import playagain_panels as panels
import playagain_tabs as tabs
import playagain_retry
import respite_expiry
import returnrace_check as prior
import returnrace_camera as camera
import returnrace_wss as wire
import seatclock_check as shared
import tickorder_check as order

ROOT = prior.ROOT.parent / 'playagain'
REV = 'bd8c0217bf86e47079250cd8684011d692fb70c2'
BASE = 'f288fafd3ef8f3daf9777c2c4cfbfa804312d9bc'
MODULES = ('client.js', 'game-reconnect.js')


def read(name):
    return json.loads((ROOT / (name + '.json')).read_bytes())


def controller(stage, pins, reference, *, read=read):
    record = read(stage + '/messages')
    assert record['reference'] is reference
    assert record['html'] == pins['index.html']
    assert record['controller'] == pins['game-reconnect.js'] and record['client'] == pins['client.js']
    assert record['labels'] == ['Check access and join', 'Create room', 'Play']
    assert record['retry'] == 'Return to game'
    action = 'Join room' if reference else 'Play'
    assert record['fallback'] == [action, action]
    assert record['controls'] == ['single-flight', 'retry', 'cancel', 'late-failure', 'welcome',
        'hand', 'network', 'storage-blocked', 'connected-denial', 'leave', 'ban-priority',
        'invalid-storage', 'clear-on-leave', 'disconnect-before-open', 'disconnect-before-rejection']
    cases = ['expired', 'conflict', 'proof', 'competing', 'full', 'verified', 'occupied',
             'denied', 'identity', 'policy', 'ban']
    assert [r['name'] for r in record['rows']] == cases
    for i, row in enumerate(record['rows']):
        assert row['offer'] == (i < 4)
        assert (action in row['text']) == row['offer']
        if not reference:
            assert 'Join room' not in row['text']
    return record['rows']


def browser(stage, receipt, pins, reference, *, read=read, root=ROOT):
    rows = controller(stage, pins, reference, read=read)
    report = read(stage + '/summary')
    assert report['reference'] is reference and report['client'] == pins['game-reconnect.js']
    assert report['archiveSha256'] == receipt['sha256'] and report['commit'] == receipt['commit']
    assert report['revision'] == receipt['worlds']['harbor']
    for name in ('inventorySha256', 'serverSha256'):
        assert report[name] == receipt[name]
    assert all(r['message'] == rows[3]['text'] for r in report['rows'])
    print(stage, 'duplicate tabs', tabs.verify(report, root / stage))
    focused = panels.verify(read(stage + '/panels'), receipt, reference, root / stage / 'panels')
    assert focused == (0 if reference else 6)
    print(stage, 'Play visible and focused in', focused, 'of six secondary panel cases')
    return rows


def check(port=None):
    release, old = read('release'), prior.read('release')
    assert release['previousCommit'] == BASE and release['serverChanges'] == {}
    pins = release['changedFiles']
    assert pins.keys() == old['changedFiles'].keys() and len(pins) == 67
    assert {k for k in pins if pins[k] != old['changedFiles'][k]} == set(MODULES)
    player, internal = read('player'), read('internal-server')
    assert release['worlds'] == old['worlds'] == player['worlds']
    client.check_client(port, release)
    previous = browser('prior', prior.read('player'), old['changedFiles'], True)
    current = browser('current', player, pins, False)
    assert previous[4:] == current[4:]
    print('Narrow touch retries', playagain_retry.verify(read('retry'), player))
    gameplay(player, internal, read=read, root=ROOT, previous=prior, revision=REV, modules=MODULES)
    print('Verified six Play recoveries, both admission orders, 16 full rooms and two stationary returns.')


def gameplay(player, internal, *, read, root, previous, revision, modules):
    checkpoint = root.name
    shared.builds({'player': player, 'internal-server': internal}, read=read, root=root,
                  checkpoint=checkpoint, revision=revision, previous=previous, changed_modules=modules)
    shared.authority(read('authority'), player)
    assert read('outbox') == dict(previous.read('outbox'), server=player['serverSha256'],
                                  inventory=player['inventorySha256'])
    print('Session sweep', order.session_profile(read('profile'), player))
    shared.browser(player, read=read, root=root)
    shared.simultaneous(read=read)
    expiry = read('expiry')
    assert expiry['commit'] == revision and expiry['archiveSha256'] == player['sha256']
    assert expiry['worldRevision'] == player['worlds']['harbor'] and expiry['serverSha256'] == player['serverSha256']
    print('Real-time seat expiry', respite_expiry.verify(expiry, root))
    for n in range(1, 4):
        order.ordered(f'orders-{n}', internal, checkpoint=checkpoint, reader=read)
    for run in shared.RUNS:
        order.corners(run, internal, checkpoint=checkpoint, reader=read)
    native = read('current/native')
    prior.native(native, player, False)
    assert native == dict(previous.read('current/native'), server=player['serverSha256'])
    replay = read('current/wss')
    assert replay['checkpoint'] == checkpoint
    results = wire.verify(replay, internal)
    assert 0 < results['plainWinners'] < results['rooms']
    print('Private WSS', results)
    frames = read('camera/summary')
    assert frames['commit'] == revision and frames['archiveSha256'] == player['sha256']
    assert frames['revision'] == player['worlds']['harbor']
    for name in ('inventorySha256', 'serverSha256'):
        assert frames[name] == player[name]
    measured = camera.verify(frames, root / 'camera')
    assert not measured['baseline'] and all(r['distanceMm'] == 0 for r in measured['drift'])



if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int)
    args = parser.parse_args()
    if not __debug__ or args.port is not None and not 0 < args.port < 65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
