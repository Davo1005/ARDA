"""Paired Kiln walk motion, Goldleaf repair and released Glaze Circuit regression."""
import gzip
import json
from pathlib import Path
import math
import sys
from goldspoke_nav import QA, read, save, require, run, fingerprint

ROOT=QA.parents[1]
WORK=ROOT/'.local-check/kilnmark-nav'
PHASES=('before','after')


def native(dest,game):
    from fifthnote_scout import VIEWS
    shots=dict(VIEWS,outer=(-10.4,8.8,math.atan2(-3.49,.36)),
               mural=(-15.7,10,math.atan2(-.4,-8.9)),close=(-15.7,8.78,math.pi))
    save(dest/'targets.json',shots)
    run('node',QA/'kilnmark_routes.mjs',game,dest/'camera.json')
    project=(QA/'fifthnote_routes.csproj').read_text()
    spec=project.replace('fifthnote_routes.cs','kilnmark_routes.cs').replace('<Compile Include="',
        '<Compile Include="'+QA.as_posix()+'/')
    (dest/'kiln.csproj').write_text(spec)
    run('dotnet','build',dest/'kiln.csproj','-c','Release','--artifacts-path',dest/'obj',
        '-o',dest/'bin','-p:GameDir='+str(game),'-v:q')
    run('dotnet',dest/'bin/BotNavigationChecks.dll',game,dest/'workshop.json',dest/'camera.json',dest/'targets.json')


def capture(phase,game,url):
    dest=WORK/phase
    dest.mkdir(parents=True,exist_ok=True)
    name='Fifthnote' if phase=='before' else 'Kilnmark'
    run(sys.executable,'-B',QA/'GlazeArrivals/run.py',phase,game,WORK/'native',name)
    native(dest,game)
    run(sys.executable,'-B',QA/'goldleaf_tour_check.py',url,dest/'tour')


def compare(data):
    workspace=data['workshop']
    paths=data['camera']
    tour=data['goldleaf']['before']
    newer=data['goldleaf']['after']
    legacy=data['return']
    paired=data['arrival']
    visits=workspace['human']
    bots=workspace['bots']
    probes=workspace['checks']
    a=['cyan','amber']
    require([(x['team'],x['crouch'])for x in visits]==[(t,b)for t in a for b in [False,True]],'seats')
    require(paths['path']==[[p['x'],p['z']] for p in workspace['path']] and len(paths['path'])==13,'route')
    require([(r['reverse'],r['crouch'],r['ticks'])for r in paths['runs']]==
            [(r,c,857 if c else 430)for r in [False,True]for c in [False,True]],'camera timing')
    legs=[l for h in visits for l in h['legs']]
    stops=[s for h in visits for s in h['stops']]
    require(len(legs)==8 and all(l['min']>.034 and l['block']==56 and len(l['frames'])==l['t'] for l in legs),'lane')
    require(all(h['error']<.003 and len(h['stops'])==11 and not h['replans'] for h in visits)
            and min(s['gap']for s in stops)>.35,'inspection')
    require(len(probes)==48 and sum(p['distance'] is None for p in probes)==24 and
            all((p['distance'] is None)==(p['expected'] is None)for p in probes),'torso lines')
    require([(b['team'],b['slot']) for b in bots]==[(t,i)for t in a for i in range(1,9)],'bot starts')
    assigned=[l for b in bots for l in b['legs']]
    require(len(assigned)==416 and all(l['plans']==1 and l['contacts']==0 and
        math.dist([l['goal'][k]for k in 'xz'],[l['feet'][k]for k in 'xz'])<.5 for l in assigned),'assigned bots')
    require(len(legacy['trips'])==4 and [len(b['turns']) for b in legacy['bots']]==[18,18],'returns')
    turns=legacy['studioTurns']
    require(len(turns)==4 and all(len(t['retry'])==(6 if t['crouch'] else 0) for t in turns),'corner retry')
    require(paired['parkedAmber2']['directSight']==[[37,41],[57,60]] and
        paired['parkedAmber2']['reachedByC1AimingAtA6']==[[29,38]],'interception')
    steps='start shard start shard supplies stamp repair grow before grow start paint pieces stamp repair grow before start'.split()
    require([(r['width'],r['touchEmulation'])for r in tour]==[(1120,False),(320,True)]
        and all([v['step'] for v in r['visits']]==steps and not r['errors'] for r in tour),'repair and restart')
    # Preserve raw browser values, allowing only roundoff in the final camera turn.
    clone=json.loads(json.dumps(newer))
    residual=[]
    for prev,cur in zip(tour,clone):
        for old,new in zip(prev['visits'],cur['visits']):
            yaw=old['camera']['yaw']
            diff=abs(yaw-new['camera']['yaw'])
            require(diff<=2*math.ulp(yaw),'camera yaw drift')
            if diff:
                residual.append(diff)
            new['camera']['yaw']=yaw
    require(clone==tour,'browser state, visits or framing changed')
    return dict(metres=paths['runs'][0]['metres'],cameraSteps=sum(r['ticks']for r in paths['runs']),
        playerSteps=sum(l['t']for l in legs),minimumLaneGapMm=round(1000*min(l['min']for l in legs),4),
        approachCount=len(stops),minimumApproachGapMm=round(1000*min(s['gap']for s in stops),4),
        maximumSpawnErrorMm=round(1000*max(h['error']for h in visits),4),clearLines=24,blockedLines=24,
        assignedSeats=len(bots),assignedLegs=len(assigned),botTicks=sum(l['ticks'] for l in assigned),
        wallTouches=sum(l['contacts']for l in assigned),patrolTurns=36,cornerRetries=sum(bool(t['retry'])for t in turns),
        collectionOrdersPerDevice=2,devices=len(tour),browserYawRoundoff=len(residual),
        maximumBrowserYawDeltaRadians=max(residual,default=0),sha256={k:fingerprint(v) for k,v in data.items()})


def seal(dest):
    source=WORK/'native/sealed'
    editions={}
    data={'arrival':read(source/'comparison.json'),'goldleaf':{}}
    for phase in PHASES:
        path=WORK/phase
        w=read(path/'workshop.json')
        r=read(source/f'{phase}-glaze-returns.json')
        require(w.pop('mapRevision')==r['revision'] and w.pop('server')==r['serverSha256'],'publication mismatch')
        editions[phase]={key:r[key] for key in ('revision','serverSha256','mapSha256')}
        data['goldleaf'][phase]=read(path/'tour/goldleaf.json')
        for k,value in {'workshop':w,'camera':read(path/'camera.json'),
                        'return':{k:r[k]for k in ('trips','bots','studioTurns')}}.items():
            require(k not in data or data[k]==value,'paired '+k+' changed')
            data[k]=value
    summary=compare(data)
    dest.mkdir(parents=True,exist_ok=True)
    for k,v in data.items():
        packed=json.dumps(v,ensure_ascii=False,separators=(',',':')).encode()
        (dest/f'{k}.json.gz').write_bytes(gzip.compress(packed,mtime=0))
    save(dest/'comparison.json',dict(packages=editions,matched=summary))
    verify(dest)


def verify(dest):
    result=read(dest/'comparison.json')
    data={k:json.loads(gzip.decompress((dest/f'{k}.json.gz').read_bytes())) for k in result['matched']['sha256']}
    require(compare(data)==result['matched'],'archive mismatch')
    for phase,ref in zip(PHASES,data['arrival']['publications'],strict=True):
        entry=result['packages'][phase]
        require(entry['serverSha256']==ref['serverSha256'] and entry['revision']==ref['mapRevision'],'edition mismatch')
    print('PASS',json.dumps({k:v for k,v in result['matched'].items() if k!='sha256'}))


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
