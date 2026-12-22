"""Bracket Melbourne 8v8 knife braking with and without a concurrent 5v5 WSS room."""
from argparse import ArgumentParser
import asyncio
from collections import defaultdict
from contextlib import asynccontextmanager, ExitStack
from hashlib import sha256
import json
from math import cos, hypot, sin, sqrt
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from time import monotonic_ns

sys.path.insert(0, str(Path(__file__).resolve().parent))
import entryfire_order as order
import glassrun_brake as brake

CONFIRM_US = 240000
MODES = (*brake.MODES, 'confirmed')
PLAN = [(mode, busy) for busy in (False,True,True,False) for mode in MODES]
ARCHIVED = '77fad189389e2d707a34549448e1f9872b471173a3797739d8968e71961aebd3'


def ramp_us(distance_um):
    # Knife sprint from rest, before the 280 ms speed cap.
    return round(1e6*sqrt(distance_um/1e6/brake.RAMP))


class Workload(order.Tap):
    @asynccontextmanager
    async def async_connect(self, *args, **kwargs):
        async with super().async_connect(*args, **kwargs) as peer:
            send = peer.send

            async def mark(raw):
                await send(raw)
                self.active.set()

            peer.send = mark
            yield peer


class Probe:
    """Time the real runner's first sprint receipt. Leave all other seats unmodified."""
    def __init__(self, client, mode):
        self.mode = mode
        self.tap = brake.Timing(client, 'delayed' if mode=='confirmed' else mode)
        self.first = None
        self.extra = 0

    @asynccontextmanager
    async def async_connect(self, *args, **kwargs):
        async with self.tap.async_connect(*args, **kwargs) as peer:
            if self.tap.seats-1 == brake.ACTOR:
                recv, send = peer.recv, peer.send

                async def read():
                    raw = await recv()
                    now = monotonic_ns()
                    if self.tap.start and self.first is None:
                        state = json.loads(raw)
                        runner = next(p for p in state['players'] if p['id']==self.runner)
                        if runner['sprinting']:
                            start, seen = self.tap.start
                            distance = hypot(runner['x']-8,runner['z']+24)
                            self.first = [state['inputTimeMs']-seen,(now-start)//1000,round(distance*1e6)]
                    elif not hasattr(self,'runner'):
                        self.runner = json.loads(raw)['id']
                    return raw

                async def write(raw):
                    m = json.loads(raw)
                    if self.mode == 'confirmed' and m['type']=='input' and not m['forward']:
                        assert self.first is not None
                        queued = monotonic_ns()
                        # The first acknowledged sprint frame already includes
                        # travel. Do not blindly add a second full hold.
                        remaining = max(0,CONFIRM_US-ramp_us(self.first[2]))
                        deadline = self.tap.start[0]+(self.first[1]+remaining)*1000
                        while (left := deadline-monotonic_ns()) > 0:
                            await asyncio.sleep(left/1e9)
                        self.extra = (monotonic_ns()-queued)//1000
                    await send(raw)

                peer.recv, peer.send = read, write
            yield peer


async def series(client, servers, receipt):
    import psutil
    rows = []
    for serial, (mode,busy) in enumerate(PLAN):
        start = monotonic_ns()
        active = asyncio.Event()

        def clock():
            return (monotonic_ns()-start)//1000

        async def sprint():
            if busy:
                await asyncio.wait_for(active.wait(),8)
            url,tls,cookies,server = servers[0]
            p = Probe(client,mode)
            row = await brake.course.room(p,url,tls,cookies,server,receipt,brake.CASE,'brake',serial,leave=True)
            assert p.tap.seats == 16
            row.update(mode=mode,writes=p.tap.writes,firstSprint=p.first,extraWaitUs=p.extra,
                       firstWriteUs=(p.tap.start[0]-start)//1000,measurement=None)
            row['measurement'] = brake.measure(row)
            return row

        async def load():
            if not busy:
                return None
            url,tls,cookies,server = servers[1]
            tap = Workload(client,clock)
            tap.active = active
            before = brake.course.cpu_ms(server)
            row = await order.trial(tap,url,tls,cookies,receipt,'melbourne',5,2*serial+1)
            row.update(serverCpuUs=round(1000*(brake.course.cpu_ms(server)-before)))
            return row,tap

        psutil.cpu_percent()
        row, background = await asyncio.gather(sprint(),load())
        row.update(elapsedUs=clock(),hostBusyPct=psutil.cpu_percent(),load=None)
        if background:
            row['load'], tap = background
            tap.attach(row['load'])
        print(serial,mode,busy,row['hostBusyPct'],row['firstSprint'],row['measurement'],flush=True)
        rows.append(row)
    return rows


def run(game, receipt):
    import crossing_wss as w
    import psutil
    inventory = game/'SHA256SUMS'
    assert sha256(inventory.read_bytes()).hexdigest() == receipt['inventorySha256']
    expected = {s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()}
    expected['SHA256SUMS'] = receipt['inventorySha256']
    assert expected['PrismYard.Server.dll'] == receipt['serverSha256'] and w.package.hashes(game)==expected
    servers = []
    with ExitStack() as stack:
        for count in (16,10):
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
                           and Path(p.cwd()).resolve()==game and all(p != s[-1] for s in servers)]
                users = [w.Account() for _ in range(count)]
                cookies = [u.enter(url,tls,sink,'code' if i%2 else 'link') for i,u in enumerate(users)]
                assert len({u.profile for u in users}) == count and sink.messages.empty()
                servers.append((url,tls,cookies,server))
        rows = asyncio.run(series(w,servers,receipt))
    assert w.package.hashes(game)==expected
    # Embed one anonymized historical record for direct offline comparison.
    old = json.loads((brake.course.ROOT/'entryfire/brake-loaded.json').read_bytes())['rows'][3]
    return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
                inventorySha256=receipt['inventorySha256'],world='melbourne',revision=receipt['worlds']['melbourne'],
                loopbackOnly=True,wss=True,installationUnchanged=True,columns=brake.course.COLUMNS,
                writeColumns=brake.WRITE_COLUMNS,confirmedHoldUs=CONFIRM_US,oldMiss=old,rows=rows)


def free_path(row):
    """Validate straight pre-wall motion, never substituting a miss for contact."""
    info = row['measurement']
    assert info == brake.measure(row)
    inferred = info['freeHoldEstimateUs']
    assert info['gapUm'] > 0 and 0 < inferred < brake.THRESHOLD*1e6
    lo, hi = info['startWindowMs']
    left, right = info['stopWindowMs']
    assert left-hi <= inferred/1000 <= right-lo
    last = 0
    for f in row['frames']:
        x,z,hit = f[4:7]
        assert not hit and z < brake.WALL_Z
        assert abs((x-8000000)*cos(brake.YAW)-(z+24000000)*sin(brake.YAW)) < 1
        assert last <= brake.travel(f) < brake.REACH*1e6
        last = brake.travel(f)
    return inferred


def historical(row):
    assert sha256(json.dumps(row,sort_keys=True,separators=(',',':')).encode()).hexdigest() == ARCHIVED
    try:
        brake.check_row(row,row['revision'])
    except AssertionError as exc:
        assert exc.args == (('normal','required wall contact missing',row['measurement']),)
    else:
        raise AssertionError('The original normal trial must still fail its contact check')
    estimate = free_path(row)
    info = row['measurement']
    assert info['sentHoldUs'] > brake.THRESHOLD*1e6 > estimate
    return dict(sentUs=info['sentHoldUs'],estimatedUs=estimate,gapUm=info['gapUm'])


def verify(data, folder):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert Path(folder).is_dir()
    assert data['loopbackOnly'] and data['wss'] and data['installationUnchanged'] and data['world']=='melbourne'
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    for key in ('archiveSha256','serverSha256','inventorySha256','revision'):
        assert re.fullmatch('[0-9a-f]{64}',data[key])
    assert not re.search(r'://|@|127\.0\.0\.1|cookie|password|returnProof|profileId|SPRINT-|ORDER-',
                         json.dumps(data), re.I)
    assert data['columns']==brake.course.COLUMNS and data['writeColumns']==brake.WRITE_COLUMNS
    assert data['confirmedHoldUs']==CONFIRM_US
    recorded = historical(data['oldMiss'])
    rows = data['rows']
    assert [(r['mode'], r['load'] is not None) for r in rows] == PLAN
    metrics = defaultdict(list)
    overlap, results = [], {}
    for row in rows:
        mode = row['mode']
        info = brake.check_row(row,data['revision'])
        assert 0 <= row['hostBusyPct'] <= 100
        first, stamp, distance = row['firstSprint']
        first_frame = next(f for f in row['frames'] if f[7])
        assert 0 <= first <= first_frame[0]
        if not any(row['unmatched']):
            assert first == first_frame[0] and abs(distance-brake.travel(first_frame)) < 2
        assert 0 <= distance and 0 <= stamp <= info['sentHoldUs']
        if mode == 'confirmed':
            assert info['sentHoldUs'] >= stamp+max(0,CONFIRM_US-ramp_us(distance))
            assert 0 <= row['extraWaitUs'] <= info['sentHoldUs']
        else:
            assert row['extraWaitUs'] == 0
        if info['firstContactMs'] is None:
            assert mode=='delayed'
            free_path(row)
        else:
            first_hit = next(f for f in row['frames'] if f[6])
            assert first_hit[5] == brake.WALL_Z
        a = row['firstWriteUs']
        b = a+info['sentHoldUs']
        assert 0 < a < b < row['elapsedUs']
        load = row['load']
        if load:
            order.check_room(load,data['revision'],row['elapsedUs'],metrics)
            times = load['arrivalUs']
            assert max(t[0] for t in times) <= a < b <= min(t[-1] for t in times)
            overlap.append(min(t[-1] for t in times)-a)
    for mode in MODES:
        runs = [r for r in rows if r['mode']==mode]
        durations = [r['measurement']['sentHoldUs'] for r in runs]
        hits = [r['measurement']['firstContactMs'] is not None for r in runs]
        results[mode] = dict(rooms=len(runs),contacts=sum(hits),busyContacts=sum(
            hit for hit,r in zip(hits,runs) if r['load']),holdRangeUs=[min(durations),max(durations)])
    assert sum(metrics['deliveries']) == len(overlap)*160
    return dict(rooms=len(rows),frames=sum(len(r['frames']) for r in rows),
                unmatched=sum(sum(r['unmatched']) for r in rows),thresholdUs=round(brake.THRESHOLD*1e6),
                original=recorded,orderRooms=len(overlap),minOverlapUs=min(overlap),
                ordered=sum(metrics['deliveries']),orderedMissing=0,intermediateMissing=sum(metrics['missing']),
                **results)



if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use a new directory outside the game with assertions enabled.')
    args.out.mkdir(parents=True)
    data = run(args.game.resolve(), json.loads(args.receipt.read_bytes()))
    (args.out/'summary.json').write_bytes((json.dumps(data, separators=(',',':'))+'\n').encode())

    print(verify(data,args.out))
