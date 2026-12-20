"""Goldtrace. Parallax screen 7, both flanks and the C7/A4 approach."""
import argparse
from hashlib import sha256
import json
import math
import sys
from pathlib import Path
import subprocess

from playwright.sync_api import sync_playwright

import filigree_lamp as f
from ParallaxArrivals import run as nav
from foilmark_routes import model, question, ray_key
from tiller_views import OPEN, LOAD, store, read, encode, digest

OUT=f.ROOT/'goldtrace/routes'
WORK=Path('.local-check/goldtrace-routes')
QA=Path(__file__).resolve().parent
STAGES=('before','after')
MODES={'webgl':'800-off','narrow':'360-off','canvas':'canvas'}


def native(stage,pub):
    pub=pub.resolve()
    work=(WORK/stage).resolve()
    work.mkdir(parents=True,exist_ok=True)
    OUT.mkdir(parents=True,exist_ok=True)
    project=(QA/'sunplume_routes.csproj').read_text().replace(
        '<Compile Include="sunplume_routes.cs"/>',
        '<Compile Include="goldtrace_routes.cs"/>')
    path=work/'Rooms.csproj'
    path.write_text(project.replace('<Compile Include="','<Compile Include="'+QA.as_posix()+'/'))
    subprocess.run(['dotnet','build',path,'-c','Release','--artifacts-path',work/'obj',
                    '-o',work/'bin',f'-p:GameDir={pub}','-v:q'],check=True)
    raw=work/'room.json'
    subprocess.run(['dotnet',work/'bin/BotNavigationChecks.dll',pub,raw],check=True)
    data=json.loads(raw.read_bytes())
    assert data['server']==sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()
    store(OUT/(stage+'-native.json.gz'),data)


SUN=f.ROOT/'sunletter'
SCREEN={'x':-2.125,'z':-1.875,'w':.75,'d':3.585,'h':1.85}
TICKS=range(589,601)
PASSES=range(393,409)
COUNT=392+16*len(TICKS)+2*len(PASSES)


def paths(stage,pub):
    name='Foilmark' if stage=='before' else 'Goldtrace'
    subprocess.run([sys.executable,nav.HERE/'run.py',stage,pub,WORK,name,'--world','parallax'],check=True)
    sealed=WORK/'sealed'
    witness=nav.read(sealed/f'{stage}-parallax.json')
    assert witness['fingerprints']==nav.read(SUN/'after-parallax.json')['fingerprints']
    assert read(sealed/f'{stage}-parallax-tracks.json.gz')['tracks']==read(SUN/'after-parallax-tracks.json.gz')['tracks']
    store(OUT/f'{stage}-paths.json.gz',witness)


def samples(page,book):
    roster=book['roster']
    poses={ray_key(r):question(roster,model(r['observer']),r['target'],4500,{r['target']:model(r['rival'])})
           for r in book['rays']}
    assert len(poses)==392
    # Preserve Sunletter's 20 Hz interpolation and centred / travel / native bearings.
    history=nav.read(SUN/'after-parallax-contact.json')['assignments']
    parked=nav.read(SUN/'after-parallax-parked.json')
    for row in parked['samples'][126:]:
        row['amber']['isMoving']=False
    for record in [*history,parked]:
        moving=record is not parked
        frames=record['samples']
        prefix='moving-'+record['cyanMark'] if moving else 'parked-B'
        for team,other in (('cyan','amber'),('amber','cyan')):
            updates=[dict(tick=i,actor=f.actor(r[other])) for i,r in enumerate(frames[:max(TICKS)+1])]
            presented=page.evaluate(f.GAIT,updates)
            for i in TICKS:
                row=frames[i]
                eye=f.actor(row[team])
                bearing=row[team+'To'+other.title()]['aimYaw']
                centred=dict(eye,yaw=bearing)
                rival=presented[i]
                exact={**rival,**{k:row[other][k] for k in ('x','y','z','yaw')}}
                angles=[('aim',centred,rival),('native',centred,exact)]
                if moving:
                    angles.append(('travel',eye,rival))
                for label,cam,bot in angles:
                    poses[f"{prefix}/{eye['id']}/{label}/{i}"]=f.query(cam,bot,i)
    # Closest native turn to the south marking, observed from either flank.
    tracks=read(SUN/'after-parallax-tracks.json.gz')['tracks']
    frames=tracks['c5-B']
    distance=lambda i:math.hypot(frames[i][0]-SCREEN['x'],frames[i][2]-(SCREEN['z']-SCREEN['d']/2))
    assert min(range(len(frames)),key=distance)==399
    native=[dict(model(roster['c5']),x=x,y=y,z=z,yaw=yaw,torsoY=h,isMoving=i>0)
            for i,(x,y,z,yaw,h) in enumerate(frames[:max(PASSES)+1])]
    clients=page.evaluate(f.GAIT,[dict(tick=i,actor=bot) for i,bot in enumerate(native)])
    for i in PASSES:
        rival={**clients[i],**native[i]}
        for side,x,low in [('west',-3.24,True),('east',1.15,False)]:
            z=-2.05
            eye=dict(model(roster['a2']),x=x,y=0,z=z,crouching=low,torsoY=.83 if low else 1.21,
                     yaw=math.atan2(rival['x']-x,rival['z']-z))
            poses[f'turn/{side}/{i}']=f.query(eye,rival,i)
    assert len(poses)==COUNT
    return poses


def write_pass(stage,part,result):
    path=OUT/f'{stage}-{part}.json.gz'
    if stage=='before':
        store(path,result)
        return
    base=read(OUT/f'before-{part}.json.gz')
    assert all(base[k]==result[k] for k in ('chrome','poses','floors'))
    # Keep both publications' hashes. Record entire replacement readings to avoid
    # depending on renderer-specific fields or re-running the browser offline.
    changes={}
    for mode,rows in result['masks'].items():
        prior=base['masks'][mode]
        assert rows.keys()==prior.keys()
        changes[mode]={k:v for k,v in rows.items() if v!=prior[k]}
    store(path,dict(revision=result['revision'],base=digest(base),rows=changes,full=digest(result)))


def load_pass(stage,part):
    proof=read(OUT/f'{stage}-{part}.json.gz')
    if stage=='before':
        return proof
    base=load_pass('before',part)
    assert digest(base)==proof['base']
    base['revision']=proof['revision']
    for mode,rows in proof['rows'].items():
        for k,v in rows.items():
            assert base['masks'][mode][k]!=v
            base['masks'][mode][k]=v
    assert digest(base)==proof['full']
    return base


def capture(stage,url,part='masks'):
    book=read(OUT/f'{stage}-native.json.gz')
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=640,height=360),reduced_motion='no-preference')
        if part=='bare':
            page.route('**/loadout-model.js*',lambda route:f.hook(route,'body'))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'observatory')
        page.evaluate("async()=>{window.boardingEyeHeight=(await import('/movement-stance.js')).eyeHeight}")
        assert page.evaluate('view.layout.blocks[7]')==SCREEN
        assert revision==book['mapRevision'] and book['block']==SCREEN
        queries=samples(page,book)
        points=[[p[k] for k in ('x','z')] for q in queries.values()
                for p in (q['camera'],next(r for r in q['actors'] if r['id']==q['target']))]
        floors=page.evaluate("""pts=>pts.map(([x,z])=>[x,z,view.floorAt(x,z),view.floorAt.heightAt(x,z),
            view.layout.blocks.some(b=>Math.abs(x-b.x)<.45+b.w/2-1e-6 && Math.abs(z-b.z)<.45+b.d/2-1e-6)])""",points)
        assert all(not p[-1] for p in floors)
        result=dict(revision=revision,chrome=browser.version,poses=digest(queries),floors=floors,masks={})
        for engine,mode in MODES.items():
            f.prepare(page,mode if engine!='canvas' else '800-off')
            if engine=='canvas':
                page.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",f.SOFTWARE)
            readings=result['masks'][engine]=f.distinct(page,queries)
            print(stage,part,engine,len(readings),'visible',sum(bool(r['body']) for r in readings.values()),flush=True)
        page.close()
    write_pass(stage,part,result)


def pulse_margins(shot,block):
    # Exact ray at both ends of the relevant exposed face. Positive outside.
    p,q=shot['observer'],shot['rival']
    front=shot['side'] in ('south','north')
    u,v=('x','z') if front else ('z','x')
    sign=-1 if shot['side'] in ('west','south') else 1
    wall=block[v]+sign*block['d' if front else 'w']/2
    half=block['w' if front else 'd']/2
    def margin(edge):
        amount=(edge-p[u])/(q[u]-p[u])
        assert 0<amount<1
        return 1000*sign*(p[v]+amount*(q[v]-p[v])-wall)
    return [margin(block[u]+side*half) for side in (-1,1)]


def room_checks(book):
    assert len(book['roster'])==16 and book['block']==SCREEN
    assert {r['id'] for r in book['roster'].values()}==set(book['roster'])
    rays={ray_key(r):r for r in book['rays']}
    assert len(rays)==392
    offsets=(-300,-200,-110,-50,-10,-4,4,10,50,110,200,300)
    result={}
    for side in ('south','north','west','east','centre'):
        successes=blocked=0
        edges=[]
        for shift in ((0,) if side=='centre' else offsets):
            for shooter,target in (('c1','a2'),('a2','c1')):
                for mode in ('SS','SC','CS','CC'):
                    key=f'{side}/{shift}/{shooter}/{mode}'
                    shot=rays[key]
                    assert shot['target']==target and shot['rival']['id']==target
                    assert shot['observer']['id']==shooter
                    assert shot['observer']['crouching']==shot['low'] and shot['rival']['crouching']==shot['targetLow']
                    opened=shift>0
                    assert shot['sight']==shot['reaches']==opened
                    assert shot['recipient']==(target if opened else None)
                    if opened:
                        assert shot['entry'] is None and shot['hit'] is None
                        successes+=1
                    else:
                        assert abs(shot['hit']-shot['entry'])<1e-6
                        blocked+=1
                    if side!='centre':
                        margins=pulse_margins(shot,book['block'])
                        assert all(abs(mm-shift)<2.001 and (mm>0)==opened for mm in margins)
                        if abs(shift)==4 and shooter=='c1' and mode=='SS':
                            edges.append(dict(intendedMm=shift,actualMm=margins))
        result[side]=dict(hits=successes,blocked=blocked,nearEdges=edges)
    return result


def movement(before,after):
    # Native path pairs use the unchanged Sunletter JSON once. Rehash the actual samples.
    tracks=read(SUN/'after-parallax-tracks.json.gz')['tracks']
    windows=nav.read(SUN/'after-parallax-openings.json')['contacts']
    contact=nav.read(SUN/'after-parallax-contact.json')['assignments']
    parked=nav.read(SUN/'after-parallax-parked.json')['samples']
    visits=nav.read(SUN/'after-parallax-returns.json')
    focus={a['cyanMark']:a['samples'] for a in contact}
    hashes=dict(positions=nav.digest(tracks),openings=nav.digest(windows),focus=nav.digest(focus),
                stopped=nav.digest(parked),visits=nav.digest({k:visits[k] for k in ('doorReturns','trips','protections','bots')}))
    baseline=nav.read(SUN/'after-parallax.json')
    assert hashes==baseline['fingerprints']
    assert len(tracks)==32 and sum(map(len,tracks.values()))==21687
    assert len(windows)==128 and len(visits['trips'])==4
    for stage,book in zip(STAGES,(before,after),strict=True):
        replay=read(OUT/f'{stage}-paths.json.gz')
        assert (replay['serverSha256'],replay['mapRevision'])==(book['server'],book['mapRevision'])
        for k in ('tickRate','paths','samples','arrivalFirsts','beforeEntry','atEntry','afterEntry',
                  'stoppedDelayTicks','examples','patrolLegs','fingerprints'):
            assert replay[k]==baseline[k]
    opening={}
    for key,rows in [*focus.items(),('parked',parked)]:
        for tick,row in enumerate(rows):
            assert row['tick']==tick
            for ray in ('cyanToAmber','amberToCyan'):
                assert row[ray]['torsoSight']==row[ray]['pulseReaches']==row['cyanToAmber']['torsoSight']
        opening[key]=next(r['tick'] for r in rows if r['cyanToAmber']['torsoSight'])
    assert opening==dict(A=592,B=594,parked=597)
    return dict(fingerprints=hashes,tracks=len(tracks),positions=sum(map(len,tracks.values())),
                openings=len(windows),doorReturns=sum(len(r['doors']) for r in visits['doorReturns']),
                trips=len(visits['trips']),patrolLegs=baseline['patrolLegs'],firstSight=opening)


def visibility(a,b):
    left,right=a['masks'],b['masks']
    assert set(left)==set(right)==set(MODES)
    summary={}
    anchors=['moving-B/c7/aim/594','moving-B/c7/travel/594','parked-B/c7/aim/594']
    for mode,old in left.items():
        new=right[mode]
        assert len(old)==COUNT and old.keys()==new.keys()
        for k,r in old.items():
            assert r['bodyHash']==new[k]['bodyHash'] and r['body']==new[k]['body'],(mode,k)
            assert r['onBody']==new[k]['onBody'],(mode,k)
            if r!=new[k]:
                assert mode!='canvas' and k.startswith(('north/','south/')) and int(k.split('/')[1])>0
                assert {field for field in r if r[field]!=new[k][field]}<={'colourDeltaHash','onBodyDelta'}
        stationary=[k for k in old if k.startswith(('south/','north/','east/','west/','centre/'))]
        groups={'clear':[k for k in stationary if int(k.split('/')[1])>0],
                'screened':[k for k in stationary if int(k.split('/')[1])<=0],
                'turn':[k for k in old if k.startswith('turn/')],
                'approach':[k for k in old if k.startswith(('moving-','parked-'))]}
        assert list(map(len,groups.values()))==[192,200,32,192]
        out=summary[mode]={'tick594':{k:new[k]['body'] for k in anchors}}
        for name,keys in groups.items():
            positive=[k for k in keys if new[k]['body']>0]
            assert all(new[k]['onBody'] for k in positive)
            if name in ('clear','turn'):
                assert len(positive)==len(keys)
            row=out[name]=dict(samples=len(keys),visible=len(positive),changedMasks=0,changedColourCounts=0,
                               minimum=min((new[k]['body'],k) for k in positive),
                               differingReadings=sum(old[k]!=new[k] for k in keys))
            if mode!='canvas':
                ratios=[(new[k]['onBodyDelta']/old[k]['onBodyDelta'],k,old[k]['onBodyDelta'],new[k]['onBodyDelta'])
                        for k in positive]
                row.update(minContrast=min(ratios),maxContrast=max(ratios))
    return summary


def compare(verify):
    before,after=(read(OUT/f'{s}-native.json.gz') for s in STAGES)
    assert before['mapRevision']!=after['mapRevision']
    assert all(before[k]==after[k] for k in ('block','roster','rays'))
    report=dict(shots=room_checks(before),movement=movement(before,after),builds={})
    reference=None
    for part in ('masks','bare'):
        pair=[]
        for stage,native_data in zip(STAGES,(before,after)):
            proof=load_pass(stage,part)
            assert proof['revision']==native_data['mapRevision']
            if reference is None:
                reference=proof
            assert all(proof[k]==reference[k] for k in ('chrome','floors','poses'))
            assert len(proof['floors'])==2*COUNT and all(not r[-1] for r in proof['floors'])
            build=report['builds'].setdefault(stage,dict(server=native_data['server'],revision=proof['revision'],
                                                        native=digest(native_data)))
            build[part]=digest(proof)
            pair.append(proof)
        report[part]=visibility(*pair)
    assert list(report['masks']['webgl']['tick594'].values())==[10538,0,80]
    report.update(chrome=reference['chrome'],floorSamples=len(reference['floors']),
                  floorDigest=digest(reference['floors']),poseDigest=reference['poses'])
    path=OUT/'comparison.json'
    if verify:
        assert json.loads(encode(report))==json.loads(path.read_bytes())
    else:
        path.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print('Verified 392 occupied shots, 21,687 positions and 3,696 paired masks.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=(*STAGES,'compare','verify'))
    parser.add_argument('--publication',type=Path)
    parser.add_argument('--url')
    parser.add_argument('--only',choices=('native','masks','bare'))
    args=parser.parse_args()
    if args.action in STAGES:
        pub,port=('foilmark-live',5081) if args.action=='before' else ('goldtrace-live',7251)
        if args.only in (None,'native'):
            native(args.action,args.publication or WORK.parent/pub)
            paths(args.action,args.publication or WORK.parent/pub)
        for part in ('masks','bare'):
            if args.only in (None,part):
                capture(args.action,args.url or f'http://127.0.0.1:{port}',part)
    else:
        compare(args.action=='verify')
