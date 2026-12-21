"""Exercise the packaged server on private HTTPS and same-origin WSS clients.

This never adds a trusted certificate to the computer. Clients trust only
a fresh localhost certificate. Test accounts and mail stay in the fixture.
"""
import argparse
import asyncio
from contextlib import AsyncExitStack
from http.cookiejar import CookieJar
import json
import math
from pathlib import Path
import re
import secrets
import shutil
import ssl
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic
from urllib.error import HTTPError
from urllib.request import build_opener, HTTPCookieProcessor, HTTPSHandler, ProxyHandler, Request
from uuid import uuid4

from websockets.asyncio.client import connect as async_connect
from dispatch_mail import mailbox
import dispatch_stage
import verify_web_package as package

QA=Path(__file__).resolve().parent
ROOT=QA.parent/'verification/arda-worlds'
ADDRESS='127.0.0.1'


def private_tls(work,env):
    tool=shutil.which('openssl')
    if not tool and sys.platform=='win32' and shutil.which('git'):
        tool=Path(shutil.which('git')).resolve().parents[1]/'usr/bin/openssl.exe'
    package.require(tool and Path(tool).is_file(),'Use OpenSSL 3 or Git for Windows')
    key,cert=work/'local.key',work/'local.pem'
    subprocess.run([str(tool),'req','-x509','-newkey','rsa:2048','-noenc','-days','1',
                    '-subj','/CN=127.0.0.1','-addext','subjectAltName=IP:127.0.0.1',
                    '-addext','extendedKeyUsage=serverAuth','-keyout',str(key),'-out',str(cert)],
                   cwd=work,env=env,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    env.update(Kestrel__Certificates__Default__Path=str(cert),
               Kestrel__Certificates__Default__KeyPath=str(key))
    return ssl.create_default_context(cafile=str(cert))


class Account:
    def __init__(self):
        self.fields=dict(email='arda.qa.'+secrets.token_hex(9)+'@gmail.com',password=secrets.token_urlsafe(24))
        self.profile=None

    def enter(self,url,context,sink,proof):
        cookies=CookieJar()
        api=build_opener(ProxyHandler({}),HTTPSHandler(context=context),HTTPCookieProcessor(cookies))

        def call(path,body=None):
            data=json.dumps(body).encode() if body is not None else None
            request=Request(url+'/api/'+path,data,headers={'Content-Type':'application/json','Origin':url})
            with api.open(request,timeout=10) as res:
                assert res.url==request.full_url
                return json.loads(res.read())

        call('profile',{})
        try:
            call('identity/local-mail')
        except HTTPError as ex:
            assert ex.code==404
        else:
            raise AssertionError('Unexpected test mailbox')
        if proof:
            call('identity/register',dict(self.fields,requestId=str(uuid4())))
            mail=sink.messages.get(timeout=10)
            assert str(mail['To'])==self.fields['email'] and str(mail['From'])=='game@arda.invalid'
            content=mail.get_content()
            token,=re.findall(re.escape(url)+r'/account/#token=([a-f0-9]{64})\b',content)
            code,=re.findall(r'browser where you started: ([0-9]{8})\b',content)
            call('identity/verify',dict(code=code) if proof=='code' else dict(token=token,password=''))
        else:
            call('identity/login',self.fields)
        me=call('identity/me')
        assert me['verified'] and me['authenticated'] and me['profileId']
        if self.profile is not None:
            assert self.profile==me['profileId']
        self.profile=me['profileId']
        login,=[c for c in cookies if c.name=='prism_player_identity']
        assert login.secure, 'Secure flag was absent'
        assert login.has_nonstandard_attr('HttpOnly') or login.has_nonstandard_attr('httponly'), 'Missing HttpOnly'
        ws=Request(url+'/ws/CROSSING')
        cookies.add_cookie_header(ws)
        return ws.get_header('Cookie')


async def play(url,tls,accounts,world,revision,*,room='CROSSING',on_hold=None):
    """Keep TLS reads and writes on one loop, including the first upgrade."""
    assert re.fullmatch(r'[A-Z0-9-]{1,16}',room)
    start=monotonic()
    peers={}
    ids={}
    counts=[0,0]
    received=[None,None]
    handshakes=[]
    welcomes=[]
    async with AsyncExitStack() as stack:
        async def join(i,previous=None):
            began=monotonic()
            try:
                await admit(i,previous,began)
            except Exception as error:
                elapsed=round((monotonic()-began)*1000)
                print(f'WSS {world} seat {i} return={bool(previous)} at {elapsed} ms, '
                      f'{len(handshakes)} upgrades, {type(error).__name__}',flush=True)
                raise

        async def admit(i,previous,began):
            path=f'/ws/{room}?size=1&gameMode=casual&world={world}&name=Visitor{i}'
            protocols=[]
            if previous:
                protocols=['py-return.v1.'+previous['returnProof']]
                path+='&preferredTeam='+previous['team']
            peer=await stack.enter_async_context(async_connect('wss'+url[5:]+path,origin=url,ssl=tls,proxy=None,
                additional_headers={'Cookie':accounts[i]},subprotocols=protocols,
                compression='deflate' if not i else None,close_timeout=2,open_timeout=8,max_queue=128))
            handshakes.append(round((monotonic()-began)*1000,2))
            compressed='permessage-deflate' in peer.response.headers.get('Sec-WebSocket-Extensions','')
            assert not compressed  # The game enables compression from 3v3 upwards.
            welcome=json.loads(await asyncio.wait_for(peer.recv(),6))
            welcomes.append(round((monotonic()-began)*1000,2))
            assert welcome['type']=='welcome' and welcome['room']==room
            assert welcome['returned']==bool(previous) and welcome['mapRevision']==revision
            assert welcome['returnProof']
            if previous:
                assert all(welcome[k]==previous[k] for k in ('id','team'))
                assert welcome['returnProof']!=previous['returnProof']
            peers[i]=peer
            ids[i]=welcome
            received[i]=None

        async def wait(label,predicate,indices=(0,1)):
            # Keep the failed step even when the test runner truncates the
            # traceback. Never write connection credentials or player records.
            try:
                await receive(label,predicate,indices)
            except Exception:
                print(f'WSS failed in {world} at {label}, seats {indices}, frames {counts}',flush=True)
                raise

        async def receive(label,predicate,indices):
            limit=monotonic()+8
            for i in indices:
                while monotonic()<limit:
                    state=json.loads(await asyncio.wait_for(peers[i].recv(),6))
                    assert state['type']=='state' and state['mapRevision']==revision
                    assert state['roomConfig']['world']==world
                    assert all(not p['isBot'] for p in state['players'])
                    counts[i]+=1
                    received[i]=state
                    actors={p['id']:p for p in state['players']}
                    if predicate(state,actors.get(ids[0]['id']),actors.get(ids[1]['id'])):
                        break
                else:
                    raise AssertionError(label)

        async def send(i,kind,**fields):
            await peers[i].send(json.dumps(dict(type=kind,**fields)))

        await join(0)
        await join(1)
        assert {row['team'] for row in ids.values()}=={'cyan','amber'}
        await wait('ready',lambda s,p,q:s['phase']=='playing' and p and q and p['weaponReady'] and q['weaponReady'])
        assert received[0]['roundId']==received[1]['roundId']
        round_id=received[0]['roundId']
        await send(0,'input',yaw=0,forward=0,strafe=0,crouch=True,sprint=False)
        await wait('crouch',lambda s,p,q:p['crouching'])
        await send(0,'pulse')
        await wait('shot',lambda s,p,q:p['pulseSequence']==1 and p['longAmmo']['loaded']==11 and p['weaponReady'])
        await send(0,'reload')
        await wait('reload',lambda s,p,q:p['longAmmo']['reloading'])
        await peers[0].close(code=1001)
        await wait('hold',lambda s,p,q: s['heldCount']==1 and s['activeCount']==1 and not p,(1,))
        if on_hold is not None:
            await on_hold()
        await join(0,ids[0])
        await wait('return',lambda s,p,q:p and q and s['heldCount']==0 and not p['longAmmo']['reloading']
             and not p['crouching'] and not p['sprinting'] and p['pulseSequence']==1
             and p['longAmmo']['loaded']==11 and p['longAmmo']['reserve']==24)
        await send(0,'reload')
        await wait('fresh reload',lambda s,p,q:p['longAmmo']['reloading'])
        await wait('loaded',lambda s,p,q:not p['longAmmo']['reloading']
             and p['longAmmo']['loaded']==12 and p['longAmmo']['reserve']==23)
        await send(1,'equip',slot=35)
        await wait('knife',lambda s,p,q:q['activeSlot']==35)
        runner=next(p for p in received[1]['players'] if p['id']==ids[1]['id'])
        yaw=runner['yaw']
        await send(1,'input',yaw=yaw,forward=1,strafe=0,crouch=False,sprint=True)
        await wait('sprint',lambda s,p,q:q['sprinting'] and math.hypot(q['x']-runner['x'],q['z']-runner['z'])>.15)
        await send(1,'input',yaw=yaw,forward=0,strafe=0,crouch=False,sprint=False)
        for index in (0,1):
            positions=[]
            def stopped(s,p,q):
                positions.append((q['x'],q['z']))
                return not q['sprinting'] and len(positions)>=3 and len(set(positions[-3:]))==1
            await wait('stop',stopped,(index,))
        assert positions[-1]!=(runner['x'],runner['z'])
        assert all(r['roundId']==round_id and r['phase']=='playing' for r in received)
        return dict(world=world,frames=counts,clients=2,deflate=[False,False],sameRound=True,
                    crouch=True,acceptedShots=1,interruptedMagazine=[11,24],freshReload=[12,23],heldReturn=True,
                    knifeSprintAndStop=True,upgradeMs=handshakes,welcomeMs=welcomes,
                    elapsedSeconds=round(monotonic()-start,3))

async def full_room(url,tls,cookies,size,revision,*,exercise=None,timeline=None):
    """Send one volley from each seat, keeping a plain peer for comparison."""
    async with AsyncExitStack() as stack:
        players={}
        peers=[]
        compressed=[]
        for i,session in enumerate(cookies[:2*size]):
            path=f'/ws/COAL-{size}?size={size}&gameMode=casual&world=gyumri&name=Runner{i}'
            print('Joining WSS',size,'per team, seat',i+1,flush=True)
            peer=await stack.enter_async_context(async_connect('wss'+url[5:]+path,origin=url,ssl=tls,proxy=None,
                additional_headers={'Cookie':session},compression='deflate' if i else None,
                close_timeout=2,open_timeout=15,max_queue=256))
            headers=peer.response.headers.get('Sec-WebSocket-Extensions','')
            compressed.append('permessage-deflate' in headers)
            assert compressed[-1]==bool(i)
            if i:
                assert 'server_no_context_takeover' in headers
            welcome=json.loads(await asyncio.wait_for(peer.recv(),8))
            assert welcome['type']=='welcome' and welcome['mapRevision']==revision
            assert welcome['room']==f'COAL-{size}' and not welcome['returned']
            players[welcome['id']]=welcome['team']
            peers.append(peer)
        assert list(players.values()).count('cyan')==list(players.values()).count('amber')==size

        last=[None]*len(peers)
        async def common(volley,loaded=None):
            began=monotonic()
            end=began+12
            first=None
            oldest=None
            gap=frames=0
            for index,peer in enumerate(peers):
                observed=0
                state=None
                while monotonic()<end:
                    observed+=1
                    state=json.loads(await asyncio.wait_for(peer.recv(),8))
                    assert state['type']=='state' and state['mapRevision']==revision
                    if state['phase']!='playing':
                        continue
                    if timeline is not None:
                        # Measure the buffered span on the server clock, independent
                        # of how long a client takes to drain its local queue.
                        stamp=state['inputTimeMs']
                        if last[index] is not None:
                            assert stamp>=last[index]
                            gap=max(gap,stamp-last[index])
                        last[index]=stamp
                        oldest=stamp if oldest is None else min(oldest,stamp)
                        frames+=1
                    roster=state['players']
                    assert {p['id']:p['team'] for p in roster}==players and not any(p['isBot'] for p in roster)
                    assert state['activeCount']==size*2 and not state['heldCount']
                    if not all(p['pulseSequence']==volley for p in roster):
                        continue
                    expected=12-volley if loaded is None else loaded
                    if loaded is not None and any(p['longAmmo']['reloading'] or
                                                  p['longAmmo']['loaded']!=expected for p in roster):
                        continue
                    assert all(p['longAmmo']['loaded']==expected for p in roster)
                    if first is None:
                        first=state
                    assert state==first
                    break
                else:
                    # Under load distinguish a stalled reader from a missed
                    # volley. Keep only game counters, never connection data.
                    histogram={}
                    for player in (state or {}).get('players',[]):
                        ammo=player.get('longAmmo') or {}
                        key=(player.get('pulseSequence'),ammo.get('loaded'),
                             ammo.get('reloading'),player.get('weaponReady'))
                        histogram[key]=histogram.get(key,0)+1
                    phase=state.get('phase') if state else None
                    raise AssertionError(f'Timed out waiting for a common snapshot '
                                         f'{volley=} {loaded=} {index=} {observed=} {phase=} {histogram=}')
            if timeline is not None:
                ammo=first['players'][0]['longAmmo']
                fields=('capacity','loaded','reserve','reloadStartedSequence','reloadCompletedSequence')
                assert all(not p['longAmmo']['reloading'] and
                           all(p['longAmmo'][key]==ammo[key] for key in fields) for p in first['players'])
                assert ammo['reloadStartedSequence']==ammo['reloadCompletedSequence']
                timeline.append(dict(volley=volley,loaded=ammo['loaded'],reserve=ammo['reserve'],
                                     reloads=ammo['reloadCompletedSequence'],peers=len(peers),frames=frames,
                                     serverMs=first['inputTimeMs'],bufferMs=first['inputTimeMs']-oldest,
                                     maxGapMs=gap,waitMs=round((monotonic()-began)*1000,2)))
            return first

        ready=await common(0)
        for peer in peers:
            await peer.send('{"type":"pulse"}')
        fired=await common(1)
        assert fired['roundId']==ready['roundId']
        if exercise is not None:
            await exercise(peers,common,fired)
        return dict(world='gyumri',perTeam=size,clients=len(peers),deflate=sum(compressed),
                    matchingSnapshots=2,acceptedShots=sum(p['pulseSequence'] for p in fired['players']))

def rehearse(source,checkpoint):
    package.require(re.fullmatch(r'[a-z0-9-]+',checkpoint),'Invalid checkpoint')
    expected=json.loads((ROOT/checkpoint/'internal-server.json').read_bytes())
    release=json.loads((ROOT/checkpoint/'release.json').read_bytes())
    # Verify the trusted checkpoint before starting an executable from the archive.
    supplied=json.loads((source/'verification.json').read_bytes())
    for name in ('commit','archive','sha256','inventorySha256','serverSha256','internalOnly'):
        assert supplied[name]==expected[name]
    assert expected['internalOnly']
    with TemporaryDirectory() as tmp,mailbox() as sink:
        work=Path(tmp)
        record,web=dispatch_stage.reopen(source,work)
        app=work/'extracted'
        initial=package.hashes(app)
        users=[Account(),Account()]
        matches=[]
        result=dict(commit=expected['commit'],archiveSha256=expected['sha256'],
                    loopbackOnly=True,mail='local SMTP test double',matches=matches)
        for restart,world in enumerate(('gyumri','yerevan')):
            attempt=work/('restart' if restart else 'first')
            attempt.mkdir()
            env=package.environment(work)
            tls=private_tls(attempt,env)
            with package.local_game(work,app,env,local_smtp_port=sink.server_address[1],
                                    reuse_profile=bool(restart),tls_context=tls) as game:
                url=f'https://{ADDRESS}:{game.port}'
                game.connect()
                assert game.sock.getpeercert() and game.sock.getpeername()[0]==ADDRESS
                negotiated=game.sock.version()
                proofs=(None,None) if restart else ('code','link')
                accounts=[user.enter(url,tls,sink,proof) for user,proof in zip(users,proofs,strict=True)]
                assert users[0].profile!=users[1].profile and sink.messages.empty()
                print('Verified two profiles',world,flush=True)
                matches.append(asyncio.run(play(url,tls,accounts,world,expected['worlds'][world])))
                print('WSS matched',world,flush=True)
                if not restart:
                    result['tls']=negotiated
                    checks=package.smoke(game,web,dispatch_stage.internal_release(release,record))
                    assert checks['worlds']==expected['worlds']
                    assert checks['servedAssets']==expected['servedAssets']
                    result['servedAssets']=checks['servedAssets']
                    result['missingFilms']=len(dispatch_stage.missing(game,record['excluded']))
                    print('HTTPS inventory confirmed',checks['servedAssets'],flush=True)
                else:
                    for i in range(14):
                        user=Account()
                        accounts.append(user.enter(url,tls,sink,'code' if i%2 else 'link'))
                        users.append(user)
                    assert len({u.profile for u in users})==16 and sink.messages.empty()
                    result['fullRooms']=[asyncio.run(full_room(url,tls,accounts,size,expected['worlds']['gyumri']))
                                         for size in (5,8)]
        assert package.hashes(app)==initial
        result.update(verifiedVia=['code','link'],returnLogins=2,installationUnchanged=True)
        return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive_folder',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--checkpoint',default='threshold')
    args=parser.parse_args()
    package.require(__debug__,'Enable assertions')
    package.require(not args.output.exists(),'Use a fresh output path')
    report=rehearse(args.archive_folder.resolve(),args.checkpoint)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('x',encoding='utf8',newline='\n') as output:
        json.dump(report,output,indent=2)
        output.write('\n')
    print('Verified local HTTPS/WSS, a clean restart and full 5v5 and 8v8 rooms.')
