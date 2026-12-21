"""Compare the old threaded upgrade with ordered and asynchronous local clients.

Serve only the verified internal package, on loopback, with a temporary TLS
certificate. Keep only timings and counts. Never export logs or wire events.
"""
from argparse import ArgumentParser
import asyncio
import json
from pathlib import Path
import platform
import re
import ssl
from statistics import median
from tempfile import TemporaryDirectory
from threading import Event
from time import monotonic

import websockets
from websockets.asyncio.client import ClientConnection as AsyncClient
from websockets.sync.client import ClientConnection as ThreadedClient, connect
import crossing_wss as w

TIMEOUT = 8


class Ordered(ThreadedClient):
    """Diagnostic control only. Change when the first threaded read can begin."""

    def __init__(self, *args, **kwargs):
        self.written = Event()
        super().__init__(*args, **kwargs)

    def send_data(self):
        super().send_data()
        self.written.set()

    def recv_events(self):
        if not self.written.wait(TIMEOUT):
            self.close_socket()
            return
        super().recv_events()


def threaded(context, endpoint, options, elapsed, sample, ordered):
    class Measure(ssl.SSLSocket):
        def do_handshake(self, *args, **kwargs):
            super().do_handshake(*args, **kwargs)
            sample['tls'] = elapsed()

        def sendall(self, *args, **kwargs):
            sample.setdefault('write', elapsed())
            super().sendall(*args, **kwargs)
            sample.setdefault('sent', elapsed())

        def recv(self, *args, **kwargs):
            sample.setdefault('read', elapsed())
            chunk = super().recv(*args, **kwargs)
            if chunk:
                sample.setdefault('data', elapsed())
            return chunk

    original = context.sslsocket_class
    try:
        context.sslsocket_class = Measure
        client = Ordered if ordered else ThreadedClient
        with connect(endpoint, **options, create_connection=client) as peer:
            sample['upgrade'] = elapsed()
            welcome = json.loads(peer.recv(timeout=6))
            sample['welcome'] = elapsed()
            peer.close(1000, 'leave')
            return welcome
    finally:
        context.sslsocket_class = original


async def single_loop(endpoint, options, elapsed, sample):
    class Measure(AsyncClient):
        def connection_made(self, transport):
            sample['tls'] = elapsed()
            super().connection_made(transport)

        async def handshake(self, *args, **kwargs):
            sample['write'] = elapsed()
            await super().handshake(*args, **kwargs)

        def data_received(self, data):
            sample.setdefault('data', elapsed())
            super().data_received(data)

    async with w.async_connect(endpoint, **options, create_connection=Measure) as peer:
        sample['upgrade'] = elapsed()
        welcome = json.loads(await asyncio.wait_for(peer.recv(), 6))
        sample['welcome'] = elapsed()
        await peer.close(1000, 'leave')
        return welcome


def markers(lines):
    """Return milliseconds relative to TCP acceptance, from one isolated request."""
    names = {
        'accepted': 'Kestrel.Connections[39]',
        'tls': 'HttpsConnectionMiddleware[3]',
        'endpoint': 'EndpointMiddleware[0]',
        'disconnect': 'Kestrel.Connections[10]',
    }
    result = {}
    for line in lines.splitlines():
        for key, marker in names.items():
            if marker not in line or (key == 'endpoint' and '/ws/{room}' not in line):
                continue
            if 'accepted' not in result and key != 'accepted':
                continue
            h, m, s, ms = map(int, re.match(r'^(\d\d):(\d\d):(\d\d)\.(\d{3}) ', line).groups())
            tick = ((h*60 + m)*60 + s)*1000 + ms
            if key == 'accepted':
                assert key not in result
                start = tick
            result[key] = (tick-start) % 86400000
    return result


async def read_markers(stream):
    # Console output is asynchronous. Wait for disconnection before starting
    # the next request so no other seat can supply this request's markers.
    stop = monotonic()+2
    chunk = b''
    while monotonic() < stop:
        chunk += stream.read()
        if b'Kestrel.Connections[10]' in chunk and b'Kestrel.Connections[39]' in chunk:
            summary = markers(chunk.decode('utf8'))
            if 'disconnect' in summary:
                return summary
        await asyncio.sleep(.005)
    raise AssertionError('Incomplete loopback timing markers')


async def exercise(url, tls, accounts, revision, log, mode, count):
    endpoint = 'wss'+url[5:]+'/ws/IDLE?world=yerevan&size=1&gameMode=casual'
    rows = []
    failure = None
    with log.open('rb') as stream:
        stream.seek(0, 2)
        for n in range(count):
            options = dict(origin=url, ssl=tls, proxy=None, subprotocols=[], max_queue=128,
                           additional_headers={'Cookie': accounts[n%2]}, close_timeout=2,
                           open_timeout=TIMEOUT, compression='deflate' if n%2 else None)
            sample = {}
            start = monotonic()

            def elapsed():
                return round((monotonic()-start)*1000, 3)

            try:
                if mode == 'asyncio':
                    welcome = await single_loop(endpoint, options, elapsed, sample)
                else:
                    welcome = threaded(tls, endpoint, options, elapsed, sample, mode == 'ordered')
            except TimeoutError as error:
                if mode != 'threaded' or str(error) != 'timed out while waiting for handshake response':
                    raise
                sample['timeout'] = elapsed()
                failure = dict(attempt=n+1, client=sample, server=await read_markers(stream))
                break
            assert welcome['type']=='welcome' and not welcome['returned'] and welcome['room']=='IDLE'
            assert welcome['mapRevision']==revision and welcome['returnProof']
            server = await read_markers(stream)
            assert set(server) == {'accepted','tls','endpoint','disconnect'}
            rows.append(dict(client=sample, server=server))
    print(mode, len(rows), 'welcomes', 'first timeout' if failure else 'complete', failure or '', flush=True)
    report = dict(successes=len(rows), failure=failure, samples=rows)
    if rows:
        for key in ('upgrade','welcome'):
            times = [r['client'][key] for r in rows]
            report[key] = dict(median=round(median(times),3), maximum=max(times))
    return report


def run(source, checkpoint, count, diagnose):
    assert re.fullmatch(r'[a-z0-9-]+', checkpoint)
    record = json.loads((w.ROOT/checkpoint/'internal-server.json').read_bytes())
    assert record == json.loads((source/'verification.json').read_bytes()) and record['internalOnly']
    report = dict(commit=record['commit'], sha256=record['sha256'], loopbackOnly=True,
                  python=platform.python_version(), websockets=websockets.__version__,
                  system=platform.system(), openssl=ssl.OPENSSL_VERSION, units='ms',
                  timeoutSeconds=TIMEOUT, attemptsPerMode=count, modes={})
    with TemporaryDirectory() as tmp, w.mailbox() as sink:
        work = Path(tmp)
        w.dispatch_stage.reopen(source, work)
        app = work/'extracted'
        initial = w.package.hashes(app)
        env = w.package.environment(work)
        tls = w.private_tls(work, env)
        for category in ('Server.Kestrel.Connections','Server.Kestrel.Https','Routing.EndpointMiddleware'):
            env['Logging__LogLevel__Microsoft.AspNetCore.'+category] = 'Debug'
        env.update(Logging__Console__FormatterName='simple',
                   Logging__Console__FormatterOptions__TimestampFormat='HH:mm:ss.fff ',
                   Logging__Console__FormatterOptions__SingleLine='true')
        with w.package.local_game(work, app, env, local_smtp_port=sink.server_address[1], tls_context=tls) as game:
            url = f'https://{w.ADDRESS}:{game.port}'
            accounts = [w.Account().enter(url,tls,sink,kind) for kind in ('code','link')]
            assert sink.messages.empty()
            for mode in (['threaded', 'ordered', 'asyncio'] if diagnose else ['asyncio']):
                report['modes'][mode] = asyncio.run(exercise(
                    url, tls, accounts, record['worlds']['yerevan'], work/'startup.log', mode, count))
        assert initial == w.package.hashes(app)
    return report


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--checkpoint', default='quickdraw')
    parser.add_argument('--count', type=int, default=256)
    parser.add_argument('--diagnose', action='store_true', help='Include both threaded controls')
    args = parser.parse_args()
    w.package.require(__debug__ and 1<=args.count<=512 and not args.out.exists(),
                      'Enable assertions, use 1 to 512 trials and a fresh output path')
    result = run(args.source.resolve(), args.checkpoint, args.count, args.diagnose)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x', encoding='utf8', newline='\n') as out:
        json.dump(result, out, indent=2)
        out.write('\n')
