"""Record exact released planner and steering from every seat to the east loft."""
import gzip,sys,subprocess
from pathlib import Path
from fanlight_routes import QA,ARCH,run,save,gz,read,check,receipt
WORK=QA.parents[1]/'.local-check/keelturn-traces'
def binary(phase):return WORK/phase/'bin/BotNavigationChecks.dll'
def build(pub,phase):
    d=WORK/phase
    d.mkdir(parents=True,exist_ok=True)
    proj=d/'Visitor.csproj'
    spec=(QA/'wheeltrack_checks.csproj').read_text()
    proj.write_text(spec.replace('wheeltrack_checks.cs',(QA/'keelturn_traces.cs').as_posix()))
    run('dotnet','build',proj,'-c','Release','--artifacts-path',d/'obj','-o',d/'bin',f'-p:GameDir={pub}','-v:q')
    run('dotnet',binary(phase),pub,WORK/(phase+'.json'))

def stress(pub,phase):
    run('dotnet',binary(phase),pub,WORK/(phase+'-stress.json'),'stress')
    summarize(read(WORK/(phase+'-stress.json')))

def summarize(data):
    from collections import Counter
    for east in (True,False):
        z=[t for t in data['trials'] if t['east']==east]
        print('east' if east else 'west',len(z),'arrivals',sum(r['arrived']for r in z),
              'worst ms stationary',max(r['maxDead']for r in z),'max plans',max(len(r['plans'])for r in z),
              'contacts',Counter(tuple(c['blocks'])for r in z for c in r['contacts']))
        for i in range(4):
            print(i,Counter(tuple(c['blocks'])for r in z if r['schedule']==i for c in r['contacts']))

ORDER=('before','after','after','before')

def bench(before,after,core='4'):
    import os,psutil
    process=psutil.Process()
    core=int(core)
    if core not in process.cpu_affinity():raise ValueError('choose an available logical processor')
    process.cpu_affinity([core])
    docs=[]
    for i,label in enumerate(ORDER):
        pub=Path(before if label=='before' else after).resolve()
        rec=WORK/f'time-{i}.json'
        subprocess.run(['dotnet',binary(label),pub,rec,'bench'],check=True,
                       env=dict(os.environ,DOTNET_TieredCompilation='0',DOTNET_PROCESSOR_COUNT='1'))
        docs.append(dict(label=label,**read(rec)))
        print('timed',label,i)
    data=dict(core=core,order=list(ORDER),runs=docs)
    save(WORK/'bench.json',data)
    print(performance(data))

def performance(data):
    from statistics import median
    check(tuple(data['order'])==ORDER and len(data['runs'])==4,'timing order')
    report={}
    for east in (True,False):
        rows=[]
        for run,phase in zip(data['runs'],ORDER,strict=True):
            check(run['label']==phase,'timing phase')
            freq=run['frequency']
            batches=[s for s in run['batches'] if s['east']==east]
            check([s['round']for s in batches]==list(range(13)),'batches')
            def metric(key,unit,scope='calls'):
                values=[s[key]*unit/freq/(16 if scope=='seat' else s['n']) for s in batches]
                return round(median(values),3)
            rows.append(dict(planUs=metric('plan',1e6,'seat'),steerNs=metric('steer',1e9),
                             moveNs=metric('move',1e9),steerUsPerVisit=metric('steer',1e6,'seat'),
                             planBytes=median(s['planBytes']/16 for s in batches),
                             maxSteerBytes=max(s['allocated'] for s in batches),
                             ticksPerBatch=median(s['n'] for s in batches),
                             contactsPerBatch=median(s['hits'] for s in batches)))
        report['east' if east else 'west']=rows
    return report

def fixed(before,after):
    import math
    baselines={r['team'][0]+str(r['slot']+1):r for r in gz(ARCH/'sailcloth/routes/east.json.gz')['visits']
               if r['target']=='sailmakers-loft'}
    check(before['goal']==after['goal'] and before['traces'].keys()==after['traces'].keys()==baselines.keys(),'seats and goal')
    report={}
    for key,a in before['traces'].items():
        b=after['traces'][key]
        check(a['plans']==b['plans'] and len(a['plans'])==1 and a['start']==b['start'],'replan '+key)
        f,g=a['frames'],b['frames']
        check(f[-1]['tick']==baselines[key]['ticks'] and f[-1]['contacts']==baselines[key]['contacts'],'original seat '+key)
        check(g[-1]['contacts']==0 and g[-1]['cursor']==len(b['plans'][0]['cells']),'candidate contact or unfinished '+key)
        for track in (f,g):
            check(all(v['tick']==i and (i==0 or (v['vx0'],v['vz0'])==(track[i-1]['vx'],track[i-1]['vz'])) for i,v in enumerate(track)),'velocity history')
            check(math.hypot(track[-1]['x']-before['goal']['x'],track[-1]['z']-before['goal']['z'])<=.8,'miss')
        first=next(i for i,(s,t) in enumerate(zip(f,g)) if s!=t)
        contacts=[row['tick'] for i,row in enumerate(f) if i and f[i-1]['contacts']!=row['contacts']]
        bends=[]
        for t in contacts:
            point=f[t]['target']
            def turn(track):
                k=next((j for j in range(1,len(track)) if track[j]['target']==point and track[j-1]['target']!=point),None)
                if k is None:return None
                return dict(tick=k,cursor=track[k]['cursor'],forward=track[k]['forward'],normalVz=track[k]['vz0'])
            # Evaluate lateral spacing only while alongside that wall.
            south=f[t]['z']<17
            def gap(track):
                return min((v['z']-14.79 if south else 19.21-v['z'])*1000 for v in track
                           if 18<=v['x']<=24 and 14.78999<=v['z']<=19.21001)
            bends.append(dict(wall=20 if south else 21,contactTick=t,gridTarget=point,
                              original=turn(f),changed=turn(g),candidateGapMm=round(gap(g),5)))
        report[key]=dict(cells=len(a['plans'][0]['cells']),firstChange=first,
                         lastTick=[f[-1]['tick'],g[-1]['tick']],bends=bends)
    check(sum(len(v['bends'])for v in report.values())==29,'historical contacts')
    return report

def jitter(a,b):
    from collections import Counter
    check(a['intervals']==b['intervals'] and len(a['trials'])==len(b['trials'])==2048,'jitter coverage')
    keys=('east','id','facing','schedule','phase','plans')
    pairs=list(zip(a['trials'],b['trials'],strict=True))
    check(len({tuple(t[k]for k in keys[:-1])for t in a['trials']})==2048,'duplicate starting condition')
    for old,new in pairs:
        check(all(old[k]==new[k] for k in keys),'different plan')
        check(len(new['plans'])==1 and all(v['arrived'] and v['miss']<=.8 for v in (old,new)),'stress arrival')
        if not new['east']:check(old==new and not new['contacts'],'west replay')
        else:
            walls={w for e in new['contacts']for w in e['blocks']}
            check(walls<={w for e in old['contacts']for w in e['blocks']} and
                  not walls.intersection({20,21}),'new or unresolved contact')
    def counts(records):
        return dict(sorted(Counter(str(k) for v in records for c in v['contacts'] for k in c['blocks']).items()))
    groups=[]
    for east in (True,False):
        for i,intervals in enumerate(a['intervals']):
            cases=[(x,y)for x,y in pairs if x['east']==east and x['schedule']==i]
            check(len(cases)==256,'missing jitter visit')
            old,new=zip(*cases)
            delta=[y['ms']-x['ms']for x,y in cases]
            def touched(v):return {k for c in v['contacts'] for k in c['blocks']}
            changed=Counter(str(k) for x,y in cases for k in touched(y)-touched(x))
            groups.append(dict(east=east,schedule=i,dtMs=intervals,before=counts(old),after=counts(new),
                               changedWallByVisit=dict(changed),unchanged=sum(x==y for x,y in cases),
                               cleared=sum(bool(x['contacts'])and not y['contacts']for x,y in cases),
                               newContactFromClean=sum(not x['contacts']and bool(y['contacts'])for x,y in cases),
                               slower=sum(d>0 for d in delta),faster=sum(d<0 for d in delta),
                               minDeltaMs=min(delta),maxDeltaMs=max(delta),
                               worstMiss=max(y['miss']for y in new),longestIdleMs=max(y['maxDead']for y in new)))
    return groups

EVIDENCE=('before','after','before-stress','after-stress','bench')
def report(raw):
    for phase in ('before','after'):
        records=[raw[phase],raw[phase+'-stress']]+[run for run in raw['bench']['runs']if run['label']==phase]
        check(len(records)==4 and len({(r['server'],r['mapRevision'])for r in records})==1,'mixed publications')
    return dict(builds={phase:{k:raw[phase][k]for k in ('server','mapRevision')} for phase in ('before','after')},
        fixed=fixed(raw['before'],raw['after']),jitter=jitter(raw['before-stress'],raw['after-stress']),
        cpu=performance(raw['bench']),digests={k:receipt(v)for k,v in raw.items()})

def seal(dest):
    dest.mkdir(parents=True,exist_ok=True)
    raw={k:read(WORK/(k+'.json'))for k in EVIDENCE}
    summary=report(raw)
    for k in raw:
        (dest/(k+'.json.gz')).write_bytes(gzip.compress((WORK/(k+'.json')).read_bytes(),compresslevel=6,mtime=0))
    save(dest/'comparison.json',summary)
    verify(dest)

def verify(dest):
    raw={k:gz(dest/(k+'.json.gz')) for k in EVIDENCE}
    result=report(raw)
    check(result==read(dest/'comparison.json'),'offline mismatch')
    print('paired paths, all original contacts, irregular visits and four timing passes verified')

if __name__=='__main__':
    mode=sys.argv[1]
    if mode in ('before','after'):
        pub=Path(sys.argv[2]).resolve()
        build(pub,mode)
        stress(pub,mode)
    elif mode=='stress':
        stress(Path(sys.argv[2]).resolve(),sys.argv[3])
    elif mode=='bench':bench(*sys.argv[2:])
    elif mode=='seal':seal(Path(sys.argv[2]))
    elif mode=='verify':verify(Path(sys.argv[2]))
    else:raise ValueError(mode)
