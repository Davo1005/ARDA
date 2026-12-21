"""Interrupt a Yerevan reload while a full Coalclay match fires on the same private TLS server."""
import argparse
import asyncio
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from time import monotonic, sleep

sys.path.insert(0,str(Path(__file__).resolve().parent))
import crossing_wss as w


async def simultaneous(url,tls,accounts,worlds,holds,cert=None,users=None):
    results=[]
    volleys=[]
    async def exercise(peers,common,initial):
        round_id=initial['roundId']
        count=1
        loaded=11
        async def clients():
            if cert is not None:
                from handback_browser import probe
                measured=await probe(url,users[:2],worlds['yerevan'],cert)
                results.append(dict(measured,startVolley=1,endVolley=count))
                return
            for i,delay in enumerate(holds):
                print('Yerevan trial',i+1,'hold ms',delay,flush=True)
                held=[]
                def hold():
                    start=monotonic()
                    sleep(delay/1000)
                    held.append(round((monotonic()-start)*1000,2))
                first=count
                row=await asyncio.to_thread(w.play,url,tls,accounts[:2],'yerevan',worlds['yerevan'],
                                            room='RETURN-'+str(i+1),on_hold=hold)
                assert len(held)==1
                results.append(dict(row,holdMs=delay,elapsedHoldMs=held[0],startVolley=first,endVolley=count))
        returns=asyncio.create_task(clients())
        try:
            while not returns.done():
                await asyncio.sleep(.31)
                if returns.done():
                    break
                if loaded==3:
                    for peer in peers:
                        await peer.send('{"type":"reload"}')
                    loaded=12
                    state=await common(count,loaded)
                    assert state['roundId']==round_id
                if count>=27:
                    break
                for peer in peers:
                    await peer.send('{"type":"pulse"}')
                count+=1
                loaded-=1
                state=await common(count,loaded)
                assert state['roundId']==round_id
                assert all(p['longAmmo']['reserve']==36-count-loaded for p in state['players'])
                volleys.append(count)
            await returns
        finally:
            if not returns.done():
                returns.cancel()
                await asyncio.gather(returns,return_exceptions=True)

    room=await w.full_room(url,tls,accounts[2:],8,worlds['gyumri'],exercise=exercise)
    assert len(results)==(1 if cert else len(holds)) and len(volleys)>=8
    assert all(r['endVolley']>r['startVolley'] for r in results)
    return dict(returns=results,room=room,volleys=1+len(volleys),shots=16*(1+len(volleys)))


def run(source,checkpoint,browser=False):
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
                    baseline=w.play(url,tls,accounts[:2],'gyumri',worlds['gyumri'])
                    print('Private profiles verified. Restarting.',flush=True)
                else:
                    accounts=[None if browser and i<2 else user.enter(url,tls,sink,None)
                              for i,user in enumerate(users)]
                    assert sink.messages.empty()
                    cert=path/'local.pem' if browser else None
                    result=asyncio.run(simultaneous(url,tls,accounts,worlds,[0,50,150,400],cert,users))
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
    args=parser.parse_args()
    w.package.require(__debug__ and not args.out.exists(),'Use assertions and a fresh output file')
    data=run(args.source.resolve(),args.checkpoint,args.browser)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open('x',encoding='utf8',newline='\n') as out:
        json.dump(data,out,indent=2)
        out.write('\n')
    label='64 Chrome returns' if args.browser else 'four interrupted reloads'
    print('Verified',label,'overlapping',data['shots'],'shots.')
