"""Pair the Ferrule rehearsal path with real movement and all sixteen workshop starts."""
import gzip
import json
from pathlib import Path
import sys
import math

from goldspoke_nav import QA, read, require, save, run, fingerprint

ROOT=QA.parents[1]
REF=ROOT/'game/verification/arda-worlds/ferrule/resonance/cameras.json'
WORK=ROOT/'.local-check/fifthnote-nav'
PHASES=('before','after')


def camera(dest,url):
    import ferrule_scout as scout
    from playwright.sync_api import sync_playwright
    # Preserve the path and the original exact-arrival assertions. Record each
    # actual movement sample and the signed waypoint that precedes it.
    route=scout.ROUTE
    for before,after in [
        ('let ticks=0,travel=0;', 'let ticks=0,travel=0, leg=0; const frames=[];'),
        ('for(const [u,v] of pts.slice(1)){','for(const [u,v] of pts.slice(1)){leg++;'),
        ('ticks++;','ticks++;frames.push([leg,cam.x,cam.y,cam.z,cam.yaw,dt]);'),
        ('results.push({crouch,reverse,ticks,','results.push({crouch,reverse,ticks,frames,')]:
        require(route.count(before)==1,'Scout changed')
        route=route.replace(before,after)
    with sync_playwright() as p,p.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(scout.OPEN)
        world=page.evaluate(scout.WORLD)
        revision=page.evaluate(scout.LOAD.replace('view.art.skyline','view.art?.skyline'),world)
        report=page.evaluate(route,world)
        require(route.count('8.68]]')==1,'Yard stop')
        extended=page.evaluate(route.replace('8.68]]','8.68],[-24.85,8.68],[-24.85,14.70],[-21.42,14.70]]'),world)
        require(not errors,'Browser errors '+repr(errors))
    report['mapRevision']=revision
    extended['mapRevision']=revision
    save(dest/'camera.json',report)
    save(dest/'extended.json',extended)
    require(guide(report)==guide(read(REF)),'Original rehearsal path')
    print(revision,guide(report)['walks'])


def guide(data):
    # The archived inspection photos carry individual PNG/WebP checksums.
    data=dict(data,shots={k:{n:x for n,x in view.items() if n!='sha256'}
                          for k,view in data['shots'].items()})
    return {k:([dict((n,x) for n,x in row.items() if n!='frames') for row in v]
               if k=='walks' else v) for k,v in data.items() if k!='mapRevision'}


def native(dest,pub):
    run('dotnet','build',QA/'fifthnote_routes.csproj','-c','Release','-p:GameDir='+str(pub),
        '--artifacts-path',dest/'obj','-o',dest/'bin','-v:q')
    run('dotnet',dest/'bin/BotNavigationChecks.dll',pub,dest,REF)
    extra=dest/'extension'
    extra.mkdir(exist_ok=True)
    run('dotnet',dest/'bin/BotNavigationChecks.dll',pub,extra,dest/'extended.json')


SOURCES={'camera':'camera.json','extended':'extended.json','circuits':'circuits.json',
         'workshop':'workshop.json','extension':'extension/workshop.json'}


def validate_path(view,native,extended):
    camera=guide(view)
    expected=guide(read(REF))
    if extended:
        expected['path'] += [[-24.85,8.68],[-24.85,14.70],[-21.42,14.70]]
        for w in expected['walks']:
            w.update(metres=33.9782,ticks=685 if w['crouch'] else 346)
    require(camera==expected,'Camera route or inspection poses changed')
    path=camera['path']
    require([[p['x'],p['z']] for p in native['path']]==path,'Different path')
    for walk in view['walks']:
        points=path[::-1] if walk['reverse'] else path
        prev=points[0]
        frames=walk['frames']
        require(len(frames)==walk['ticks'],'Missing poses')
        for index,(leg,x,y,z,yaw,dt) in enumerate(frames):
            speed=3 if walk['crouch'] else 6
            require(y==0 and 0<dt<=1/60 and math.hypot(x-prev[0]-math.sin(yaw)*speed*dt,
                        z-prev[1]-math.cos(yaw)*speed*dt)<1e-7,'Slide or blocked step')
            if index==len(frames)-1 or leg!=frames[index+1][0]:
                require(math.dist(points[leg],[x,z])<1e-7,'Wrong waypoint')
            prev=[x,z]
    visits=native['visits']
    require({(r['team'],r['crouch']) for r in visits}=={(t,c) for t in ['cyan','amber'] for c in [True,False]},
            'Missing team or stance')
    legs=[s for v in visits for s in v['legs']]
    require(len(legs)==8 and all(r['min']>0 and r['ticks']==len(r['frames']) for r in legs),'Contact')
    seats=native['seats']
    require(len({(b['team'],b['slot']) for b in seats})==16,'Roster')
    goals=[p for v in seats for p in v['legs']]
    require(len(goals)==16*2*len(path) and all(p['miss']<.5 and p['calls']==1 and
            not p['contacts'] and math.dist([p['pos']['x'],p['pos']['z']],
            [p['cell']['x'],p['cell']['z']])<.0751 for p in goals),'Bot goals')
    return dict(camera=camera['walks'],nativeTicks=sum(r['ticks'] for r in legs),
                minClearanceMm=round(min(r['min'] for r in legs)*1000,3),
                botGoals=len(goals),botTicks=sum(r['ticks'] for r in goals),maxGoalError=round(max(r['miss'] for r in goals),5),
                botContacts=sum(r['contacts'] for r in goals),replans=sum(r['calls']-1 for r in goals))


def check(data,builds):
    for k,source in SOURCES.items():
        for pub in builds:
            stamps=pub['stamps'][k]
            require(stamps.get('revision',stamps.get('mapRevision'))==pub['revision'],'Revision mismatch')
            if k not in ('camera','extended'):
                require(stamps.get('serverSha256',stamps.get('server'))==pub['server'],'Assembly mismatch')
    require(builds[0]['revision']!=builds[1]['revision'],'Identical builds')
    short=validate_path(data['camera'],data['workshop'],False)
    extended=validate_path(data['extended'],data['extension'],True)
    routes=data['circuits']
    trips=routes['trips']
    counts={key:sum(len(t[key]) for t in trips) for key in ('visits','rooms','crossings','sight','views','routes')}
    counts.update(botLegs=sum(len(b['turns']) for b in routes['bots']),ticks=sum(t['totalTicks'] for t in trips))
    sample=data['workshop']
    require(sample['sight']==data['extension']['sight'] and sample['doors']==data['extension']['doors'],'Door state')
    sight=sample['sight']
    require(len(sight)==64 and sum(r['hit'] is None for r in sight)==24,'Cover evidence')
    bench=[w for w in sight if w['key']=='bench cross' and w['team']=='cyan']
    require(len(bench)==4 and all(w['hitY']==min(w['torsoHeight'],.84)
            and w['expected']==69 and abs(w['hit']-2.12)<1e-7 for w in bench if w['reverse']),'Bench height')
    return dict(builds=builds,standard=short,extended=extended,returns=counts,
                doors=sample['doors'],bench=bench,evidence={k:fingerprint(v) for k,v in data.items()})


def seal(dest):
    groups=[]
    builds=[]
    for phase in PHASES:
        data={key:read(WORK/phase/path) for key,path in SOURCES.items()}
        stamps={k:{field:r.pop(field) for field in ['server','serverSha256','revision','mapRevision'] if field in r}
                for k,r in data.items()}
        builds.append(dict(phase=phase,revision=stamps['camera']['mapRevision'],server=stamps['workshop']['server'],
                           stamps=stamps))
        groups.append(data)
    require(groups[0]==groups[1],'Paired trajectories differ')
    data=groups[0]
    summary=check(data,builds)
    dest.mkdir(parents=True,exist_ok=True)
    save(dest/'results.json',summary)
    for name,obj in data.items():
        body=json.dumps(obj,separators=(',',':')).encode()
        (dest/(name+'.json.gz')).write_bytes(gzip.compress(body,mtime=0,compresslevel=6))
    verify(dest)


def verify(dest):
    report=read(dest/'results.json')
    data={k:json.loads(gzip.decompress((dest/(k+'.json.gz')).read_bytes())) for k in report['evidence']}
    require(check(data,report['builds'])==report,'Archive mismatch')
    print(report['standard'],report['extended'],report['returns'])


if __name__=='__main__':
    op=sys.argv[1]
    if op in PHASES:
        dest=WORK/op
        dest.mkdir(exist_ok=True,parents=True)
        camera(dest,sys.argv[3])
        native(dest,Path(sys.argv[2]).resolve())
    elif op=='seal':
        seal(Path(sys.argv[2]))
    elif op=='verify':
        verify(Path(sys.argv[2]))
    else:
        raise ValueError(op)
