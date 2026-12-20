"""Replay controlled high-latency steps against the unchanged movement integrator."""
from pathlib import Path
import os, sys, math, gzip
from collections import Counter
import keelturn_traces as k
from keelturn_traces import QA,ARCH,run,read,save,receipt,check,gz,binary

WORK=QA.parents[1]/'.local-check/breakwater-trace'
k.WORK=WORK
PHASES=('before','after')
BURST=(3,71,36,100,5,43,2,56)

def harness():
    source=(QA/'keelturn_traces.cs').read_text(encoding='utf8')
    # Reuse the standard four-schedule stress test. Use its last schedule
    # for the detailed traces, retaining the old 60 Hz loop as a control.
    start=source.index('var traces=')
    head,trace=source[:start],source[start:]
    edits=[
        ('var traces=', 'int[] intervalsMs=[3,71,36,100,5,43,2,56];\nvar traces='),
        ('var start=BotPoint.At(actor);','var start=BotPoint.At(actor);\n    int stamp=0;'),
        ('var now=TimeSpan.FromSeconds(tick/60d);',
         'int dt=intervalsMs[tick%8];\n        var now=TimeSpan.FromMilliseconds(stamp);'),
        ('actor.Move(1d/60,world);','actor.Move(dt/1000d,world);'),
        ('new{tick,actor.X','new{tick,dt,ms=stamp,actor.X'),
        ('prev,route.Cursor','speed=Math.Sqrt(Math.Pow(Inputs.VX(motion),2)+Math.Pow(Inputs.VZ(motion),2)),prev,route.Cursor'),
        ('if(route.Arrived)break;','stamp+=dt;\n        if(route.Arrived)break;'),
        ('goal,traces','goal,intervalsMs,traces'),
    ]
    for old,new in edits:
        check(trace.count(old)==1,'Keelturn driver changed: '+old)
        trace=trace.replace(old,new)
    # Keep the original 60 Hz control as a separate run.
    split=head.index('if(args.Length==3')
    # Keep the stopwatch calls themselves intact. Add a burst batch beside
    # each standard batch so a timing run also reaches the affected turns.
    bench=head.index('if(args.Length==3&&args[2]=="bench")')
    timing=head[bench:]
    for old,new in [
        ('foreach(bool east','foreach(bool burst in new[]{false,true})\n    foreach(bool east'),
        ('for(int tick=0;','int elapsed=0;\n            for(int tick=0;'),
        ('var now=TimeSpan.FromSeconds(tick/60d);',
         'int dt=benchmarkIntervals[tick%8];\n                var now=burst?TimeSpan.FromMilliseconds(elapsed):TimeSpan.FromSeconds(tick/60d);\n                elapsed+=dt;\n                var seconds=burst?dt/1000d:1d/60;'),
        ('actor.Move(1d/60,world);','actor.Move(seconds,world);'),
        ('new{round,east,','new{round,east,burst,'),
        ('var batches=', 'int[] benchmarkIntervals=[3,71,36,100,5,43,2,56];\n    var batches='),
    ]:
        check(timing.count(old)==1,'timing driver changed')
        timing=timing.replace(old,new)
    head=head[:bench]+timing
    extra=(QA/'breakwater_trace.cs').read_text(encoding='utf8')
    orig=source[start:source.index('static class Inputs')]
    prefix='if(args.Length==3&&args[2]=="regular"){\n'+orig+'\nreturn;\n}'
    # A sibling block keeps the original variable names in scope.
    return head[:split]+extra+'\n'+head[split:]+prefix+'\n{\n'+trace.replace('static class Inputs','}\nstatic class Inputs')

def build(pub,phase):
    folder=WORK/phase
    folder.mkdir(parents=True,exist_ok=True)
    spec=(QA/'wheeltrack_checks.csproj').read_text()
    project=folder/'Visitor.csproj'
    project.write_text(spec.replace('wheeltrack_checks.cs','Visitor.cs'))
    (folder/'Visitor.cs').write_text(harness(),encoding='utf8')
    run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj',
        '-o',folder/'bin',f'-p:GameDir={pub}','-v:q')
    run('dotnet',binary(phase),pub,WORK/(phase+'.json'))

def perturb(pub,phase):
    run('dotnet',binary(phase),pub,WORK/(phase+'-regular.json'),'regular')
    run('dotnet',binary(phase),pub,WORK/(phase+'-vary.json'),'vary',WORK/'before-stress.json')

def performance(data):
    def subset(burst):
        selected=[dict(t,batches=[a for a in t['batches']if a['burst']==burst])for t in data['runs']]
        return k.performance(dict(data,runs=selected))
    return dict(regular=subset(False),burst=subset(True))

def bench(before,after,core='4'):
    import psutil,subprocess
    process=psutil.Process()
    core=int(core)
    check(core in process.cpu_affinity(),'unavailable logical CPU')
    process.cpu_affinity([core])
    readings=[]
    for index,label in enumerate(k.ORDER):
        pub=Path(before if label=='before' else after).resolve()
        dest=WORK/f'time-{index}.json'
        subprocess.run(['dotnet',binary(label),pub,dest,'bench'],check=True,
                       env=dict(os.environ,DOTNET_TieredCompilation='0',DOTNET_PROCESSOR_COUNT='1'))
        readings.append(dict(label=label,**read(dest)))
    data=dict(core=core,order=list(k.ORDER),runs=readings)
    save(WORK/'bench.json',data)
    print(performance(data))

def desiredX(row):
    a,b=row['vx0'],row['vz0']
    f,s,y=row['forward'],row['strafe'],row['yaw']
    scale=6./max(1,math.hypot(f,s))
    dx=(f*math.sin(y)+s*math.cos(y))*scale-a
    dz=(f*math.cos(y)-s*math.sin(y))*scale-b
    tau=math.hypot(dx,dz)/(30 if f or s else 60)
    dt=row['dt']*.001
    ramp=min(dt,tau)
    v=a+dx*(ramp/tau if tau else 1)
    return (a+v)*ramp/2+(dt-ramp)*v

def flat(trace,stress):
    # Independently integrate the lateral displacement on a flat deck. The
    # visitor walks without recoil, knockback, sprint or stance modifiers.
    check(tuple(trace['intervalsMs'])==BURST,'burst clock')
    signed={t['id']:t for t in stress['trials']if t['east']and t['phase']==0
            and not t['facing'] and t['schedule']==3}
    check(signed.keys()==trace['traces'].keys()and len(signed)==16,'seat coverage')
    collisions={}
    for key,track in trace['traces'].items():
        run=signed[key]
        plan,=track['plans']
        check(run['plans']==[receipt(plan['cells'])],'recorded cells')
        check(track['model']=='fitter'and track['activeSlot']==19,'equipment')
        hit=[]
        elapsed=0
        vx=vz=0.
        x=track['start']['x']
        for i,row in enumerate(track['frames']):
            dt=BURST[i%8]
            check((row['tick'],row['dt'],row['ms'])==(i,dt,elapsed),'time')
            check((row['vx0'],row['vz0'])==(vx,vz),'velocity')
            elapsed+=dt
            actual=row['x']-x
            desired=desiredX(row)
            if row['contacts']!=len(hit):
                witness=run['contacts'][len(hit)]
                check(row['contacts']==len(hit)+1 and witness['tick']==i and witness['x']==row['x']
                      and witness['z']==row['z'] and witness['cursor']==row['cursor'],'touch witness')
                check(desired>actual and row['vx']==0,'horizontal clip')
                hit.append(dict(tick=i,wall=witness['blocks'][0],entrySpeed=vx,
                                requestedMm=1000*desired,travelMm=1000*actual,clippedMm=1000*(desired-actual)))
            else:check(abs(desired-actual)<1e-10,'unexpected horizontal input')
            x,vx,vz=row['x'],row['vx'],row['vz']
            check(abs(math.hypot(vx,vz)-row['speed'])<1e-10,'speed mismatch')
        check(len(hit)==len(run['contacts']) and elapsed==run['ms'] and
              len(track['frames'])==run['tick']+1,'arrival')
        collisions[key]=hit
    return collisions

def tracks(before,after,old,new):
    hits=flat(before,old)
    revised=flat(after,new)
    check({k for k,v in hits.items() if v}=={'c4','c6','a2','a8'},'original impacts')
    check(before['goal']==after['goal'],'same destination')
    result={}
    for key,a in before['traces'].items():
        z=after['traces'][key]
        check(a['start']==z['start'] and a['plans']==z['plans'],'route')
        f,g=a['frames'],z['frames']
        first=next((i for i,(q,r)in enumerate(zip(f,g))if q!=r),None)
        def duration(s):return s[-1]['ms']+s[-1]['dt']
        turns=[]
        for hit in hits[key]:
            point=f[hit['tick']]['target']
            def turn(seq):
                j=next(i for i,v in enumerate(seq) if v['target']==point)
                # On the segment after turning, track how close the centre gets
                # to the contact plane found on the matching original run.
                run=[v for v in seq if v['target']==point]
                gap=f[hit['tick']]['x']-max(v['x']for v in run)
                return dict(tick=j,vx=seq[j]['vx0'],forward=seq[j]['forward'],gapMm=gap*1000)
            turns.append(dict(**hit,target=point,before=turn(f),after=turn(g)))
        result[key]=dict(cells=len(a['plans'][0]['cells']),firstChange=first,turns=turns,newHits=revised[key],
                         lastTick=[f[-1]['tick'],g[-1]['tick']],elapsedMs=[duration(f),duration(g)])
    return result

def counts(records):
    return dict(sorted(Counter(str(w)for r in records for c in r['contacts']for w in c['blocks']).items()))

def label(row):
    return row['id'],row['phase'],row['facing']

def variations(data,schedules,old):
    expected={label(t):t for t in old['trials']if t['contacts']}
    seats={label(t):t for t in schedules['trials'] if t['east'] and t['schedule']==3}
    check(len(expected)==len(data['runs'])==64 and tuple(data['clockMs'])==BURST,'perturbation schedule')
    cases={}
    for run in data['runs']:
        key=label(run)
        base,control=expected[key],seats[key]
        check([c['tick']for c in base['contacts']]==[run['t26'],run['t22']],'event clock')
        timing=dict(whole71=-1,whole100=-1,first71=run['t26']-1,first100=run['t26']+1,
                    second71=run['t22']-2,second100=run['t22'])
        check(timing.keys()==run['sets'].keys(),'cases')
        for name,s in run['sets'].items():
            check(timing[name]==s['at'] and name.endswith(str(s['original'])),'changed step schedule')
            for duration,r in zip(data['variations'],s['results'],strict=True):
                check(duration==r['replacement'] and r['plans']==base['plans'],'cells')
                check(r['arrived'] and r['miss']<=.8,'actual destination')
                if duration==s['original']:
                    check(all(r[k]==control[k]for k in ('tick','ms','miss','arrived','plans','maxDead')),
                          'no-op replacement')
                    check(r['contacts']==[{k:v for k,v in c.items()if k!='from'}for c in control['contacts']],
                          'no-op contacts')
                cases[key,name,duration]=r
    check(len(cases)==3456,'perturbation coverage')
    return cases

def varied(old,new,a,b):
    x=variations(old,a,a)
    y=variations(new,b,a)
    check(x.keys()==y.keys(),'conditions')
    summary=[]
    for name,d in dict.fromkeys((case,dt) for _,case,dt in x):
        pairs=[(x[k],y[k])for k in x if k[1:]==(name,d)]
        check(len(pairs)==64,'seats')
        p,q=zip(*pairs)
        diff=[v['ms']-u['ms']for u,v in pairs]
        delta=Counter(block for u,v in pairs for block in counts([v]).keys()-counts([u]).keys())
        summary.append(dict(case=name,ms=d,before=counts(p),after=counts(q),newWallByVisit=dict(delta),
                            unchanged=sum(u==v for u,v in pairs),minDeltaMs=min(diff),maxDeltaMs=max(diff),
                            newFromClean=sum(not u['contacts']and bool(v['contacts'])for u,v in pairs),
                            worstMiss=max(v['miss']for v in q),maxDead=max(v['maxDead']for v in q)))
    check(not any(row['newFromClean'] or row['newWallByVisit'] for row in summary),'new contact')
    deltas=Counter(y[key]['ms']-d['ms'] for key,d in x.items())
    return dict(original=counts(x.values()),candidate=counts(y.values()),samePlans=len(x),
                cleared=sum(bool(r['contacts']) and not y[key]['contacts'] for key,r in x.items()),
                stillTouched=sum(bool(r['contacts'])for r in y.values()),
                differencesMs={str(dt):n for dt,n in sorted(deltas.items())},grid=summary)

STEMS=('','-stress','-vary')

def regular(regulars):
    # Reuse the committed tape if the traces (including every input) still
    # agree. Timing tests exercise the same kernel at 60 Hz separately.
    prior=gz(ARCH/'keelturn/traces/after.json.gz')
    for r in regulars:
        check(r==dict(prior,server=r['server'],mapRevision=r['mapRevision']),'changed regular path')
    return dict(unchanged=len(prior['traces']),ticks=sum(len(s['frames']) for s in prior['traces'].values()),
                sha256=receipt(prior['traces']))

def report(raw):
    bench=raw['bench']
    for phase in PHASES:
        docs=[raw[phase+suffix]for suffix in STEMS]+[t for t in bench['runs']if t['label']==phase]
        check(len(docs)==5 and len({(d['server'],d['mapRevision']) for d in docs})==1,'mixed editions')
    prior=gz(ARCH/'keelturn/traces/after-stress.json.gz')
    a,b=raw['before-stress'],raw['after-stress']
    check(a==dict(prior,server=a['server'],mapRevision=a['mapRevision']),'archived baseline changed')
    jitter=k.jitter(a,b)
    check(sum(len(v['contacts']) for v in a['trials'])==128 and not any(v['contacts'] for v in b['trials']),
          'primary contacts')
    check(all((u['tick'],u['ms'])==(v['tick'],v['ms'])for u,v in zip(a['trials'],b['trials'],strict=True)),
          'primary arrival clock')
    track=tracks(raw['before'],raw['after'],a,b)
    variations_=varied(raw['before-vary'],raw['after-vary'],a,b)
    compare=performance(bench)
    reference=gz(ARCH/'keelturn/traces/after.json.gz')
    for phase in PHASES:
        rebuilt=dict(reference,server=raw[phase]['server'],mapRevision=raw[phase]['mapRevision'])
        check(receipt(rebuilt)==raw['regular'][phase],'regular recording digest')
    reg=dict(unchanged=len(reference['traces']),ticks=sum(len(t['frames'])for t in reference['traces'].values()),
             sha256=receipt(reference['traces']))
    check(all(r['maxSteerBytes']==0 for test in compare.values()for rows in test.values()for r in rows),
          'steering allocated')
    for index,phase in enumerate(k.ORDER):
        for east,direction in ((True,'east'),(False,'west')):
            visits=[r for r in raw[phase+'-stress']['trials'] if r['schedule']==3 and
                    r['phase']==0 and r['east']==east and not r['facing']]
            row=compare['burst'][direction][index]
            check(row['ticksPerBatch']==sum(v['tick']+1 for v in visits) and
                  row['contactsPerBatch']==sum(len(v['contacts']) for v in visits),'timing path')
    return dict(builds={s:{key:raw[s][key]for key in ('server','mapRevision')}for s in PHASES},
        regular=reg,phaseZero=track,jitter=jitter,perturbation=variations_,cpu=compare,
        digests={name:receipt(body) for name,body in raw.items()})

def seal(dest):
    items={s+w:read(WORK/(s+w+'.json'))for s in PHASES for w in STEMS}
    items['bench']=read(WORK/'bench.json')
    standard=[read(WORK/(s+'-regular.json'))for s in PHASES]
    regular(standard)
    items['regular']={s:receipt(t)for s,t in zip(PHASES,standard,strict=True)}
    check(all(r['server']==items[s]['server'] and r['mapRevision']==items[s]['mapRevision']
              for s,r in zip(PHASES,standard,strict=True)),'regular publication')
    summary=report(items)
    dest.mkdir(parents=True,exist_ok=True)
    for k in items:
        if k=='regular':
            save(dest/'regular.json',items[k])
            continue
        (dest/(k+'.json.gz')).write_bytes(gzip.compress((WORK/(k+'.json')).read_bytes(),compresslevel=6,mtime=0))
    save(dest/'comparison.json',summary)
    verify(dest)

def verify(dest):
    items={s+w:gz(dest/(s+w+'.json.gz'))for s in PHASES for w in STEMS}
    items['bench']=gz(dest/'bench.json.gz')
    items['regular']=read(dest/'regular.json')
    summary=report(items)
    check(summary==read(dest/'comparison.json'),'changed report')
    print('Verified paired traces, 2,048 schedules, 3,456 controlled visits and four CPU passes')

if __name__=='__main__':
    op=sys.argv[1]
    arg=Path(sys.argv[2]).resolve()
    if op in PHASES:
        build(arg,op)
        k.stress(arg,op)
        perturb(arg,op)
    elif op=='vary':
        perturb(arg,sys.argv[3])
    elif op=='bench':bench(*sys.argv[2:])
    elif op=='seal':seal(arg)
    elif op=='verify':verify(arg)
    else:raise ValueError(op)
