"""Measure isolated 8v8 rooms using independent verified loopback sessions."""
import argparse
import asyncio
from contextlib import AsyncExitStack
from functools import lru_cache
from hashlib import sha256
import json
import math
from pathlib import Path
from time import perf_counter as now, sleep

import psutil
from websockets.asyncio.client import connect
from roundtrip_wire import Seat,player_sessions
from continuity_ranked import private_build

ROOT=Path('.local-check/safestop-final/rooms').resolve()
N=16
SECONDS=8.0


def ms(delta):
    return round(delta*1000,3)


def movement(step):
    # 160 ms refresh keeps the held axes current. Let players settle before firing.
    return dict(forward=.32 if step<3 else .24 if 40<=step<43 else 0,
                strafe=.24 if 7<=step<12 or 32<=step<35 else -.24 if 12<=step<17 else 0,
                crouch=22<=step<26,sprint=40<=step<43)


class Room:
    def __init__(self,code,sessions,echo,*,compressed_seats=15):
        if type(compressed_seats) is not int or not 0<=compressed_seats<=N:
            raise ValueError(f'compressed_seats must be an integer from 0 to {N}')
        self.compressed_seats=compressed_seats
        self.code=code
        self.sessions=sessions
        self.echo=echo
        self.sockets=[]
        self.ids=[]
        self.teams=[]
        self.tasks=[]
        self.latest=[None]*N
        self.sent=[0]*N
        self.payload=[0]*N
        self.echoed=[0]*N
        self.hints=[0]*N
        self.counts=[0]*N
        self.sizes=[0]*N
        self.actions={}
        self.receipts=[{} for _ in range(N)]
        self.gaps=[[] for _ in range(N)]
        self.travel=[0]*N
        self.seen=[set() for _ in range(N)]
        self.ordered=[[] for _ in range(N)]
        self.private=set()
        self.active=False

    async def open(self,stack,url):
        for index,cookie in enumerate(self.sessions):
            address='ws'+url[4:]+f'/ws/{self.code}?size=8&world=tokyo&gameMode=casual&name=Courier{index}'
            ws=await stack.enter_async_context(connect(address,origin=url,proxy=None,
                additional_headers={'Cookie':cookie},compression='deflate' if index<self.compressed_seats else None,
                create_connection=Seat,close_timeout=2,max_queue=96))
            offer=ws.response.headers.get('Sec-WebSocket-Extensions','')
            assert ('permessage-deflate' in offer and 'server_no_context_takeover' in offer)==(index<self.compressed_seats)
            hello=json.loads(await asyncio.wait_for(ws.recv(),5))
            assert hello['type']=='welcome' and not hello.get('returned',False)
            self.sockets.append(ws)
            self.ids.append(hello['id'])
            self.teams.append(hello['team'])
        assert sorted(self.teams)==['amber']*8+['cyan']*8

        # Validate/decode shared payloads once per distinct byte string. Each reader
        # independently measures its own socket, observed events and arrival clock.
        @lru_cache(32)
        def parse(raw):
            s=json.loads(raw)
            if s['phase']=='waiting':
                return None
            assert s['type']=='state' and s['phase']=='playing' and s['roomConfig']['teamSize']==8
            assert s['activeCount']==N and s['heldCount']==0
            assert [p['id'] for p in s['players']]==self.ids
            assert [p['team'] for p in s['players']]==self.teams
            assert all(not p['isBot'] and p['activeSlot']==19 for p in s['players'])
            assert s['scores']==dict(cyan=0,amber=0)
            return s,tuple(p['pulseSequence'] for p in s['players']),sha256(raw).digest()

        async def read(i,ws):
            last=None
            shots=(0,)*N
            while True:
                raw=await ws.recv(decode=False)
                at=now()
                info=parse(raw)
                if not info:
                    assert self.latest[i] is None
                    continue
                state,current,stamp=info
                prior=self.latest[i]
                self.latest[i]=state
                if prior:
                    assert state['roundId']==prior['roundId'] and state['matchId']==prior['matchId']
                if state['teamPings']:
                    assert self.teams[i]==self.teams[0] and len(state['teamPings'])==1
                    self.private.add(i)
                if not self.active:
                    continue
                if last is not None:
                    self.gaps[i].append(ms(at-last))
                last=at
                self.counts[i]+=1
                self.sizes[i]+=len(raw)
                if self.echo:
                    hint=state['inputTimeMs']
                    assert isinstance(hint,(float,int)) and hint>=prior['inputTimeMs']
                    self.hints[i]+=1
                p=state['players'][i]
                x,z=self.positions[i]
                if not shots[i]:
                    self.travel[i]=max(self.travel[i],math.hypot(p['x']-x,p['z']-z))
                flags=self.seen[i]
                if not p['grounded']:
                    flags.add('jump')
                if p['sprinting']:
                    flags.add('sprint')
                if p['crouching']:
                    flags.add('crouch')
                if p['longAmmo']['reloading']:
                    flags.add('reload')
                if current!=shots:
                    changed,=[k for k in range(N) if current[k]!=shots[k]]
                    assert current[changed]==shots[changed]+1
                    key=changed,current[changed]
                    assert key in self.actions
                    self.receipts[i][key]=ms(at-self.actions[key])
                    self.ordered[i].append(stamp)
                    shots=current

        self.tasks=[asyncio.create_task(read(i,ws)) for i,ws in enumerate(self.sockets)]

    def healthy(self):
        for task in self.tasks:
            if task.done():
                task.result()
                raise RuntimeError('Reader stopped')

    async def send(self,i,kind,**fields):
        self.sent[i]+=1
        message=dict(type=kind,sequence=self.sent[i],**fields)
        if self.echo and kind in ('input','jump','pulse'):
            message['seenTimeMs']=self.latest[i]['inputTimeMs']
            self.echoed[i]+=1
        text=json.dumps(message,separators=(',',':'))
        if self.active:
            self.payload[i]+=len(text.encode())
        await self.sockets[i].send(text)

    def begin(self):
        self.bytes=[ws.received for ws in self.sockets]
        self.remaining=[s['remaining'] for s in self.latest]
        self.positions=[(p['x'],p['z']) for p in self.latest[0]['players']]
        self.yaw=[p['yaw']+math.pi for p in self.latest[0]['players']]
        self.active=True

    async def issue(self,action,arg):
        if action=='input':
            for i in range(N):
                await self.send(i,'input',yaw=self.yaw[i],**movement(arg))
        elif action=='pulse':
            index,n=arg
            self.actions[index,n]=now()
            await self.send(index,'pulse')
        else:
            for i in range(N):
                await self.send(i,action)

    def end(self):
        self.active=False
        self.network=[ws.received-start for ws,start in zip(self.sockets,self.bytes)]
        self.progress=[start-s['remaining'] for start,s in zip(self.remaining,self.latest)]
        for s in self.latest:
            for p in s['players']:
                mag=p['longAmmo']
                assert p['pulseSequence']==10 and p['lastLongUse']['outcome']=='miss'
                assert mag['loaded']==10 and mag['reserve']==16 and mag['reloadCompletedSequence']==1
                assert not p['sprinting'] and not p['crouching'] and p['grounded'] and p['landingSequence']==1
        assert all(x==self.ordered[0] for x in self.ordered) and len(self.ordered[0])==160
        assert all(flags=={'jump','sprint','crouch','reload'} for flags in self.seen),self.seen
        assert min(self.travel)>.02,self.travel

    def result(self):
        assert self.private=={i for i in range(N) if self.teams[i]==self.teams[0]}
        return dict(states=self.counts,decodedBytes=self.sizes,receivedBytes=self.network,
                    commandJSONBytes=self.payload,echoes=self.echoed,timedFrames=self.hints,
                    progress=self.progress,travel=[round(v,3) for v in self.travel],
                    privateRecipients=len(self.private),sequences=[p['pulseSequence'] for p in self.latest[0]['players']],
                    stateGapsMs=self.gaps,shotFeedHash=sha256(b''.join(self.ordered[0])).hexdigest(),
                    ownMs=[self.receipts[key[0]][key] for key in self.actions],
                    allMs=[max(r[key] for r in self.receipts) for key in self.actions])


def schedule():
    events=[(i*.16,'input',i) for i in range(50)]
    events.extend([(2.25,'jump',0),(5.15,'reload',0)])
    for shot,t in enumerate([.7,1.22,1.74,2.45,2.97,3.49,4.01,4.53,6.8,7.32],1):
        for i in range(N):
            events.append((t+.012*i,'pulse',(i,shot)))
    return sorted(events)


def cpu(process):
    value=process.cpu_times()
    return value.user+value.system


async def trial(url,sessions,process,index,room_count,echo,*,compressed_seats=15):
    rooms=[Room(f'SAFE-{index}-{i}',sessions[N*i:N*(i+1)],echo,compressed_seats=compressed_seats)
           for i in range(room_count)]
    async with AsyncExitStack() as stack:
        try:
            for room in rooms:
                await room.open(stack,url)
            until=now()+6
            while not all(all(r.latest) for r in rooms):
                for r in rooms:
                    r.healthy()
                if now()>until:
                    raise RuntimeError('Joining all rooms timed out')
                await asyncio.sleep(.02)
            await asyncio.sleep(.75)
            assert len({p for r in rooms for p in r.ids})==room_count*N
            assert len({r.latest[0]['matchId'] for r in rooms})==room_count
            rss=[]
            async def sample():
                while True:
                    rss.append(process.memory_info().rss)
                    await asyncio.sleep(.08)

            sampler=asyncio.create_task(sample())
            try:
                for r in rooms:
                    r.begin()
                drift=[]
                c0=cpu(process)
                start=now()
                for delay,kind,arg in schedule():
                    await asyncio.sleep(max(0,start+delay-now()))
                    drift.append(ms(now()-start-delay))
                    for room in rooms:
                        room.healthy()
                        await room.issue(kind,arg)
                await asyncio.sleep(max(0,start+SECONDS-now()))
                elapsed=now()-start
                used=cpu(process)-c0
                for room in rooms:
                    room.healthy()
                    room.end()
            finally:
                sampler.cancel()
                await asyncio.gather(sampler,return_exceptions=True)
            # Private marker probe outside the measured interval.
            for room in rooms:
                await room.send(0,'ping')
            await asyncio.sleep(.35)
            for room in rooms:
                room.healthy()
            return dict(elapsedMs=ms(elapsed),serverCpuMs=ms(used),workingSetSamples=rss,
                        sendDriftMs=drift,rooms=[room.result() for room in rooms])
        finally:
            tasks=[t for room in rooms for t in room.tasks]
            for t in tasks:
                t.cancel()
            await asyncio.gather(*tasks,return_exceptions=True)
            await asyncio.gather(*(ws.close() for r in rooms for ws in r.sockets),return_exceptions=True)


def run(package,side,folder,single=False):
    echo=side!='before'
    path=folder/side
    path.mkdir(parents=True,exist_ok=True)
    output=dict(server=sha256((package/'PrismYard.Server.dll').read_bytes()).hexdigest(),echo=echo,
                logicalProcessors=psutil.cpu_count(),trials=[])
    with private_build(package,path) as url:
        process,=[p for p in psutil.Process().children() if p.name()=='PrismYard.Server.exe' and p.cmdline()[-1]==url]
        sessions=[]
        for session in player_sessions(url):
            sessions.append(session)
            if len(sessions)==1:
                # Both register and verify have a 20/minute local quota.
                # Start a second batch only after the first window closes.
                next_window=now()+62
        print('First 16 verified sessions ready',flush=True)
        for index,n in enumerate([1] if single else [1,2,2,1]):
            if not single and index==(0 if side=='repeat' else 1):
                sleep(max(0,next_window-now()))
                sessions.extend(player_sessions(url))
                assert len(set(sessions))==32
                print('All 32 verified sessions ready',flush=True)
            record=asyncio.run(trial(url,sessions,process,index,n,echo))
            output['trials'].append(record)
            print(index+1,n,'rooms',record['elapsedMs'],'ms',record['serverCpuMs'],'cpu ms',
                  [min(r['states']) for r in record['rooms']],max(record['sendDriftMs']),flush=True)
            name='single.json' if single else 'record.json'
            (path/name).write_text(json.dumps(output),encoding='utf8')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('package',type=Path)
    p.add_argument('side',choices=('before','after','repeat'))
    p.add_argument('--out',type=Path,default=ROOT)
    p.add_argument('--single',action='store_true',help='One room and 16 profiles for a quick regression check.')
    a=p.parse_args()
    run(a.package,a.side,a.out.resolve(),a.single)
