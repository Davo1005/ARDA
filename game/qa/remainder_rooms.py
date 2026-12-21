"""Exercise all 17 firearm magazines on both sides of private 1v1 WSS rooms."""
from argparse import ArgumentParser
import asyncio
from contextlib import AsyncExitStack
import json
import math
from pathlib import Path
import re
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds'
WORLD='gyumri'
LANES=5
# Stable slot -> game key, capacity, server reload duration and shot interval (ms).
PROFILES={
    18:('five-seven',10,950,310),19:('m4a4',12,1200,220),20:('r8-revolver',6,1450,520),
    21:('xm1014',7,1580,510),22:('aug',14,1320,240),23:('desert-eagle',8,1250,430),
    24:('mp5-sd',18,1100,165),25:('tec-9',15,1030,260),26:('ump-45',16,1160,195),
    27:('awp',5,1780,820),28:('mp7',18,1140,170),29:('famas',15,1270,210),
    30:('galil-ar',16,1350,225),31:('p250',11,920,315),32:('p90',22,1430,160),
    33:('ak-47',12,1350,250),34:('mac-10',17,1050,155)
}
FIELDS=['step','firstMs','secondMs','slot','equip','shots','loaded','reserve','started',
        'completed','reloading','empty','ready']


def stages(slot,hook=False,after=False):
    """Expected shared observations. No server code computes the test oracle."""
    _,capacity,_,_=PROFILES[slot]
    left=capacity//4
    alternate=23 if slot==19 else 19
    equip=int(slot!=19)
    n=0
    loaded,reserve=capacity,2*capacity
    started=completed=empty=0

    def pose(reloading=False,ready=True):
        return [slot,equip,n,loaded,reserve,started,completed,reloading,empty,ready]

    yield 'armed',pose()
    # Leave a quarter magazine each time. The third refill can only add
    # twice that remainder, regardless of the original magazine size.
    for cycle in (1,2,3):
        while loaded>left:
            loaded-=1
            n+=1
            yield 'shot',pose()
        started+=1
        yield 'begin',pose(True)
        if cycle==3:
            equip+=1
            other=PROFILES[alternate][1]
            yield 'away',[alternate,equip,n,other,2*other,0,0,False,0,True]
            equip+=1
            yield 'back',pose()
            yield 'canceled',pose()
            if hook:
                started+=1
                yield 'rejoined',pose()
            started+=1
            yield 'restart',pose(True)
        transfer=capacity-left if cycle<3 else 2*left
        loaded+=transfer
        reserve-=transfer
        completed+=1
        yield 'filled',pose()
    if after:
        yield 'retained',pose()
    while loaded:
        loaded-=1
        n+=1
        yield 'shot',pose()
    for empty in (1,2):
        yield 'dry',pose(ready=False)
        yield 'settled',pose()


def verify_row(row,hook=False,after=False):
    slot=row['slot']
    key,capacity,reload_ms,cadence=PROFILES[slot]
    assert [row[k] for k in ('weapon','capacity','reloadMs','cadenceMs')]==[key,capacity,reload_ms,cadence]
    assert sorted(row['teams'])==['amber','cyan'] and row['hits']==0
    assert len(row['frames'])==2 and min(row['frames'])>=len(row['timeline'])
    previous=[0,0]
    begun=None
    for entry,(step,expected) in zip(row['timeline'],stages(slot,hook,after),strict=True):
        assert entry[0]==step and entry[3:]==expected,(slot,step)
        stamps=entry[1:3]
        assert all(type(t)==int and t>=prior for t,prior in zip(stamps,previous))
        if step in ('begin','restart'):
            begun=stamps
        if step in ('back','canceled','filled'):
            elapsed=[t-start for t,start in zip(stamps,begun)]
            if step=='back':
                assert max(elapsed)<reload_ms
            elif step=='canceled':
                assert min(elapsed)>=reload_ms+100
            else:
                assert min(elapsed)>=reload_ms-2
        if step=='settled':
            assert all(t-p>=cadence-2 for t,p in zip(stamps,previous))
        if step!='away':
            assert sum(entry[5:8])==capacity*3
        previous=stamps
    assert row['timeline'][-1][5:]==[capacity*3,0,0,4+int(hook),3,False,2,True]


def totals(rows):
    seats=2*len(rows)
    return dict(rooms=len(rows),seats=seats,shots=sum(2*r['timeline'][-1][5] for r in rows),
                reloads=3*seats,partialReloads=seats,canceledReloads=seats,staleCommands=2*seats,
                dryTriggers=2*seats,pairedChecks=sum(len(r['timeline']) for r in rows),
                frames=sum(sum(r['frames']) for r in rows))


def verify(data):
    """Recheck a default run without importing the WSS or browser libraries."""
    if not __debug__:
        raise AssertionError('Enable Python assertions')
    assert re.fullmatch('[a-z0-9-]+',data['checkpoint'])
    receipt=json.loads((ROOT/data['checkpoint']/'internal-server.json').read_bytes())
    assert receipt['internalOnly'] and data['loopbackOnly'] and data['wss']
    for key in ('commit','sha256','inventorySha256','serverSha256'):
        assert data[key]==receipt[key]
    assert data['world']==WORLD and data['worldRevision']==receipt['worlds'][WORLD]
    assert data['fields']==FIELDS and data['lanes']==LANES
    assert [r['slot'] for r in data['rows']]==list(PROFILES)
    for row in data['rows']:
        verify_row(row)
    assert data['totals']==totals(data['rows'])
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token',
                         json.dumps(data),re.I)
    return data['totals']


def state_of(player):
    m=player['longAmmo']
    return [player['activeSlot'],player['equipSequence'],player['pulseSequence'],m['loaded'],m['reserve'],
            m['reloadStartedSequence'],m['reloadCompletedSequence'],m['reloading'],m['emptySequence'],player['weaponReady']]


async def exercise(w,url,tls,cookies,revision,slot,hook=None,after=None):
    """Check one slot. Optional callbacks must replace both peer snapshots on return."""
    key,capacity,reload_ms,cadence=PROFILES[slot]
    room='REMAINDER-'+str(slot)
    peers,welcomes=[],[]
    snapshots=[None,None]
    frames=[0,0]
    timeline=[]
    round_id=None
    step='join'
    async with AsyncExitStack() as stack:
        for i,cookie in enumerate(cookies):
            path=f'/ws/{room}?size=1&gameMode=casual&world={WORLD}&name=Seat{i}'
            peer=await stack.enter_async_context(w.async_connect('wss'+url[5:]+path,origin=url,ssl=tls,
                proxy=None,additional_headers={'Cookie':cookie},compression=None,close_timeout=2,
                open_timeout=10,max_queue=128))
            welcome=json.loads(await asyncio.wait_for(peer.recv(),8))
            assert welcome['type']=='welcome' and welcome['room']==room and not welcome['returned']
            assert welcome['mapRevision']==revision and welcome['returnProof']
            peers.append(peer)
            welcomes.append(welcome)
        teams=[p['team'] for p in welcomes]
        assert sorted(teams)==['amber','cyan']
        roster={p['id']:p['team'] for p in welcomes}
        assert len(roster)==2

        async def read(i,expected=None,minimum=0):
            while True:
                s=json.loads(await peers[i].recv())
                frames[i]+=1
                assert s['type']=='state' and s['mapRevision']==revision
                if round_id is None and s['phase']=='waiting':
                    continue
                assert s['phase']=='playing' and s['activeCount']==2 and s['heldCount']==0
                assert s['roomConfig']['world']==WORLD and s['roomConfig']['mode']=='casual'
                assert s['scores']=={'cyan':0,'amber':0}
                assert {p['id']:p['team'] for p in s['players']}==roster and len(s['players'])==2
                assert round_id is None or s['roundId']==round_id
                for p in s['players']:
                    assert not p['isBot'] and p['hp']==100 and p['armor']==50
                    if p['pulseSequence']:
                        use=p['lastLongUse']
                        assert use['outcome']=='miss' and use['sourceId']==p['id']
                        assert use['slot']==slot and use['pulseSequence']==p['pulseSequence']
                    if p['activeSlot']==slot:
                        m=p['longAmmo']
                        assert [p['deviceKey'],m['capacity'],m['reloadDurationMs'],m['cadenceMs']]==list(PROFILES[slot])
                if expected is not None:
                    if step=='armed' and any(abs(math.remainder(p['yaw']-yaw,math.tau))>.001 for p in s['players']):
                        continue
                    matches=all(state_of(p)==expected for p in s['players'])
                    if step=='canceled':
                        assert matches
                    if not matches or s['inputTimeMs']<minimum:
                        continue
                snapshots[i]=s
                return s['inputTimeMs']

        async def pair(expected=None,minimum=0):
            return await asyncio.wait_for(asyncio.gather(*(read(i,expected,minimum) for i in range(2))),8)

        async def send(kind,stale=False,**fields):
            for i,peer in enumerate(peers):
                state=snapshots[i]
                p=next(p for p in state['players'] if p['id']==welcomes[i]['id'])
                cmd=dict(type=kind,seenSpawn=p['spawnSequence'],**fields)
                if kind in ('input','pulse'):
                    cmd['seenTimeMs']=state['inputTimeMs']
                if kind in ('pulse','reload'):
                    cmd.update(seenSlot=p['activeSlot'],seenEquip=p['equipSequence']-(2 if stale else 0))
                await peer.send(json.dumps(cmd))

        try:
            await pair()
            round_id=snapshots[0]['roundId']
            assert round_id and snapshots[1]['roundId']==round_id
            # Parallel sight lines, perpendicular to the line joining both spawns.
            a,b=snapshots[0]['players']
            yaw=math.atan2(a['z']-b['z'],b['x']-a['x'])
            await send('input',yaw=yaw,forward=0,strafe=0)
            for step,expected in stages(slot,bool(hook),bool(after)):
                minimum=0
                if step in ('armed','away','back'):
                    await send('equip',slot=expected[0])
                elif step=='shot':
                    await send('pulse')
                elif step in ('begin','restart'):
                    await send('reload')
                elif step=='canceled':
                    # Both commands carry the old visit to the same slot.
                    await send('pulse',True)
                    await send('reload',True)
                    minimum=max(begun)+reload_ms+100
                elif step in ('rejoined','retained'):
                    callback=hook if step=='rejoined' else after
                    await callback(slot,peers,welcomes,cookies,room,snapshots,stack)
                elif step=='dry':
                    await send('pulse')
                    await send('reload')
                stamps=await pair(expected,minimum)
                if step=='begin':
                    begun=stamps
                timeline.append([step,*stamps,*state_of(snapshots[0]['players'][0])])
        except Exception:
            print('Failed slot',slot,'step',step,'paired',len(timeline),'frames',frames,flush=True)
            raise
        await asyncio.gather(*(peer.close(code=1000,reason='Leave') for peer in peers))
    row=dict(slot=slot,weapon=key,capacity=capacity,reloadMs=reload_ms,cadenceMs=cadence,
             teams=teams,frames=frames,timeline=timeline,hits=0)
    verify_row(row,bool(hook),bool(after))
    print('Verified',key,capacity*6,'shots on two teams',flush=True)
    return row


async def matrix(w,url,tls,cookies,revision,hook=None,after=None):
    assert len(cookies)==2*LANES
    # Reuse a verified pair only after both sockets have left the preceding room.
    queue=iter(sorted(PROFILES,key=lambda s:-(3*PROFILES[s][1]*PROFILES[s][3]+4*PROFILES[s][2])))
    rows=[]
    async def lane(pair):
        for slot in queue:
            rows.append(await exercise(w,url,tls,pair,revision,slot,hook,after))
    await asyncio.gather(*(lane(cookies[i:i+2]) for i in range(0,len(cookies),2)))
    return sorted(rows,key=lambda r:r['slot'])


def run(source,out,checkpoint):
    import crossing_wss as w
    assert re.fullmatch('[a-z0-9-]+',checkpoint)
    receipt=json.loads((ROOT/checkpoint/'internal-server.json').read_bytes())
    assert receipt['internalOnly'] and json.loads((source/'verification.json').read_bytes())==receipt
    revision=receipt['worlds'][WORLD]
    with TemporaryDirectory(dir=out.parent) as tmp,w.mailbox() as sink:
        work=Path(tmp)
        w.dispatch_stage.reopen(source,work)
        app=work/'extracted'
        initial=w.package.hashes(app)
        env=w.package.environment(work)
        tls=w.private_tls(work,env)
        with w.package.local_game(work,app,env,local_smtp_port=sink.server_address[1],tls_context=tls) as server:
            server.connect()
            assert server.sock.getpeername()[0]==w.ADDRESS and server.sock.getpeercert()
            url=f'https://{w.ADDRESS}:{server.port}'
            users=[w.Account() for _ in range(2*LANES)]
            cookies=[u.enter(url,tls,sink,'code' if i%2 else 'link') for i,u in enumerate(users)]
            assert len({u.profile for u in users})==len(users) and sink.messages.empty()
            rows=asyncio.run(matrix(w,url,tls,cookies,revision))
        assert initial==w.package.hashes(app)
    data={k:receipt[k] for k in ('commit','sha256','inventorySha256','serverSha256')}
    data.update(checkpoint=checkpoint,loopbackOnly=True,wss=True,world=WORLD,worldRevision=revision,
                lanes=LANES,fields=FIELDS,rows=rows,totals=totals(rows))
    verify(data)
    with out.open('x',encoding='utf8',newline='\n') as f:
        json.dump(data,f,separators=(',',':'))
        f.write('\n')
    print('Verified private rooms',data['totals'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--checkpoint',default='anchor')
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.source.resolve()):
        raise RuntimeError('Enable assertions and choose a new output outside the package')
    args.out.parent.mkdir(parents=True,exist_ok=True)
    try:
        run(args.source.resolve(),args.out.resolve(),args.checkpoint)
    except Exception as e:
        import traceback
        # Never print a connection exception, request, credential or player record.
        lines=[f.lineno for f in traceback.extract_tb(e.__traceback__) if f.filename==__file__]
        raise RuntimeError(f'Private firearm check failed at {lines} ({type(e).__name__})') from None
