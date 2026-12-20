"""Tuglight. Occupied shots around Breakwater, deck approaches and the pump."""
import argparse
from hashlib import sha256
import json
import math
import sys
from pathlib import Path
import subprocess

from playwright.sync_api import sync_playwright

import filigree_lamp as f
import goldtrace_routes as gold
from unittest.mock import patch
from foilmark_routes import model, question, ray_key
from tiller_views import OPEN, LOAD, store, read, encode, digest

OUT=f.ROOT/'tuglight/routes'
WORK=Path('.local-check/tuglight-routes')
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
        '<Compile Include="tuglight_routes.cs"/>')
    path=work/'Rooms.csproj'
    path.write_text(project.replace('<Compile Include="','<Compile Include="'+QA.as_posix()+'/'))
    subprocess.run(['dotnet','build',path,'-c','Release','--artifacts-path',work/'obj',
                    '-o',work/'bin',f'-p:GameDir={pub}','-v:q'],check=True)
    raw=work/'room.json'
    subprocess.run(['dotnet',work/'bin/BotNavigationChecks.dll',pub,raw],check=True)
    data=json.loads(raw.read_bytes())
    assert data['server']==sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()
    store(OUT/(stage+'-native.json.gz'),data)


SOUND=f.ROOT/'sounding'
COVER={'x':-3.5,'z':-5,'w':2.1,'d':.95,'h':1.65}
TICKS={'c2-a3':(4,5,6,28,29,30,31,32,33,34),'c3-a2':(4,5,6,15,16,17)}
COUNT=440+8+2*(10*3+6*2)


def samples(page,book):
    roster=book['roster']
    poses={}
    for r in book['rays']:
        q=question(roster,model(r['observer']),r['target'],4500,{r['target']:model(r['rival'])})
        poses[ray_key(r)]=q
        if r['recipient']=='c4':
            poses['intercept/'+ray_key(r)]=dict(q,target='c4')
    assert len(poses)==448
    contact=json.loads((SOUND/'after-breakwater-contact.json').read_bytes())
    bank={k:f.actor(v) for k,v in contact['rosterAtSpawn'].items()}
    for case in contact['assignments']:
        who=case['pair']
        movers=who.split('-')
        frames=case['samples']
        gait={}
        for name in movers:
            inputs=[dict(tick=r['tick'],actor=f.actor(r['occupiedMovers'][name])) for r in frames]
            gait[name]=page.evaluate(f.GAIT,inputs)
        for tick in TICKS[who]:
            r=frames[tick]
            bots={name:{**gait[name][tick],**f.actor(r['occupiedMovers'][name])} for name in movers}
            for side,(src,dst) in [('cyanToAmber',movers),('amberToCyan',movers[::-1])]:
                camera=dict(bots[src],yaw=r[side]['aimYaw'])
                q=question(bank,camera,dst,4500+tick*1000/60,bots)
                key=f"race/{who}/{case['cyanMark']}/{tick}/{src}/"
                poses[key+dst]=q
                if src=='a3':
                    poses[key+'c1']=dict(q,target='c1')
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
        revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'harbor')
        page.evaluate("async()=>{window.boardingEyeHeight=(await import('/movement-stance.js')).eyeHeight}")
        assert page.evaluate('view.layout.blocks[17]')==COVER
        assert revision==book['mapRevision'] and book['block']==COVER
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



def focus(stage,url):
    from base64 import b64decode
    import sounding_views as sounding
    from lampline_check import make_cases
    native_data=read(OUT/f'{stage}-native.json.gz')
    result={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=360,height=204),reduced_motion='reduce')
        page.goto(url+'/health')
        page.evaluate(OPEN)
        revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'harbor')
        assert revision==native_data['mapRevision']
        data=samples(page,native_data)
        page.evaluate("async()=>{window.boardingEyeHeight=(await import('/movement-stance.js')).eyeHeight}")
        f.prepare(page,'360-on')
        for mark in ('A','B'):
            for tick in (4,5,6,29,30,32,33):
                key=f'race/c2-a3/{mark}/{tick}/a3/c1'
                shot=data[key]
                removed=dict(shot,actors=[p for p in shot['actors'] if p['id']!='c1'],target='c2')
                trial=f.distinct(page,dict(c1=shot,c2=dict(shot,target='c2'),noC1=removed))
                if mark=='A' and tick in (5,6):
                    pixels=page.evaluate('q=>stepPhoto(q)',shot)
                    raw=b64decode(pixels)
                    name=f'edge-{tick}.png'
                    if stage=='after':
                        (OUT/name).write_bytes(raw)
                    trial.update(file=name,sha256=sha256(raw).hexdigest())
                result[key]=trial
        contact=json.loads((SOUND/'after-breakwater-contact.json').read_bytes())
        poses,_,_=make_cases(page,contact,{'routes':[]},sounding.BREAKWATER)
        controls=sounding.cabinet_controls(page,sounding.BREAKWATER,poses,None)
        controls.pop('renderer')
        result['controls']=controls
        page.close()
    print(stage,[(k,v['c1']['onBody']) for k,v in result.items() if k.startswith('race/')][:7])
    store(OUT/f'{stage}-edge.json.gz',result)


def witness(root,stamp):
    def record(name=''):
        return json.loads((root/(stamp+'-breakwater'+name+'.json')).read_bytes())
    summary=record()
    revision=summary['mapRevision']
    tracks=read(root/(stamp+'-breakwater-tracks.json.gz'))
    contact,visits,openings,interception,edges=[record('-'+key) for key in
        ('contact','returns','openings','interception','cabinet')]
    assert all(r['mapRevision']==revision for r in (tracks,contact,openings,interception,edges))
    assert visits['revision']==revision
    assert all(r['serverSha256']==summary['serverSha256'] for r in (tracks,visits,openings))
    poses=tracks['paths']
    cases=contact['assignments']
    rows=[r for c in cases for r in c['samples']]
    assert all(len(row['omittedSeats'])==14 for row in rows)
    shots=sum(trial['acceptedShots'] for r in rows for trial in (r['occupied'],r['duel'],*r['omittedSeats'].values()))
    assert shots==7808 and edges['acceptedSupplementalDirectShots']==122
    assert len(poses)==32 and summary['samples']==13140 and len(openings['contacts'])==128
    selected={}
    for case in edges['cases']:
        row=case['samples'][5]
        assert row['recipients']['occupied']['toC2']=='c1' and row['recipients']['withoutC1']['toC2']=='c2'
        assert row['directToC1'] is None and row['signedEdge']['westClearanceMm']>0>row['directEdge']['westClearanceMm']
        assert row['c1DiskEntryFromAmber']['distanceM']<row['c2DiskEntryFromAmberM']
        selected[case['cyanMark']]=row
    hashes={k:digest(v) for k,v in dict(tracks=poses,roster=contact['rosterAtSpawn'],races=cases,
        openings=openings['contacts'],visits=visits['trips'],patrols=visits['bots'],
        supplemental=interception['cases'],edges=edges['cases']).items()}
    return dict(revision=revision,server=summary['serverSha256'],hashes=hashes,
                walks=len(poses),positions=summary['samples'],pairings=len(openings['contacts']),
                trips=len(visits['trips']),patrols=summary['patrolLegs'],shots=shots,supplemental=122,edge=selected)


def record_paths(stage):
    store(OUT/f'{stage}-paths.json.gz',witness(WORK/'sealed',stage))


def shots(book):
    assert book['block']==COVER
    cabinet=[r for r in book['rays'] if r['side']!='hose']
    with patch.object(gold,'SCREEN',COVER):
        proof=gold.room_checks(dict(book,rays=cabinet))
    rays=[r for r in book['rays'] if r['side']=='hose']
    assert len(set(map(ray_key,rays)))==48
    for row in rays:
        assert row['sight'] and row['reaches'] and row['hit'] is None
        intercept=row['mm'] in (-5750,-6988) and row['shooter']=='a2'
        assert row['recipient']==('c4' if intercept else row['target'])
    return dict(cover=proof,hose=dict(clear=len(rays),interceptions=sum(r['recipient']=='c4' for r in rays)))


def masks(part,books):
    a,b=[load_pass(stage,part) for stage in STAGES]
    assert [entry['revision'] for entry in (a,b)]==[entry['mapRevision'] for entry in books]
    assert a['chrome']==b['chrome'] and a['poses']==b['poses'] and a['floors']==b['floors']
    assert len(a['floors'])==2*COUNT and not any(row[-1] for row in a['floors'])
    assert a['masks']==b['masks'] and set(a['masks'])==set(MODES)
    readings={}
    for mode,rows in b['masks'].items():
        assert len(rows)==COUNT
        groups={label:[] for label in ('clear','blocked','hose','intercept','race')}
        for key in rows:
            name,param=key.split('/')[:2]
            if name not in groups:
                name='clear' if int(param)>0 else 'blocked'
            groups[name].append(key)
        assert list(map(len,groups.values()))==[192,200,48,8,84]
        result=readings[mode]={}
        for label,keys in groups.items():
            positive=[k for k in keys if rows[k]['body']]
            if label in ('clear','intercept'):
                assert len(positive)==len(keys)
            if label=='hose':
                assert all('intercept/'+k in rows for k in keys if not rows[k]['body'])
            result[label]=dict(total=len(keys),visible=len(positive),minPixels=min(rows[k]['body'] for k in positive))
    return dict(readings=readings,poses=a['poses'],floors=digest(a['floors']),chrome=a['chrome'])


def angle_checks():
    a,b=[json.loads((OUT/f'{s}-angles.json').read_bytes()) for s in STAGES]
    assert a['views'].keys()==b['views'].keys() and len(a['views'])==32
    counts={}
    for key,r in b['views'].items():
        old=a['views'][key]
        assert r['eye']==old['eye'] and r['clean']==old['clean']==old['tagged']
        assert not any(v['outside'] or v['drift'] for v in (r,old))
        engine,spot,posture,stage=key.split('/')
        should_paint=stage=='explore' and spot!='rear'
        assert (r['pixels']>0)==(r['clean']!=r['tagged'])==should_paint
        if 'file' in r:
            assert sha256((OUT/r['file']).read_bytes()).hexdigest()==r['sha256']
        counts[key]=r['pixels']
    return counts


def edge_checks():
    a,b=[read(OUT/f'{stage}-edge.json.gz') for stage in STAGES]
    assert a==b
    controls=a['controls']
    assert controls['restoredAlpha'] and len(controls['rows'])==156
    focus={}
    for tick in (5,6):
        raw=a[f'race/c2-a3/A/{tick}/a3/c1']
        assert sha256((OUT/raw['file']).read_bytes()).hexdigest()==raw['sha256']
        replay=controls['rows'][f'c2A-a3B/a3/occupied/c1/{tick}']
        assert replay['box'][0]==0 and replay['removed'][1]>0
        focus[tick]=dict(client=replay,native=raw['c1']['onBody'],target=raw['c2']['onBody'])
    assert focus[5]['client']['original'][1]==focus[5]['native']==0
    return focus


def compare(verify):
    import tuglight_routes_live as live
    books=[read(OUT/f'{s}-native.json.gz') for s in STAGES]
    a,b=books
    assert a['mapRevision']!=b['mapRevision']
    assert all(a[k]==b[k] for k in ('roster','block','rays'))
    history=witness(SOUND,'after')
    versions={}
    for stage,book in zip(STAGES,books):
        paths=read(OUT/f'{stage}-paths.json.gz')
        room=json.loads((OUT/f'{stage}-live.json').read_bytes())
        angles=json.loads((OUT/f'{stage}-angles.json').read_bytes())
        assert paths['revision']==room['revision']==angles['revision']==book['mapRevision']
        assert paths['server']==book['server']
        assert all(paths[k]==v for k,v in history.items() if k not in ('server','revision'))
        live.check(stage,room)
        versions[stage]=dict(server=paths['server'],revision=paths['revision'],activeFrames=room['renders'],
           fullFrames=room['full'],elapsedMs=room['samples'][-1]['ms'],deliveryFaces=room['delivery']['faces'],
           markedFrames=room['signals'],matchFaces=room['faces'],activeCallbacks=room['activeCallbacks'])
    summary=dict(builds=versions,shots=shots(a),paths=history['hashes'],angles=angle_checks(),
                 masks=masks('masks',books),bare=masks('bare',books),edge=edge_checks())
    assert summary['masks']['poses']==summary['bare']['poses']
    path=OUT/'comparison.json'
    if verify:
        assert json.loads(json.dumps(summary))==json.loads(path.read_bytes())
    else:
        path.write_bytes((json.dumps(summary,indent=2)+'\n').encode())
    print('Verified two live matches, 440 paired shots, 3,192 actor masks and 32 angle controls.')


if __name__=='__main__':
    import tuglight_routes_live as live
    import tuglight_routes_angles as angles
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=(*STAGES,'compare','verify'))
    parser.add_argument('--publication',type=Path)
    parser.add_argument('--url')
    parser.add_argument('--port',type=int,help='Private live room port')
    parser.add_argument('--only',choices=('native','masks','bare','live','angles','focus'))
    args=parser.parse_args()
    if args.action in STAGES:
        stage=args.action
        label,port,private=('Goldtrace',5081,7280) if stage=='before' else ('Tuglight',7252,7281)
        pub=(args.publication or WORK.parent/(label.lower()+'-live')).resolve()
        url=args.url or f'http://127.0.0.1:{port}'
        if args.only in (None,'native'):
            native(stage,pub)
            subprocess.run([sys.executable,'-B',QA/'BreakwaterArrivals/run.py',stage,pub,WORK,label],check=True)
            record_paths(stage)
        for part in ('masks','bare'):
            if args.only in (None,part):
                capture(stage,url,part)
        if args.only in (None,'live'):
            live.capture(stage,pub,args.port or private)
        if args.only in (None,'angles'):
            angles.capture(stage,url)
        if args.only in (None,'focus'):
            focus(stage,url)
    else:
        compare(args.action=='verify')
