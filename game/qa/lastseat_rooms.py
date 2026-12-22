"""Exercise simultaneous 8v8 departures, seat holds and team markers on two private rooms."""
from argparse import ArgumentParser
import asyncio
from contextlib import AsyncExitStack
from itertools import islice
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, sleep

from websockets.asyncio.client import connect
from websockets.exceptions import ConnectionClosed
from dispatch_stage import reopen
from roundtrip_wire import player_sessions
from trigger_upgrade import extract
from verify_web_package import DLL, environment, hashes, local_game


BASE = Path(__file__).resolve().parents[1]/'verification/arda-worlds/dispatchcheck/package'
TEAMS = ('cyan', 'amber')


def sessions(url):
    yield from player_sessions(url)
    print('First 16 profiles ready. Waiting for next registration window.',flush=True)
    sleep(62)
    yield from player_sessions(url)
    yield from islice(player_sessions(url), 4)


class Match:
    def __init__(self, stack, url, room, world, revision, accounts):
        self.stack = stack
        self.url = url
        self.room = room
        self.world = world
        self.revision = revision
        self.accounts = accounts
        self.peers = {}
        self.readers = {}
        self.current = {}
        self.welcome = {}
        self.states = [0]*16
        self.private = [0]*16
        self.stopping = set()

    def socket(self, index, previous=None, replacement=False):
        endpoint = f'/ws/{self.room}?name=Relay{index}&world={self.world}&size=8&gameMode=casual'
        protocols = []
        if previous:
            protocols.append('py-return.v1.'+previous['returnProof'])
            endpoint += '&preferredTeam='+previous['team']
        return connect('ws'+self.url[4:]+endpoint, origin=self.url, proxy=None,
                       additional_headers={'Cookie':self.accounts[index]}, subprotocols=protocols,
                       compression='deflate' if index < 14 and not replacement else None,
                       max_queue=128, close_timeout=2, open_timeout=5)

    async def join(self, index, resume=False, replacement=False, late=None):
        before = self.welcome[index] if resume else None
        peer = await self.stack.enter_async_context(self.socket(index, before or late, replacement))
        compressed = 'permessage-deflate' in peer.response.headers.get('Sec-WebSocket-Extensions','')
        assert compressed == (index < 14 and not replacement)
        welcome = json.loads(await asyncio.wait_for(peer.recv(),5))
        assert welcome['type']=='welcome' and welcome['room']==self.room
        assert welcome['returned']==resume and welcome['returnWindowSeconds']==30
        assert welcome['returnProof'] and welcome['mapRevision']==self.revision
        if resume:
            assert before['id']==welcome['id'] and before['team']==welcome['team']
            assert before['returnProof']!=welcome['returnProof']
        self.welcome[index] = welcome
        self.peers[index] = peer
        self.readers[index] = asyncio.create_task(self.watch(index, peer))

    async def watch(self, index, peer):
        own = self.welcome[index]
        try:
            async for payload in peer:
                state = json.loads(payload)
                assert state['type']=='state' and state['mapRevision']==self.revision
                assert state['roomConfig']['world']==self.world and state['roomConfig']['mode']=='casual'
                players = {p['id']:p for p in state['players']}
                assert len(players)==state['activeCount']==len(state['players'])
                assert len(players)+state['heldCount']<=16 and own['id'] in players
                assert players[own['id']]['team']==own['team']
                assert all(not p['isBot'] for p in players.values())
                marks = state['teamPings']
                assert len({m['sourceId'] for m in marks})==len(marks)
                for m in marks:
                    assert players[m['sourceId']]['team']==own['team']
                    assert 0<m['remainingMs']<=4000
                self.states[index] += 1
                self.private[index] += bool(marks)
                self.current[index] = state
        except ConnectionClosed:
            if peer not in self.stopping:
                raise
        assert peer in self.stopping, 'Unexpected end of room updates'

    async def wait(self, label, test, timeout=6):
        deadline = monotonic()+timeout
        while True:
            for task in self.readers.values():
                if task.done():
                    task.result()
            if self.current.keys()==self.peers.keys() and all(test(i,s) for i,s in self.current.items()):
                return
            if monotonic()>deadline:
                raise TimeoutError(f'{self.world} {label}, active observers {len(self.current)}')
            await asyncio.sleep(.012)

    async def send(self, indices, action, **fields):
        data = json.dumps(dict(type=action, **fields))
        await asyncio.gather(*(self.peers[i].send(data) for i in indices))

    async def drop(self, indices, kind):
        async def close(i):
            ws = self.peers.pop(i)
            self.stopping.add(ws)
            if kind=='transport':
                ws.transport.abort()
            elif kind=='tab':
                await ws.close(code=1001)
            else:
                await ws.close(code=1000, reason='Leave room')
            await asyncio.wait_for(self.readers.pop(i), 4)
            self.current.pop(i, None)
        await asyncio.gather(*(close(i) for i in indices))

    def roster(self):
        return {w['id']:w['team'] for i,w in self.welcome.items() if i in self.peers}

    async def converge(self, phase, held):
        seats = self.roster()
        assert len(seats)==len(self.peers)
        await self.wait('roster '+phase, lambda i,s:
                        s['phase']==phase and s['heldCount']==held and
                        {p['id']:p['team'] for p in s['players']}==seats)
        if phase=='playing':
            assert all(list(seats.values()).count(t)==8-held//2 for t in TEAMS)

    def pair(self, offset):
        return [[i for i in sorted(self.peers) if self.welcome[i]['team']==t][offset] for t in TEAMS]

    def identity(self):
        matches = {(s['matchId'],s['roundId']) for s in self.current.values()}
        assert len(matches)==1
        return matches.pop()

    def player(self, i, state):
        return next(p for p in state['players'] if p['id']==self.welcome[i]['id'])

    async def mark(self, indices):
        await self.send(indices, 'ping')
        def visible(i,s):
            expected = {self.welcome[k]['id'] for k in indices
                        if self.welcome[k]['team']==self.welcome[i]['team']}
            return {m['sourceId'] for m in s['teamPings']}==expected
        await self.wait('team marks',visible)

    async def seat_check(self):
        # A spare observer trying to join a full room must get no protected seat.
        async with self.socket(16) as peer:
            try:
                await asyncio.wait_for(peer.recv(),4)
            except ConnectionClosed as closed:
                assert closed.rcvd and closed.rcvd.code==1008
                assert closed.rcvd.reason=='Room is full.'
                return
            raise AssertionError('Reserved seat admitted an extra observer')

    async def volley(self, indices):
        # The first drops can finish before the previous shot cooldown ends.
        await self.wait('ready to fire',lambda j,s: all(
            self.player(i,s)['weaponReady'] for i in indices))
        counts = {i:self.player(i,self.current[i])['pulseSequence'] for i in indices}
        for i in indices:
            # Aim away from the opposing spawn. Only the first volley needs to turn.
            player = self.player(i,self.current[i])
            if not counts[i]:
                await self.send([i],'input',yaw=player['yaw']+math.pi,forward=0,strafe=0)
        await self.send(indices,'pulse')
        await self.wait('volley',lambda j,s: all(
            self.player(i,s)['pulseSequence']==count+1 for i,count in counts.items()))

    async def wave(self, step):
        away = self.pair(2*step)+self.pair(2*step+1)
        remaining = [i for i in self.peers if i not in away]
        match = self.identity()
        await self.mark(away)
        await self.wait('ready to reload',lambda j,s: all(
            self.player(i,s)['weaponReady'] for i in away))
        await self.send(away,'reload')
        await self.wait('pre-drop reload',lambda i,s:
                        all(self.player(k,s)['longAmmo']['reloading'] for k in away))
        before = {i:self.player(i,self.current[i]) for i in away}
        start = monotonic()
        kind = 'transport' if step%2==0 else 'tab'
        await self.drop(away, kind)
        await self.converge('playing',4)
        assert not any(s['teamPings'] for s in self.current.values())
        counts = self.states.copy()
        await self.seat_check()
        # New markers from a different pair must also reach the returning peers.
        keep = self.pair(0 if step>=2 else -1)
        await self.mark(keep)
        await self.volley(remaining)
        await self.wait('progress while held',lambda i,s: self.states[i]-counts[i]>=7)
        progress = min(self.states[i]-counts[i] for i in remaining)
        await asyncio.gather(*(self.join(i,resume=True) for i in away))
        await self.converge('playing',0)
        assert self.identity()==match
        for i,s in self.current.items():
            expected = {self.welcome[k]['id'] for k in keep if self.welcome[k]['team']==self.welcome[i]['team']}
            assert {m['sourceId'] for m in s['teamPings']}==expected
            for k in away:
                seat = self.player(k,s)
                assert all(seat[key]==before[k][key] for key in
                           ('spawnSequence','pulseSequence','team','activeSlot'))
                assert not any(seat[key] for key in ('sprinting','crouching'))
                assert not seat['longAmmo']['reloading']
                assert all(seat['longAmmo'][key]==before[k]['longAmmo'][key] for key in ('loaded','reserve'))
        elapsed = round((monotonic()-start)*1000)
        await self.send(away,'reload')
        await self.wait('new reload',lambda i,s: all(
            self.player(k,s)['longAmmo']['loaded']==12
            and self.player(k,s)['longAmmo']['reserve']==before[k]['longAmmo']['reserve']
            -(12-before[k]['longAmmo']['loaded']) for k in away))
        await self.volley(away)
        await self.wait('ping expiry',lambda i,s: not s['teamPings'])
        return dict(drop=kind, seats=4, plain=sum(i>=14 for i in away),
                    heldUpdatesMin=progress, returnMs=elapsed,
                    sameTeamAndRound=True, fullRefused=True, heldReloadCancelled=True,
                    expiredMarksCleared=True, reloadAndShotSeenBy=16)

    async def replace_pair(self):
        # The Leave button releases the seat immediately. Two new profiles fill it.
        departing = self.pair(0)
        old = self.identity()
        old_ids = {self.welcome[i]['id'] for i in departing}
        await self.mark(departing)
        await self.drop(departing,'leave')
        await self.converge('waiting',0)
        assert not any(s['teamPings'] for s in self.current.values())
        for i,j in zip(departing,(16,17),strict=True):
            self.accounts[i] = self.accounts[j]
        await asyncio.gather(*(self.join(i,replacement=True) for i in departing))
        await self.converge('playing',0)
        assert not old_ids.intersection(self.roster())
        assert self.identity()!=old
        await self.volley(sorted(self.peers))
        return dict(removed=2, immediateReplacements=2, freshSeries=True, accepted=16)

    async def expiry(self):
        away = self.pair(-1)
        old = self.identity()
        old_ids = {self.welcome[i]['id'] for i in away}
        await self.mark(away)
        started = monotonic()
        await self.drop(away,'tab')
        await self.converge('playing',2)
        counts = self.states.copy()
        await self.wait('reservation expiry',lambda i,s: s['phase']=='waiting' and s['heldCount']==0,36)
        duration = round((monotonic()-started)*1000)
        assert 30000<=duration<36000
        ticks = min(self.states[i]-counts[i] for i in self.peers)
        assert ticks>300
        # After the timeout the UI offers a fresh seat on the previous team.
        teams = {i:self.welcome[i]['team'] for i in away}
        async def return_late(i):
            previous = self.welcome[i]
            await self.join(i,resume=False,late=previous)
            assert self.welcome[i]['team']==teams[i]
        await asyncio.gather(*(return_late(i) for i in away))
        await self.converge('playing',0)
        assert not old_ids.intersection(self.roster()) and self.identity()!=old
        await self.volley(sorted(self.peers))
        return dict(expired=2, observedMs=duration, updatesMin=ticks, teamRestored=True,
                    newSeats=True, freshSeries=True, accepted=16)

    async def exercise(self):
        try:
            await asyncio.gather(*(self.join(i) for i in range(16)))
            await self.converge('playing',0)
            await self.volley(sorted(self.peers))
            waves = []
            for step in range(4):
                waves.append(await self.wave(step))
                print(self.world,'wave',step+1,'passed',flush=True)
            replacement = await self.replace_pair()
            expiry = await self.expiry()
            assert all(self.private)
            return dict(world=self.world, mapRevision=self.revision, waves=waves,
                        replacement=replacement, expiry=expiry, frames=self.states,
                        framesWithMarks=self.private)
        finally:
            self.stopping.update(self.peers.values())
            await asyncio.gather(*(ws.close(code=1000,reason='Leave room') for ws in self.peers.values()),
                                 return_exceptions=True)
            for reader in self.readers.values():
                reader.cancel()
            await asyncio.gather(*self.readers.values(),return_exceptions=True)


async def play(url, accounts, record):
    assert len(accounts)==len(set(accounts))==36
    async with AsyncExitStack() as stack:
        rooms = [Match(stack,url,code,world,record['worlds'][world],
                       accounts[i*16:i*16+16]+accounts[32+i*2:34+i*2])
                 for i,(world,code) in enumerate([('yerevan','ROSE-HALL'),('tokyo','COIL-HALL')])]
        tasks = [asyncio.create_task(room.exercise()) for room in rooms]
        try:
            return await asyncio.gather(*tasks)
        finally:
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks,return_exceptions=True)


def run(folder, label, *, checkpoint='dispatchcheck'):
    with TemporaryDirectory() as directory:
        work = Path(directory).resolve()
        game = work/'extracted'
        if checkpoint == 'dispatchcheck':
            receipt = BASE/('portable.json' if label == 'player' else 'verification.json')
        else:
            receipt = BASE.parents[1]/checkpoint/('player.json' if label == 'player' else 'internal-server.json')
        reference = json.loads(receipt.read_bytes())
        assert json.loads((folder/'verification.json').read_bytes())==reference
        if label=='player':
            record,_ = extract(folder/'verification.json',game)
        else:
            record,_ = reopen(folder,work)
        before = hashes(game)
        assert record['serverSha256']==before[DLL]
        with local_game(work,game,environment(work)) as server:
            url = 'http://127.0.0.1:'+str(server.port)
            profiles = list(sessions(url))
            rooms = asyncio.run(play(url,profiles,record))
        assert before==hashes(game)
    return dict(archive=record['sha256'],assembly=before[DLL],installationUnchanged=True,
                profiles=len(profiles), rooms=rooms)


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('kind',choices=['server','player'])
    parser.add_argument('folder',type=Path,help='Verified ZIP and verification.json directory')
    parser.add_argument('out',type=Path,help='New report JSON file')
    parser.add_argument('--checkpoint', choices=('dispatchcheck', 'seatclock', 'returnrace', 'playagain', 'stillaim', 'shiftfire', 'lastshot', 'mixedfire', 'marchline', 'glassrun', 'lockstep', 'firstdraw', 'drawclock', 'entryfire', 'lightpass', 'linewatch'), default='dispatchcheck')
    args = parser.parse_args()
    if not __debug__ or args.out.exists():
        parser.error('Enable assertions and select a new output file')
    report = run(args.folder.resolve(), args.kind, checkpoint=args.checkpoint)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open('x',encoding='utf8',newline='\n') as output:
        json.dump(report,output,indent=2)
        output.write('\n')
    print('Confirmed both 8v8 rooms, immediate replacements and late returns on',args.kind)
