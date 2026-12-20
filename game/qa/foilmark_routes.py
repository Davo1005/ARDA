"""Foilmark. Occupied fire and A1/A2 movement around cabinet 19 in Salt Archive."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess

from playwright.sync_api import sync_playwright

import filigree_lamp as f
import latchmark_salt as salt
import undertow_views as salt_views
from tiller_views import player, GAIT, OPEN, LOAD, store, read, encode, digest

OUT=f.ROOT/'foilmark/routes'
WORK=Path('.local-check/foilmark-routes')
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
        '<Compile Include="foilmark_routes.cs"/><Compile Include="latchmark_salt.cs"/>')
    path=work/'Rooms.csproj'
    path.write_text(project.replace('<Compile Include="','<Compile Include="'+QA.as_posix()+'/'))
    subprocess.run(['dotnet','build',path,'-c','Release','--artifacts-path',work/'obj',
                    '-o',work/'bin',f'-p:GameDir={pub}','-v:q'],check=True)
    raw=work/'room.json'
    subprocess.run(['dotnet',work/'bin/BotNavigationChecks.dll',pub,raw],check=True)
    data=json.loads(raw.read_bytes())
    assert data['server']==sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()
    store(OUT/(stage+'-native.json.gz'),data)


def model(p):
    return dict(p,modelId=p['model'],pulseSequence=0)


def question(roster,observer,target,at,participants):
    actors=[participants.get(who,model(bot)) for who,bot in roster.items() if who!=observer['id']]
    assert len(actors)==15 and any(a['id']==target for a in actors)
    return dict(camera=observer,actors=actors,target=target,timeMs=at,active=False)


def ray_key(r):
    stance=''.join('C' if low else 'S' for low in (r['low'],r['targetLow']))
    return f"{r['side']}/{r['mm']}/{r['shooter']}/{stance}"


def samples(page,book):
    roster=book['roster']
    poses={ray_key(r):question(roster,model(r['observer']),r['target'],4500,{r['target']:model(r['rival'])})
           for r in book['rays']}
    assert len(poses)==len(book['rays'])==296
    for run in book['runs']:
        if run['allyFirst']:
            continue
        frames=run['frames'][:180]
        poses_by_id={}
        for who in ('a1','a2'):
            updates=[dict(bot=model(frame[who]),time=4500+frame['thirds']/3) for frame in frames]
            poses_by_id[who]=[dict(**u['bot'],**gait) for u,gait in zip(updates,page.evaluate(GAIT,updates),strict=True)]
        for station,x,z,low in [('front',20.90,7.96,True),('east',24.8,6.2,False)]:
            for step in (158,164,167,168,169,170,171,172,173,174,176,180):
                people={who:track[step-1] for who,track in poses_by_id.items()}
                for who,bot in people.items():
                    yaw=math.atan2(bot['x']-x,bot['z']-z)
                    eye=player('c1',(x,0,z,yaw),low)
                    at=4500+frames[step-1]['thirds']/3
                    poses[f"pass/{run['start']}/{station}/{step}/{who}"]=question(roster,eye,who,at,people)
    assert len(poses)==392
    return poses


def capture(stage,url,part='masks'):
    book=read(OUT/f'{stage}-native.json.gz')
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=640,height=360),reduced_motion='no-preference')
        if part=='bare':
            page.route('**/loadout-model.js*',lambda route:f.hook(route,'body'))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),salt_views.WORLD)
        page.evaluate("async()=>{window.boardingEyeHeight=(await import('/movement-stance.js')).eyeHeight}")
        assert page.evaluate('view.layout.blocks[19]')==salt_views.SHELF
        assert revision==book['mapRevision'] and book['block']==salt_views.SHELF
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
            store(OUT/f'{stage}-{part}.json.gz',result)
            print(stage,part,engine,len(readings),'visible',sum(bool(r['body']) for r in readings.values()),flush=True)
        page.close()


def pulse_margins(shot,block):
    # Exact ray at both ends of the relevant exposed face. Positive outside.
    p,q=shot['observer'],shot['rival']
    front=shot['side']=='end'
    u,v=('x','z') if front else ('z','x')
    sign=-1 if shot['side']=='west' else 1
    wall=block[v]+sign*block['d' if front else 'w']/2
    half=block['w' if front else 'd']/2
    def margin(edge):
        amount=(edge-p[u])/(q[u]-p[u])
        assert 0<amount<1
        return 1000*sign*(p[v]+amount*(q[v]-p[v])-wall)
    return [margin(block[u]+side*half) for side in (-1,1)]


def room_checks(book):
    assert len(book['roster'])==16 and book['block']==salt_views.SHELF
    assert {r['id'] for r in book['roster'].values()}==set(book['roster'])
    rays={ray_key(r):r for r in book['rays']}
    assert len(rays)==296
    offsets=(-300,-200,-110,-50,-10,-4,4,10,50,110,200,300)
    result={}
    for side in ('end','west','east','centre'):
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


def crossings(book):
    focus=read(salt.HERE/'focus.json.gz')
    summary=[]
    for case in focus:
        base,reverse=[r for r in book['runs'] if r['start']==case['departureMs']]
        assert not base['allyFirst'] and reverse['allyFirst']
        assert all(base[k]==reverse[k] for k in ('frames','thirds','probe','burst'))
        frames=base['frames']
        probe=base['probe']
        old=case['original']
        assert case['burstMs']==base['burst'] and old['steps']==len(frames)==probe['endChecks']
        assert old['track']==probe['track'] and old['spans']==salt.spans(probe['windows'])
        assert old['minimum']==min(w['min'] for w in probe['windows'] if w['step']>=169)
        hits=[]
        for step,row in enumerate(frames,1):
            begin,dt=salt.timing(case,step)
            assert row['step']==step and row['thirds']==begin+dt
            assert row['a1']['grounded'] and row['a2']['grounded'] and not row['a2']['wallContactSequence']
            if row['a1']['wallContactSequence']>len(hits):
                hits.append(step)
        assert frames[-1]['thirds']==base['thirds'] and len(hits)==2
        summary.append(dict(departure=base['start'],steps=len(frames),arrivalMs=base['thirds']/3,
                            spanMs=old['spans'],durationMs=old['totalMs'],minimumMm=old['minimum']*1000,
                            atMs=old['atMs'],a1Contacts=hits))
    return summary


def visibility(a,b):
    left,right=a['masks'],b['masks']
    assert set(left)==set(right)==set(MODES)
    summary={}
    for mode,old in left.items():
        new=right[mode]
        assert len(old)==392 and old.keys()==new.keys()
        for k,r in old.items():
            assert r['bodyHash']==new[k]['bodyHash'] and r['body']==new[k]['body']
            assert r['onBody']==new[k]['onBody']
        groups={'clear':[k for k in old if not k.startswith('pass/') and int(k.split('/')[1])>0],
                'screened':[k for k in old if not k.startswith('pass/') and int(k.split('/')[1])<=0],
                'moving':[k for k in old if k.startswith('pass/')]}
        assert list(map(len,groups.values()))==[144,152,96]
        out=summary[mode]={}
        for name,keys in groups.items():
            positive=[k for k in keys if new[k]['body']>0]
            assert all(new[k]['onBody'] for k in positive)
            if name!='screened':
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
    assert all(before[k]==after[k] for k in ('block','roster','rays','runs'))
    report=dict(shots=room_checks(before),traffic=crossings(before),builds={})
    reference=None
    for part in ('masks','bare'):
        pair=[]
        for stage,native_data in zip(STAGES,(before,after)):
            proof=read(OUT/f'{stage}-{part}.json.gz')
            assert proof['revision']==native_data['mapRevision']
            if reference is None:
                reference=proof
            assert all(proof[k]==reference[k] for k in ('chrome','floors','poses'))
            assert len(proof['floors'])==784 and all(not r[-1] for r in proof['floors'])
            build=report['builds'].setdefault(stage,dict(server=native_data['server'],revision=proof['revision'],
                                                        native=digest(native_data)))
            build[part]=digest(proof)
            pair.append(proof)
        report[part]=visibility(*pair)
    report.update(chrome=reference['chrome'],floorSamples=len(reference['floors']),
                  floorDigest=digest(reference['floors']),poseDigest=reference['poses'])
    path=OUT/'comparison.json'
    if verify:
        assert json.loads(encode(report))==json.loads(path.read_bytes())
    else:
        path.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print('Verified 296 paired shots, 4 traffic replays and 2,352 masks.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=(*STAGES,'compare','verify'))
    parser.add_argument('--publication',type=Path)
    parser.add_argument('--url')
    parser.add_argument('--only',choices=('native','masks','bare'))
    args=parser.parse_args()
    if args.action in STAGES:
        pub,port=('latchmark-live',5081) if args.action=='before' else ('foilmark-live',7250)
        if args.only in (None,'native'):
            native(args.action,args.publication or WORK.parent/pub)
        for part in ('masks','bare'):
            if args.only in (None,part):
                capture(args.action,args.url or f'http://127.0.0.1:{port}',part)
    else:
        compare(args.action=='verify')
