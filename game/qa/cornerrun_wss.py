"""Replay cover contacts in full, private ARDA rooms on a single loopback host."""
from argparse import ArgumentParser
import asyncio
from contextlib import AsyncExitStack, asynccontextmanager
import json
from math import ceil, hypot
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import monotonic

QA = Path(__file__).resolve().parent
sys.path.insert(0, str(QA))
ROOT = QA.parent / 'verification/arda-worlds'
# Zero-based seat numbers. Melbourne Cyan 6 cannot exist in a five-seat team.
COURSES = [
    ('yerevan', 5, 'amber', 0, 35),
    ('melbourne', 8, 'cyan', 6, 35),
    ('yerevan', 8, 'amber', 0, 35),
    ('melbourne', 8, 'cyan', 6, 19),
]
SPAWNS = {'yerevan': [-4, 12, 2.72], 'melbourne': [8, -24, -.47]}
RESPONSES = ('brake', 'crouch', 'walk', 'continue')
COLUMNS = ['serverMs', 'actorGapUs', 'observerGapUs', 'latestGapUs', 'xMicrons',
           'zMicrons', 'contacts', 'sprint', 'crouch', 'matchedSeats', 'movingSeats']


def cpu_ms(server):
    stamp = server.cpu_times()
    return round(1000 * (stamp.user + stamp.system), 3)


@asynccontextmanager
async def connected(w, url, tls, cookies, world, size, code, observer, revision, *, leave=False):
    count = 2 * size
    async with AsyncExitStack() as stack:
        ids, sockets = [], []
        for seat in range(count):
            path = f'/ws/{code}?size={size}&gameMode=casual&world={world}&name=Dash{seat}'
            plain = seat == observer
            peer = await stack.enter_async_context(w.async_connect(
                'wss' + url[5:] + path, origin=url, ssl=tls, proxy=None,
                additional_headers={'Cookie': cookies[seat]}, compression=None if plain else 'deflate',
                close_timeout=2, open_timeout=15, max_queue=256))
            accepted = peer.response.headers.get('Sec-WebSocket-Extensions', '')
            assert ('permessage-deflate' in accepted) == (not plain)
            welcome = json.loads(await asyncio.wait_for(peer.recv(), 8))
            assert welcome['type'] == 'welcome' and welcome['room'] == code and not welcome['returned']
            assert welcome['mapRevision'] == revision and welcome['team'] == ('amber' if seat % 2 else 'cyan')
            ids.append(welcome['id'])
            sockets.append(peer)
        assert len(set(ids)) == count
        yield ids, sockets
        if leave:
            # Match the browser's explicit exit. With an empty reason the
            # server keeps a reconnect slot for a potential page reload.
            for peer in reversed(sockets):
                await peer.close(code=1000, reason='Left room.')
                sent = peer.protocol.close_sent
                assert sent.code == 1000 and sent.reason == 'Left room.'


def common_payload(packets, future, actor):
    """Select one distinct full state at this stamp, with one lookahead per seat."""
    first, second = packets[actor][1:], future[actor][1:]
    assert len(packets) == len(future)
    assert all(a[1:3] == first[:2] and b[2] == first[1] and 0 <= b[1]-a[1] < 500
               for a, b in zip(packets, future))
    # Two identical consecutive actor frames are one candidate value.
    # Keep the second copy queued if the first one was selected.
    candidates = (first,) if second == first else (first, second)
    shared = [v for v in candidates if v[0] == first[0] and all(
        a[1:] == v or b[1:] == v for a, b in zip(packets, future))]
    signatures = []

    def label(packet):
        state = packet[1:]
        if state not in signatures:
            signatures.append(state)
        return [packet[1], signatures.index(state)]

    pairs = [[label(a), label(b)] for a, b in zip(packets, future)]
    if len(shared) != 1:
        raise AssertionError(('Expected one common state at this millisecond', len(shared), pairs))
    return shared[0], pairs


async def room(w, url, tls, cookies, server, receipt, case, response, serial, *, leave=False):
    world, size, team, slot, weapon = case
    revision = receipt['worlds'][world]
    code = f'SPRINT-{serial}'
    actor = 2 * slot + int(team == 'amber')
    observer = actor ^ 1
    count = 2 * size
    async with connected(w, url, tls, cookies, world, size, code, observer, revision, leave=leave) as (ids, sockets):
        lookahead = {}
        coincident, pairs_by_stamp = [], []
        last_stamp = [None] * count
        origins = set()

        async def read(i):
            if i in lookahead:
                return lookahead.pop(i)
            while True:
                text = await sockets[i].recv()
                seen = monotonic()
                state = json.loads(text)
                assert state['type'] == 'state' and state['mapRevision'] == revision
                assert state['roomConfig']['world'] == world and state['roomConfig']['mode'] == 'casual'
                if state['phase'] == 'playing':
                    assert state['activeCount'] == count and not state['heldCount']
                    assert len(state['players']) == count and all(not p['isBot'] for p in state['players'])
                    players = {p['id']: p for p in state['players']}
                    roster = [players[k] for k in ids]
                    origins.add((state['roundId'], tuple(p['spawnSequence'] for p in roster)))
                    assert len(origins) == 1
                    stamp = state['inputTimeMs']
                    assert last_stamp[i] is None or 0 <= stamp - last_stamp[i] < 500
                    last_stamp[i] = stamp
                    return seen, stamp, state['roundId'], roster
                assert state['phase'] == 'waiting'

        unmatched = [0] * count

        async def align():
            # A busy outbox may replace an unsent periodic snapshot. Do not
            # compare two different instants or conceal gaps in the room clock.
            packets = await asyncio.gather(*(read(i) for i in range(count)))
            while True:
                newest = max(p[1] for p in packets)
                behind = [i for i in range(count) if packets[i][1] < newest]
                if not behind:
                    return packets
                for i, packet in zip(behind, await asyncio.gather(*(read(i) for i in behind))):
                    unmatched[i] += 1
                    packets[i] = packet

        async def frame():
            packets = await asyncio.wait_for(align(), 8)
            first = packets[actor][1:]
            # Check full precision on every socket before retaining rounded coordinates.
            if any(p[1:] != first for p in packets):
                # Two broadcasts may share the millisecond stamp. If just one
                # was coalesced, all streams must still have an identical copy
                # of the other. Save the lookahead on streams already aligned.
                future = await asyncio.wait_for(asyncio.gather(*(read(i) for i in range(count))), 8)
                first, pairs = common_payload(packets, future, actor)
                pairs_by_stamp.append(pairs)
                skipped = 0
                for i, packet in enumerate(packets):
                    if packet[1:] == first:
                        lookahead[i] = future[i]
                    else:
                        unmatched[i] += 1
                        skipped += 1
                        packets[i] = future[i]
                coincident.append(skipped)
            assert all(p[1:] == first for p in packets)
            return [p[0] for p in packets], *first

        times, stamp, round_id, home = await frame()
        origin = home[actor]
        start = [origin[k] for k in ('x', 'z', 'yaw')]
        assert start == SPAWNS[world] and origin['team'] == team
        assert origin['activeSlot'] == 19 and not origin['wallContactSequence']
        if weapon != 19:
            await sockets[actor].send(json.dumps(dict(type='equip', slot=weapon, seenSpawn=origin['spawnSequence'])))
        for _ in range(8):
            times, stamp, current, players = await frame()
            assert current == round_id
            p = players[actor]
            if p['activeSlot'] == weapon and p['weaponReady']:
                break
        else:
            raise AssertionError('Initial weapon was unavailable')
        assert [p[k] for k in ('x', 'z', 'yaw')] == start
        assert p['moveScale'] == (1.18 if weapon == 35 else 1)
        frames, inputs = [], []
        begin, cpu, initial = monotonic(), cpu_ms(server), stamp
        last, transition, stop = -1000, None, None
        # All seats run forward, refreshing their real, expiring input timestamps.
        # Never reposition players or change the room clock.
        while monotonic() - begin < 8:
            elapsed = stamp - initial
            pressed = False
            target = (320 if world == 'yerevan' else 245 if weapon == 35 else 270)
            if transition is None and elapsed >= target - 25:
                transition = elapsed
                pressed = True
            if stop is None and transition is not None and elapsed >= (
                    transition if response == 'brake' else transition + 260 if response == 'crouch' else 1000):
                stop = elapsed
                pressed = True
            if pressed or (stop is None and elapsed - last >= 135):
                crouch = response == 'crouch' and transition is not None and stop is None
                sprint = stop is None and not (response == 'walk' and transition is not None)
                for i, peer in enumerate(sockets):
                    command = dict(type='input', seenTimeMs=stamp, seenSpawn=players[i]['spawnSequence'],
                                   yaw=home[i]['yaw'], forward=int(stop is None), strafe=0,
                                   sprint=sprint, crouch=i == actor and crouch)
                    await peer.send(json.dumps(command, separators=(',', ':')))
                inputs.append([elapsed, int(stop is None), int(crouch), int(sprint)])
                last = elapsed
            previous = times
            times, stamp, current, players = await frame()
            assert current == round_id
            p = players[actor]
            for i, player in enumerate(players):
                assert all(player[k] == home[i][k] for k in ('spawnSequence', 'hp', 'pulseSequence'))
            assert p['activeSlot'] == weapon and p['yaw'] == start[2]
            assert p['grounded'] and p['landingSequence'] == origin['landingSequence']
            gaps = [round(1e6 * (t - old)) for t, old in zip(times, previous)]
            moving = sum((v['x'], v['z']) != (u['x'], u['z']) for u, v in zip(home, players))
            frames.append([stamp - initial, gaps[actor], gaps[observer], max(gaps),
                           round(p['x'] * 1e6), round(p['z'] * 1e6), p['wallContactSequence'],
                           int(p['sprinting']), int(p['crouching']), count, moving])
            if stop is not None and stamp - initial - stop >= 620:
                break
        else:
            raise AssertionError('Timed out during sprint')
        duration = round(1000 * (monotonic() - begin), 2)
        used = round(cpu_ms(server) - cpu, 2)
        print(case, response, 'contacts', frames[-1][6], 'frames', len(frames),
              'elapsed', duration, 'cpu', used, flush=True)
        return dict(course=list(case), response=response, spawn=start, revision=revision,
                    observer='plain', deflate=count-1, wallMs=duration, cpuMs=used,
                    unmatched=unmatched, coincident=coincident, pairs=pairs_by_stamp,
                    frames=frames, transition=transition, stop=stop, inputs=inputs)


async def matrix(w, url, tls, cookies, server, receipt, *, leave=False):
    rows = []
    for response in RESPONSES:
        for case in COURSES:
            rows.append(await room(w, url, tls, cookies, server, receipt, case, response, len(rows), leave=leave))
    return rows


def capture(source, checkpoint, *, scenario=matrix):
    import crossing_wss as w
    import psutil
    receipt = json.loads((ROOT/checkpoint/'internal-server.json').read_bytes())
    assert receipt['internalOnly'] and json.loads((source/'verification.json').read_bytes()) == receipt
    with TemporaryDirectory() as tmp, w.mailbox() as sink:
        work = Path(tmp)
        w.dispatch_stage.reopen(source, work)
        app = work/'extracted'
        initial = w.package.hashes(app)
        env = w.package.environment(work)
        tls = w.private_tls(work, env)
        with w.package.local_game(work, app, env, local_smtp_port=sink.server_address[1], tls_context=tls) as game:
            game.connect()
            assert game.sock.getpeername()[0] == w.ADDRESS and game.sock.getpeercert()
            server, = [p for p in psutil.Process().children() if p.name().lower() in ('dotnet', 'dotnet.exe')
                       and Path(p.cwd()).resolve() == app.resolve()]
            url = f'https://{w.ADDRESS}:{game.port}'
            users = [w.Account() for _ in range(16)]
            cookies = [u.enter(url, tls, sink, 'code' if i%2 else 'link') for i, u in enumerate(users)]
            assert len({u.profile for u in users}) == 16 and sink.messages.empty()
            rows = asyncio.run(scenario(w, url, tls, cookies, server, receipt))
        assert initial == w.package.hashes(app)
    return dict(checkpoint=checkpoint, commit=receipt['commit'], archive=receipt['sha256'],
                server=receipt['serverSha256'], loopbackOnly=True, wss=True, installationUnchanged=True,
                columns=COLUMNS, rows=rows)


def percentile(values, quantile):
    return sorted(values)[ceil(len(values)*quantile)-1]


def totals(rows):
    results = {}
    for size in (5, 8):
        cases = [r for r in rows if r['course'][1] == size]
        gaps = [b[0]-a[0] for r in cases for a, b in zip(r['frames'], r['frames'][1:])]
        received = [f[3]/1000 for r in cases for f in r['frames'][1:]]
        results[str(size)] = dict(
            rooms=len(cases), contacts=sum(r['frames'][-1][6] for r in cases),
            frames=sum(len(r['frames']) for r in cases),
            unmatched=sum(sum(r['unmatched']) for r in cases),
            sameStampResyncs=sum(len(r['coincident']) for r in cases),
            medianServerGapMs=percentile(gaps, .5), p95ServerGapMs=percentile(gaps, .95),
            maxServerGapMs=max(gaps), p95SlowestReadGapMs=percentile(received, .95),
            maxReadGapMs=max(received),
            cpuMsPerSecond=round(sum(r['cpuMs'] for r in cases)*1000/sum(r['wallMs'] for r in cases), 2))
    return results


def verify(data, receipt):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert data['commit'] == receipt['commit'] and data['archive'] == receipt['sha256']
    assert data['server'] == receipt['serverSha256'] and data['wss'] and data['loopbackOnly']
    assert data['installationUnchanged'] and data['columns'] == COLUMNS
    assert [(tuple(r['course']), r['response']) for r in data['rows']] == [
        (case, action) for action in RESPONSES for case in COURSES]
    for row in data['rows']:
        world, size, team, slot, weapon = row['course']
        action = row['response']
        assert row['revision'] == receipt['worlds'][world] and row['spawn'] == SPAWNS[world]
        count = size*2
        assert row['deflate'] == count-1 and row['observer'] == 'plain'
        assert len(row['unmatched']) == count and min(row['unmatched']) >= 0
        assert all(0 < k < count for k in row['coincident'])
        assert sum(row['coincident']) <= sum(row['unmatched'])
        assert 0 < row['wallMs'] < 8000 and row['cpuMs'] >= 0
        transition, stop = row['transition'], row['stop']
        controls, frames = row['inputs'], row['frames']
        assert controls[0] == [0, 1, 0, 1] and controls[-1] == [stop, 0, 0, 0]
        assert all(0 < b[0]-a[0] < 500 for a, b in zip(controls, controls[1:]))
        target = 320 if world == 'yerevan' else 245 if weapon == 35 else 270
        assert transition == next(f[0] for f in frames if f[0] >= target-25)
        assert stop == next(f[0] for f in frames if f[0] >= (
            transition if action == 'brake' else transition+260 if action == 'crouch' else 1000))
        assert transition in [t for t, _, _, _ in controls]
        for t, forward, crouch, sprint in controls[:-1]:
            assert sprint == int(action != 'walk' or t < transition)
            assert forward == 1 and crouch == int(action == 'crouch' and t >= transition)
        assert all(0 <= b[0]-a[0] < 500 for a, b in zip(frames, frames[1:]))
        assert frames[-1][0] >= stop+620
        assert max(f[10] for f in frames) == count
        poses, settled, last_contact = [], [], 0
        for t, actor, observer, slow, x, z, contact, sprint, crouch, peers, moved in frames:
            assert peers == count and 0 <= moved <= count
            assert 0 <= min(actor, observer) <= max(actor, observer) <= slow < 500000
            assert last_contact <= contact <= 1
            last_contact = contact
            # Expanded cover bounds with player radius, in micrometres.
            if world == 'yerevan':
                assert not (-5950000 < x < -3050000 and 8700000 < z < 10300000)
            else:
                assert not (7350000 < x < 9400000 and -22935000 < z < -21315000)
            if t >= stop+260:
                settled.append((t, x, z))
                assert not sprint and not crouch
            if not poses or poses[-1] != (sprint, crouch):
                poses.append((sprint, crouch))
        if poses[0] == (0, 0):
            poses.pop(0)
        assert poses == ([(1, 0), (0, 1), (0, 0)] if action == 'crouch' else [(1, 0), (0, 0)])
        if action == 'walk':
            walking = [f for f in frames if transition+150 <= f[0] < stop]
            assert len(walking) >= 3 and all(f[7:9] == [0, 0] for f in walking)
            assert hypot(walking[-1][4]-walking[0][4], walking[-1][5]-walking[0][5]) > 1000000
        assert len({s[1:] for s in settled}) == 1
        # Count the full stationary suffix, including the last matching
        # samples before the braking allowance elapsed.
        first_still = frames[-1][0]
        for f in reversed(frames):
            if f[0] <= stop or f[4:6] != frames[-1][4:6] or f[7] or f[8]:
                break
            first_still = f[0]
        assert frames[-1][0] - first_still >= 300
        assert hypot(settled[0][1]/1e6-row['spawn'][0], settled[0][2]/1e6-row['spawn'][1]) > 1
        if data['checkpoint'] in ('cornerrun', 'seatclock', 'returnrace', 'playagain', 'stillaim', 'shiftfire', 'lastshot', 'mixedfire', 'marchline', 'glassrun', 'lockstep', 'firstdraw', 'drawclock', 'entryfire', 'lightpass', 'linewatch'):
            assert last_contact == 1
    assert data['totals'] == totals(data['rows'])
    return data['totals']


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('archive_folder', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--checkpoint', choices=('runningfire', 'cornerrun', 'seatclock', 'returnrace', 'playagain', 'stillaim', 'shiftfire', 'lastshot', 'mixedfire', 'marchline', 'glassrun', 'lockstep', 'firstdraw', 'drawclock', 'entryfire', 'lightpass', 'linewatch'), default='cornerrun')
    parser.add_argument('--leave', action='store_true', help='Send the explicit browser leave reason after each run')
    args = parser.parse_args()
    if not __debug__ or args.output.exists():
        parser.error('Enable assertions and supply a new output file')
    from functools import partial
    report = capture(args.archive_folder.resolve(), args.checkpoint, scenario=partial(matrix, leave=args.leave))
    report['explicitLeave'] = args.leave
    report['totals'] = totals(report['rows'])
    print(verify(report, json.loads((ROOT/args.checkpoint/'internal-server.json').read_bytes())))
    with args.output.open('x', encoding='utf8', newline='\n') as stream:
        json.dump(report, stream, separators=(',', ':'))
        stream.write('\n')
