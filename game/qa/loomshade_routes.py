"""Loomshade. C3 behind the two racers and a live match after Fly signal."""
import argparse
from hashlib import sha256
import json
import sys
from pathlib import Path
import subprocess

from playwright.sync_api import sync_playwright

import filigree_lamp as f
import twinfoil_routes as tw
from twinfoil_routes import SPLICE, MODES, STAGES, CROUCH, case_key, witness, shots
from foilmark_routes import model, question
from tiller_views import OPEN, LOAD, store, read, digest

OUT=f.ROOT/'loomshade/routes'
WORK=Path('.local-check/loomshade-routes')
QA=Path(__file__).resolve().parent


def native(stage,pub):
    pub=pub.resolve()
    work=(WORK/stage).resolve()
    work.mkdir(parents=True,exist_ok=True)
    OUT.mkdir(parents=True,exist_ok=True)
    project=(QA/'sunplume_routes.csproj').read_text().replace(
        '<Compile Include="sunplume_routes.cs"/>',
        '<Compile Include="loomshade_routes.cs"/>')
    path=work/'Rooms.csproj'
    path.write_text(project.replace('<Compile Include="','<Compile Include="'+QA.as_posix()+'/'))
    subprocess.run(['dotnet','build',path,'-c','Release','--artifacts-path',work/'obj',
                    '-o',work/'bin',f'-p:GameDir={pub}','-v:q'],check=True)
    for tag in ('edge','native'):
        raw=work/(tag+'.json')
        subprocess.run(['dotnet',work/'bin/BotNavigationChecks.dll',pub,raw,tag,work/'lines.json'],check=True)
        data=json.loads(raw.read_bytes())
        assert data['server']==sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()
        store(OUT/f'{stage}-{tag}.json.gz',data)
    store(OUT/f'{stage}-lines.json.gz',json.loads((work/'lines.json').read_bytes()))


SIZES=dict(masks=320,bare=320,intercept=24,edge=336,c3=168,c3bare=168)


def samples(page,book,part):
    roster=book['roster']
    poses={}
    paths={p['name']:p['samples'] for p in read(SPLICE/'after-opal-tracks.json.gz')['paths']}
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
                    isMoving=p[6]>.01,grounded=p[9],torsoY=p[2]+1.21)) for p in paths[route][:551]]
                remote[route]=page.evaluate(f.GAIT,records)
            actors[name]=remote[route][tick]
        for shot in row['shots']:
            src,dst=shot['src'],shot['dst']
            low=shot['eyeLow'] or shot['targetLow']
            if part=='intercept':
                if not shot['actual'] or shot['actual']==dst:
                    continue
            elif part in ('c3','c3bare'):
                if src!='a3':
                    continue
            elif part!='edge' and low and (row['amber']!='a8' or tick not in CROUCH):
                continue
            cam=dict(model(row['movers'][src]),crouching=shot['eyeLow'],yaw=shot['yaw'])
            target={**actors[dst],**model(row['movers'][dst]),'crouching':shot['targetLow']}
            time=4500+1000*tick/60
            if part in ('intercept','c3','c3bare'):
                subject=shot['actual'] if part=='intercept' else 'c3'
                poses[case_key(row,shot,subject)]=question(roster,cam,subject,time,{dst:target})
                continue
            poses[case_key(row,shot)]=question(roster,cam,dst,time,{dst:target})
            if not low and who=='c8' and row['amber']=='a8' and 37<=tick<=50:
                poses[case_key(row,shot,'20Hz')]=question(roster,cam,dst,time,{dst:actors[dst]})
    assert len(poses)==SIZES[part],len(poses)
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
    tag='edge' if part in ('edge','c3','c3bare') else 'native'
    book=read(OUT/f'{stage}-{tag}.json.gz')
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=640,height=360),reduced_motion='no-preference')
        if part in ('bare','c3bare'):
            page.route('**/loadout-model.js*',lambda route:f.hook(route,'body'))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'opal-viaduct')
        page.evaluate("async()=>{window.boardingEyeHeight=(await import('/movement-stance.js')).eyeHeight}")
        assert revision==book['mapRevision']
        queries=samples(page,book,part)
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
    write_pass(stage,'duel' if part=='edge' else part,result)


def record_paths(stage,sealed):
    store(OUT/f'{stage}-paths.json.gz',witness(sealed,stage))


def paired(part,books):
    key='duel' if part=='edge' else part
    a,b=[load_pass(stage,key) for stage in STAGES]
    assert [entry['revision'] for entry in (a,b)]==[entry['mapRevision'] for entry in books]
    assert b==dict(a,revision=b['revision']),part
    assert set(a['masks'])==set(MODES)
    assert len(a['floors'])==2*SIZES[part] and not any(row[-1] for row in a['floors'])
    assert all(len(rows)==SIZES[part] for rows in a['masks'].values())
    if part in ('masks','bare','intercept'):
        assert a==tw.load_pass('after',part)
    return a


def traces(edge):
    records=[]
    for stage,book in zip(STAGES,edge):
        proof=read(OUT/f'{stage}-lines.json.gz')
        assert proof['server']==book['server'] and proof['mapRevision']==book['mapRevision']
        records.append(proof['lines'])
    assert records[0]==records[1] and len(records[0])==336
    by_pose={(s['mark'],s['tick'],s['eyeLow'],s['targetLow'],s['id']):s for s in records[0]}
    assert len(by_pose)==336
    standing=[]
    for row in edge[0]['rows']:
        t=row['tick']
        for shot in row['shots']:
            if shot['src']!='a3':
                continue
            key=(row['mark'],t,shot['eyeLow'],shot['targetLow'])
            c3,c8=(by_pose[(*key,who)] for who in ('c3','c8'))
            eligible=[]
            for sample in (c3,c8):
                assert shot['yaw']==sample['yaw']
                assert sample['within']==(abs(sample['offset'])<=sample['radius'])
                if not sample['within']:
                    assert sample['entry'] is None and sample['blocker'] is None
                    continue
                entry=sample['along']-(sample['radius']**2-sample['offset']**2)**.5
                assert abs(entry-sample['entry'])<1e-8
                if sample['blocker'] is None:
                    eligible.append((entry,sample['id']))
                else:
                    assert 0<sample['blocker']<entry
            assert c3['within']==(111<=t<=120)
            assert c8['within'] and shot['reaches']==(c8['blocker'] is None)
            assert shot['actual']==(min(eligible)[1] if eligible else None)
            if key[0]=='A' and not any(key[2:]):
                standing.append(dict(tick=t,centreOffsetMm=round(1000*abs(c3['offset']),3),
                    c3EntryM=c3['entry'],c8EntryM=c8['entry'],c8BlockerM=c8['blocker'],actual=shot['actual']))
    assert len(standing)==21
    return dict(digest=digest(records[0]),standing=standing)


def sequence(books,history,passes):
    edge=[read(OUT/f'{stage}-edge.json.gz') for stage in STAGES]
    for book,seq in zip(books,edge):
        assert all(seq[k]==book[k] for k in ('mapRevision','server','roster'))
        assert len(seq['rows'])==42
    rows=edge[0]['rows']
    assert rows==edge[1]['rows']
    assert [(r['mark'],r['tick']) for r in rows]==[(m,i) for m in 'AB' for i in range(102,123)]
    old={(r['mark'],r['tick']):r for r in books[0]['rows'] if (r['cyan'],r['amber'])==('c8','a3')}
    paths={p['name']:p['samples'] for p in read(SPLICE/'after-opal-tracks.json.gz')['paths']}
    counts=dict(hits=0,blocked=0,interceptions=0)
    overlap=0
    duel=passes['edge']['masks']
    subject=passes['c3']['masks']
    bare=passes['c3bare']['masks']
    assert passes['c3']['poses']==passes['c3bare']['poses']
    offsets=[]
    for row in rows:
        assert (row['cyan'],row['amber'])==('c8','a3')
        tick,mark=row['tick'],row['mark']
        if (mark,tick) in old:
            assert old[mark,tick]==row
            overlap+=len(row['shots'])
        for seat,dest in [('c8',mark),('a3','B' if mark=='A' else 'A')]:
            p=row['movers'][seat]
            native=paths[seat+'-'+dest][tick]
            assert [p[k] for k in ('x','y','z','yaw')]==[native[i] for i in (1,2,3,19)]
            assert p['grounded'] and p['activeSlot']==19
        windows=history['crossings']['c8-a3/'+mark]['cyanToAmber']
        opened=any(lo<=tick<=hi for lo,hi in windows)
        assert opened==(tick in (105,112))
        assert len(row['shots'])==8
        assert {(s['src'],s['eyeLow'],s['targetLow']) for s in row['shots']}=={
            (who,c,d) for who in ('a3','c8') for c in (True,False) for d in (True,False)}
        for s in row['shots']:
            target='c8' if s['src']=='a3' else 'a3'
            assert s['dst']==target and s['sight']==s['reaches']==opened
            intercepted=tick==112 and s['src']=='a3'
            assert s['actual']==('c3' if intercepted else target if opened else None)
            counts['interceptions' if intercepted else 'hits' if opened else 'blocked']+=1
            for mode in MODES:
                aimed=duel[mode][case_key(row,s)]
                if opened:
                    assert aimed['onBody']>0
                if s['src']!='a3':
                    continue
                name=case_key(row,s,'c3')
                full,hidden=subject[mode][name],bare[mode][name]
                assert full['bodyHash']==hidden['bodyHash']
                if full['onBody']!=hidden['onBody']:
                    offsets.append([mode,name,full['onBody'],hidden['onBody']])
                if tick<109:
                    assert full['onBody']==0
                if intercepted:
                    assert full['onBody'] and full==hidden==passes['intercept']['masks'][mode][name]
    assert counts==dict(hits=24,blocked=304,interceptions=8) and overlap==96
    assert offsets==[['smooth',f'c8-a3/{mark}/110/a3/SC/c3',18,20] for mark in 'AB']
    frames={}
    for mode in MODES:
        def readout(mark,stance):
            return [subject[mode][f'c8-a3/{mark}/{i}/a3/{stance}/c3']['onBody'] for i in range(102,123)]
        series={s:readout('A',s) for s in ('SS','SC','CS','CC')}
        assert series=={s:readout('B',s) for s in series}
        frames[mode]=dict(c3=series,visible=sum(bool(x['onBody']) for x in subject[mode].values()),
                          aimedVisible=sum(bool(x['onBody']) for x in duel[mode].values()))
    return dict(first=102,last=122,overlap=overlap,**counts,countsByStance=frames,hiddenChanges=offsets,
                trace=traces(edge))


def compare(verify):
    import loomshade_routes_live as live
    books=[read(OUT/f'{s}-native.json.gz') for s in STAGES]
    a,b=books
    assert a['mapRevision']!=b['mapRevision']
    assert a['roster']==b['roster'] and a['rows']==b['rows']
    assert a==read(tw.OUT/'after-native.json.gz')
    history=witness(SPLICE,'after')
    versions={}
    for stage,book in zip(STAGES,books):
        paths=read(OUT/f'{stage}-paths.json.gz')
        room=json.loads((OUT/f'{stage}-live.json').read_bytes())
        assert paths['revision']==room['revision']==book['mapRevision']
        assert paths['server']==book['server']
        assert all(paths[k]==v for k,v in history.items() if k not in ('server','revision'))
        live.check(stage,room)
        assert room['delivery']['progress']>=3000 and room['activeCallbacks']>=room['full']
        versions[stage]=dict(server=paths['server'],revision=paths['revision'],activeFrames=room['renders'],
            fullFrames=room['full'],elapsedMs=room['samples'][-1]['ms'],deliveryFaces=room['delivery']['faces'],
            markedFrames=room['signals'],matchFaces=room['faces'],activeCallbacks=room['activeCallbacks'])
    passes={k:paired(k,books) for k in SIZES}
    assert len({r['chrome'] for r in passes.values()})==1
    series=sequence(books,history,passes)
    pairedMasks={k:dict(count=SIZES[k]*len(MODES),digest=digest(v['masks']),poses=v['poses']) for k,v in passes.items()}
    assert sum(r['count'] for r in pairedMasks.values())==5344
    summary=dict(builds=versions,shots=shots(a,history['crossings']),paths=history['hashes'],
                 masks=pairedMasks,chrome=passes['edge']['chrome'],edge=series)
    path=OUT/'comparison.json'
    if verify:
        assert json.loads(json.dumps(summary))==json.loads(path.read_bytes())
    else:
        path.write_bytes((json.dumps(summary,indent=2)+'\n').encode())
    print('Verified two live matches, 912 + 336 paired shots and 5,344 actor masks.')


if __name__=='__main__':
    import loomshade_routes_live as live

    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=(*STAGES,'compare','verify'))
    parser.add_argument('--publication',type=Path)
    parser.add_argument('--url')
    parser.add_argument('--arrivals',type=Path,help='Existing OpalArrivals sealed directory from the same pair')
    parser.add_argument('--port',type=int,help='Private live room port')
    parser.add_argument('--only',choices=('native',*SIZES,'live'))
    args=parser.parse_args()
    if args.action in STAGES:
        stage=args.action
        label,port,private=('Twinfoil',5081,7280) if stage=='before' else ('Loomshade',7255,7281)
        pub=(args.publication or WORK.parent/(label.lower()+'-live')).resolve()
        url=args.url or f'http://127.0.0.1:{port}'
        if args.only in (None,'native'):
            native(stage,pub)
            if args.arrivals is None:
                subprocess.run([sys.executable,'-B',QA/'OpalArrivals/run.py',stage,pub,WORK,label],check=True)
            record_paths(stage,args.arrivals or WORK/'sealed')
        for part in SIZES:
            if args.only in (None,part):
                capture(stage,url,part)
        if args.only in (None,'live'):
            live.capture(stage,pub,args.port or private)
    else:
        compare(args.action=='verify')
