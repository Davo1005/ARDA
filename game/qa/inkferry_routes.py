"""Rime Ferry walk, chart turn, print route and restored crossing in two published packages."""
import gzip
import json
from pathlib import Path
import hashlib
import math
import sys
from goldspoke_nav import QA, read, save, require, run

ROOT=QA.parents[1]
WORK=ROOT/'.local-check/inkferry-nav'
PHASES=('before','after')


def native(dest,game):
    from kilnmark_scout import VIEWS
    save(dest/'targets.json',VIEWS)
    run('node',QA/'kilnmark_ferry.mjs',game,dest/'turn.json')
    require(read(dest/'turn.json')==read(ROOT/'game/verification/arda-worlds/kilnmark/ferry/turn.json'),
            'The signed chart turn or blocked gap differs from Kilnmark.')
    run('node',QA/'inkferry_routes.mjs',game,dest/'camera.json',dest/'turn.json')
    project=(QA/'fifthnote_routes.csproj').read_text()
    spec=project.replace('fifthnote_routes.cs','inkferry_routes.cs').replace('<Compile Include="',
        '<Compile Include="'+QA.as_posix()+'/')
    (dest/'ferry.csproj').write_text(spec)
    run('dotnet','build',dest/'ferry.csproj','-c','Release','--artifacts-path',dest/'obj',
        '-o',dest/'bin','-p:GameDir='+str(game),'-v:q')
    run('dotnet',dest/'bin/BotNavigationChecks.dll',game,dest/'printer.json',dest/'camera.json',dest/'targets.json')


def capture(phase,game,url):
    dest=WORK/phase
    dest.mkdir(parents=True,exist_ok=True)
    native(dest,game)
    run(sys.executable,'-B',QA/'ferry_tour_check.py',url,dest/'tour')
    run(sys.executable,'-B',QA/'seedwake_tour_check.py',url,dest/'seedwake')


def navigation(printer,camera,turn):
    require(turn==read(ROOT/'game/verification/arda-worlds/kilnmark/ferry/turn.json'),'turn reference')
    require(camera['checkpoints']==['Ticket window','Waiting porch','Chart table'] and
            camera['path'][-7:]==turn['path'] and len(camera['path'])==17 and
            camera['path']==[[q['x'],q['z']] for q in printer['path']],'camera and server route')
    require([(r['reverse'],r['crouch'],r['ticks'])for r in camera['runs']]==
            [(r,c,992 if c else 503) for r in [False,True] for c in [False,True]],'client timing')
    teams=['cyan','amber']
    visits=printer['human']
    require([(h['team'],h['crouch'])for h in visits]==[(t,c)for t in teams for c in [False,True]],'coverage')
    legs=[l for h in visits for l in h['legs']]
    stops=[s for h in visits for s in h['stops']]
    require(len(legs)==8 and all(l['min']>.099 and l['block']==8 and l['t']==len(l['frames']) for l in legs),'porch')
    require(all(h['error']<.003 and len(h['stops'])==14 and not h['replans'] for h in visits) and
            all(s['gap']>.098 and s['exact']>0 for s in stops),'inspection')
    probes=printer['checks']
    require(len(probes)==104 and sum(p['expected'] is None for p in probes)==56 and
            all((p['distance'] is None)==(p['expected'] is None) for p in probes),'cover cues')
    attempts=printer['attempts']
    require(len(attempts)==8 and all(r['contacts']==1 and r['first'] in range(1,121)
            and abs(r['end']['x']-(-9.36 if r['reverse'] else -7.74))<1e-8 for r in attempts),'narrow gap')
    scans=printer['apertures']
    require(len(scans)==16 and all(k['widthMm']==k['openShots'] and
            (k['first'],k['last'],k['widthMm'],k['crossableMm'],k['firstMm'],k['lastMm'])==
            ((11,13,3070,2170,450,2619) if i%2==0 else (13,17,740,0,None,None))
            for i,k in enumerate(scans)),'millimetre sweep')
    assigned=printer['bots']
    shortcut=printer['detours']
    seats=[(t,i)for t in teams for i in range(1,9)]
    require([(b['team'],b['slot']) for b in assigned]==seats and
            [(b['team'],b['slot'],b['rate'])for b in shortcut]==[(t,i,r)for t,i in seats for r in (60,20)],'bot coverage')
    prescribed=[l for b in assigned for l in b['legs']]
    detours=[l for b in shortcut for l in b['legs']]
    require(len(prescribed)==544 and len(detours)==128 and
            all(l['plans']==1 and l['contacts']==0 and
                math.dist([l['goal'][k]for k in 'xz'],[l['feet'][k]for k in 'xz'])<.5
                for l in prescribed+detours),'arrival at goal, no contact or retry')
    crossings=[leg['crossZ'] for leg in detours if leg['crossZ'] is not None]
    require(len(crossings)==64 and all(-9.86<=z<=-7.69 for z in crossings),'leave through wide entrance')
    return dict(metres=camera['runs'][0]['metres'],cameraTicks=sum(c['ticks']for c in camera['runs']),
                turnMetres=turn['runs'][0]['metres'],turnTicks=sum(c['ticks']for c in turn['runs']),
                serverTicks=sum(l['t']for l in legs),minGapMm=round(1000*min(l['min']for l in legs),4),
                inspectionCount=len(stops),minInspectionGapMm=round(1000*min(s['gap']for s in stops),4),
                maxSpawnErrorMm=round(1000*max(h['error'] for h in visits),4),
                levelClear=56,levelBlocked=48,blockedWalks=len(attempts),
                gapRows=sum(k['widthMm']for k in scans),crossableRows=sum(k['crossableMm']for k in scans),
                assignedLegs=len(prescribed),assignedTicks=sum(l['ticks']for l in prescribed),
                detourLegs=len(detours),detourTicks=sum(l['ticks']for l in detours),wallContacts=0,
                crossings=len(crossings),crossingZ=[min(crossings),max(crossings)])


def browser(raw,packages):
    pair=json.loads(json.dumps(raw))
    for phase in PHASES:
        ferry=pair[phase]['ferry']
        seed=pair[phase]['seed']
        require([(q['width'],q['touch']) for q in ferry]==[(320,True),(1120,False)],'ferry input')
        for q in ferry:
            require(q.pop('revision')==packages[phase]['mapRevision'],'browser vs publication')
            require(not q['pageErrors'] and q['postcards']==4 and q['savedReturns']==q['scenicReturns']==2,
                    'receiver loop')
            require([v['stop'] for v in q['visits']]==['Ferry receiver','Frozen gate','Waiting ferry']*2,
                    'loop stops')
        require([(q['width'],q['touchEmulation'])for q in seed]==[(1120,False),(320,True)],'story input')
        for q in seed:
            intro='nursery banks call lock lever deck first '
            sun='sunPick sunMiss sunSet firLast firFull firBoth '
            fir='first firPick firMiss firSet sunLast sunFull sunBoth '
            steps=intro+sun+fir+'done done home done '+intro+sun+'done home nursery'
            require(not q['errors'] and [v['step']for v in q['visits']]==steps.split(),'loading sequence')
    require(pair['before']==pair['after'],'browser visits or movement changed')
    return dict(loopViews=12,postcards=8,crossingReturns=4,scenicReturns=4,loadingViews=80)


def analyze(payload,packages):
    raw=payload['printer']
    printer=json.loads(raw)
    for phase,edition in packages.items():
        require(all(len(edition[k])==64 for k in ('server','mapRevision')),'metadata')
        restored=raw
        for key in ('server','mapRevision'):
            restored=restored.replace(printer[key].encode(),edition[key].encode(),1)
        require(hashlib.sha256(restored).hexdigest()==edition['nativeSha256'],'native digest '+phase)
    require(all(printer[k]==packages['after'][k]for k in ('server','mapRevision')),'active release')
    return dict(movement=navigation(printer,json.loads(payload['camera']),json.loads(payload['turn'])),
                browser=browser(json.loads(payload['stories']),packages),
                sha256={k:hashlib.sha256(v).hexdigest() for k,v in payload.items()})


def seal(dest):
    packages={}
    payload={}
    stories={}
    for phase in PHASES:
        d=WORK/phase
        for name in ('camera','turn','printer'):
            raw=(d/f'{name}.json').read_bytes()
            if name!='printer':
                require(name not in payload or payload[name]==raw,'movement changed '+name)
            else:
                history=json.loads(raw)
                packages[phase]=dict(server=history['server'],mapRevision=history['mapRevision'],
                                     nativeSha256=hashlib.sha256(raw).hexdigest())
            payload[name]=raw
        stories[phase]=dict(ferry=read(d/'tour/ferry-tour.json'),seed=read(d/'seedwake/seedwake.json'))
    payload['stories']=json.dumps(stories,ensure_ascii=False,separators=(',',':')).encode()
    result=analyze(payload,packages)
    dest.mkdir(parents=True,exist_ok=True)
    for name,v in payload.items():
        (dest/f'{name}.json.gz').write_bytes(gzip.compress(v,mtime=0))
    save(dest/'comparison.json',dict(packages=packages,matched=result))
    verify(dest)


def verify(dest):
    result=read(dest/'comparison.json')
    source={k:gzip.decompress((dest/f'{k}.json.gz').read_bytes()) for k in ('camera','printer','turn','stories')}
    require(analyze(source,result['packages'])==result['matched'],'archive mismatch')
    print('PASS',result['matched']['movement'],result['matched']['browser'])


if __name__=='__main__':
    op=sys.argv[1]
    if op in PHASES:
        capture(op,Path(sys.argv[2]).resolve(),sys.argv[3])
    elif op=='seal':
        seal(Path(sys.argv[2]))
    elif op=='verify':
        verify(Path(sys.argv[2]))
    else:
        raise ValueError(op)
