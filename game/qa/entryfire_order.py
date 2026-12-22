"""Measure 5v5 Melbourne WSS delivery with one and three active loopback rooms."""
from argparse import ArgumentParser
import asyncio
from contextlib import asynccontextmanager, ExitStack
from hashlib import sha256
import json
from math import ceil
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from time import monotonic_ns

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cornerrun_wss import cpu_ms
from tickorder_wss import FIELDS, ORDERED, STEPS, trial

# Each lane has a private packaged server, database and 10 verified seats.
# Rotate the single active lane and finish with another isolated measurement.
LANES = ((0,), (0,1,2), (1,), (0,1,2), (2,), (0,1,2), (0,))
SHOT = ['seat','seenServerMs','sendStartUs','sendEndUs']


class Tap:
    """Stamp the client's recv return before parsing. Keep raw frames in memory only."""
    def __init__(self, client, clock):
        self.client = client
        self.clock = clock
        self.received = []
        self.shots = []

    @asynccontextmanager
    async def async_connect(self, *args, **kwargs):
        seat = len(self.received)
        frames = []
        self.received.append(frames)
        async with self.client.async_connect(*args, **kwargs) as peer:
            recv, send = peer.recv, peer.send

            async def read():
                raw = await recv()
                frames.append((self.clock(), raw))
                return raw

            async def write(raw):
                command = json.loads(raw)
                if command['type'] == 'pulse':
                    start = self.clock()
                    await send(raw)
                    self.shots.append([seat, command['seenTimeMs'], start, self.clock()])
                else:
                    await send(raw)

            peer.recv, peer.send = read, write
            yield peer
            # A normal browser Leave avoids keeping an old room active in
            # the next group while its return window counts down.
            await peer.close(code=1000, reason='Left room.')
            assert peer.protocol.close_sent.reason == 'Left room.'

    def attach(self, row):
        arrivals = []
        raw = {}
        for packets, stream in zip(self.received, row['streams'], strict=True):
            # Only the welcome and waiting frames precede the full-room stream.
            start = len(packets)-len(stream)
            assert start >= 1
            assert json.loads(packets[0][1])['type'] == 'welcome'
            assert all(json.loads(t)['phase'] == 'waiting' for _, t in packets[1:start])
            for tag, (at, text) in zip(stream, packets[start:], strict=True):
                assert raw.setdefault(tag, text) == text
                assert json.loads(text)['inputTimeMs'] == row['labels'][tag][0]
            arrivals.append([at for at,_ in packets[start:]])
        assert len(set(raw.values())) == len(raw) == len(row['labels'])
        row.update(arrivalUs=arrivals, shots=self.shots)


async def bench(w, servers, receipt):
    import psutil
    client = psutil.Process()
    groups = []
    serial = 0
    for lanes in LANES:
        start = monotonic_ns()

        def clock():
            return (monotonic_ns()-start)//1000

        async def run_lane(lane, number):
            url, tls, cookies, server = servers[lane]
            tap = Tap(w, clock)
            before = cpu_ms(server)
            # Match the original Melbourne 5v5 path. Seat 1 takes the plain
            # stream, and all nine other seats negotiate deflate.
            row = await trial(tap, url, tls, cookies, receipt, 'melbourne', 5, 2*number+1)
            row.update(lane=lane, serverCpuUs=round((cpu_ms(server)-before)*1000))
            return row, tap

        # Event-loop delays are local scheduling evidence, not server timestamps.
        gaps = []

        async def sample():
            last = clock()
            while True:
                await asyncio.sleep(.010)
                now = clock()
                gaps.append(now-last)
                last = now

        monitor = asyncio.create_task(sample())
        before = cpu_ms(client)
        psutil.cpu_percent()
        try:
            pairs = await asyncio.gather(*(run_lane(lane, serial+i) for i,lane in enumerate(lanes)))
        finally:
            monitor.cancel()
            await asyncio.gather(monitor, return_exceptions=True)
        group = dict(elapsedUs=clock(), hostBusyPct=psutil.cpu_percent(),
                     clientCpuUs=round((cpu_ms(client)-before)*1000), loopGapUs=gaps, rows=[])
        serial += len(lanes)
        # Join the raw receipts to the opaque packet labels after timing ends.
        for row,tap in pairs:
            tap.attach(row)
            group['rows'].append(row)
        print('lanes',lanes,'host',group['hostBusyPct'],'loop max us',max(gaps),flush=True)
        groups.append(group)
    return groups


def run(game, receipt):
    import crossing_wss as w
    import psutil
    inventory = game/'SHA256SUMS'
    assert sha256(inventory.read_bytes()).hexdigest() == receipt['inventorySha256']
    expected = {s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()}
    expected['SHA256SUMS'] = receipt['inventorySha256']
    assert expected['PrismYard.Server.dll'] == receipt['serverSha256'] and w.package.hashes(game) == expected
    servers = []
    with ExitStack() as stack:
        for lane in range(3):
            work = Path(stack.enter_context(TemporaryDirectory()))
            env = w.package.environment(work)
            tls = w.private_tls(work,env)
            with w.mailbox() as sink:
                local = w.package.local_game(work,game,env,local_smtp_port=sink.server_address[1],tls_context=tls)
                conn = stack.enter_context(local)
                conn.connect()
                assert conn.sock.getpeername()[0] == w.ADDRESS and conn.sock.getpeercert()
                url = f'https://{w.ADDRESS}:{conn.port}'
                server, = [p for p in psutil.Process().children() if p.name().lower() in ('dotnet','dotnet.exe')
                           and Path(p.cwd()).resolve() == game and all(p != s[-1] for s in servers)]
                users = [w.Account() for _ in range(10)]
                cookies = [u.enter(url,tls,sink,'code' if i%2 else 'link') for i,u in enumerate(users)]
                assert len({u.profile for u in users}) == 10 and sink.messages.empty()
                servers.append((url,tls,cookies,server))
                print('ready',lane,flush=True)
        groups = asyncio.run(bench(w,servers,receipt))
    assert w.package.hashes(game) == expected
    return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
                inventorySha256=receipt['inventorySha256'],world='melbourne',revision=receipt['worlds']['melbourne'],
                loopbackOnly=True,wss=True,installationUnchanged=True,fields=FIELDS,steps=STEPS,shotColumns=SHOT,
                groups=groups)


def check_room(row, revision, elapsed, metrics):
    """Check the original two action paths by byte-equivalent label, then join arrival clocks."""
    labels, streams, times = row['labels'], row['streams'], row['arrivalUs']
    assert row['world'] == 'melbourne' and row['size'] == 5 and row['revision'] == revision
    assert row['plain'] == 1 and row['serverCpuUs'] > 0
    assert len(streams) == len(times) == 10
    assert {tag for stream in streams for tag in stream} == set(range(len(labels)))
    assert max(label[3] for label in labels) == 10
    assert all(0 <= moving <= 10 and stamp >= 0 for stamp,_,_,moving in labels)
    ordered = []
    edges = []
    for stream, arrivals in zip(streams, times):
        assert 0 <= arrivals[0] < arrivals[-1] <= elapsed and len(stream) == len(arrivals)
        assert labels[stream[0]][1:3] == [0,0] and labels[stream[-1]][1:3] == [9,9]
        path = []
        edges.append(set(zip(stream,stream[1:])))
        for j, (a,b) in enumerate(zip(stream,stream[1:])):
            before, after = labels[a], labels[b]
            delta = after[0]-before[0]
            receipt = arrivals[j+1]-arrivals[j]
            assert 0 <= delta < 500 and 0 <= receipt < 500000
            metrics['server'].append(delta)
            metrics['receipt'].append(receipt)
            changes = [i for i in (1,2) if before[i] != after[i]]
            for i in changes:
                assert after[i] == before[i]+1
                if after[i] in ORDERED:
                    assert len(changes) == 1
                    path.append(b)
        assert len(path) == 2*len(ORDERED)
        ordered.append(path)
        # This measures omission relative to other listeners only. A long
        # interval common to everyone is not proof of a missing snapshot.
        metrics['missing'].append(len(labels)-len(set(stream)))
    assert all(path == ordered[row['plain']] for path in ordered)
    metrics['common'].extend(labels[b][0]-labels[a][0] for a,b in set.intersection(*edges))
    metrics['deliveries'].append(sum(map(len, ordered)))
    metrics['serverCpu'].append(row['serverCpuUs'])

    assert len(row['shots']) == 4
    for actor in (0,1):
        commands = [s for s in row['shots'] if s[0] == actor]
        assert len(commands) == 2
        for step, (_,seen,start,end) in zip((5,8),commands):
            assert 0 <= start <= end <= elapsed
            tag = next(t for t in ordered[0] if labels[t][1+actor] == step)
            assert 0 <= labels[tag][0]-seen < 500
            # seenTimeMs must be a real, already delivered state of that shooter.
            assert any(labels[t][0] == seen and stamp <= start
                       for t,stamp in zip(streams[actor],times[actor]))
            for seat, (stream,arrivals) in enumerate(zip(streams,times)):
                latency = arrivals[stream.index(tag)]-start
                assert 0 <= latency < 500000
                if step == 5:
                    metrics['local' if seat == actor else 'remote'].append(latency)


def extent(values):
    ordered = sorted(values)
    return [ordered[0], ordered[ceil(.95*len(ordered))-1], ordered[-1]]


def measure(data):
    assert data['fields'] == FIELDS and data['steps'] == STEPS and data['shotColumns'] == SHOT
    assert len(data['groups']) == len(LANES)
    result = {}
    for mode in ('isolated','concurrent'):
        samples = {k:[] for k in ('server','receipt','missing','common','deliveries','local','remote',
                                   'serverCpu','clientCpu','loop','host','overlap')}
        for lanes, group in zip(LANES,data['groups']):
            if (len(lanes) == 1) != (mode == 'isolated'):
                continue
            elapsed = group['elapsedUs']
            assert [r['lane'] for r in group['rows']] == list(lanes)
            assert group['clientCpuUs'] > 0 and 0 <= group['hostBusyPct'] <= 100
            assert min(group['loopGapUs']) > 0 and sum(group['loopGapUs']) <= elapsed
            samples['loop'].extend(group['loopGapUs'])
            samples['clientCpu'].append(group['clientCpuUs'])
            samples['host'].append(group['hostBusyPct'])
            windows = [arrival for row in group['rows'] for arrival in row['arrivalUs']]
            overlap = min(t[-1] for t in windows)-max(t[0] for t in windows)
            assert overlap > 0
            samples['overlap'].append(overlap)
            for row in group['rows']:
                check_room(row,data['revision'],elapsed,samples)
        rooms = len(samples['deliveries'])
        assert len(samples['local']) == rooms*2 and len(samples['remote']) == rooms*18
        result[mode] = dict(rooms=rooms,seats=rooms*10,deliveries=sum(samples['deliveries']),
            missingOrdered=0,missingObserved=sum(samples['missing']),firstShots=len(samples['local']),
            peerReceipts=len(samples['remote']),commonGapMaxMs=max(samples['common']),
            minOverlapUs=min(samples['overlap']),serverGapMs=extent(samples['server']),
            receiveGapUs=extent(samples['receipt']),firstLocalUs=extent(samples['local']),
            firstRemoteUs=extent(samples['remote']),hostBusyPct=extent(samples['host']),
            serverCpuUs=extent(samples['serverCpu']),clientCpuUs=extent(samples['clientCpu']),
            loopGapUs=extent(samples['loop']))
    return result


def verify(data, folder):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert Path(folder).is_dir()
    assert data['loopbackOnly'] and data['wss'] and data['installationUnchanged'] and data['world']=='melbourne'
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    for key in ('archiveSha256','serverSha256','inventorySha256','revision'):
        assert re.fullmatch('[0-9a-f]{64}', data[key])
    assert not re.search(r'://|@|127\.0\.0\.1|cookie|password|returnProof|profileId|ORDER-', json.dumps(data), re.I)
    assert data['extent'] == ['min','p95','max']
    summary = measure(data)
    assert summary == data['summary']
    return summary



if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use a new directory outside the game with assertions enabled.')
    args.out.mkdir(parents=True)
    data = run(args.game.resolve(), json.loads(args.receipt.read_bytes()))
    data['extent'] = ['min','p95','max']
    data['summary'] = measure(data)
    (args.out/'summary.json').write_bytes((json.dumps(data, separators=(',',':'))+'\n').encode())
    print(verify(data,args.out))
