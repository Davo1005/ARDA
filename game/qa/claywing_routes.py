"""Rosevault station walk, jar loop and clockwork controls."""
import gzip
import hashlib
import json
from pathlib import Path
import math
from urllib.request import urlopen
import sys
from goldspoke_nav import QA, read, save, require, run, fingerprint

ROOT=QA.parents[1]
WORK=ROOT/'.local-check/claywing-nav'
PHASES=('before','after')


def native(dest,game):
    reference=read(ROOT/'game/verification/arda-worlds/goldfold/rose/cameras.json')
    VIEWS={k:[v['x'],v['z'],v['yaw']] for k,v in reference['shots'].items()}
    require(len(VIEWS)==21 and all(v['y']==0 for v in reference['shots'].values()),'view count')
    save(dest/'targets.json',VIEWS)
    run('node',QA/'claywing_routes.mjs',game,dest/'camera.json')
    project=(QA/'fifthnote_routes.csproj').read_text()
    spec=project.replace('fifthnote_routes.cs','claywing_routes.cs').replace('<Compile Include="',
        '<Compile Include="'+QA.as_posix()+'/')
    (dest/'station.csproj').write_text(spec)
    run('dotnet','build',dest/'station.csproj','-c','Release','--artifacts-path',dest/'obj',
        '-o',dest/'bin','-p:GameDir='+str(game),'-v:q')
    run('dotnet',dest/'bin/BotNavigationChecks.dll',game,dest/'station.json',dest/'camera.json',dest/'targets.json')


def revision(dest,url):
    with urlopen(url.rstrip('/')+'/api/arena?world=yerevan',timeout=10) as response:
        active=json.load(response)['mapRevision']
    require(active==read(dest/'station.json')['mapRevision'],'station server and native publication differ')
    save(dest/'browser.json',dict(mapRevision=active))


def capture(phase,game,url):
    dest=WORK/phase
    dest.mkdir(parents=True,exist_ok=True)
    native(dest,game)
    revision(dest,url)
    legacy(phase,game)
    run(sys.executable,'-B',QA/'pinion_tour.py',dest/'tour','--url',url)


def legacy(phase,game):
    import pinion_routes as pin
    path=WORK/'pinion'
    pin.play(phase,game,path)
    if phase=='before':
        run('node',QA/'pinion_routes.mjs',game,path/phase)


def compare(p,cam):
    require(cam['checkpoints']==['Platform exit','Clockmaker’s bench','Potters’ lane'] and
            cam['path']==[[q['x'],q['z']]for q in p['path']] and
            cam['path'][14:]==[[-37.1,57.15],[-36.55,57.15],[-36.55,59.12],[-36.55,61.25],[-42.6,61.25],
                             [-42.6,55.6],[-42.6,53.6],[-39.65,53.6],[-35.35,53.6],[-35.35,57.15],[-37.1,57.15]],'loop')
    require([(r['reverse'],r['crouch'],r['ticks'])for r in cam['runs']]==
            [(r,c,2295 if c else 1155)for r in [False,True]for c in [False,True]],'camera steps')
    teams=('cyan','amber')
    platform=cam['platform']
    require(len(platform)==48 and all(c['clear']==(c['offsetMm']<=25) and
            (c['clear'] or abs(c['endZ']-(14.775 if c['reverse'] else 13.225))<1e-7)
            for c in platform),'platform tangent')
    seats=[(t,n)for t in teams for n in range(1,9)]
    require([(b['team'],b['slot'])for b in p['bots']]==seats,'seats')
    bots=[l for b in p['bots'] for l in b['legs']]
    require(len(bots)==800 and all(l['plans']==1 and not l['contacts'] and
            math.dist([l['goal'][k] for k in 'xz'],[l['feet'][k] for k in 'xz'])<.5 for l in bots),'bot approach')
    visitors=p['human']
    require([(r['team'],r['crouch']) for r in visitors]==[(t,c)for t in teams for c in [False,True]],'teams')
    views=read(ROOT/'game/verification/arda-worlds/goldfold/rose/cameras.json')['shots']
    for h in visitors:
        require(len(h['stops'])==len(views)==21 and all(
            s['gap']>.498 and s['exact']>.498 and
            [s['target']['x'],s['target']['z'],s['yaw']]==[views[s['name']][k]for k in ('x','z','yaw')]
            for s in h['stops']),'21 camera approaches')
    walks=[l for h in visitors for l in h['legs']]
    require(len(walks)==8 and all(l['block']==92 and l['min']>.0249 and l['minLoop']>.573 and
            l['loopBlock']==71 and len(l['frames'])==l['t'] for l in walks)
            and all(h['error']<.003 and not h['replans'] for h in visitors),'boundaries')
    shots=p['checks']
    require(len(shots)==112 and sum(s['expected'] is None for s in shots)==56 and
            all((s['distance'] is None)==(s['expected'] is None)for s in shots),'gates and cover')
    require(len(p['gates'])==24 and all((g['expectedMm'],g['clear'])==
        ((1020,120) if g['name']=='between jars' else (2100,1200))for g in p['gates']),'millimetre bands')
    trials=p['releases']
    require(len(trials)==92 and sum(q['contacts'] for q in trials)==44,'jamb probes')
    for q in trials:
        require(q['contacts']==int(q['expected'])==int(q['first']>0) and
            math.dist([q['initial'][k] for k in 'xz'],[q['restored'][k] for k in 'xz'])<.006,'release')
        if q['name']=='jars':
            require(abs(q['end']['x']-(-46.135 if q['offset']==0 else -44.45))<1e-5,'jar')
        else:
            require(q['expected']==(abs(q['offset'])==610),'door shoulder')
    return dict(metres=cam['runs'][0]['metres'],loopMetres=round(sum(math.dist(a,b)
                    for a,b in zip(cam['path'][14:],cam['path'][15:])),4),
                cameraSteps=sum(r['ticks']for r in cam['runs']),playerSteps=sum(l['t']for l in walks),
                loopSteps=sum(l['loopTicks']for l in walks),minWalkGapMm=round(1000*min(l['min']for l in walks),4),
                minLoopGapMm=round(1000*min(l['minLoop']for l in walks),4),
                inspections=sum(len(h['stops'])for h in visitors),
                maxReturnErrorMm=round(1000*max(h['error']for h in visitors),4),
                botLegs=len(bots),botTicks=sum(l['ticks']for l in bots),botContacts=sum(l['contacts']for l in bots),
                clearRays=56,blockedRays=56,sweepRows=sum(g['expectedMm'] for g in p['gates']),
                passageAttempts=len(trials),deliberateStops=sum(q['contacts']for q in trials),
                platformAttempts=len(platform),platformThrough=sum(int(c['clear'])for c in platform))


def retained(phase):
    import pinion_routes as pin
    d=WORK/'pinion'/phase
    raw=pin.phase_files(d)
    check=pin.inspect(raw)
    cached=ROOT/'game/verification/arda-worlds/pinion/routes'
    previous={name:gzip.decompress((cached/(name+'.gz')).read_bytes()) for name in pin.FILES}
    live=pin.receipt(raw)
    old=pin.receipt(previous)
    require(previous==pin.baseline_bytes(raw,dict(after=live,before=old)),'original station traces')
    model=read(d/'flight.json')
    source=json.loads(gzip.decompress((cached/'flight.json.gz').read_bytes()))
    source['report']['mapRevision']=live['mapRevision']
    require(model==source,'clockwork geometry changed')
    return dict(source=live,flight=fingerprint(model),originalDoorTests=check['through']+check['stopped'],
                originalGoals=check['botGoals'],frames=len(model['frames']))


def story(browsers):
    import pinion_tour as bird
    rows=[]
    for phase in PHASES:
        visits=browsers[phase]
        require(len(visits)==6,'browser cases')
        for record,case in zip(visits,bird.CASES,strict=True):
            require((record['width'],record['mode']=='canvas',record['motion'])==case and
                    not record['errors'] and len(record['visits'])==32 and
                    record['visits'][-1]['tag']=='walk','browser walk or reset')
            require(all(c['exactFrame'] and c['world']=='yerevan' for c in record['cards']),'card framing')
        rows.append([r['visits'] for r in visits])
    require(rows[0]==rows[1],'tour timing or camera changed')
    return dict(paths=6,visits=sum(len(v)for v in rows[0]),
                exactCards=sum(len(b['cards'])for b in browsers['after']))


def analyze(payload,packages):
    import pinion_routes as pin
    original=ROOT/'game/verification/arda-worlds/pinion/routes'
    walk={name:gzip.decompress((original/(name+'.gz')).read_bytes()) for name in pin.FILES}
    geometry=json.loads(gzip.decompress((original/'flight.json.gz').read_bytes()))
    raw=payload['station']
    station=json.loads(raw)
    for phase,edition in packages.items():
        restored=raw
        for key in ('server','mapRevision'):
            restored=restored.replace(station[key].encode(),edition[key].encode(),1)
        require(hashlib.sha256(restored).hexdigest()==edition['nativeSha256'],'native digest '+phase)
        source=edition['retained']['source']
        require(source['mapRevision']==edition['mapRevision'] and source['serverSha256']==edition['server'],
                'original controls and package differ')
        restored=pin.baseline_bytes(walk,dict(before=source,after=pin.receipt(walk)))
        require(pin.receipt(restored)==source,'retained trace digest')
        geometry['report']['mapRevision']=edition['mapRevision']
        require(fingerprint(geometry)==edition['retained']['flight'],'flight digest')
    require(all(station[k]==packages['after'][k]for k in ('server','mapRevision')),'active release')
    return dict(walk=compare(station,json.loads(payload['camera'])),bird=story(json.loads(payload['bird'])),
                sha256={k:hashlib.sha256(v).hexdigest() for k,v in payload.items()})


def seal(dest):
    import pinion_tour as bird
    packages={}
    payload={}
    browsers={}
    for phase in PHASES:
        d=WORK/phase
        bird.verify(d/'tour')
        browsers[phase]=read(d/'tour/tour.json')
        for name in ('camera','station'):
            raw=(d/f'{name}.json').read_bytes()
            if name!='station':
                require(name not in payload or payload[name]==raw,'movement changed '+name)
            else:
                data=json.loads(raw)
                require(read(d/'browser.json')['mapRevision']==data['mapRevision'],'browser edition')
                packages[phase]=dict(server=data['server'],mapRevision=data['mapRevision'],
                                     nativeSha256=hashlib.sha256(raw).hexdigest(),retained=retained(phase))
            payload[name]=raw
    payload['bird']=json.dumps(browsers,ensure_ascii=False,separators=(',',':')).encode()
    result=analyze(payload,packages)
    dest.mkdir(parents=True,exist_ok=True)
    for name,v in payload.items():
        (dest/f'{name}.json.gz').write_bytes(gzip.compress(v,mtime=0))
    save(dest/'comparison.json',dict(packages=packages,matched=result))
    verify(dest)


def verify(dest):
    result=read(dest/'comparison.json')
    source={k:gzip.decompress((dest/f'{k}.json.gz').read_bytes()) for k in ('camera','station','bird')}
    require(analyze(source,result['packages'])==result['matched'],'archive mismatch')
    print('PASS',result['matched']['walk'],result['matched']['bird'])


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
