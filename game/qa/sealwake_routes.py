"""Sealwake. Tideglass Works gate, opening fire and the occupied room."""
import argparse
from hashlib import sha256
import json
import math
import sys
from pathlib import Path
import subprocess

from playwright.sync_api import sync_playwright

import filigree_lamp as f
from foilmark_routes import model, question
from tiller_views import OPEN, LOAD, store, read, encode, digest

OUT=f.ROOT/'sealwake/routes'
WORK=Path('.local-check/sealwake-routes')
QA=Path(__file__).resolve().parent
STAGES=('before','after')
MODES={'webgl':'800-off','narrow':'360-off','smooth':'360-on','canvas':'canvas'}


def native(stage,pub):
    pub=pub.resolve()
    work=(WORK/stage).resolve()
    work.mkdir(parents=True,exist_ok=True)
    OUT.mkdir(parents=True,exist_ok=True)
    project=(QA/'sunplume_routes.csproj').read_text().replace(
        '<Compile Include="sunplume_routes.cs"/>',
        '<Compile Include="sealwake_routes.cs"/>')
    path=work/'Rooms.csproj'
    path.write_text(project.replace('<Compile Include="','<Compile Include="'+QA.as_posix()+'/'))
    subprocess.run(['dotnet','build',path,'-c','Release','--artifacts-path',work/'obj',
                    '-o',work/'bin',f'-p:GameDir={pub}','-v:q'],check=True)
    raw=work/'room.json'
    subprocess.run(['dotnet',work/'bin/BotNavigationChecks.dll',pub,raw],check=True)
    data=json.loads(raw.read_bytes())
    assert data['server']==sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()
    store(OUT/(stage+'-native.json.gz'),data)


FERRY=f.ROOT/'ferryman'
WHEEL={0,8,9,10,11,12,13,14,15,16,17,33,34,35,36,37,38,60}
CROUCH={13,14,15,34,35,36,37}


def case_key(row,shot,label='native'):
    stance=''.join('C' if low else 'S' for low in (shot['eyeLow'],shot['targetLow']))
    return f"{row['cyan']}-{row['amber']}/{row['mark']}/{row['tick']}/{shot['src']}/{stance}/{label}"


def samples(page,book):
    roster=book['roster']
    poses={}
    paths={p['name']:p['samples'] for p in read(FERRY/'after-tideglass-tracks.json.gz')['paths']}
    remote={}
    for row in book['rows']:
        tick=row['tick']
        who=row['cyan']
        actors={}
        for name,bot in row['movers'].items():
            mark=row['mark'] if name==who else ('A' if row['mark']=='B' else 'B')
            route=name+'-'+mark
            if route not in remote:
                records=[dict(tick=p[0],actor=dict(model(bot),x=p[1],y=p[2],z=p[3],yaw=p[19],
                    isMoving=p[6]>.01,grounded=p[9],torsoY=p[2]+1.21)) for p in paths[route][:257]]
                remote[route]=page.evaluate(f.GAIT,records)
            actors[name]=remote[route][tick]
        for shot in row['shots']:
            src,dst=shot['src'],shot['dst']
            low=shot['eyeLow'] or shot['targetLow']
            if who=='c2' and (tick not in WHEEL or low and tick not in CROUCH):
                continue
            cam=dict(model(row['movers'][src]),crouching=shot['eyeLow'],yaw=shot['yaw'])
            target={**actors[dst],**model(row['movers'][dst]),'crouching':shot['targetLow']}
            time=4500+1000*tick/60
            poses[case_key(row,shot)]=question(roster,cam,dst,time,{dst:target})
            if not low and who=='c2':
                poses[case_key(row,shot,'20Hz')]=question(roster,cam,dst,time,{dst:actors[dst]})
    assert len(poses)==420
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
        revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'tideglass-works')
        page.evaluate("async()=>{window.boardingEyeHeight=(await import('/movement-stance.js')).eyeHeight}")
        assert revision==book['mapRevision']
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




def witness(root,stamp):
    def get(suffix):
        return json.loads((root/f'{stamp}-tideglass{suffix}.json').read_bytes())
    summary,opening,focus,returns=map(get,('','-openings','-contact','-returns'))
    tracks=read(root/f'{stamp}-tideglass-tracks.json.gz')
    assert summary['mapRevision']==opening['mapRevision']==focus['mapRevision']==returns['revision']==tracks['mapRevision']
    assert summary['serverSha256']==tracks['serverSha256']==opening['serverSha256']
    assert len(opening['contacts'])==128 and len(tracks['paths'])==32
    assert sum(len(p['samples']) for p in tracks['paths'])==summary['samples']==27054
    crossings={}
    for case in opening['contacts']:
        if (case['cyan'],case['amber']) in ((2,6),(5,3)):
            key=f"c{case['cyan']}-a{case['amber']}/{case['cyanMark']}"
            assert case['cyanToAmber']==case['amberToCyan']
            crossings[key]=case
    history={k:returns[k] for k in ('views','protections','contacts','doorReturns','trips','bots')}
    hashes={k:digest(v) for k,v in dict(tracks=tracks['paths'],windows=opening['contacts'],
        focus=focus['assignments'],visits=history).items()}
    return dict(server=summary['serverSha256'],revision=summary['mapRevision'],hashes=hashes,
                samples=summary['samples'],first=summary['arrivalFirsts'],crossings=crossings,
                visits=summary['physical'],patrols=summary['patrolLegs'],
                medianGapSeconds=summary['timing']['elapsedGapSeconds'])


def record_paths(stage):
    store(OUT/f'{stage}-paths.json.gz',witness(WORK/'sealed',stage))


def shots(book,windows):
    assert len(book['roster'])==16 and len(book['rows'])==146
    tracks={p['name']:p['samples'] for p in read(FERRY/'after-tideglass-tracks.json.gz')['paths']}
    controls=json.loads((FERRY/'after-tideglass-contact.json').read_bytes())
    frames={c['cyanMark']:c['samples'] for c in controls['assignments']}
    states={}
    for row in book['rows']:
        tick=row['tick']
        cid,aid,mark=row['cyan'],row['amber'],row['mark']
        key=f'{cid}-{aid}/{mark}'
        test=states.setdefault(key,dict(hits=0,blocked=0,ticks=[]))
        test['ticks'].append(tick)
        for actor,pose in row['movers'].items():
            dest=mark if actor==cid else ('A' if mark=='B' else 'B')
            actual=tracks[actor+'-'+dest][tick]
            assert [pose[k] for k in ('x','y','z','yaw')]==[actual[i] for i in (1,2,3,19)]
            assert pose['grounded'] and pose['activeSlot']==19
        reachable=any(lo<=tick<=hi for lo,hi in windows[key]['cyanToAmber'])
        assert {(p['src'],p['eyeLow'],p['targetLow']) for p in row['shots']}=={
            (src,low,a) for src in (cid,aid) for low in (False,True) for a in (False,True)}
        for shot in row['shots']:
            assert shot['actual']==(shot['dst'] if reachable else None)
            assert shot['sight']==shot['reaches']==reachable
            if cid=='c2':
                expected=frames[mark][tick]['cyanToAmber' if shot['src']==cid else 'amberToCyan']
                assert abs(shot['yaw']-expected['aimYaw'])<1e-8 and expected['pulseReaches']==reachable
            test['hits' if reachable else 'blocked']+=1
    for key,case in states.items():
        assert case['ticks']==(list(range(61)) if key.startswith('c2-') else [*range(112,118),*range(251,257)])
    assert sum(t['hits'] for t in states.values())==448
    assert sum(t['blocked'] for t in states.values())==720
    return dict(rows=states,edgeMm={mark:[rows[i]['clearanceZAtWestFaceM']*1000 for i in (13,14)]
                                   for mark,rows in frames.items()})


def masks(part,books):
    a,b=[load_pass(stage,part) for stage in STAGES]
    assert [entry['revision'] for entry in (a,b)]==[entry['mapRevision'] for entry in books]
    assert a['chrome']==b['chrome'] and a['poses']==b['poses'] and a['floors']==b['floors']
    assert len(a['floors'])==840 and not any(row[-1] for row in a['floors'])
    assert a['masks']==b['masks'] and set(a['masks'])==set(MODES)
    hits={case_key(r,s):bool(s['actual']) for r in books[0]['rows'] for s in r['shots']}
    readings={}
    for mode,rows in b['masks'].items():
        assert len(rows)==420
        direct=[k for k in rows if hits.get(k)]
        assert len(direct)==172 and all(rows[k]['onBody'] for k in direct)
        groups=dict(open=direct,blocked=[k for k in rows if k in hits and not hits[k]],
                    client=[k for k in rows if k.endswith('/20Hz')])
        assert list(map(len,groups.values()))==[172,176,72]
        record=readings[mode]={}
        for label,keys in groups.items():
            visible=[k for k in keys if rows[k]['onBody']]
            record[label]=dict(total=len(keys),visible=len(visible),minimum=min((rows[k]['onBody'],k) for k in visible))
        record['wheel']={str(i):rows[f'c2-a6/A/{i}/a6/SS/20Hz']['onBody'] for i in (8,9,10,13,14)}
    return dict(readings=readings,poses=a['poses'],floors=digest(a['floors']),chrome=a['chrome'])


def angle_checks():
    a,b=[json.loads((OUT/f'{s}-angles.json').read_bytes()) for s in STAGES]
    assert a['views'].keys()==b['views'].keys() and len(a['views'])==40
    counts={}
    for key,r in b['views'].items():
        old=a['views'][key]
        assert r['eye']==old['eye'] and r['clean']==old['clean']==old['tagged']
        assert not any(v['outside'] or v['drift'] for v in (r,old))
        engine,spot,posture,stage=key.split('/')
        paint=stage=='explore' and spot!='rear'
        assert (r['pixels']>0)==(r['clean']!=r['tagged'])==paint
        clean=[[0,0]]+([[112,112]]*4 if stage=='explore' else [[0,0]]*4)
        assert old['phases']==clean
        assert r['phases']==(clean[:-1]+[[112,114]] if paint else clean)
        if 'file' in r:
            assert sha256((OUT/r['file']).read_bytes()).hexdigest()==r['sha256']
        counts[key]=r['pixels']
    return counts


def compare(verify):
    import sealwake_routes_live as live
    books=[read(OUT/f'{s}-native.json.gz') for s in STAGES]
    a,b=books
    assert a['mapRevision']!=b['mapRevision']
    assert a['roster']==b['roster'] and a['rows']==b['rows']
    history=witness(FERRY,'after')
    versions={}
    for stage,book in zip(STAGES,books):
        paths=read(OUT/f'{stage}-paths.json.gz')
        room=json.loads((OUT/f'{stage}-live.json').read_bytes())
        angles=json.loads((OUT/f'{stage}-angles.json').read_bytes())
        assert paths['revision']==room['revision']==angles['revision']==book['mapRevision']
        assert paths['server']==book['server']
        assert all(paths[k]==v for k,v in history.items() if k not in ('server','revision'))
        live.check(stage,room)
        assert room['delivery']['progress']==1 and room['activeCallbacks']>=room['full']
        versions[stage]=dict(server=paths['server'],revision=paths['revision'],activeFrames=room['renders'],
            fullFrames=room['full'],elapsedMs=room['samples'][-1]['ms'],deliveryFaces=room['delivery']['faces'],
            markedFrames=room['signals'],matchFaces=room['faces'],activeCallbacks=room['activeCallbacks'])
    summary=dict(builds=versions,shots=shots(a,history['crossings']),paths=history['hashes'],angles=angle_checks(),
                 masks=masks('masks',books),bare=masks('bare',books))
    assert summary['masks']['poses']==summary['bare']['poses']
    path=OUT/'comparison.json'
    if verify:
        assert json.loads(json.dumps(summary))==json.loads(path.read_bytes())
    else:
        path.write_bytes((json.dumps(summary,indent=2)+'\n').encode())
    print('Verified two live matches, 1,168 paired shots, 3,360 actor masks and 40 angle controls.')


if __name__=='__main__':
    import sealwake_routes_live as live
    import sealwake_routes_angles as angles
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=(*STAGES,'compare','verify'))
    parser.add_argument('--publication',type=Path)
    parser.add_argument('--url')
    parser.add_argument('--port',type=int,help='Private live room port')
    parser.add_argument('--only',choices=('native','masks','bare','live','angles'))
    args=parser.parse_args()
    if args.action in STAGES:
        stage=args.action
        label,port,private=('Tuglight',5081,7280) if stage=='before' else ('Sealwake',7253,7281)
        pub=(args.publication or WORK.parent/(label.lower()+'-live')).resolve()
        url=args.url or f'http://127.0.0.1:{port}'
        if args.only in (None,'native'):
            native(stage,pub)
            subprocess.run([sys.executable,'-B',QA/'TideglassArrivals/run.py',stage,pub,WORK,label],check=True)
            record_paths(stage)
        for part in ('masks','bare'):
            if args.only in (None,part):
                capture(stage,url,part)
        if args.only in (None,'live'):
            live.capture(stage,pub,args.port or private)
        if args.only in (None,'angles'):
            angles.capture(stage,url)
    else:
        compare(args.action=='verify')
