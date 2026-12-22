"""Compare every ordered action on plain and compressed sockets on private loopback."""
from argparse import ArgumentParser
import asyncio
import json
from pathlib import Path
import sys
from time import monotonic

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cornerrun_wss import ROOT, capture, connected

SCHEDULE = [('yerevan', 5), ('melbourne', 8), ('yerevan', 8), ('melbourne', 5)]
# Each row is a public full-room snapshot. Keep opaque indices for exact
# byte equality. Player IDs, room IDs, account data and raw frames stay local.
FIELDS = ['slot', 'equips', 'shots', 'starts', 'completions', 'loaded', 'reserve']
STEPS = [
    [19, 0, 0, 0, 0, 12, 24], [35, 1, 0, None, None, None, None], [19, 2, 0, 0, 0, 12, 24],
    [35, 3, 0, None, None, None, None], [19, 4, 0, 0, 0, 12, 24],
    [19, 4, 1, 0, 0, 11, 24], [19, 4, 1, 1, 0, 11, 24], [19, 4, 1, 1, 1, 12, 23],
    [19, 4, 2, 1, 1, 11, 23], [35, 5, 2, None, None, None, None],
]
# Completion is advanced on a timer and can be coalesced. Only advance
# past it after every listener has actually acknowledged the loaded state.
ORDERED = (1, 2, 3, 4, 5, 6, 8, 9)


async def trial(w, url, tls, cookies, receipt, world, size, serial):
    revision = receipt['worlds'][world]
    count = size * 2
    plain = serial % 2
    async with connected(w, url, tls, cookies, world, size, f'ORDER-{serial}', plain, revision) as (ids, sockets):
        rounds, origins, tags, labels = set(), [], {}, []
        streams = [[] for _ in ids]
        last = [None] * count
        progress = [[-1, -1] for _ in ids]
        notice = asyncio.Event()
        errors = []

        async def receive(seat):
            try:
                while True:
                    text = await sockets[seat].recv()
                    state = json.loads(text)
                    assert state['type'] == 'state' and state['mapRevision'] == revision
                    if state['phase'] == 'waiting':
                        assert not streams[seat]
                        continue
                    assert state['phase'] == 'playing' and state['activeCount'] == count and state['heldCount'] == 0
                    assert state['roomConfig']['world'] == world
                    rounds.add(state['roundId'])
                    assert len(rounds) == 1
                    players = {p['id']: p for p in state['players']}
                    assert set(players) == set(ids) and not any(p['isBot'] for p in players.values())
                    roster = [players[identity] for identity in ids]
                    if not origins:
                        origins.extend(roster)
                    assert all(p['spawnSequence'] == original['spawnSequence'] and p['team'] == original['team']
                               for p, original in zip(roster, origins))
                    stamp = state['inputTimeMs']
                    assert last[seat] is None or 0 <= stamp - last[seat] < 500
                    last[seat] = stamp
                    if text not in tags:
                        tags[text] = len(labels)
                        steps = []
                        for p, original in zip(roster[:2], origins[:2]):
                            magazine = p['longAmmo'] or {}
                            shape = [p['activeSlot'], p['equipSequence'] - original['equipSequence'],
                                     p['pulseSequence'], magazine.get('reloadStartedSequence'),
                                     magazine.get('reloadCompletedSequence'),
                                     magazine.get('loaded'), magazine.get('reserve')]
                            assert shape in STEPS, shape
                            assert bool(magazine.get('reloading')) == (STEPS.index(shape) == 6)
                            steps.append(STEPS.index(shape))
                        moving = sum(p['sprinting'] or p['crouching'] for p in roster)
                        labels.append([stamp, *steps, moving])
                    tag = tags[text]
                    streams[seat].append(tag)
                    progress[seat] = labels[tag][1:3]
                    notice.set()
                    if progress[seat] == [9, 9]:
                        return
            except Exception as exc:
                errors.append(exc)
                notice.set()

        async def barrier(step):
            deadline = monotonic() + 8
            while True:
                if errors:
                    raise errors[0]
                if all(p == [step, step] for p in progress):
                    return
                notice.clear()
                await asyncio.wait_for(notice.wait(), deadline - monotonic())

        async def input_wave(speed, crouch=False):
            for i, peer in enumerate(sockets):
                await peer.send(json.dumps(dict(type='input', seenTimeMs=last[i],
                    seenSpawn=origins[i]['spawnSequence'], yaw=origins[i]['yaw'], strafe=0,
                    forward=speed, sprint=speed == 1, crouch=crouch)))

        async def sequence(seat, commands):
            for command in commands:
                data = dict(type='equip', slot=command) if isinstance(command, int) else dict(type=command)
                data['seenSpawn'] = origins[seat]['spawnSequence']
                if command in ('pulse', 'reload'):
                    data.update(seenSlot=19, seenEquip=origins[seat]['equipSequence']+4)
                if command == 'pulse':
                    data['seenTimeMs'] = last[seat]
                await sockets[seat].send(json.dumps(data))

        async def both(*commands):
            await asyncio.gather(*(sequence(i, commands) for i in (0, 1)))

        tasks = [asyncio.create_task(receive(i)) for i in range(count)]
        try:
            await barrier(0)
            await input_wave(1)
            await asyncio.sleep(.13)
            await both(35, 19, 35, 19)
            await barrier(4)
            await input_wave(1, True)
            await asyncio.sleep(.14)
            await both('pulse', 'reload')
            await barrier(6)
            await input_wave(0)
            await barrier(7)
            await both('pulse', 35)
            await barrier(9)
        finally:
            for t in tasks:
                t.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
        return dict(world=world, size=size, plain=plain, revision=revision,
                    labels=labels, streams=streams)


async def matrix(w, url, tls, cookies, server, receipt):
    rows = []
    for index, (world, size) in enumerate(SCHEDULE * 2):
        row = await trial(w, url, tls, cookies, receipt, world, size, index)
        print(index, world, size, len(row['labels']), flush=True)
        rows.append(row)
    return rows


def verify(report, receipt, *, checkpoint='cornerrun'):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert report['archive'] == receipt['sha256'] and report['commit'] == receipt['commit']
    assert report['checkpoint'] == checkpoint and report['server'] == receipt['serverSha256']
    assert report['loopbackOnly'] and report['wss'] and report['installationUnchanged']
    assert report['fields'] == FIELDS and report['steps'] == STEPS
    rows = report['rows']
    assert [(r['world'], r['size']) for r in rows] == SCHEDULE * 2
    seats = actions = tied = deliveries = max_gap = 0
    for index, r in enumerate(rows):
        count = r['size'] * 2
        seats += count
        assert r['revision'] == receipt['worlds'][r['world']] and r['plain'] == index % 2
        streams, labels = r['streams'], r['labels']
        assert len(streams) == count
        assert {tag for stream in streams for tag in stream} == set(range(len(labels)))
        assert all(0 <= n <= count for ms, cyan, amber, n in labels)
        assert max(row[3] for row in labels) == count
        paths = []
        for stream in streams:
            assert labels[stream[0]][1:3] == [0, 0] and labels[stream[-1]][1:3] == [9, 9]
            path = []
            for before, after in zip(stream, stream[1:]):
                a, b = labels[before], labels[after]
                gap = b[0] - a[0]
                assert 0 <= gap < 500
                max_gap = max(max_gap, gap)
                changes = [i for i in (1, 2) if a[i] != b[i]]
                for i in changes:
                    assert b[i] == a[i] + 1
                    if b[i] in ORDERED:
                        # Each ordered change seals its own frame, even if another
                        # action on the same clock tick has the same millisecond.
                        assert len(changes) == 1
                        path.append(after)
            assert len(path) == 2 * len(ORDERED)
            paths.append(path)
        # Compare exact ordered payloads. Timer-only frames may disappear
        # from a busy socket and are checked for progression above.
        assert all(path == paths[r['plain']] for path in paths)
        path = paths[0]
        actions += len(path)
        deliveries += count * len(path)
        tied += sum(labels[a][0] == labels[b][0] for a, b in zip(path, path[1:]))
    return dict(rooms=len(rows), seats=seats, actions=actions, deliveries=deliveries,
                adjacentSameMs=tied, maxGapMs=max_gap)


def describe(report):
    del report['columns']
    report.update(fields=FIELDS, steps=STEPS)
    return report


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('archive_folder', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--checkpoint', choices=('cornerrun', 'seatclock', 'returnrace', 'playagain', 'stillaim', 'shiftfire', 'lastshot', 'mixedfire', 'marchline', 'glassrun', 'lockstep', 'firstdraw', 'drawclock', 'entryfire', 'lightpass', 'linewatch'), default='cornerrun')
    args = parser.parse_args()
    if not __debug__ or args.output.exists():
        parser.error('Enable assertions and supply a new output file')
    report = describe(capture(args.archive_folder.resolve(), args.checkpoint, scenario=matrix))
    receipt = json.loads((ROOT/args.checkpoint/'internal-server.json').read_bytes())
    print(verify(report, receipt, checkpoint=args.checkpoint))
    with args.output.open('x', encoding='utf8', newline='\n') as stream:
        json.dump(report, stream, separators=(',', ':'))
        stream.write('\n')
