"""Return both teams to a busy, private 8v8 room using disposable loopback profiles."""
import argparse
import asyncio
from contextlib import AsyncExitStack
import hashlib
import json
import math
from pathlib import Path
import time

from websockets.asyncio.client import connect
from websockets.exceptions import ConnectionClosed
from frontline_load_check import local_build
from roundtrip_wire import player_sessions


async def wait_for(test, readers):
    deadline = time.monotonic() + 8
    while not test():
        for task in readers:
            if task.done():
                task.result()
        if time.monotonic() > deadline:
            raise RuntimeError('Room observation timed out')
        await asyncio.sleep(.012)


async def play(url, sessions, mode, room):
    sockets, identities, readers, current = {}, {}, [], {}
    counts = [0]*16
    disconnected = set()
    errors = []
    roster = {}
    observations = []
    async with AsyncExitStack() as stack:
        async def watch(index, ws):
            try:
                async for raw in ws:
                    state = json.loads(raw)
                    assert state['type']=='state'
                    assert state['roomConfig']['mode']==mode
                    if state['phase']=='waiting' and index not in current:
                        continue
                    assert state['phase']=='playing'
                    assert state['activeCount']+state['heldCount']==16
                    players = state['players']
                    assert len({p['id'] for p in players})==state['activeCount']
                    assert not any(p['isBot'] for p in players)
                    current[index] = state
                    counts[index] += 1
            except ConnectionClosed:
                if ws not in disconnected:
                    errors.append(index)

        async def join(index):
            previous = identities.get(index)
            path = f'/ws/{room}?name=Runner{index}&world=tokyo&gameMode={mode}&size=8'
            protocols = []
            if previous:
                protocols = ['py-return.v1.'+previous['returnProof']]
                path += '&preferredTeam='+previous['team']
            ws = await stack.enter_async_context(connect(
                'ws'+url[4:]+path, origin=url, proxy=None, subprotocols=protocols,
                additional_headers={'Cookie':sessions[index]},
                compression=None if index in (14,15) else 'deflate', close_timeout=2))
            active = 'permessage-deflate' in ws.response.headers.get('Sec-WebSocket-Extensions','')
            assert active==(index<14)
            welcome = json.loads(await asyncio.wait_for(ws.recv(), 5))
            assert welcome['type']=='welcome'
            assert welcome['returned']==bool(previous)
            if previous:
                assert previous['id']==welcome['id'] and previous['team']==welcome['team']
                assert previous['returnProof']!=welcome['returnProof']
            identities[index] = welcome
            sockets[index] = ws
            readers.append(asyncio.create_task(watch(index, ws)))

        async def send(index, kind, **kwargs):
            await sockets[index].send(json.dumps(dict(type=kind, **kwargs)))

        def seat(index, observer):
            return next(p for p in current[observer]['players'] if p['id']==identities[index]['id'])

        def full():
            return len(current)==16 and all(s['activeCount']==16 for s in current.values())

        for i in range(16):
            await join(i)
        await wait_for(full, readers)
        match = current[0]['matchId']
        round_id = current[0]['roundId']
        teams = {k:[i for i in identities if identities[i]['team']==k] for k in ('cyan','amber')}
        assert all(len(team)==8 for team in teams.values())
        for i in identities:
            roster[i] = seat(i,i)['yaw']+math.pi
        for i in identities:
            await send(i,'input',forward=0,strafe=0,yaw=roster[i])
        await asyncio.gather(*(send(i,'pulse') for i in identities))
        await wait_for(lambda: all(all(p['pulseSequence']==1 for p in s['players'])
                                   for s in current.values()), readers)
        # One client per team drops during a reload. Repeat with plain connections.
        for step in (0, -1):
            away = [team[step] for team in teams.values()]
            rest = [i for i in identities if i not in away]
            for i in away:
                await send(i,'input',forward=.45,strafe=0,yaw=roster[i],sprint=True)
                await send(i,'reload')
            await wait_for(lambda: all(seat(i,i)['longAmmo']['reloading'] for i in away), readers)
            before = {i:seat(i,i) for i in away}
            seen = counts.copy()
            for i in away:
                disconnected.add(sockets[i])
                sockets[i].transport.abort()
            await wait_for(lambda: all(current[j]['heldCount']==2 for j in rest), readers)
            for i in away:
                current.pop(i)
            for n in range(3):
                await asyncio.sleep(.46)
                for j in rest:
                    await send(j,'input',forward=.2 if n==0 else 0,strafe=0,yaw=roster[j])
                    await send(j,'pulse')
            await asyncio.sleep(.32)
            progress = min(counts[j]-seen[j] for j in rest)
            assert progress>24
            for i in away:
                await join(i)
            await wait_for(full, readers)
            resumed = time.monotonic()
            await asyncio.sleep(.35)
            for j in identities:
                state = current[j]
                assert state['matchId']==match and state['roundId']==round_id
                for i in away:
                    player = seat(i,j)
                    b = before[i]
                    for field in ('team','activeSlot','pulseSequence','spawnSequence'):
                        assert player[field]==b[field]
                    assert not player['sprinting'] and not player['crouching']
                    ammo = player['longAmmo']
                    assert not ammo['reloading']
                    assert all(ammo[k]==b['longAmmo'][k] for k in ('loaded','reserve'))
            for i in away:
                await send(i,'reload')
            await wait_for(lambda: all(seat(i,i)['longAmmo']['reloading'] for i in away), readers)
            await wait_for(lambda: all(not seat(i,j)['longAmmo']['reloading']
                                       for i in away for j in identities), readers)
            for i in away:
                b = before[i]
                mag = seat(i,i)['longAmmo']
                assert mag['loaded']==12 and mag['reserve']==24-b['pulseSequence']
                await send(i,'pulse')
            await wait_for(lambda: all(seat(i,j)['pulseSequence']==before[i]['pulseSequence']+1
                                       for i in away for j in identities), readers)
            observations.append(dict(teams=['cyan','amber'],compressed=[i<14 for i in away],
                                     held=2,updatesWhileAwayMin=progress,observers=len(rest),
                                     sameTeamAndRound=True,interruptedReloadCancelled=True,
                                     confirmedReloadAndFirstShot=True,receivingPeers=16,
                                     reloadAndShotMs=round((time.monotonic()-resumed)*1000)))
        await asyncio.sleep(.35)
        final = [seat(i,i)['pulseSequence'] for i in identities]
        assert all([seat(i,j)['pulseSequence'] for i in identities]==final for j in identities)
        assert len(set(disconnected))==4 and not errors
        for t in readers:
            t.cancel()
        await asyncio.gather(*readers, return_exceptions=True)
        return dict(mode=mode, trials=observations, finalSequences=final, states=counts)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('publication', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions.')
    with local_build(args.publication) as url:
        sessions = list(player_sessions(url))
        cases = []
        for mode, code in [('casual','COIL-CUP'),('gun-game','COIL-RUN')]:
            run = asyncio.run(play(url, sessions, mode, code))
            print(mode, run['finalSequences'], flush=True)
            cases.append(run)
    dll = (args.publication/'PrismYard.Server.dll').read_bytes()
    record = dict(assembly=hashlib.sha256(dll).hexdigest(), cases=cases)
    args.out.write_bytes((json.dumps(record, indent=2)+'\n').encode())
