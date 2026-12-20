"""Coil Market access from the kitchen to the umbrella repair yard."""
import gzip
import hashlib
import json
from pathlib import Path
import math
from urllib.request import urlopen
import sys
from goldspoke_nav import QA, read, save, require, run

ROOT=QA.parents[1]
WORK=ROOT/'.local-check/goldfold-nav'
PHASES=('before','after')


def native(dest,game):
    from inkferry_scout import VIEWS
    save(dest/'targets.json',VIEWS)
    run('node',QA/'goldfold_routes.mjs',game,dest/'camera.json')
    project=(QA/'fifthnote_routes.csproj').read_text()
    spec=project.replace('fifthnote_routes.cs','goldfold_routes.cs').replace('<Compile Include="',
        '<Compile Include="'+QA.as_posix()+'/')
    (dest/'market.csproj').write_text(spec)
    run('dotnet','build',dest/'market.csproj','-c','Release','--artifacts-path',dest/'obj',
        '-o',dest/'bin','-p:GameDir='+str(game),'-v:q')
    run('dotnet',dest/'bin/BotNavigationChecks.dll',game,dest/'market.json',dest/'camera.json',dest/'targets.json')


def revision(dest,url):
    with urlopen(url.rstrip('/')+'/api/arena?world=tokyo',timeout=10) as response:
        active=json.load(response)['mapRevision']
    require(active==read(dest/'market.json')['mapRevision'],'courier server and native publication differ')
    save(dest/'browser.json',dict(mapRevision=active))


def capture(phase,game,url):
    dest=WORK/phase
    dest.mkdir(parents=True,exist_ok=True)
    native(dest,game)
    revision(dest,url)
    run(sys.executable,'-B',QA/'waxwing_tour_check.py',url,dest/'quest')


def compare(data):
    p=json.loads(data['market'])
    cam=json.loads(data['camera'])
    quest=json.loads(data['courier'])
    require(cam['checkpoints']==['Fish counter','Indigo curtains','Soba kitchen'] and
            cam['path']==[[q['x'],q['z']]for q in p['path']] and
            cam['path'][-6:]==[[48.75,-3.66],[53.075,-3.66],[53.075,-9.48],[53.075,-11.36],
                             [48.75,-11.36],[44.71,-11.36]],'market guide')
    require([(r['reverse'],r['crouch'],r['ticks'])for r in cam['runs']]==
            [(r,c,1107 if c else 559)for r in [False,True]for c in [False,True]],'turns')
    teams=('cyan','amber')
    seats=[(t,n)for t in teams for n in range(1,9)]
    require([(b['team'],b['slot'])for b in p['bots']]==seats,'seats')
    bots=[l for b in p['bots'] for l in b['legs']]
    require(len(bots)==512 and all(l['plans']==1 and not l['contacts'] and
            math.dist([l['goal'][k] for k in 'xz'],[l['feet'][k] for k in 'xz'])<.5 for l in bots),'bot gate')
    visitors=p['human']
    require([(r['team'],r['crouch']) for r in visitors]==[(t,c)for t in teams for c in (False,True)],'teams')
    visits=[s for h in visitors for s in h['stops']]
    walks=[l for h in visitors for l in h['legs']]
    require(len(visits)==56 and all(s['gap']>.433 and s['exact']>.433 for s in visits),'pose clearance')
    require(len(walks)==8 and all(l['block']==88 and l['min']>.433 and len(l['frames'])==l['t'] for l in walks)
            and all(h['error']<.003 and not h['replans'] for h in visitors),'lane and return')
    shots=p['checks']
    require(len(shots)==112 and sum(s['expected'] is None for s in shots)==64 and
            all((s['distance'] is None)==(s['expected'] is None)for s in shots),'gates and cover')
    require([(t['width'],t['touchEmulation'])for t in quest]==[(320,True),(1120,False)],'courier inputs')
    for t in quest:
        steps=[v['step']for v in t['visits']]
        require(not t['errors'] and len(steps)==43 and steps.count('delivered')==3 and
                steps.count('scan')==2 and 'kite' in steps and 'check' in steps,'courier')
    return dict(metres=cam['runs'][0]['metres'],cameraSteps=sum(r['ticks']for r in cam['runs']),
                playerSteps=sum(l['t']for l in walks),minLaneGapMm=round(1000*min(l['min']for l in walks),4),
                approaches=len(visits),minStopGapMm=round(1000*min(s['gap']for s in visits),4),
                maxReturnErrorMm=round(1000*max(h['error']for h in visitors),4),
                botLegs=len(bots),botTicks=sum(l['ticks']for l in bots),botContacts=sum(l['contacts']for l in bots),
                clearRays=64,blockedRays=48,courierChecks=sum(len(q['visits'])for q in quest),
                sha256={k:hashlib.sha256(v).hexdigest()for k,v in data.items()})


def analyze(payload,packages):
    raw=payload['market']
    market=json.loads(raw)
    for phase,edition in packages.items():
        require(all(len(edition[k])==64 for k in ('server','mapRevision')),'metadata')
        restored=raw
        for key in ('server','mapRevision'):
            restored=restored.replace(market[key].encode(),edition[key].encode(),1)
        require(hashlib.sha256(restored).hexdigest()==edition['nativeSha256'],'native digest '+phase)
    require(all(market[k]==packages['after'][k]for k in ('server','mapRevision')),'active release')
    return compare(payload)


def seal(dest):
    packages={}
    payload={}
    for phase in PHASES:
        d=WORK/phase
        for name,filename in [('camera','camera.json'),('market','market.json'),('courier','quest/waxwing.json')]:
            raw=(d/filename).read_bytes()
            if name!='market':
                require(name not in payload or payload[name]==raw,'movement changed '+name)
            else:
                history=json.loads(raw)
                require(read(d/'browser.json')['mapRevision']==history['mapRevision'],'browser edition')
                packages[phase]=dict(server=history['server'],mapRevision=history['mapRevision'],
                                     nativeSha256=hashlib.sha256(raw).hexdigest())
            payload[name]=raw
    result=analyze(payload,packages)
    dest.mkdir(parents=True,exist_ok=True)
    for name,v in payload.items():
        (dest/f'{name}.json.gz').write_bytes(gzip.compress(v,mtime=0))
    save(dest/'comparison.json',dict(packages=packages,matched=result))
    verify(dest)


def verify(dest):
    result=read(dest/'comparison.json')
    source={k:gzip.decompress((dest/f'{k}.json.gz').read_bytes()) for k in ('camera','market','courier')}
    require(analyze(source,result['packages'])==result['matched'],'archive mismatch')
    print('PASS',{k:v for k,v in result['matched'].items() if k!='sha256'})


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
