"""Frostwheel floor contacts on published players, planners and maps."""
import gzip, math, sys
from pathlib import Path
from collections import Counter
from fanlight_routes import QA, ARCH, run, check, receipt, save, read, gz

WORK=QA.parents[1]/'.local-check/icebound-trace'
PRIOR=ARCH/'keelturn/checks/regression.json'
PHASES=('before','after')

def binary(tag):
    return WORK/tag/'bin/BotNavigationChecks.dll'

def build(tag,pub):
    folder=WORK/tag
    folder.mkdir(parents=True,exist_ok=True)
    project=folder/'Visitor.csproj'
    template=(QA/'wheeltrack_checks.csproj').read_text()
    project.write_text(template.replace('wheeltrack_checks.cs',(QA/'icebound_trace.cs').as_posix()))
    run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj',
        '-o',folder/'bin',f'-p:GameDir={pub}','-v:q')
    run('dotnet',binary(tag),pub,WORK/(tag+'.json'),'trace',PRIOR)
    run('dotnet',binary(tag),pub,WORK/(tag+'-burst.json'),'burst',PRIOR)
    run('dotnet',binary(tag),pub,WORK/(tag+'-rates.json'),'rates',PRIOR)

ORDER=('before','after','after','before')

def benchmark(before,after,core='4'):
    import subprocess,os,psutil
    core=int(core)
    process=psutil.Process()
    check(core in process.cpu_affinity(),'unavailable CPU')
    process.cpu_affinity([core])
    records=[]
    for i,phase in enumerate(ORDER):
        path=WORK/f'bench-{i}.json'
        pub=Path(before if phase=='before'else after).resolve()
        subprocess.run(['dotnet',binary(phase),pub,path,'bench',PRIOR],check=True,
                       env=dict(os.environ,DOTNET_PROCESSOR_COUNT='1',DOTNET_TieredCompilation='0'))
        records.append(dict(phase=phase,**read(path)))
    save(WORK/'bench.json',dict(core=core,runs=records))

def timings(data,rates):
    from statistics import median
    output={}
    for burst in (False,True):
        samples=[]
        for expected,run_ in zip(ORDER,data['runs'],strict=True):
            check(expected==run_['phase'],'benchmark order')
            rows=[r for r in run_['batches']if r['burst']==burst]
            check([r['round']for r in rows]==list(range(13)),'incomplete timing')
            trials=[r for r in rates[expected]['trials'][:1924] if not r['fixedYaw'] and not r['phase']
                    and (r['schedule']==3 if burst else r['hz']==60)]
            steps=sum(r['tick']+1 for r in trials)
            events=sum(len(r['contacts'])for r in trials)
            check(len(trials)==26 and all(r['steps']==steps and r['contacts']==events for r in rows),
                  'benchmark differs from route replay')
            def clock(key,gain,basis):
                return round(median(s[key]for s in rows)*gain/run_['frequency']/basis,3)
            samples.append(dict(planUs=clock('plan',1e6,26),steerNs=clock('steer',1e9,steps),
                                steerUsPerVisit=clock('steer',1e6,26),moveNs=clock('move',1e9,steps),
                                planBytesPerBatch=median(r['planBytes']for r in rows),
                                peakSteerBytes=max(r['allocated']for r in rows),steps=steps,contacts=events))
        output['burst'if burst else 'regular']=samples
    return output

def identity(t):
    return t['name'],t['fixedYaw'],t['hz'],t['schedule'],t['phase']

def check_rates(data):
    old,new=(data[p]for p in PHASES)
    check(old['rates']==new['rates']==[20,30,40,50,60] and old['schedules']==new['schedules'],'schedules')
    check(len(old['trials'])==len(new['trials'])==64*74,'rate coverage')
    original={f"{r['team'][0]}{r['slot']+1}/{r['target']}"for r in
              read(PRIOR)['turns']['unchangedContacts']if r['world']=='montreal'}
    by_clock={}
    identities=set()
    for i,(a,b) in enumerate(zip(old['trials'],new['trials'],strict=True)):
        key=identity(a)
        check(identity(b)==key and key not in identities,'repeated condition')
        identities.add(key)
        check(len(a['plans'])==1 and a['plans']==b['plans'],'different grid path')
        check(all(v['arrived']and v['miss']<=.8 and all(f['valid'] for f in v['footing'])for v in (a,b)),
              'invalid movement or failed arrival')
        for state in (a,b):
            check(state['counts']['steps']==state['tick']+1,'incomplete sweep')
            check(all(not p['grounded'] and p['y']>p['floor'] for p in state['footing']),'ground mismatch')
        check((i<1924)==(a['name'] in original),'historical group')
        clock='fixed'+str(a['hz'])if a['hz']else 'irregular'+str(a['schedule'])
        by_clock.setdefault((i<1924,clock),[]).append((a,b))
    def count(rows):
        return dict(visits=len(rows),events=sum(len(v['contacts'])for v in rows),
                    sweeps={k:sum(v['counts'][k]for v in rows)for k in rows[0]['counts']},
                    affected=sum(bool(v['contacts'])for v in rows),
                    walls=dict(Counter(str(w)for v in rows for c in v['contacts']for w in c['blocks'])),
                    inAir=sum(bool(v['footing'])for v in rows),airSteps=sum(len(v['footing'])for v in rows),
                    maxMissM=max(v['miss']for v in rows))
    groups=[]
    for (historic,clock),pairs in by_clock.items():
        a,b=zip(*pairs)
        delta=[v['elapsedMs']-u['elapsedMs']for u,v in pairs]
        check(len(a)==(26 if historic else 38)*(2 if a[0]['hz']else 16),'rates')
        groups.append(dict(historic=historic,clock=clock,before=count(a),after=count(b),
                           revisedAir=sum(u['footing']!=v['footing']for u,v in pairs),
                           same=sum(x==y for x,y in pairs),earlier=sum(d<0 for d in delta),later=sum(d>0 for d in delta),
                           minDeltaMs=min(delta),maxDeltaMs=max(delta),sameTick=sum(x['tick']==y['tick'] for x,y in pairs),
                           newFromClean=sum(not x['contacts']and bool(y['contacts'])for x,y in pairs)))
    return dict(groups=groups,samePlans=len(identities),before=count(old['trials']),after=count(new['trials']))

def ledge(surfaces,radius,row):
    d=row['detail']
    check(d['wallX']==d['desiredX']==row['x'] and d['wallZ']==d['desiredZ'] and
          not(d['dropX'] or d['dropZ']) and row['z']==d['z']<d['desiredZ'],'wall or drop')
    # Ground sweep runs after X has advanced. The native pre-step Z and
    # desired Z are both within one player radius of the raised edge.
    for i,s in enumerate(surfaces):
        low=s['x']-s['width']/2
        boundary=s['z']-s['depth']/2
        if low<=row['x']<=low+s['width'] and 0<=boundary-d['z']<=radius:
            fraction=(row['x']-low)/s['width']if s['axis']=='x'else 0
            h=s['startY']+(s['endY']-s['startY'])*fraction
            check(h>d['y']+1e-8 and i in (5,6)and row['vz']==0,'not a raised edge')
            return dict(index=i,edgeZ=boundary,riseM=h-d['y'],clippedMm=1000*(d['desiredZ']-row['z']))
    raise AssertionError('no supporting edge')

def movement(track,calendar):
    controls={r['name']:r for r in calendar['trials'] if r['hz']==60 and not r['fixedYaw']}
    for name,visit in track['traces'].items():
        plan,=visit['plans']
        trials=controls[name]
        check(trials['plans']==[receipt(plan['cells'])],'recorded plan')
        frames=visit['frames']
        check(trials['tick']==len(frames)-1 and len(trials['contacts'])==frames[-1]['contacts'],'recorded arrival')
        counts=trials['counts']
        check(sum(r['detail']is not None for r in frames)==counts['floorZ'] and
              not (counts['wallX']or counts['wallZ']or counts['floorX']),'independent clip counts')
        vx=vz=0.
        for i,r in enumerate(frames):
            check(r['tick']==i and (r['vx0'],r['vz0'])==(vx,vz),'history')
            vx,vz=r['vx'],r['vz']
            check(abs(math.hypot(vx,vz)-r['speed'])<1e-10,'speed')
            if r['target'] is not None:
                check(r['target']==plan['points'][r['cursor']],'turn target')
            if r['detail']:
                check(i and (r['detail']['x'],r['detail']['z'])==(frames[i-1]['x'],frames[i-1]['z']),'previous pose')
    check(len(track['traces'])==26 and track['radius']==.45,'visits')

def detailed(tapes,calendars):
    for tag in PHASES:
        movement(tapes[tag],calendars[tag])
    old,new=(tapes[s]for s in PHASES)
    check(old['surfaces']==new['surfaces'],'floor changed')
    report={}
    old_events=[e for e in read(PRIOR)['turns']['unchangedContacts']if e['world']=='montreal']
    surfaces=Counter()
    for item in old_events:
        name=f"{item['team'][0]}{item['slot']+1}/{item['target']}"
        before,after=(r['traces'][name]for r in (old,new))
        for key in ('team','slot','start','model','activeSlot','goal','plans'):
            check(before[key]==after[key],'different inputs')
        f,g=before['frames'],after['frames']
        stop,=item['events']
        t=stop['tick']
        check([stop[k]for k in 'XYZ']==[f[t][k]for k in 'xyz']and
              f[t-1]['contacts']==0 and f[t]['contacts']==f[-1]['contacts']==1,'earlier incident')
        clip=[(r['tick'],ledge(old['surfaces'],old['radius'],r))for r in f if r['detail']]
        surfaces.update(str(c['index'])for _,c in clip)
        check([v for v,_ in clip]==list(range(t,t+len(clip))),'disjoint clips')
        step=next(q['tick']for q in f if q['cursor']==f[t]['cursor'])
        route=before['plans'][0]
        first=next((i for i,(p,q)in enumerate(zip(f,g)) if p!=q),None)
        details=[r for r in g if r['detail']]
        report[name]=dict(tick=t,previousCell=route['cells'][f[step]['prev']],
            targetCell=route['cells'][f[t]['cursor']],target=f[t]['target'],turnStep=step,
            first=clip[0][1],lastStep=clip[-1][0],clips=len(clip),newClips=len(details),
            firstDifference=first,arrival=[len(f)-1,len(g)-1],contacts=[f[-1]['contacts'],g[-1]['contacts']])
    check(surfaces=={'5':1449,'6':510},'original clipped steps')
    return dict(contacts=report,clipBySurface=dict(surfaces),steps={p:sum(len(v['frames']) for v in t['traces'].values())
                                                              for p,t in tapes.items()})

NAMES=('before','after','before-rates','after-rates','before-burst','after-burst','bench')

def overshoot(raw,rates):
    name='c2/opposing-spawn'
    turns={}
    for tag in PHASES:
        tape=raw[tag+'-burst']['traces'][name]
        visit=next(q for q in rates[tag]['trials']if q['name']==name and q['schedule']==3 and
                   q['phase']==0 and not q['fixedYaw'])
        seq=tape['frames']
        check(seq[-1]['tick']==visit['tick'] and seq[-1]['contacts']==len(visit['contacts'])
              and [receipt(tape['plans'][0]['cells'])]==visit['plans'],'C2 timing replay')
        turns[tag]=[next(v['tick']for v in seq if v['cursor']==j)for j in (100,113,114,118,137)]
    samples=[]
    for tick in (215,247):
        p,q=seq[tick-1:tick+1]
        x,z=(p['target'][k]for k in ('x','z'))
        dx,dz=q['x']-p['x'],q['z']-p['z']
        scale=((x-p['x'])*dx+(z-p['z'])*dz)/(dx*dx+dz*dz)
        start=math.hypot(x-p['x'],z-p['z'])
        end=math.hypot(x-q['x'],z-q['z'])
        nearest=math.hypot(x-p['x']-scale*dx,z-p['z']-scale*dz)
        check(0<scale<1 and nearest<.075<min(start,end) and p['target']==q['target'],'swept interval')
        samples.append(dict(tick=tick,target=p['target'],startMm=start*1000,endMm=end*1000,nearestMm=nearest*1000))
    return dict(name=name,schedule=3,phase=0,cursors=[100,113,114,118,137],turns=turns,segments=samples)

def report(raw):
    tapes={s:raw[s]for s in PHASES}
    calendars={s:raw[s+'-rates']for s in PHASES}
    for tag,tape in tapes.items():
        tests=[calendars[tag],raw[tag+'-burst']]+[r for r in raw['bench']['runs']if r['phase']==tag]
        check(len(tests)==4 and all(r['server']==tape['server'] and r['mapRevision']==tape['mapRevision']
                                  for r in tests),'mixed packages')
    comparison=detailed(tapes,calendars)
    rates=check_rates(calendars)
    check(all(not visit['newClips'] and visit['contacts']==[1,0] for visit in comparison['contacts'].values()),
          '60 Hz contacts or clipped travel')
    check(rates['before']['sweeps']==dict(steps=2694346,wallX=0,wallZ=4,floorX=0,floorZ=108390)
          and rates['before']['airSteps']==36,'original anomalies')
    check(rates['after']['sweeps']==dict(steps=2697232,wallX=0,wallZ=0,floorX=0,floorZ=0)
          and not (rates['after']['events'] or rates['after']['airSteps']),'remaining sweep or footing issue')
    check(sum(g['same']for g in rates['groups']if not g['historic'])==2812,'changed controls')
    burst=overshoot(raw,calendars)
    perf=timings(raw['bench'],calendars)
    check(all(not u['peakSteerBytes']for turns in perf.values()for u in turns),'steering allocation')
    return dict(builds={s:{k:r[k]for k in ('server','mapRevision')}for s,r in tapes.items()},
                replay=comparison,rates=rates,timing=perf,burst=burst,digests={k:receipt(v)for k,v in raw.items()})

def seal(dest):
    records={key:read(WORK/(key+'.json'))for key in NAMES}
    summary=report(records)
    dest.mkdir(parents=True,exist_ok=True)
    for name in NAMES:
        source=(WORK/(name+'.json')).read_bytes()
        (dest/(name+'.json.gz')).write_bytes(gzip.compress(source,compresslevel=6,mtime=0))
    save(dest/'comparison.json',summary)
    verify(dest)

def verify(dest):
    rows={name:gz(dest/(name+'.json.gz'))for name in NAMES}
    result=report(rows)
    check(result==read(dest/'comparison.json'),'report mismatch')
    print('Verified',result['replay']['steps'],result['rates']['before'],result['rates']['after'])

if __name__=='__main__':
    op=sys.argv[1]
    arg=Path(sys.argv[2]).resolve()
    if op in PHASES:
        build(op,arg)
    elif op=='bench':benchmark(*sys.argv[2:])
    elif op=='seal':seal(arg)
    elif op=='verify':verify(arg)
    else:raise ValueError(op)
