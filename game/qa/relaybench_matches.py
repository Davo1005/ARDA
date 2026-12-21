"""Two simultaneous 90 s 8v8 rounds per trial on the verified Windows ZIP."""
from argparse import ArgumentParser
import asyncio
from contextlib import AsyncExitStack
from functools import lru_cache
from hashlib import sha256
import json
import math
from pathlib import Path
import tempfile
from time import perf_counter as now, sleep

import psutil
from roundtrip_wire import Seat, connect, player_sessions, playing
from safestop_rooms import cpu, movement, ms
from trigger_upgrade import extract
from verify_web_package import DLL, environment, hashes, local_game


def stream_plan():
    # Refresh held stances at the game's cadence. Spread volleys across the full round.
    plan = []
    for offset in (0, 30, 60):
        for step in range(50):
            move = movement(step)
            if offset:
                move.update(forward=0, strafe=0, sprint=False)
            plan.append((offset+1+step*.16, 'input', None, move))
        plan.append((offset+3.25, 'jump', None, {}))
        for shot in range(8):
            for player in range(16):
                plan.append((offset+2+shot*3+.012*player, 'pulse', player, {}))
        plan.append((offset+25, 'reload', None, {}))
    return sorted(plan)


class Match:
    def __init__(self, code, profiles):
        self.code = code
        self.profiles = profiles
        self.peers = []
        self.actions = {}
        self.fired = [0]*16
        self.sequence = [0]*16
        self.latest = [None]*16
        self.watchers = []

    async def join(self, stack, url, compression):
        for i, cookie in enumerate(self.profiles):
            enabled = compression and i < 15
            peer = await stack.enter_async_context(connect(
                'ws'+url[4:]+f'/ws/{self.code}?size=8&world=tokyo&gameMode=casual&name=Courier{i}',
                origin=url, proxy=None, additional_headers={'Cookie':cookie},
                compression='deflate' if enabled else None, create_connection=Seat,
                close_timeout=2, max_queue=128))
            offer = peer.response.headers.get('Sec-WebSocket-Extensions','')
            assert ('permessage-deflate' in offer) == enabled
            assert not enabled or 'server_no_context_takeover' in offer
            assert json.loads(await asyncio.wait_for(peer.recv(),5))['type']=='welcome'
            self.peers.append(peer)
        states = await asyncio.gather(*(playing(p) for p in self.peers))
        assert states[1:] == states[:-1]
        self.initial = states[0]
        players = self.initial['players']
        assert len(players)==16 and all(not p['isBot'] and p['activeSlot']==19 for p in players)
        assert sorted(p['team'] for p in players)==['amber']*8+['cyan']*8
        self.yaw = [p['yaw']+math.pi for p in players]
        self.latest = [self.initial['inputTimeMs']]*16

    def begin(self):
        @lru_cache(32)
        def parse(raw):
            state = json.loads(raw)
            assert state['matchId']==self.initial['matchId'] and state['roundId']==self.initial['roundId']
            assert state['activeCount']==16 and state['heldCount']==0 and not state['teamPings']
            assert state['scores']=={'amber':0,'cyan':0}
            assert [(p['id'],p['team']) for p in state['players']]==[(p['id'],p['team']) for p in self.initial['players']]
            return state, tuple(p['pulseSequence'] for p in state['players']), sha256(raw).digest()

        async def observe(index, peer):
            prior = (0,)*16
            decoded = 0
            first = peer.received
            accepted = {}
            digest = sha256()
            last = None
            gaps = []
            stances = set()
            while True:
                raw = await peer.recv(decode=False)
                at = now()
                state, counts, stamp = parse(raw)
                decoded += len(raw)
                if last is not None:
                    gaps.append(ms(at-last))
                last = at
                assert state['inputTimeMs'] >= self.latest[index]
                self.latest[index] = state['inputTimeMs']
                player = state['players'][index]
                if player['crouching']: stances.add('crouch')
                if player['sprinting']: stances.add('sprint')
                if not player['grounded']: stances.add('jump')
                if player['longAmmo']['reloading']: stances.add('reload')
                if prior != counts:
                    changed, = [i for i in range(16) if prior[i]!=counts[i]]
                    assert counts[changed]==prior[changed]+1
                    key = changed, counts[changed]
                    accepted[key] = ms(at-self.actions[key])
                    digest.update(stamp)
                    prior = counts
                if state['phase']=='finished':
                    assert state['remaining']==0 and state['matchCompleted'] and state['winner'] is None
                    assert counts==(24,)*16 and len(accepted)==384
                    assert stances=={'sprint','jump','reload','crouch'}
                    for p in state['players']:
                        mag = p['longAmmo']
                        assert mag['loaded']==12 and mag['reserve']==0
                        assert mag['reloadCompletedSequence']==3 and p['landingSequence']==3
                    return dict(decoded=decoded, wire=peer.received-first, events=digest.hexdigest(),
                                delays=accepted, gaps=gaps)
                assert state['phase']=='playing'

        self.watchers = [asyncio.create_task(observe(i,p)) for i,p in enumerate(self.peers)]

    async def stop_readers(self):
        # The normal path awaits every result. An early failed assertion must also
        # stop sibling readers before the stack disposes their sockets.
        for task in self.watchers:
            task.cancel()
        await asyncio.gather(*self.watchers, return_exceptions=True)

    async def issue(self, kind, who, fields):
        for i in range(16) if who is None else [who]:
            self.sequence[i] += 1
            data = dict(type=kind, sequence=self.sequence[i], **fields)
            if kind=='input':
                data['yaw'] = self.yaw[i]
            if kind!='reload':
                data['seenTimeMs'] = self.latest[i]
            if kind=='pulse':
                self.fired[i] += 1
                self.actions[i,self.fired[i]] = now()
            await self.peers[i].send(json.dumps(data,separators=(',',':')))

    async def result(self):
        rows = await asyncio.gather(*self.watchers)
        assert len({r['events'] for r in rows})==1
        return dict(decoded=[r['decoded'] for r in rows],wire=[r['wire'] for r in rows],
                    frames=[len(r['gaps'])+1 for r in rows],maxGap=[max(r['gaps']) for r in rows],
                    orderedShots=rows[0]['events'],reloadsPerSeat=3,jumpsPerSeat=3,
                    lastObserver=[max(r['delays'][key] for r in rows) for key in self.actions])

    async def restart(self):
        await self.peers[0].send(json.dumps(dict(type='restart',sequence=self.sequence[0]+1)))
        states = await asyncio.gather(*(playing(p) for p in self.peers))
        assert states[1:]==states[:-1]
        assert states[0]['roundId']!=self.initial['roundId'] and states[0]['matchId']!=self.initial['matchId']
        assert all(p['weaponReady'] and p['longAmmo']['loaded']==12 and p['longAmmo']['reserve']==24
                   for p in states[0]['players'])

def counters(path):
    lines = path.read_bytes().split(b'\n')[:-1]
    return [list(map(int,line.split(b','))) for line in lines]


async def window(url, profiles, process, iteration, compressed, samples):
    games = [Match(f'RB-{iteration}-{i}',profiles[16*i:16*(i+1)]) for i in range(2)]
    async with AsyncExitStack() as stack:
        await asyncio.gather(*(g.join(stack,url,compressed) for g in games))
        assert len({g.initial['matchId'] for g in games})==2
        assert len({p['id'] for g in games for p in g.initial['players']})==32
        for g in games:
            g.begin()
            stack.push_async_callback(g.stop_readers)
        start_index = len(counters(samples))-1
        assert start_index>=0
        initial = cpu(process)
        started = now()
        drift = []
        rss = []
        for delay,kind,who,fields in stream_plan():
            await asyncio.sleep(max(0,started+delay-now()))
            drift.append(ms(now()-started-delay))
            for game in games:
                for watcher in game.watchers:
                    if watcher.done():
                        watcher.result()
                        raise RuntimeError('Game feed closed before the round ended')
                await game.issue(kind,who,fields)
            if not rss or now()-started >= len(rss):
                rss.append(process.memory_info().rss)
        results = await asyncio.wait_for(asyncio.gather(*(g.result() for g in games)),12)
        elapsed = now()-started
        used = cpu(process)-initial
        runtime = counters(samples)[start_index:]
        assert 88<elapsed<94 and len(runtime)>300
        runtime = [[t-runtime[0][0], *values] for t,*values in runtime]
        await asyncio.wait_for(asyncio.gather(*(g.restart() for g in games)),6)
        return dict(compressedSeats=15 if compressed else 0, rooms=results, rematch=True, drift=drift,
                    elapsedMs=ms(elapsed), serverCpuMs=ms(used), workingSet=rss, runtime=runtime)


def run(work, manifest, hook, target):
    app = work/'server'
    pkg, files = extract(manifest.resolve(),app)
    assert pkg['serverSha256']==files[DLL]
    samples = work/'runtime.csv'
    env = environment(work)
    env.update(DOTNET_STARTUP_HOOKS=str(hook.resolve(strict=True)),ARDA_TEST_COUNTERS=str(samples))
    data = dict(assembly=files[DLL],archive=pkg['sha256'],commit=pkg['commit'],
                processors=psutil.cpu_count(),windows=[])
    with local_game(work,app,env) as connection:
        url = 'http://127.0.0.1:'+str(connection.port)
        proc, = [p for p in psutil.Process().children() if p.name()=='dotnet.exe' and DLL in p.cmdline()]
        assert len(counters(samples))>0
        profiles = list(player_sessions(url))
        print('First 16 players verified. Waiting for the next registration window.',flush=True)
        sleep(62)
        profiles.extend(player_sessions(url))
        assert len(set(profiles))==32
        print('32 profiles ready.',flush=True)
        for number,compressed in enumerate([True,False,False,True],1):
            print('Starting two full rooms',number, compressed,flush=True)
            trial = asyncio.run(window(url,profiles,proc,number,compressed,samples))
            data['windows'].append(trial)
            target.write_text(json.dumps(data),encoding='utf8')
            print(number,'CPU ms',trial['serverCpuMs'],'seconds',trial['elapsedMs']/1000,
                  'accepted',sum(len(r['lastObserver']) for r in trial['rooms']),flush=True)
            sleep(2)
    assert hashes(app)==files
    data['installationUnchanged'] = True
    target.write_text(json.dumps(data),encoding='utf8')


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('manifest',type=Path)
    parser.add_argument('counters',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions.')
    with tempfile.TemporaryDirectory() as temp:
        run(Path(temp).resolve(),args.manifest,args.counters,args.output)
