"""Recheck ARDA held movement, simultaneous seat claims and late commands offline."""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import product
import json
from math import hypot
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cornerrun_check as client
import respite_expiry
import returnrace_camera as camera
import returnrace_wss as wire
import seatclock_check as prior
import tickorder_check as order

ROOT = prior.ROOT.parent / 'returnrace'
REV = '32edc758cd87830683b1ec48c76b8e1e0e1cc826'
BASE = '613190e47eac7123ca4276af3e8ac77e96f4dd17'
SOURCES = ('GameRoom.Reconnect.cs', 'Player.cs', 'Worlds/MovementPhysics.cs')


def read(name):
    return json.loads((ROOT / (name + '.json')).read_bytes())


def native(data, player, reference):
    assert data['server'] == player['serverSha256'] and data['baseline'] == reference
    cases = {'sprint': 4000, 'jump': 4000, 'feedback': 4000, 'shortFeedback': 100,
             'nearExpiry': 29999, 'expired': 30000}
    assert [(r['team'], r['stance']) for r in data['rows']] == list(product(wire.TEAMS, cases))
    for r in data['rows']:
        case = r['stance']
        assert r['holdMs'] == cases[case] and r['returned'] == (r['holdMs'] < 30000)
        assert r['winners'] == r['declined'] == 1 and r['secondReturn'] and r['staleCommandsDenied'] == 4
        if reference:
            assert (r['driftMm'] > 0) == r['returned']
            assert (r['heldSpeedMmS'] > 0) == (case not in ('feedback', 'shortFeedback'))
        else:
            assert r['heldSpeedMmS'] == 0
            assert r['driftMm'] == (89 if case == 'shortFeedback' else 0)
            assert r['feedbackMilli'] == (714 if case == 'shortFeedback' else 0)
    assert [(r['team'], r['action'], r['fresh']) for r in data['samples']] == list(
        product(wire.TEAMS, ('input', 'pulse', 'jump'), (False, True)))
    for r in data['samples']:
        assert r['seenMs'] == (350 if r['fresh'] else 100) and r['returnMs'] == 350
        assert r['floorMs'] == (0 if reference else 350)
        assert r['applied'] == (reference or r['fresh'])
        assert r['pulses'] == int(r['applied'] and r['action'] == 'pulse')
        assert r['loaded'] == 12 - r['pulses']
        assert (r['heightMm'] > 0) == (r['applied'] and r['action'] == 'jump')
        assert (r['distanceMm'] > 0) == (r['applied'] and r['action'] != 'jump')


def stage(tag):
    reference = tag == 'prior'
    player, internal = [(prior.read if reference else read)(k) for k in ('player', 'internal-server')]
    native(read(tag + '/native'), player, reference)
    trial = read(tag + '/wss')
    assert trial['checkpoint'] == ('seatclock' if reference else 'returnrace')
    result = wire.verify(trial, internal)
    assert 0 < result['plainWinners'] < result['rooms']
    print(tag, 'local WSS', result)
    data = read(tag + '/summary')
    assert data['archiveSha256'] == player['sha256'] and data['commit'] == player['commit']
    assert data['serverSha256'] == player['serverSha256'] and data['inventorySha256'] == player['inventorySha256']
    assert data['revision'] == player['worlds']['harbor']
    traces = camera.verify(data, ROOT / tag)
    assert traces['baseline'] == reference
    print(tag, 'Chrome', traces)
    graph = []
    for row in data['rows']:
        trace = row['actor']['trace']
        start, x0, z0 = trace[0][:3]
        graph.append([[t - start, round(hypot(x - x0, z - z0) / 10, 1)] for t, x, z, *_ in trace])
    return graph


def check(port=None):
    release = read('release')
    assert release['previousCommit'] == BASE
    assert release['serverChanges'] == {
        name: sha256((client.WEB.parent / name).read_bytes()).hexdigest() for name in SOURCES}
    assert release['changedFiles'] == prior.read('release')['changedFiles'] and len(release['changedFiles']) == 67
    assert release['worlds'] == prior.read('release')['worlds'] == read('player')['worlds']
    client.check_client(port, release)
    player, internal = read('player'), read('internal-server')
    prior.builds({'player': player, 'internal-server': internal}, read=read, root=ROOT,
                 checkpoint='returnrace', revision=REV, previous=prior)
    prior.authority(read('authority'), player)
    assert read('outbox') == dict(prior.read('current/outbox'), server=player['serverSha256'],
                                  inventory=player['inventorySha256'])
    print('Session sweep', order.session_profile(read('profile'), player))
    prior.browser(player, read=read, root=ROOT)
    prior.simultaneous(read=read)
    expiry = read('expiry')
    assert expiry['commit'] == REV and expiry['archiveSha256'] == player['sha256']
    assert expiry['worldRevision'] == player['worlds']['harbor'] and expiry['serverSha256'] == player['serverSha256']
    print('Real-time seat expiry', respite_expiry.verify(expiry, ROOT))
    for n in range(1, 4):
        order.ordered(f'orders-{n}', internal, checkpoint='returnrace', reader=read)
    for run in prior.RUNS:
        order.corners(run, internal, checkpoint='returnrace', reader=read)
    series = [stage(label) for label in ('prior', 'current')]
    assert 'const distances = ' + prior.inline(series) + ';' in (ROOT/'index.html').read_text('utf8')
    print('Verified both teams, all 32 WSS races and 24 native seat races.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int)
    args = parser.parse_args()
    if not __debug__ or args.port is not None and not 0 < args.port < 65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
