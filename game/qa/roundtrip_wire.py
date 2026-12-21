"""Exercise all 16 seats with throwaway profiles on a private Windows publication."""
import argparse
import asyncio
from contextlib import AsyncExitStack
from hashlib import sha256
import json
from pathlib import Path
import statistics
import time

from playwright.sync_api import sync_playwright
import psutil
from websockets.asyncio.client import ClientConnection, connect
from frontline_load_check import local_build, register


class Seat(ClientConnection):
    # Meter only the incoming byte count at the transport boundary. No payload capture.
    received = 0

    def data_received(self, data):
        self.received += len(data)
        super().data_received(data)


def player_sessions(url):
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome",args=['--mute-audio']) as browser:
        for _ in range(16):
            page=browser.new_page()
            register(page,url)
            assert page.request.get(url+'/api/identity/me').json()['verified']
            session='; '.join(c['name']+'='+c['value'] for c in page.context.cookies(url))
            page.close()
            yield session


async def playing(seat):
    while True:
        state=json.loads(await asyncio.wait_for(seat.recv(),6))
        if state['type']=='state' and state['phase']=='playing':
            return state


async def measure(url,sessions,process,mode,attempt,active,world='tokyo'):
    # Keep one peer on plain frames to compare the same snapshots in the same room.
    async with AsyncExitStack() as room:
        members=[]
        teams=[]
        offers=[]
        for i,session in enumerate(sessions):
            address='ws'+url[4:]+f'/ws/RT{attempt}?size=8&world={world}&gameMode={mode}&name=Courier{i}'
            seat=await room.enter_async_context(connect(address,origin=url,proxy=None,
                additional_headers={'Cookie':session},compression='deflate' if i<15 else None,
                create_connection=Seat,close_timeout=2,max_queue=200))
            offers.append(seat.response.headers.get("Sec-WebSocket-Extensions",""))
            welcome=json.loads(await seat.recv())
            assert welcome['type']=='welcome'
            teams.append(welcome['team'])
            members.append(seat)
        assert teams.count('cyan')==teams.count('amber')==8
        assert all(('permessage-deflate' in s and 'server_no_context_takeover' in s)==active for s in offers[:-1])
        assert not offers[-1]
        first=await asyncio.gather(*(playing(s) for s in members))
        assert first[1:]==first[:-1] and len(first[0]['players'])==16
        assert all(not p['isBot'] for p in first[0]['players'])
        # Wake the engine and drain the initial roster broadcasts before counting.
        await asyncio.gather(*(playing(s) for s in members))
        start=[s.received for s in members]
        count=[0]*16
        sizes=[0]*16
        frames=[[] for _ in members]
        ordered=[[] for _ in members]
        pulses=[0]*16
        ping=[False]*16
        async def watch(i,seat):
            while True:
                frame=await asyncio.wait_for(seat.recv(),6)
                packet=json.loads(frame)
                if packet['type']=='consoleResult':
                    assert packet['ok']
                    break
                assert packet['type']=='state' and packet['phase']=='playing'
                assert len(packet['players'])==16
                count[i]+=1
                sizes[i]+=len(frame.encode())
                digest=sha256(frame.encode()).digest()
                frames[i].append(digest)
                shots=sum(p['pulseSequence'] for p in packet['players'])
                if shots!=pulses[i]:
                    assert shots==pulses[i]+1
                    ordered[i].append(digest)
                    pulses[i]=shots
            # The next broadcast contains the same roster at the ordered boundary.
            end=seat.received
            while True:
                state=await playing(seat)
                if state['teamPings']:
                    assert teams[i]==teams[0] and len(state['teamPings'])==1
                    ping[i]=True
                if state['players'][0]['crouching']:
                    return end

        readers=[asyncio.create_task(watch(i,s)) for i,s in enumerate(members)]
        cpu=process.cpu_times()
        t=time.monotonic()
        async def all_send(command):
            await asyncio.gather(*(seat.send(json.dumps(command)) for seat in members))
        await all_send(dict(type='input',forward=.3,strafe=0,yaw=1.35))
        await asyncio.sleep(.52)
        await all_send(dict(type='input',forward=0,strafe=0,yaw=1.35))
        for _ in range(3):
            await all_send(dict(type='pulse'))
            await asyncio.sleep(.44)
        await asyncio.sleep(.46)
        await members[0].send(json.dumps(dict(type='console',command='help')))
        await asyncio.sleep(.18)
        await members[0].send(json.dumps(dict(type='ping')))
        await asyncio.sleep(.16)
        await members[0].send(json.dumps(dict(type='input',forward=0,strafe=0,yaw=1.35,crouch=True)))
        end=await asyncio.gather(*readers)
        elapsed=time.monotonic()-t
        done=process.cpu_times()
        assert ping==[team==teams[0] for team in teams]
        assert min(pulses)==max(pulses)==48,pulses
        # PlayerOutbox can replace a pending periodic tick. Never allow missing
        # or reordered shot events. Require every shorter feed to be a byte-for-byte
        # subsequence of the longest feed, including both ends of the window.
        assert all(stream==ordered[0] for stream in ordered)
        longest=max(frames,key=len)
        for stream in frames:
            reference=iter(longest)
            assert stream[0]==longest[0] and stream[-1]==longest[-1],count
            assert all(digest in reference for digest in stream),count
        network=[b-a for a,b in zip(start,end)]
        assert min(count)>64 and min(network)>0
        ratio=statistics.median(network[:15])/network[-1]
        assert ratio<.5 if active else abs(ratio-1)<.05,ratio
        return dict(mode=mode,seats=len(members),publicStates=count[0],accepted=pulses[0],
                    sameStateStream=min(count)==max(count),perSeatStates=count,
                    sameOrderedShots=True,beaconRecipients=sum(ping),negotiated=sum(bool(s) for s in offers),
                    decodedStateBytes=sizes[0],transportBytes=network,
                    medianRatio=round(ratio,4),elapsed=round(elapsed,3),
                    processCpuMs=round((done.user+done.system-cpu.user-cpu.system)*1000,2),
                    rssMiB=round(process.memory_info().rss/2**20,2))


def run(package,active):
    with local_build(package) as url:
        process,=[p for p in psutil.Process().children() if p.name()=='PrismYard.Server.exe'
                  and p.cmdline()[-1]==url]
        sessions=list(player_sessions(url))
        samples=[]
        for i,mode in enumerate(('casual','gun-game','casual')):
            result=asyncio.run(measure(url,sessions,process,mode,i,active))
            print(result,flush=True)
            samples.append(result)
        return dict(server=sha256((package/'PrismYard.Server.dll').read_bytes()).hexdigest(),samples=samples)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--plain',action='store_true')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions.')
    data=run(args.package,not args.plain)
    args.out.write_bytes((json.dumps(data,indent=2)+'\n').encode())
