"""Check both verified packages, room motion, reconnect timing and session lifetime."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anchor_rollback
import beacon_rebuild
import cornerrun_check as prior
from harborseal_check import multiplayer
from lastseat_verify import check_room
import relaykeys_check as suite
import focusreturn_modes
import respite_narrow
from tumbler_check import verify_audio
import respite_expiry
import tickorder_camera as camera
import tickorder_check as order

ROOT = prior.ROOT.parent / 'seatclock'
REV = '9f1d82a454b648251b96ea2e7db55ac49f8ce3ed'
BASE = 'a1f426ee5753702deb5fd20faf330a976b991378'
RUNS = ('leave1', 'hold1', 'hold2', 'leave2')


def read(name):
    return json.loads((ROOT / (name + '.json')).read_bytes())


def inline(data):
    return json.dumps(data, separators=(',', ':'))


def digest(rows):
    return sha256(inline(rows).encode()).hexdigest()


def authority(d, player):
    assert d['server'] == player['serverSha256']
    assert d['stores'] == 3 and d['bindings'] == 23
    assert d['staleCommandDenied'] and d['heldCommandDenied'] and d['retryWithinSweep']
    assert d['explicitLogoutBindings'] == 2 and d['validCommands'] == 4
    assert d['failedCallbacks'] == 3 and d['failedStoreBindings'] == 2
    assert [(r['label'], r['sweep'], r['active'], r['held'], r['revoked']) for r in d['stages']] == [
        ('joined', False, 13, 10, 0), ('valid', True, 13, 10, 0),
        ('command', False, 12, 10, 1), ('heldCommand', True, 12, 9, 2),
        ('logout', False, 11, 8, 4), ('removedExpiredAndRevoked', True, 8, 6, 9),
        ('isolatedFailure', True, 5, 4, 14), ('otherStoreExpired', True, 4, 3, 16),
        ('repeat', True, 4, 3, 16)]


def sessions(stage, player):
    data = read(stage + '/authority')
    authority(data, player)
    assert data == dict(read('prior/authority'), server=player['serverSha256'])
    assert read(stage + '/outbox') == dict(order.read('outbox'), server=player['serverSha256'],
                                            inventory=player['inventorySha256'])
    profiles = read(stage + '/sessions')
    assert len(profiles) == 3
    for row in profiles:
        order.session_profile(row, player)
    # Take the median of all 33 direct calls at each population.
    return [median(t for p in profiles for t in p['rows'][j]['microseconds']) for j in (3, 4, 5)]


def views(stage, player):
    d = read(stage + '/summary')
    assert d['commit'] == player['commit'] and d['revision'] == player['worlds']['yerevan']
    assert d['inventorySha256'] == player['inventorySha256']
    assert d['archiveSha256'] == player['sha256'] and d['serverSha256'] == player['serverSha256']
    results = camera.verify(d, ROOT / stage)
    assert results['changes'] == 43 and results['images'] == 5
    print(stage, 'Chrome', results)
    return {key: value[1:3] for key, value in d['actor']['views'].items()}


def intervals(data):
    rows = data['rows']
    gaps = [b[0] - a[0] for r in rows for a, b in zip(r['frames'], r['frames'][1:])]
    assert sum(t['contacts'] for t in data['totals'].values()) == len(rows) == 16
    return dict(count=len(gaps), slow=sum(g >= 100 for g in gaps), peak=max(gaps),
                realigned=sum(len(r['coincident']) for r in rows))


def stage_data(stage):
    return dict(sweep=sessions(stage, (prior.read if stage == 'prior' else read)('player')),
                runs=[intervals(read(stage + '/' + name)) for name in RUNS],
                views=views(stage, (prior.read if stage == 'prior' else read)('player')))


def builds(refs, *, read=read, root=ROOT, revision=REV, checkpoint='seatclock', previous=prior,
           changed_modules=()):
    player = refs['player']
    assert player['checkpoint'] == checkpoint and player['commit'] == revision
    beacon_rebuild.verify(read('reproduced'), refs)
    anchor_rollback.verify(read('recovery'), (previous.ROOT.name, checkpoint))
    comparison = read('comparison')
    outputs = read('pair')
    for key, data in refs.items():
        changed = ['PrismYard.Server.dll', 'PrismYard.Server.staticwebassets.endpoints.json', 'SHA256SUMS']
        if key == 'player':
            changed.append('README.txt')
        web_files = ['wwwroot/' + module + suffix for module in changed_modules for suffix in ('', '.br', '.gz')]
        changed.extend(web_files)
        assert comparison[key] == dict(before=previous.read(key)['sha256'], after=data['sha256'],
                                       changed=sorted(changed),
                                       identicalWebFiles=data['servedAssets'] + 2 * data['compressedPairs'] - len(web_files))
        assert outputs[key] == dict(commit=revision, archive=data['sha256'], inventory=data['inventorySha256'],
                                    server=data['serverSha256'], files=data['files'],
                                    output=sha256((root/'native.json').read_text('utf8').encode()).hexdigest())
    for name in ('native', 'lives'):
        assert read(name) == dict(previous.read(name), serverSha256=player['serverSha256'])
    assert suite.world_results(read('worlds'), player) == suite.world_results(previous.read('worlds'), previous.read('player'))
    assert read('movement') == dict(server=player['serverSha256'], comparedWith=previous.REV,
                                    trajectories=7680, corners=80, starts=prior.read('starts')['sha256'],
                                    contacts=digest(prior.read('current/bench')['contacts']))
    multiplayer(refs['internal-server'], checkpoint=checkpoint, reader=read)


def simultaneous(*, read=read):
    for label, key in [('player', 'player'), ('server', 'internal-server')]:
        receipt = read(key)
        result = read('two' + label)
        assert result['archive'] == receipt['sha256'] and result['assembly'] == receipt['serverSha256']
        assert result['installationUnchanged'] and result['profiles'] == 36
        for room, world in zip(result['rooms'], ('yerevan', 'tokyo'), strict=True):
            check_room(room, world, receipt)
        print(label, 'two concurrent 8v8 rooms, 32 returns, four replacements and four fresh late seats')


def browser(player, *, read=read, root=ROOT):
    client = read('release')['changedFiles']['client.js']
    for mode in focusreturn_modes.MODES:
        folder = root / 'modes' / mode
        data = read('modes/' + mode + '/summary')
        assert data['mode'] == mode
        assert focusreturn_modes.verify(data, folder, player, client, False) == 0
    sound = read('audio/summary')
    assert sound['commit'] == player['commit'] and sound['archiveSha256'] == player['sha256']
    assert sound['sound'] == [65, False, False, False] and sound['reference'] is False
    verify_audio(sound)
    images = {key: value for r in sound['rows'] for key, value in r['images'].items()}
    assert set(images) == {'profile-0.png', 'profile-1.png', 'cyan-return.png', 'amber-return.png'}
    for name, stamp in images.items():
        assert sha256((root/'audio'/name).read_bytes()).hexdigest() == stamp
    narrow = read('narrow/summary')
    assert narrow['commit'] == player['commit'] and narrow['archiveSha256'] == player['sha256']
    assert narrow['worldRevision'] == player['worlds']['depot']
    print('Five modes, saved sound and narrow return', respite_narrow.verify(narrow, root/'narrow'))


def check(port=None):
    # The previous client and all world revisions were preserved. Recheck
    # that baseline, including its HTTP hashes when a port is supplied.
    order.check(port)
    release = read('release')
    assert release['previousCommit'] == BASE
    assert release['serverChanges'] == {
        name: sha256((prior.WEB.parent / name).read_bytes()).hexdigest()
        for name in ('Identity/PlayerIdentity.cs', 'RoomDirectory.cs')}
    assert release['changedFiles'] == prior.read('release')['changedFiles']
    assert release['worlds'] == prior.read('release')['worlds'] == read('player')['worlds']
    player, internal = read('player'), read('internal-server')
    builds({'player': player, 'internal-server': internal})
    browser(player)
    simultaneous()
    expiry = read('expiry')
    assert expiry['commit'] == REV and expiry['archiveSha256'] == player['sha256']
    assert expiry['worldRevision'] == player['worlds']['harbor'] and expiry['serverSha256'] == player['serverSha256']
    print('Real-time return expiry', respite_expiry.verify(expiry, ROOT))
    for n in range(1, 4):
        order.ordered(f'orders-{n}', internal, checkpoint='seatclock', reader=read)
    for stage, server, name in [('prior', prior.read('internal-server'), 'cornerrun'),
                                 ('current', internal, 'seatclock')]:
        for run in RUNS:
            order.corners(run, server, checkpoint=name, reader=lambda key: read(stage + '/' + key))
    results = {stage: stage_data(stage) for stage in ('prior', 'current')}
    earlier, current = results['prior'], results['current']
    assert all(b < a for a, b in zip(earlier['sweep'], current['sweep']))
    assert 'const samples = ' + inline(results) + ';' in (ROOT/'index.html').read_text('utf8')
    print('Median session sweep in microseconds at 0, 80, 160 holds', earlier['sweep'], 'to', current['sweep'])


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int)
    args = parser.parse_args()
    if not __debug__ or args.port is not None and not 0 < args.port < 65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
