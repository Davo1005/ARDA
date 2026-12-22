"""Repeat the Melbourne 8v8 knife brake in a private WSS room and diagnose short stops."""
from argparse import ArgumentParser
import asyncio
from contextlib import asynccontextmanager
from functools import partial
import json
from math import cos, hypot, sin, sqrt
from pathlib import Path
import re
import sys
from time import monotonic_ns

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cornerrun_wss as course

CASE = ('melbourne', 8, 'cyan', 6, 35)
ACTOR = 2 * CASE[3]
MODES = ('normal', 'delayed', 'minimumHold')
WRITE_COLUMNS = ['seenMs', 'sentUs', 'writeUs', 'queuedUs']
LAG_MS = 55
MIN_HOLD_US = 240000
WALL_Z = -22935000
YAW = -.47
# Ground ramp from rest is 30 units/s² until 8.4 units/s, braking is
# 60 units/s². The knife multiplies travel by 1.18, not elapsed time.
RAMP = 30 * 1.18 / 2
STOP_DISTANCE = RAMP * (1 + 30/60)
REACH = (WALL_Z / 1e6 + 24) / cos(YAW)
THRESHOLD = sqrt(REACH / STOP_DISTANCE)


class Timing:
    """Only delay sends, preserving all original commands and server clocks."""
    def __init__(self, client, mode):
        self.mode = mode
        self.client = client
        self.seats = 0
        self.writes = []
        self.start = None

    @asynccontextmanager
    async def async_connect(self, *args, **kwargs):
        seat = self.seats
        self.seats += 1
        async with self.client.async_connect(*args, **kwargs) as peer:
            if seat == ACTOR:
                send = peer.send

                async def timed(raw):
                    command = json.loads(raw)
                    if command['type'] != 'input':
                        return await send(raw)
                    queued = monotonic_ns()
                    deadline = queued
                    if self.start is None and self.mode != 'normal':
                        deadline += LAG_MS * 1_000_000
                    elif not command['forward'] and self.mode == 'minimumHold':
                        deadline = self.start[0] + MIN_HOLD_US * 1000
                    while (remaining := deadline-monotonic_ns()) > 0:
                        await asyncio.sleep(remaining / 1e9)
                    start = monotonic_ns()
                    if self.start is None:
                        self.start = start, command['seenTimeMs']
                    await send(raw)
                    self.writes.append([command['seenTimeMs']-self.start[1],
                                        (start-self.start[0])//1000, (monotonic_ns()-start)//1000,
                                        (start-queued)//1000])
                peer.send = timed
            yield peer


async def repeats(w, url, tls, cookies, server, receipt, *, count):
    rows = []
    for number, mode in enumerate(MODES * count):
        timings = Timing(w, mode)
        row = await course.room(timings, url, tls, cookies, server, receipt, CASE, 'brake', number)
        assert timings.seats == 16
        row.update(mode=mode, writes=timings.writes)
        # Preserve a failed attempt too, even if it never entered sprint.
        row['measurement'] = measure(row)
        print('run', number+1, mode, row['writes'], row['frames'][-1][4:7], flush=True)
        rows.append(row)
    return rows


def travel(frame):
    return hypot(frame[4]-8000000, frame[5]+24000000)


def measure(row):
    """Bracket accepted input changes with consecutive authoritative frames.

    The server stamps are integer milliseconds relative to the equip snapshot.
    Include one millisecond of rounding on each side. Infer a sprint duration
    from free travel only when the stopping path never touched a wall.
    """
    frames = row['frames']
    first = next((i for i, f in enumerate(frames) if f[7]), None)
    if first is None:
        return None
    release = next((i for i, f in enumerate(frames[first:], first) if not f[7]), None)
    if release is None:
        return None
    start_window = [max(0, frames[first-1][0]-1) if first else 0, frames[first][0]+1]
    stop_window = [max(row['stop'], frames[release-1][0])-1, frames[release][0]+1]
    last = frames[-1]
    contact = next((f[0] for f in frames if f[6]), None)
    at_command = next(f for f in frames if f[0] == row['stop'])
    free_us = None
    if contact is None:
        free_us = round(1e6 * sqrt(travel(last) / 1e6 / STOP_DISTANCE))
    return dict(startWindowMs=start_window, stopWindowMs=stop_window,
                sentHoldUs=row['writes'][-1][1], atBrakeUm=round(travel(at_command)),
                displacementUm=round(travel(last)), gapUm=WALL_Z-last[5],
                firstContactMs=contact, freeHoldEstimateUs=free_us)


def check_row(row, revision):
    assert tuple(row['course']) == CASE and row['response'] == 'brake'
    assert row['revision'] == revision and row['spawn'] == course.SPAWNS['melbourne']
    assert row['deflate'] == 15 and row['observer'] == 'plain'
    assert len(row['unmatched']) == 16 and min(row['unmatched']) >= 0
    assert all(0 < n < 16 for n in row['coincident'])
    assert sum(row['coincident']) <= sum(row['unmatched'])
    assert 0 < row['wallMs'] < 8000 and row['cpuMs'] >= 0
    frames, stop, controls = row['frames'], row['stop'], row['inputs']
    assert row['transition'] == stop == next(f[0] for f in frames if f[0] >= 220)
    assert controls[0] == [0, 1, 0, 1] and controls[-1] == [stop, 0, 0, 0]
    assert all(c[1:] == [1, 0, 1] for c in controls[:-1])
    assert all(0 < b[0]-a[0] < 500 for a, b in zip(controls, controls[1:]))
    assert all(0 <= b[0]-a[0] < 500 for a, b in zip(frames, frames[1:]))
    assert frames[-1][0] >= stop+620 and max(f[10] for f in frames) == 16

    writes, mode = row['writes'], row['mode']
    assert [c[0] for c in controls] == [w[0] for w in writes]
    assert writes[0][1] == 0
    assert all(min(w) >= 0 for w in writes)
    assert all(a[1]+a[2] <= b[1] for a, b in zip(writes, writes[1:]))
    if mode != 'normal':
        assert writes[0][3] >= 1000 * LAG_MS
    if mode == 'minimumHold':
        assert writes[-1][1] >= MIN_HOLD_US

    sprint_edges, hits, final = [], 0, frames[-1]
    for stamp, actor, observer, slow, x, z, contact, sprint, crouch, peers, moved in frames:
        assert peers == 16 and 0 <= moved <= 16 and not crouch
        assert 0 <= min(actor, observer) <= max(actor, observer) <= slow < 500000
        assert hits <= contact <= 1
        hits = contact
        assert not (7350000 < x < 9400000 and WALL_Z < z < -21315000)
        if not sprint_edges or sprint_edges[-1] != sprint:
            sprint_edges.append(sprint)
        if stamp >= stop+260:
            assert not sprint and [x, z] == final[4:6]
    assert sprint_edges in ([1, 0], [0, 1, 0])
    first_still = final[0]
    for frame in reversed(frames):
        if frame[0] <= stop or frame[4:6] != final[4:6] or frame[7]:
            break
        first_still = frame[0]
    assert final[0]-first_still >= 300
    info = measure(row)
    assert info is not None and info == row['measurement']
    if hits:
        assert travel(final) > 1000000
        assert next(f for f in frames if f[6])[5] == WALL_Z
    elif mode == 'delayed':
        # Only the deliberately delayed experiment can end short. Reject a
        # missing wall event at the boundary, penetration or a diverted path.
        assert info['gapUm'] > 0 and 0 < info['freeHoldEstimateUs'] < THRESHOLD*1e6
        for f in frames:
            dx, dz = f[4]-8000000, f[5]+24000000
            assert dz >= 0 and f[5] < WALL_Z and abs(dx*cos(YAW)-dz*sin(YAW)) < 1
        lo, hi = info['startWindowMs']
        left, right = info['stopWindowMs']
        assert left-hi <= info['freeHoldEstimateUs']/1000 <= right-lo
    else:
        raise AssertionError((mode, 'required wall contact missing', info))
    return info


def verify(data, receipt):
    """Recheck unmodified brake timing and the two separate timing controls offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert receipt['internalOnly'] and data['checkpoint'] in ('marchline', 'glassrun', 'lockstep', 'firstdraw', 'drawclock', 'entryfire', 'lightpass', 'linewatch')
    assert data['commit'] == receipt['commit'] and data['archive'] == receipt['sha256']
    assert data['server'] == receipt['serverSha256']
    assert data['loopbackOnly'] and data['wss'] and data['installationUnchanged']
    assert data['columns'] == course.COLUMNS and data['writeColumns'] == WRITE_COLUMNS
    assert data['lagMs'] == LAG_MS and data['minHoldUs'] == MIN_HOLD_US
    assert not re.search(r'https?://|wss?://|cookie|password|profileId|@|returnProof|resumeProof|SPRINT-|127\.0\.0\.1',
                         json.dumps(data), re.I)
    assert 2 <= data['count'] <= 8
    assert tuple(r['mode'] for r in data['rows']) == MODES * data['count']
    results = {}
    for mode in MODES:
        rows = [r for r in data['rows'] if r['mode'] == mode]
        measurements = [check_row(r, receipt['worlds']['melbourne']) for r in rows]
        holds = [m['sentHoldUs'] for m in measurements]
        short = [m['gapUm'] for m in measurements if m['firstContactMs'] is None]
        results[mode] = dict(trials=len(rows), contacts=len(rows)-len(short), shortStops=len(short),
                             holdRangeUs=[min(holds), max(holds)], shortfallUm=short)
    return dict(rooms=len(data['rows']), frames=sum(len(r['frames']) for r in data['rows']),
                reachUm=round(REACH*1e6), thresholdUs=round(THRESHOLD*1e6), **results)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('archive_folder', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--checkpoint', choices=('marchline', 'glassrun', 'lockstep', 'firstdraw', 'drawclock', 'entryfire', 'lightpass', 'linewatch'), required=True)
    parser.add_argument('--count', type=int, default=6, help='number of three-room series')
    args = parser.parse_args()
    if not __debug__ or args.output.exists() or not 2 <= args.count <= 8:
        parser.error('Enable assertions, select 2–8 series and use a new output path.')
    data = course.capture(args.archive_folder.resolve(), args.checkpoint,
                          scenario=partial(repeats, count=args.count))
    data.update(count=args.count, lagMs=LAG_MS, minHoldUs=MIN_HOLD_US, writeColumns=WRITE_COLUMNS)
    # Save before enforcing contact. The original timing and travel must remain
    # available to diagnose any genuine missed wall event.
    with args.output.open('x', encoding='utf8', newline='\n') as f:
        json.dump(data, f, separators=(',', ':'))
        f.write('\n')
    receipt = json.loads((args.archive_folder/'verification.json').read_bytes())
    print(verify(data, receipt))
