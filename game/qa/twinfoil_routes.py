"""Twinfoil. Opal Viaduct sign, opening fire and the occupied room."""
import argparse
from hashlib import sha256
import json
import sys
from pathlib import Path
import subprocess

from playwright.sync_api import sync_playwright

import filigree_lamp as f
from foilmark_routes import model, question
from tiller_views import OPEN, LOAD, store, read, digest

OUT=f.ROOT/'twinfoil/routes'
WORK=Path('.local-check/twinfoil-routes')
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
        '<Compile Include="twinfoil_routes.cs"/>')
    path=work/'Rooms.csproj'
    path.write_text(project.replace('<Compile Include="','<Compile Include="'+QA.as_posix()+'/'))
    subprocess.run(['dotnet','build',path,'-c','Release','--artifacts-path',work/'obj',
                    '-o',work/'bin',f'-p:GameDir={pub}','-v:q'],check=True)
    raw=work/'room.json'
    subprocess.run(['dotnet',work/'bin/BotNavigationChecks.dll',pub,raw],check=True)
    data=json.loads(raw.read_bytes())
    assert data['server']==sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()
    store(OUT/(stage+'-native.json.gz'),data)


SPLICE=f.ROOT/'splice'
CROUCH={42,43,44}


def case_key(row,shot,label='native'):
    stance=''.join('C' if low else 'S' for low in (shot['eyeLow'],shot['targetLow']))
    return f"{row['cyan']}-{row['amber']}/{row['mark']}/{row['tick']}/{shot['src']}/{stance}/{label}"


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
            elif low and (row['amber']!='a8' or tick not in CROUCH):
                continue
            cam=dict(model(row['movers'][src]),crouching=shot['eyeLow'],yaw=shot['yaw'])
            target={**actors[dst],**model(row['movers'][dst]),'crouching':shot['targetLow']}
            time=4500+1000*tick/60
            if part=='intercept':
                poses[case_key(row,shot,shot['actual'])]=question(roster,cam,shot['actual'],time,{dst:target})
                continue
            poses[case_key(row,shot)]=question(roster,cam,dst,time,{dst:target})
            if not low and who=='c8' and row['amber']=='a8' and 37<=tick<=50:
                poses[case_key(row,shot,'20Hz')]=question(roster,cam,dst,time,{dst:actors[dst]})
    assert len(poses)==(24 if part=='intercept' else 320),len(poses)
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
    write_pass(stage,part,result)


def witness(root,stamp):
    def get(suffix):
        return json.loads((root/f'{stamp}-opal{suffix}.json').read_bytes())
    summary,opening,focus,returns=map(get,('','-openings','-contact','-returns'))
    tracks=read(root/f'{stamp}-opal-tracks.json.gz')
    assert summary['mapRevision']==opening['mapRevision']==focus['mapRevision']==returns['revision']==tracks['mapRevision']
    assert summary['serverSha256']==tracks['serverSha256']==opening['serverSha256']
    assert len(opening['contacts'])==128 and len(tracks['paths'])==32
    assert sum(len(p['samples']) for p in tracks['paths'])==summary['samples']==31640
    crossings={}
    for case in opening['contacts']:
        key=f"c{case['cyan']}-a{case['amber']}/{case['cyanMark']}"
        assert case['cyanToAmber']==case['amberToCyan']
        crossings[key]=case
    history={k:returns[k] for k in ('views','protections','lanes','crossings','vanApproaches','doorReturns','trips','bots')}
    kite=read(f.ROOT/'kitewire/native/after-opal-tracks.json.gz')['tracks']
    for p in tracks['paths']:
        old=kite[p['name']]
        assert len(old)>=len(p['samples'])
        for sample in p['samples']:
            assert old[sample[0]][:4]==[sample[i] for i in (1,2,3,19)]
    hashes={k:digest(v) for k,v in dict(tracks=tracks['paths'],windows=opening['contacts'],
        focus=focus['assignments'],visits=history).items()}
    return dict(server=summary['serverSha256'],revision=summary['mapRevision'],hashes=hashes,
                samples=summary['samples'],first=summary['arrivalFirsts'],crossings=crossings,
                visits=summary['physical'],patrols=summary['patrolLegs'],
                elapsedGapSeconds=summary['timing']['elapsedGapSeconds'])


def record_paths(stage,sealed):
    store(OUT/f'{stage}-paths.json.gz',witness(sealed,stage))


def shots(book,windows):
    assert len(book['roster'])==16 and len(book['rows'])==114
    tracks={p['name']:p['samples'] for p in read(SPLICE/'after-opal-tracks.json.gz')['paths']}
    history=json.loads((f.ROOT/'kitewire/native/after-opal-recipients.json').read_bytes())
    prior={(s['cyan']['id'],s['amber']['id'],group['cyanMark'],s['tick']):s['occupied']
           for group in history['assignments'] for s in group['samples'] if s['occupied']}
    checked=0
    intercepted={('c8','a8',8):'a1',('c8','a8',9):'a1',('a3','c8',112):'c3'}
    states={}
    for row in book['rows']:
        tick=row['tick']
        cid,aid,mark=row['cyan'],row['amber'],row['mark']
        key=f'{cid}-{aid}/{mark}'
        test=states.setdefault(key,dict(hits=0,blocked=0,interceptions=0,ticks=[]))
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
            alternate=intercepted.get((shot['src'],shot['dst'],tick))
            assert shot['actual']==(alternate or (shot['dst'] if reachable else None))
            assert shot['sight']==shot['reaches']==reachable
            earlier=prior.get((cid,aid,mark,tick))
            if earlier and not (shot['eyeLow'] or shot['targetLow']):
                assert earlier['cyanRecipient' if shot['src']==cid else 'amberRecipient']==shot['actual']
                checked+=1
            test['interceptions' if alternate else 'hits' if reachable else 'blocked']+=1
    assert len(states)==18 and checked==84
    counts={k:sum(case[k] for case in states.values()) for k in ('hits','blocked','interceptions')}
    assert counts==dict(hits=416,blocked=472,interceptions=24)
    return dict(rows=states,**counts,kitewireRecipients=checked)


def masks(part,books):
    a,b=[load_pass(stage,part) for stage in STAGES]
    assert [entry['revision'] for entry in (a,b)]==[entry['mapRevision'] for entry in books]
    assert a['chrome']==b['chrome'] and a['poses']==b['poses'] and a['floors']==b['floors']
    bystander=part=='intercept'
    size=24 if bystander else 320
    assert len(a['floors'])==size*2 and not any(row[-1] for row in a['floors'])
    assert set(a['masks'])==set(b['masks'])==set(MODES)
    hits={case_key(r,s):s['actual'] for r in books[0]['rows'] for s in r['shots']}
    readings={}
    for mode,rows in b['masks'].items():
        prior=a['masks'][mode]
        assert rows.keys()==prior.keys() and len(rows)==size
        changes={}
        for k,v in rows.items():
            assert v.keys()==prior[k].keys()
            diff={key for key in v if v[key]!=prior[k][key]}
            assert diff<={'onBody','colourSupportHash','colourDeltaHash','onBodyDelta'}
            assert mode=='smooth' or not diff
            if v['onBody']!=prior[k]['onBody']:
                changes[k]=[prior[k]['onBody'],v['onBody']]
                assert changes[k][1]==changes[k][0]+1
        assert len(changes)==(4 if mode=='smooth' and not bystander else 0)
        if bystander:
            groups={'intercepted':list(rows)}
            assert all(hits[k.rsplit('/',1)[0]+'/native']==k.split('/')[-1] for k in rows)
        else:
            groups={'direct':[],'blocked':[],'intercepted':[],'client':[]}
            for k in rows:
                pair,mark,tick,src,stance,kind=k.split('/')
                dst=next(who for who in pair.split('-') if who!=src)
                label='client' if kind=='20Hz' else 'direct' if hits[k]==dst else 'intercepted' if hits[k] else 'blocked'
                groups[label].append(k)
            assert list(map(len,groups.values()))==[128,130,6,56]
        record=readings[mode]=dict(onePixelGains=changes,rawChanges=sum(v!=prior[k] for k,v in rows.items()))
        for label,keys in groups.items():
            visible=[k for k in keys if rows[k]['onBody']]
            if label!='blocked':
                assert len(visible)==len(keys)
            record[label]=dict(total=len(keys),visible=len(visible),minimum=min((rows[k]['onBody'],k) for k in visible))
        if not bystander:
            record['post30']={src:[rows[f'c8-a8/A/{i}/{src}/SS/native']['onBody'] for i in (42,43,44)]
                              for src in ('a8','c8')}
    return dict(readings=readings,poses=a['poses'],floors=digest(a['floors']),chrome=a['chrome'])


def compare(verify):
    import twinfoil_routes_live as live
    books=[read(OUT/f'{s}-native.json.gz') for s in STAGES]
    a,b=books
    assert a['mapRevision']!=b['mapRevision']
    assert a['roster']==b['roster'] and a['rows']==b['rows']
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
    summary=dict(builds=versions,shots=shots(a,history['crossings']),paths=history['hashes'],intercept=masks('intercept',books),
                 masks=masks('masks',books),bare=masks('bare',books))
    for key in ('poses','floors','chrome'):
        assert summary['masks'][key]==summary['bare'][key]
    assert summary['intercept']['chrome']==summary['masks']['chrome']
    assert summary['masks']['readings']['smooth']['onePixelGains']==summary['bare']['readings']['smooth']['onePixelGains']
    path=OUT/'comparison.json'
    if verify:
        assert json.loads(json.dumps(summary))==json.loads(path.read_bytes())
    else:
        path.write_bytes((json.dumps(summary,indent=2)+'\n').encode())
    print('Verified two live matches, 912 paired shots and 2,656 actor masks.')


if __name__=='__main__':
    import twinfoil_routes_live as live

    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=(*STAGES,'compare','verify'))
    parser.add_argument('--publication',type=Path)
    parser.add_argument('--url')
    parser.add_argument('--arrivals',type=Path,help='Existing OpalArrivals sealed directory from the same pair')
    parser.add_argument('--port',type=int,help='Private live room port')
    parser.add_argument('--only',choices=('native','masks','bare','intercept','live'))
    args=parser.parse_args()
    if args.action in STAGES:
        stage=args.action
        label,port,private=('Sealwake',5081,7280) if stage=='before' else ('Twinfoil',7254,7281)
        pub=(args.publication or WORK.parent/(label.lower()+'-live')).resolve()
        url=args.url or f'http://127.0.0.1:{port}'
        if args.only in (None,'native'):
            native(stage,pub)
            if args.arrivals is None:
                subprocess.run([sys.executable,'-B',QA/'OpalArrivals/run.py',stage,pub,WORK,label],check=True)
            record_paths(stage,args.arrivals or WORK/'sealed')
        for part in ('masks','bare','intercept'):
            if args.only in (None,part):
                capture(stage,url,part)
        if args.only in (None,'live'):
            live.capture(stage,pub,args.port or private)
    else:
        compare(args.action=='verify')
