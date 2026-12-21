"""Compare a full 8v8 round, including the first state of the rematch."""
import argparse
import asyncio
from contextlib import AsyncExitStack
from hashlib import sha256
import json
from pathlib import Path
import time

import psutil
from frontline_load_check import local_build
from roundtrip_wire import connect, player_sessions, playing, Seat


async def match(package,url,sessions,process,active):
    async with AsyncExitStack() as room:
        seats=[]
        for i,session in enumerate(sessions):
            address='ws'+url[4:]+f'/ws/ROUNDTRIP?size=8&world=tokyo&gameMode=casual&name=Courier{i}'
            seat=await room.enter_async_context(connect(address,origin=url,proxy=None,
                additional_headers={'Cookie':session},compression='deflate',
                create_connection=Seat,close_timeout=2,max_queue=256))
            assert json.loads(await seat.recv())['type']=='welcome'
            assert ('permessage-deflate' in seat.response.headers.get('Sec-WebSocket-Extensions',''))==active
            seats.append(seat)
        frames=await asyncio.gather(*(playing(s) for s in seats))
        assert all(len(row['players'])==row['activeCount']==16 for row in frames)
        assert frames[1:]==frames[:-1]
        participants=frames[0]['players']
        assert sum(p['team']=='amber' for p in participants)==8
        assert not any(p['isBot'] for p in participants)
        async def watch(socket):
            count=0
            digest=sha256()
            size=0
            start=socket.received
            while True:
                raw=await asyncio.wait_for(socket.recv(),6)
                digest.update(raw.encode())
                size+=len(raw.encode())
                count+=1
                state=json.loads(raw)
                assert state['activeCount']==16 and state['roundId']==frames[0]['roundId']
                if state['phase']=='finished':
                    assert state['remaining']==0 and state['matchCompleted'] and state['winner'] is None
                    assert state['scores']=={'cyan':0,'amber':0}
                    assert all(p['pulseSequence']==5 for p in state['players'])
                    return digest.hexdigest(),count,size,socket.received-start
        initial=process.cpu_times()
        end_samples=[]
        started=time.monotonic()
        watchers=[asyncio.create_task(watch(s)) for s in seats]
        for i in range(5):
            now=started+6+17*i
            await asyncio.sleep(max(0,now-time.monotonic()))
            # Aim back toward the map edge. Preserve both teams for the timeout and replay.
            for seat,p in zip(seats,participants):
                await seat.send(json.dumps(dict(type='input',forward=0,strafe=0,yaw=p['yaw']+3.141592653589793)))
                await seat.send(json.dumps(dict(type='pulse')))
            end_samples.append(int(process.memory_info().rss/2**20))
        result=await asyncio.wait_for(asyncio.gather(*watchers),30)
        elapsed=time.monotonic()-started
        final=process.cpu_times()
        assert 88<elapsed<100
        assert len({r[0] for r in result})==1,[r[1] for r in result]
        await seats[0].send(json.dumps(dict(type="restart")))
        replay=await asyncio.gather(*(playing(s) for s in seats))
        assert replay[1:]==replay[:-1]
        assert replay[0]['roundId']!=frames[0]['roundId'] and replay[0]['matchId']!=frames[0]['matchId']
        assert all(p['weaponReady'] and p['longAmmo']['loaded']==12 and
                   p['longAmmo']['reserve']==24 for p in replay[0]['players'])
        return dict(server=sha256((package/'PrismYard.Server.dll').read_bytes()).hexdigest(),
                    seats=16,negotiated=active,elapsed=round(elapsed,3),states=result[0][1],
                    samePublicStates=True,accepted=80,rematchReady=True,decodedBytes=result[0][2],
                    perSeatBytes=[r[3] for r in result],totalMiB=round(sum(r[3] for r in result)/2**20,3),
                    serverCpuMsPerSecond=round(1000*(final.user+final.system-initial.user-initial.system)/elapsed,2),
                    samplesMiB=end_samples)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--plain',action='store_true')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions.')
    with local_build(args.package) as url:
        process,=[p for p in psutil.Process().children() if p.name()=='PrismYard.Server.exe'
                  and p.cmdline()[-1]==url]
        sessions=list(player_sessions(url))
        print('16 verified test profiles, starting 90 second game.',flush=True)
        result=asyncio.run(match(args.package,url,sessions,process,not args.plain))
    args.out.write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(result)
