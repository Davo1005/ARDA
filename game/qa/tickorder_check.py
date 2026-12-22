"""Verify local ARDA outbox, WSS ordering and Chrome action captures."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cornerrun_check as prior
from cornerrun_wss import common_payload, verify as check_corners
from harborseal_check import multiplayer
from relaykeys_check import world_results
import tickorder_camera as camera
import tickorder_wss as wire

ROOT = prior.ROOT.parent / 'tickorder'


def read(name):
    return json.loads((ROOT / (name + '.json')).read_bytes())


def replay(pairs, actor=0):
    # Rebuild the equality classes without retaining coordinates or identities.
    def packet(stamp, label):
        return 0, stamp, 'round', [{'x': label}]

    current, future = zip(*[(packet(*a), packet(*b)) for a, b in pairs])
    state, ids = common_payload(current, future, actor)
    return state, ids, sum(row[1:] != state for row in current)


def reject(pairs):
    try:
        replay(pairs)
    except AssertionError:
        return
    raise AssertionError('Accepted missing, ambiguous or regressive state')


def native(player):
    data = read('outbox')
    assert data['server'] == player['serverSha256'] and data['inventory'] == player['inventorySha256']
    assert data['capacity'] == 32 and data['maxDepth'] == 7
    assert data['boundary'] == dict(sealedPrefix=32, replaceAtCapacity=True, orderedOverflowCloses=True)
    groups = data['groups']
    assert set(groups) == {f'{n}-{events}-{kind}' for n in (2, 3, 4) for events in ('ticks', 'events')
                           for kind in ('distinct', 'repeated')}
    counts = {key: sum(row[key] for row in groups.values()) for key in next(iter(groups.values()))}
    assert counts == dict(scripts=1476, streams=16580, orderedDelivered=36912, replaced=30786,
                          pairs=249960, failures=43724, ambiguous=10972, unresolved=32976)
    examples = data['examples']
    assert set(examples) == {'ambiguous', 'deeper', 'repeated', 'ordered', 'disjoint'}
    for name, example in examples.items():
        source = example['source']
        assert len(source) == len(example['script'])
        for key in ('actor', 'peer'):
            indices = example[key + 'Indices']
            assert indices == sorted(set(indices))
            assert [source[i] for i in indices] == example[key]
            assert all(i in indices for i, op in enumerate(example['script']) if op in 'EeFR')
        pairs = [example[key][:2] for key in ('actor', 'peer')]
        if name == 'ambiguous':
            state, _, skipped = replay(pairs)
            assert state == (100, 'round', [{'x': 1}]) and skipped == 1
            assert replay(pairs[::-1], 1)[0] == state
        else:
            reject(pairs)
    a, b, later = [100, 1.0], [100, 1.00000001], [150, 2.0]
    reject([[a, b], [b, a]])  # two distinct common values
    reject([[a, later], [b, later]])  # rounding or switching stamps would hide this
    reject([[a, [99, 2]], [b, a]])
    reject([[a, [600, 2]], [b, a]])
    print('Controlled outbox cases', counts)


def corners(name, receipt, *, checkpoint='cornerrun', reader=read):
    data = reader(name)
    assert data['checkpoint'] == checkpoint
    totals = check_corners(data, receipt)
    if name.startswith(('hold', 'leave')):
        assert data['explicitLeave'] == name.startswith('leave')
    if name != 'original':
        for r in data['rows']:
            world, size, team, slot, weapon = r['course']
            assert len(r['pairs']) == len(r['coincident'])
            for pairs, skips in zip(r['pairs'], r['coincident']):
                assert len(pairs) == size * 2
                _, ids, skipped = replay(pairs, 2 * slot + int(team == 'amber'))
                assert ids == pairs and skipped == skips
    frames = sum(v['frames'] for v in totals.values())
    print(name, frames, 'matched frames, peak server gap', max(v['maxServerGapMs'] for v in totals.values()))


def ordered(name, receipt, *, checkpoint='cornerrun', reader=read):
    data = reader(name)
    stats = wire.verify(data, receipt, checkpoint=checkpoint)
    assert stats['seats'] == 104 and stats['deliveries'] == 1664 and stats['adjacentSameMs'] > 0
    print(name, stats)
    # Delete an equip on a single socket only. The remaining streams and
    # timestamp bins must never be enough to validate that room.
    row = data['rows'][0]
    stream = row['streams'][0]
    first = next(i for i, tag in enumerate(stream) if row['labels'][tag][1:3] != [0, 0])
    del stream[first]
    try:
        wire.verify(data, receipt, checkpoint=checkpoint)
    except AssertionError:
        return
    raise AssertionError('Missing ordered equip was accepted')


def session_profile(profile, player):
    assert profile['server'] == player['serverSha256'] and profile['window'] == 30
    assert profile['retainedPerRoom'] == 13
    rows = profile['rows']
    assert [(r['hold'], r['round']) for r in rows] == [(h, n) for h in (False, True) for n in (0, 5, 10)]
    for r in rows:
        assert r['active'] == 16 and r['held'] == (r['round'] * 16 if r['hold'] else 0)
        samples = r['microseconds']
        assert len(samples) == 11 and all(type(t) is int and t > 0 for t in samples)
    return [sorted(r['microseconds'])[5] for r in rows]


def check(port=None):
    prior.check(port)
    player, internal = prior.read('player'), prior.read('internal-server')
    assert world_results(read('worlds'), player) == world_results(prior.read('worlds'), player)
    multiplayer(internal, checkpoint='cornerrun', reader=read)
    native(player)
    profiles = read('sessions')
    assert len(profiles) == 3
    for profile in profiles:
        print('Median session sweep in microseconds', session_profile(profile, player))
    for name in ('original', 'updated', 'leave1', 'hold1', 'hold2', 'leave2'):
        corners(name, internal)
    for n in range(1, 4):
        ordered(f'orders-{n}', internal)
    data = read('camera/summary')
    assert data['commit'] == prior.REV and data['revision'] == player['worlds']['yerevan']
    assert data['serverSha256'] == player['serverSha256'] and data['archiveSha256'] == player['sha256']
    assert data['inventorySha256'] == player['inventorySha256']
    views = camera.verify(data, ROOT / 'camera')
    assert views['images'] == 5 and len(views['pairedStamps']) == 11
    actor = data['actor']
    changes = actor['changes']
    pairs = [[a, b] for a, b in zip(changes, changes[1:]) if a[0] == b[0]]
    frames = [[key, *actor['views'][key][1:3]] for key in ('before', 'knife', 'paired', 'loading', 'after')]
    page = (ROOT / 'index.html').read_text(encoding='utf8')
    for key, value in [('views', frames), ('pairs', pairs)]:
        assert f'const {key} = ' + json.dumps(value, separators=(',', ':')) + ';' in page
    print('Chrome', views)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int)
    args = parser.parse_args()
    if not __debug__ or args.port is not None and not 0 < args.port < 65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
