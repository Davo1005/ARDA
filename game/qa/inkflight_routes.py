"""Inkflight. Direct Coil Market replay and an isolated opening-turn experiment."""
import sys, json, hashlib, gzip
from pathlib import Path
import gatefoil_routes as gf
from gatefoil_routes import QA, market, ARCHIVE, run, read, save, require, PHASES
import threadwell_routes as tw
WORK=gf.WORK=market.WORK=market.old.WORK=market.old.ROOT/'.local-check/inkflight-nav'
GATE=ARCHIVE/'gatefoil/routes'
ROOT=market.old.ROOT
GOLD=ARCHIVE/'goldfold/routes'

def archived(name):
    return gzip.decompress(((GOLD if name in ('camera','market') else GATE)/(name+'.json.gz')).read_bytes())

def native(phase,pub):
    d=WORK/phase
    d.mkdir(parents=True,exist_ok=True)
    market.old.native(d,pub)
    market.booth(phase,pub)
    workshop(phase,pub)
    market.native(phase,pub)
    m=read(d/'market.json')
    meta=dict(server=tw.digest(pub/'PrismYard.Server.dll'),mapRevision=m['mapRevision'])
    for name in ('camera','market','booth','rooms'):
        source=archived(name)
        if name!='camera':source=market.restored(source,meta)
        require(source==(d/(name+'.json')).read_bytes(),'production replay '+name)
        meta[name+'Sha256']=hashlib.sha256(source).hexdigest()
    save(d/'production.json',meta)
    print('PASS production market, stand and crouch, booth and first rooms',meta)

def trial(pub,phase):
    tmp=WORK/f'trial-{phase}'
    tmp.mkdir(exist_ok=True,parents=True)
    pre,post=(QA/'inkflight_routes.cs').read_text(encoding='utf8').split('// END LAYOUTS')
    base=(QA/'nutfall_routes.cs').read_text(encoding='utf8')
    source=gf.splice(base,'foreach(var variant in new[]','    var rows=',pre)
    paths=(QA/'gatefoil_routes.cs').read_text(encoding='utf8').replace(
        'grid.AddRange(','''foreach(var id in route.Cells)masks[id]=[Links(startMesh)[id],Slim(startMesh)[id]];
                grid.AddRange(''')
    source=gf.splice(source,'async Task<object> Tracks','[UnsafeAccessor(UnsafeAccessorKind.Field,Name="clock")]',
                     paths+'\n'+post+'\n')
    source=source.replace('new{add,rows,paths}','new{add,rows,paths,topology=Topology(await BotNavigationMesh.Load(w))}')
    source=source.replace('original.MapRevision,variants','original.MapRevision,variants,masks')
    program=tmp/'Run.cs'
    program.write_text(source,encoding='utf8')
    exe=tw.build(tmp,pub,[program,QA/'BotNavigationChecks/RoomDamageReplay.cs'])
    (tmp/'original.json').write_bytes(archived('rooms'))
    run('dotnet',exe,pub,tmp/'original.json',tmp/'variants.json')

def workshop(phase,pub):
    d=WORK/phase
    spec=(d/'market.csproj').read_text()
    directory=d/'print'
    directory.mkdir(exist_ok=True)
    code=(QA/'goldfold_routes.cs').read_text()
    tests="""
    Ray("Across both doors",new(42.5,10),new(53.075,10),null);
    Ray("West south",new(42.5,8),new(45.5,8),41);
    Ray("West north",new(42.5,12),new(45.5,12),42);
    Ray("East south",new(50.5,8),new(53.075,8),43);
    Ray("East north",new(50.5,12),new(53.075,12),44);
    Ray("Inside workshop",new(45.5,11),new(50.5,11),null);
    Ray("From bench",new(48,11),new(48,5),39);
"""
    code=gf.splice(code,'    Ray("Fish hall entrance"','    Check(!world.CanOccupy(53.60',tests)
    file=directory/'Studio.cs'
    file.write_text(code)
    project=directory/'Studio.csproj'
    project.write_text(spec.replace((QA/'goldfold_routes.cs').as_posix(),file.as_posix()))
    save(directory/'path.json',dict(path=[[x,10] for x in [42.5,44,45.5,48,50.5,52,53.075]]))
    save(directory/'views.json',dict(west=[42.5,10,1.5707963267948966],east=[53.075,10,-1.5707963267948966],
                                      bench=[48,11,0],wall=[48,8,3.141592653589793]))
    run('dotnet','build',project,'-c','Release','--artifacts-path',directory/'obj',
        '-o',directory/'bin','-p:GameDir='+str(pub),'-v:q')
    run('dotnet',directory/'bin/BotNavigationChecks.dll',pub,d/'studio.json',directory/'path.json',directory/'views.json')

def route_cost(grid,masks,changed,width):
    """Weight of an already chosen grid arc under another layout's adjacency masks."""
    def index(p):
        return (round(p['z']/.4)+width//2)*width+round(p['x']/.4)+width//2
    def mask(i):
        return changed.get(str(i),masks[str(i)])
    ids=list(map(index,grid))
    arc=[1,width,-1,-width]
    charges=[]
    for i,j in zip(ids,ids[1:]):
        step=arc.index(j-i)
        if not mask(i)[0] & 1<<step:
            return None
        charges.append(10+3*(mask(j)[0]!=15)+26*bool(mask(i)[1]&1<<step))
    return sum(charges)

def reprice(old,new,masks,top):
    width=top['size']
    changes=top['edits']
    pre=old['grid']
    post=new['grid']
    scores={}
    for name,grid in [('original',pre),('replacement',post)]:
        scores[name]=[route_cost(grid,masks,change,width) for change in [{},changes]]
    assert scores['original'][0] is not None and scores['replacement'][1] is not None
    first=None
    for k,p in enumerate(pre):
        i=(round(p['z']/.4)+width//2)*width+round(p['x']/.4)+width//2
        if str(i) in changes:
            first=dict(index=k,cell=p,before=masks[str(i)],after=changes[str(i)])
            break
    return dict(scores=scores,sameAnchors=(pre[0]==post[0] and pre[-1]==post[-1]),firstChangedOriginalCell=first)

def studio_summary(data):
    import math
    human=data['human']
    bots=data['bots']
    require({(p['team'],p['crouch']) for p in human}=={(team,c) for team in ('cyan','amber') for c in [False,True]},'both sides')
    require({(p['team'],p['slot']) for p in bots}=={(team,i) for team in ('cyan','amber') for i in range(1,9)},'seats')
    require([[p['x'],p['z']] for p in data['path']]==[[x,10] for x in [42.5,44,45.5,48,50.5,52,53.075]],'both doors')
    require(all([l['reverse'] for l in h['legs']]==[False,True] and not h['replans'] and len(h['stops'])==4 and
                h['error']<.002 and all(l['t']==(841 if h['crouch'] else 435) for l in h['legs']) for h in human),'round trip')
    legs=[l for b in bots for l in b['legs']]
    require(len(legs)==224 and all(l['plans']==1 and not l['contacts'] and
            math.hypot(*(l['feet'][k]-l['goal'][k] for k in 'xz'))<.5 for l in legs),'bot approach')
    shots=data['checks']
    require(len(shots)==56 and sum(s['expected'] is None for s in shots)==16 and
            all((s['expected'] is None)==(s['distance'] is None) for s in shots),'threshold shelter')
    return dict(botLegs=len(legs),botTicks=sum(l['ticks'] for l in legs),botContacts=0,
                steps=sum(l['t'] for h in human for l in h['legs']),
                gapMm=round(1000*min(l['min'] for h in human for l in h['legs']),4),open=16,blocked=40)

def evaluate(raw):
    stats=gf.summarize(raw)
    data=json.loads(raw)
    variants=data['variants']
    base=variants['base']
    old=json.loads(gzip.decompress((GATE/'isolation.json.gz').read_bytes()))['variants']
    for key in ('base','108-east-fit','111-west','six-fit'):
        require(all(variants[key][k]==v for k,v in old[key].items()),'Gatefoil '+key)
    for key,v in variants.items():
        s=stats[key]
        top=v['topology']
        s['editedMasks']=len(top['edits'])
        s['c8at400']=[pair for pair,row in v['rows'].items() if pair.endswith('/c8') and row['sweep'][8]['damaged']]
        for route,p in v['paths'].items():
            audit=reprice(base['paths'][route],p,data['masks'],top)
            if route in s['divergence']:
                s['divergence'][route].update(audit)
    for a,b,n in [('pair25','pair26',9),('six25','six26',9),('limit108','past108',17),('doubleLimit','doublePast',26)]:
        changes=[]
        for k,row in variants[a]['rows'].items():
            nxt=variants[b]['rows'][k]
            require(all(row[j]==nxt[j] for j in row if j!='sweep'),'fixed '+k)
            for p,q in zip(row['sweep'],nxt['sweep'],strict=True):
                if p==q: continue
                require({j for j in p if p[j]!=q[j]}=={'selectable','clear'} and p['damaged']=='c8'
                        and p['selectable']==p['clear']==q['selectable']+1==q['clear']+1,'fresh shots '+k)
                changes.append([k,p['ms'],p['selectable'],q['selectable']])
        expected=[] if n==17 else [['a1/c8',450,10,9],['a8/c8',100,11,10],['a8/c8',500,11,10]]
        require(sorted(changes)==expected and stats[a]['changed']==0 and stats[b]['changed']==n,'millimetre control '+a)
        stats[b]['headingLossesFrom'+a]=sorted(changes)
    first=stats['pair26']['divergence']['c8/a']
    require(first['tick']==110 and first['scores']==dict(original=[670,679],replacement=[670,679])
             and first['deck']==-55 and first['oldCellCovered'] is None,'C8 neighbour costs')
    require(stats['past108']['divergence']['a2/a']['deck']==97,'A2 deck')
    return stats

def audit(packages,studio,trial,queueProof):
    datasets={key:archived(key) for key in ('camera','market','rooms','booth')}
    datasets.update(studio=studio,trial=trial,queue=queueProof)
    for key,raw in datasets.items():
        for phase in PHASES:
            stamped=market.restored(raw,packages[phase]) if key!='camera' else raw
            require(hashlib.sha256(stamped).hexdigest()==packages[phase][key+'Sha256'],phase+' '+key)
            if key in ('studio','trial','queue') and phase=='after':
                require(stamped==raw,'after seal '+key)
    room=json.loads(datasets['rooms'])
    # Use only historical courier stops to satisfy the existing validator.
    # Browser tours are out of scope for this native comparison.
    paths=market.old.compare(dict(market=datasets['market'],camera=datasets['camera'],
                                  courier=gzip.decompress((GOLD/'courier.json.gz').read_bytes())))
    data=dict(packages=packages,printWorkshop=studio_summary(json.loads(studio)),
              market={k:v for k,v in paths.items() if k not in ('sha256','courierChecks')},
              booth=market.physical(room,json.loads(datasets['booth'])),openings=market.openings(room))
    data['queue']=queue_summary(json.loads(queueProof),json.loads(trial)['variants'])
    return data,evaluate(trial)

def seal(dest):
    dest.mkdir(exist_ok=True,parents=True)
    packages={}
    for phase in PHASES:
        meta=packages[phase]=read(WORK/phase/'production.json')
        studio=(WORK/phase/'studio.json').read_bytes()
        trial=(WORK/('trial-'+phase)/'variants.json').read_bytes()
        queueProof=(WORK/('queue-'+phase)/'queue.json').read_bytes()
        for key,raw in [('studio',studio),('trial',trial),('queue',queueProof)]:
            meta[key+'Sha256']=hashlib.sha256(raw).hexdigest()
    report,stats=audit(packages,studio,trial,queueProof)
    save(dest/'comparison.json',report)
    save(dest/'turns.json',stats)
    for key,raw in [('studio',studio),('trial',trial),('queue',queueProof)]:
        (dest/(key+'.json.gz')).write_bytes(gzip.compress(raw,compresslevel=6,mtime=0))
    verify(dest)

def verify(dest):
    expected=read(dest/'comparison.json')
    report,stats=audit(expected['packages'],*[gzip.decompress((dest/(key+'.json.gz')).read_bytes()) for key in ('studio','trial','queue')])
    require(report==expected and stats==read(dest/'turns.json'),'summary')
    print('PASS paired print workshop, Coil Market, 16 isolated layouts and 768 paths')

def queue(pub,phase):
    d=WORK/('queue-'+phase)
    d.mkdir(parents=True,exist_ok=True)
    pre=(QA/'nutfall_routes.cs').read_text().split('foreach(var variant in new[]')[0]
    pre=gf.splice(pre,'using var prior=','var front=','')
    pre=gf.splice(pre,'static double Wire','static string Id','')
    pre=gf.splice(pre,'double Heading','var plates=','')
    layout=(QA/'inkflight_routes.cs').read_text()
    head=layout.split('var masks=')[0]
    head=gf.splice(head,'ArenaBlock[] Six','var fit=','')
    probes=layout.split('// END LAYOUTS')[1].split('object Topology')[0]
    code=d/'Queue.cs'
    code.write_text(pre+head+'\n'+probes+'\n'+(QA/'inkflight_routes_queue.cs').read_text())
    exe=tw.build(d,pub,[code,QA/'BotNavigationChecks/RoomDamageReplay.cs'])
    run('dotnet',exe,pub,d/'queue.json')

def queue_summary(q,v):
    n=q['width']
    def cells(name,k):
        return [(round(p['z']/.4)+n//2)*n+round(p['x']/.4)+n//2 for p in v[name]['paths'][k]['grid']]
    require(len(q['result'])==48 and n==297,'queue dimensions')
    for k,row in q['result'].items():
        require(row['basePath']==cells('base',k) and row['both']==cells('pair26',k),'grid replay '+k)
    return {mode:dict(changed=[k for k,r in q['result'].items() if r[mode]!=r['basePath']],
                      differsFromPair26=[k for k,r in q['result'].items() if r[mode]!=r['both']])
            for mode in ('removedEdges','neighbourCosts','both')}

if __name__=='__main__':
    op=sys.argv[1]
    arg=Path(sys.argv[2]).resolve()
    if op in PHASES:
        native(op,arg)
    elif op=='trial':
        trial(arg,sys.argv[3])
    elif op=='queue':
        queue(arg,sys.argv[3])
    elif op=='workshop':
        workshop(sys.argv[3],arg)
    elif op=='seal':
        seal(arg)
    elif op=='verify':
        verify(arg)
    else:
        raise ValueError(op)
