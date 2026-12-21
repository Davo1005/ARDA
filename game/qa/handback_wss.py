"""Interrupt a Yerevan reload while a full Coalclay match fires on the same private TLS server."""
import argparse
import asyncio
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from time import monotonic

sys.path.insert(0,str(Path(__file__).resolve().parent))
import crossing_wss as w


async def simultaneous(url,tls,accounts,worlds,holds,cert=None,users=None,*,exhaust=False):
    results=[]
    timeline=[]
    async def exercise(peers,common,initial):
        round_id=initial['roundId']
        count=1
        capacity,loaded,reserve=12,11,24
        stock=1+loaded+reserve
        reloads=0
        def check(state):
            assert state['roundId']==round_id and count+loaded+reserve==stock
            for player in state['players']:
                ammo=player['longAmmo']
                assert (ammo['capacity'],ammo['loaded'],ammo['reserve'])==(capacity,loaded,reserve)
                assert ammo['reloadStartedSequence']==ammo['reloadCompletedSequence']==reloads
                assert not ammo['reloading']
        check(initial)
        async def clients():
            if cert is not None:
                from handback_browser import probe
                measured=await probe(url,users[:2],worlds['yerevan'],cert)
                results.append(dict(measured,startVolley=1,endVolley=count))
                return
            for i,delay in enumerate(holds):
                print('Yerevan trial',i+1,'hold ms',delay,flush=True)
                held=[]
                async def hold():
                    start=monotonic()
                    await asyncio.sleep(delay/1000)
                    held.append(round((monotonic()-start)*1000,2))
                first=count
                row=await w.play(url,tls,accounts[:2],'yerevan',worlds['yerevan'],
                                 room='RETURN-'+str(i+1),on_hold=hold)
                assert len(held)==1
                results.append(dict(row,holdMs=delay,elapsedHoldMs=held[0],startVolley=first,endVolley=count))
        returns=asyncio.create_task(clients())
        try:
            while count<stock and (exhaust or not returns.done()):
                await asyncio.sleep(.31)
                if returns.done() and not exhaust:
                    break
                if loaded==3 and reserve:
                    for peer in peers:
                        await peer.send('{"type":"reload"}')
                    # The third reload has just six rounds left in reserve.
                    transfer=min(capacity-loaded,reserve)
                    loaded+=transfer
                    reserve-=transfer
                    reloads+=1
                    check(await common(count,loaded))
                for peer in peers:
                    await peer.send('{"type":"pulse"}')
                count+=1
                loaded-=1
                check(await common(count,loaded))
            await returns
        finally:
            if not returns.done():
                returns.cancel()
                await asyncio.gather(returns,return_exceptions=True)

    room=await w.full_room(url,tls,accounts[2:],8,worlds['gyumri'],exercise=exercise,timeline=timeline)
    volleys=timeline[-1]['volley']
    assert len(results)==(1 if cert else len(holds)) and volleys>=9
    if exhaust:
        assert volleys==36 and len(timeline)==40
    assert all(r['endVolley']>r['startVolley'] for r in results)
    return dict(returns=results,room=room,volleys=volleys,shots=16*volleys,
                exhaust=exhaust,timeline=timeline)


def run(source,checkpoint,browser=False,*,exhaust=False):
    assert re.fullmatch(r'[a-z0-9-]+',checkpoint)
    expected=json.loads((w.ROOT/checkpoint/'internal-server.json').read_bytes())
    record=json.loads((source/'verification.json').read_bytes())
    assert record==expected and record['internalOnly']
    worlds=record['worlds']
    with TemporaryDirectory() as tmp,w.mailbox() as sink:
        work=Path(tmp)
        w.dispatch_stage.reopen(source,work)
        app=work/'extracted'
        initial=w.package.hashes(app)
        users=[w.Account() for _ in range(18)]
        for restart in (False,True):
            path=work/('second' if restart else 'first')
            path.mkdir()
            env=w.package.environment(work)
            tls=w.private_tls(path,env)
            with w.package.local_game(work,app,env,local_smtp_port=sink.server_address[1],
                                      reuse_profile=restart,tls_context=tls) as game:
                url=f'https://{w.ADDRESS}:{game.port}'
                game.connect()
                assert game.sock.getpeername()[0]==w.ADDRESS and game.sock.getpeercert()
                if not restart:
                    accounts=[user.enter(url,tls,sink,'code' if i%2 else 'link') for i,user in enumerate(users)]
                    assert len({u.profile for u in users})==18 and sink.messages.empty()
                    baseline=asyncio.run(w.play(url,tls,accounts[:2],'gyumri',worlds['gyumri']))
                    print('Private profiles verified. Restarting.',flush=True)
                else:
                    accounts=[None if browser and i<2 else user.enter(url,tls,sink,None)
                              for i,user in enumerate(users)]
                    assert sink.messages.empty()
                    cert=path/'local.pem' if browser else None
                    result=asyncio.run(simultaneous(url,tls,accounts,worlds,[0,50,150,400],cert,users,exhaust=exhaust))
                    result.update(commit=record['commit'],sha256=record['sha256'],loopbackOnly=True,
                                  verifiedProfiles=len(users),restart=True,initial=baseline)
        assert w.package.hashes(app)==initial
        return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--checkpoint',default='handback')
    parser.add_argument('--browser',action='store_true',help='Alternate Chrome seat returns in place of reloads')
    parser.add_argument('--exhaust',action='store_true',help='Keep firing through all 36 rounds after returns finish')
    args=parser.parse_args()
    w.package.require(__debug__ and not args.out.exists(),'Use assertions and a fresh output file')
    data=run(args.source.resolve(),args.checkpoint,args.browser,exhaust=args.exhaust)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open('x',encoding='utf8',newline='\n') as out:
        json.dump(data,out,indent=2)
        out.write('\n')
    label='64 Chrome returns' if args.browser else 'four interrupted reloads'
    print('Verified',label,'and',data['shots'],'shots in the concurrent room.')
