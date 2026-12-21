"""Check both sides of the last partial magazine transfer across real seat returns."""
from argparse import ArgumentParser
import asyncio
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import monotonic

QA=Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
import remainder_rooms as rooms


def seat(state,welcome):
    return next((p for p in state['players'] if p['id']==welcome['id']),None)


def counters(player):
    mag=player['longAmmo']
    return [player['activeSlot'],player['pulseSequence'],mag['loaded'],mag['reserve'],
            mag['reloadStartedSequence'],mag['reloadCompletedSequence'],mag['reloading']]


def callbacks(w,url,tls,records):
    def callback(interrupt):
        async def probe(slot,peers,welcomes,cookies,room,snapshots,stack):
            origin=snapshots[0]
            initial=[seat(origin,v) for v in welcomes]
            cap=initial[0]['longAmmo']['capacity']
            duration=initial[0]['longAmmo']['reloadDurationMs']
            left=cap//4
            volley=(cap-left)*3
            prior=[slot,volley,left,2*left,3,2,False]
            canceled=[slot,volley,left,2*left,4,2,False]
            accepted=[slot,volley,3*left,0,5,3,False]
            expected=[prior if interrupt else accepted]*2
            assert [counters(p) for p in initial]==expected
            identity=('team','spawnSequence','equipSequence','activeSkinId','activeSlot','pulseSequence')

            async def wait(i,match):
                limit=monotonic()+8
                while monotonic()<limit:
                    state=json.loads(await asyncio.wait_for(peers[i].recv(),5))
                    assert state['type']=='state' and state['phase']=='playing'
                    assert state['roundId']==origin['roundId'] and state['mapRevision']==origin['mapRevision']
                    assert state['activeCount']+state['heldCount']==2 and not any(p['isBot'] for p in state['players'])
                    for j,entry in enumerate(welcomes):
                        p=seat(state,entry)
                        if p:
                            assert all(p[k]==initial[j][k] for k in identity)
                    if match(state):
                        snapshots[i]=state
                        return state
                raise AssertionError(('seat return',slot,interrupt,i))

            def together(state):
                return state['activeCount']==2 and not state['heldCount']

            async def pair(match):
                return await asyncio.gather(*(wait(j,lambda s:together(s) and match(s)) for j in range(2)))

            for i in range(2):
                old=welcomes[i]
                observer=1-i
                if interrupt:
                    await peers[i].send('{"type":"reload"}')
                    states=await pair(lambda s:seat(s,old)['longAmmo']['reloading'])
                    for state in states:
                        assert counters(seat(state,old))==canceled[:-1]+[True]
                        assert counters(seat(state,welcomes[observer]))==expected[observer]
                    expected[i]=canceled
                began=snapshots[i]
                start=began['inputTimeMs']
                remaining=seat(began,old)['longAmmo']['reloadRemainingMs']
                stop=start+remaining
                # Preserve the observer throughout. One seat comes back at once.
                # For the other, let the old reload deadline expire in the room.
                await peers[i].close(code=1001)
                def held(s):
                    return s['heldCount']==1 and not seat(s,old)
                first=await wait(observer,held)
                assert counters(seat(first,welcomes[observer]))==expected[observer]
                late=interrupt and i==slot%2
                if late:
                    await wait(observer,lambda s:held(s) and s['inputTimeMs']>=stop+100)
                path=f'/ws/{room}?size=1&gameMode=casual&world=gyumri&name=Seat{i}&preferredTeam='+old['team']
                peer=await stack.enter_async_context(w.async_connect(
                    'wss'+url[5:]+path,origin=url,ssl=tls,proxy=None,compression=None,
                    additional_headers={'Cookie':cookies[i]},subprotocols=['py-return.v1.'+old['returnProof']],
                    close_timeout=2,open_timeout=10,max_queue=128))
                welcome=json.loads(await asyncio.wait_for(peer.recv(),6))
                assert welcome['type']=='welcome' and welcome['returned']
                assert all(welcome[k]==old[k] for k in ('id','room','team','mapRevision'))
                assert welcome['returnProof'] and welcome['returnProof']!=old['returnProof']
                peers[i],welcomes[i]=peer,welcome
                restored=await pair(lambda s:True)
                stable=await pair(lambda s:s['inputTimeMs']>=stop+170)
                for state in restored+stable:
                    assert [counters(seat(state,v)) for v in welcomes]==expected
                    assert not any(p['sprinting'] or p['crouching'] for p in state['players'])
                records.append(dict(slot=slot,team=welcome['team'],capacity=cap,durationMs=duration,
                    stage='pending' if interrupt else 'spent',delayed=late,
                    before=counters(seat(began,old)),returned=counters(seat(restored[i],welcome)),
                    settled=counters(seat(stable[i],welcome)),remainingMs=remaining,
                    heldMs=first['inputTimeMs']-start,returnMs=restored[i]['inputTimeMs']-start,
                    stableMs=min(s['inputTimeMs']-start for s in stable),
                    checkedBoth=True,unchangedSeat=True,rotated=True))
            print('seat returns',slot,'pending' if interrupt else 'transferred',len(records),flush=True)
        return probe
    return callback(True),callback(False)


def verify(report):
    assert report['loopbackOnly'] and report['world']=='gyumri' and report['installationUnchanged']
    rows=report['returns']
    assert len(rows)==68
    assert {(r['slot'],r['team'],r['stage']) for r in rows}=={
        (s,t,k) for s in range(18,35) for t in ('cyan','amber') for k in ('pending','spent')}
    for r in rows:
        slot=r['slot']
        cap=r['capacity']
        left=cap//4
        shots=3*(cap-left)
        post=[slot,shots,left*3,0,5,3,False]
        if r['stage']=='pending':
            assert r['before']==[slot,shots,left,left*2,4,2,True]
            assert r['returned']==r['before'][:-1]+[False]
            assert 0<=r['heldMs']<r['remainingMs']<=r['durationMs']
            assert (r['returnMs']>=r['remainingMs'])==r['delayed']
        else:
            assert not r['remainingMs'] and r['before']==r['returned']==post
            assert not r['delayed']
        assert 0<=r['heldMs']<=r['returnMs']<=r['stableMs']
        assert r['stableMs']>=r['remainingMs']+170
        assert r['settled']==r['returned'] and sum(r['settled'][1:4])==cap*3
        assert r['checkedBoth'] and r['unchangedSeat'] and r['rotated']
    for slot,trial in zip(range(18,35),report['trials'],strict=True):
        assert trial['slot']==slot
        rooms.verify_row(trial,hook=True,after=True)
        group=[r for r in rows if r['slot']==slot]
        assert {(r['capacity'],r['durationMs']) for r in group}=={(trial['capacity'],trial['reloadMs'])}
        assert sum(r['delayed'] for r in group)==1


def run(source,checkpoint='anchor'):
    import crossing_wss as w
    import re
    assert re.fullmatch(r'[a-z0-9-]+',checkpoint)
    record=json.loads((w.ROOT/checkpoint/'internal-server.json').read_bytes())
    assert record==json.loads((source/'verification.json').read_bytes()) and record['internalOnly']
    rows=[]
    with TemporaryDirectory() as tmp,w.mailbox() as sink:
        work=Path(tmp)
        w.dispatch_stage.reopen(source,work)
        app=work/'extracted'
        initial=w.package.hashes(app)
        env=w.package.environment(work)
        tls=w.private_tls(work,env)
        with w.package.local_game(work,app,env,local_smtp_port=sink.server_address[1],tls_context=tls) as server:
            url=f'https://{w.ADDRESS}:{server.port}'
            server.connect()
            assert server.sock.getpeername()[0]==w.ADDRESS and server.sock.getpeercert()
            players=[w.Account() for _ in range(10)]
            cookies=[p.enter(url,tls,sink,'link' if i%2 else 'code') for i,p in enumerate(players)]
            assert len({p.profile for p in players})==10 and sink.messages.empty()
            trials=asyncio.run(rooms.matrix(w,url,tls,cookies,record['worlds']['gyumri'],*callbacks(w,url,tls,rows)))
        assert initial==w.package.hashes(app)
    report=dict(commit=record['commit'],sha256=record['sha256'],world='gyumri',
                trials=trials,loopbackOnly=True,installationUnchanged=True,returns=sorted(rows,key=lambda r:(r['slot'],r['team'],r['stage'])))
    verify(report)
    return report


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--checkpoint',default='anchor')
    args=parser.parse_args()
    if not __debug__ or args.out.exists():
        parser.error('Use assertions and a fresh report.')
    data=run(args.source.resolve(),args.checkpoint)
    args.out.parent.mkdir(exist_ok=True,parents=True)
    with args.out.open('x',encoding='utf8',newline='\n') as stream:
        json.dump(data,stream,indent=2)
        stream.write('\n')
    print('Verified 68 authenticated seat returns in 17 rooms.')
