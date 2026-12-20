"""Private Salt Archive trial. Distinguish parallel catch-up from a crossing."""
from argparse import ArgumentParser
from pathlib import Path
from statistics import median
from math import ceil
import json
import hashlib
import os
import reedwax_salt as reed
from reedwax_salt import brake,prior,bench,ORDERS,QA,zipped,spans

RULES=('half','fixed','project','clear')
HERE=bench.ARCHIVE/'sealcut/salt'


def build(pub,work):
    reed.build(pub,work)
    s=(work/'PairDriver.cs').read_text()
    def swap(a,b):
        nonlocal s
        s=bench.replace(s,a,b)
    swap('REEDWAX_MODE','SEALCUT_MODE')
    swap(json.dumps(reed.RULES),json.dumps(RULES))
    start=s.index('            if ((o.StartMs switch')
    end=s.index('            foreach (bool allyFirst',start)
    s=s[:start]+'''
            bool extra=mode=="all" || mode=="edge";
            if (!extra && (o.StartMs switch {2628=>3,2640=>54,2734=>1,2750=>1,2800=>0,_=>-1})!=o.BurstMs.FirstOrDefault()) continue;
            bool focus=mode=="focus";
            for (int target=extra?0:398;target<=(extra?0:409);++target)
            foreach(var (change,second) in new[]{(1,100),(100,1),(33,75),(75,33),(75,100),(100,75)})
            for(int repetition=0;repetition<(timing?24:1);++repetition)
            if (extra ? change==1 : (!timing && !focus || (target==(o.StartMs==2640?398:405) &&
                ((change==75 && second==100) || (change==100 && second==75)))))
'''+s[end:]
    swap('if (i==target) dt=change*3; else if (i==target+1) dt=second*3;',
         'if (!extra) { if (i==target) dt=change*3; else if (i==target+1) dt=second*3; }')
    swap('var phase=new Phase();','var phase=new Phase(); var follower=new CatchUp();')
    swap('brake==0)','brake==0 && follower.Brake==0)')
    swap('forecast==null && (rule=="ahead" || rule=="urgent")','forecast==null')
    start=s.index('                                long at=0,used=0;')
    end=s.index('                                early=forecast!=null;',start)
    s=s[:start]+'''                                forecast=Brake.Check(phase,a,b,world,points,false,ref scans);
'''+s[end:]
    swap('bool observe=!timing && (focus || brake!=0 || (rule=="native" && elapsed>=start));',
        '''if (watch && brake==0 && rule!="half" && follower.Resume==0)
                        {
                            long at=0,used=0;
                            if (profile) { used=GC.GetAllocatedBytesForCurrentThread(); at=Stopwatch.GetTimestamp(); }
                            follower.Update(rule,a,b,points,world,i,elapsed,phase,focus);
                            if (profile)
                            {
                                ticks+=Stopwatch.GetTimestamp()-at;
                                allocated+=GC.GetAllocatedBytesForCurrentThread()-used;
                                ++attempts;
                            }
                        }
                        bool observe=!timing && (focus || follower.Brake!=0 ||
                            (!extra && rule=="half" && elapsed>=start));''')
    swap('phase.Decisions,phase.Probes','follower,phase.Probes')
    swap('attempts,ticks,allocated','attempts,ticks,allocated,follower')
    swap('mode=="tail" && finish==0','o.AllySlot==5 && o.StartMs>=2500 && finish==0')
    (work/'Follow.cs').write_bytes(s.encode())
    src=(QA/'loomshade_brake.cs').read_text()
    (work/'Half.cs').write_bytes(bench.replace(src,'if (gap>Arena.PlayerRadius)','if (gap>.500)').encode())
    exe=bench.original.tw.build(work,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        work/'Follow.cs',QA/'loomshade_salt.cs',work/'Half.cs',QA/'sealcut_salt.cs'])
    (work/'exe.txt').write_text(str(exe))


def capture(pub,work,mode):
    pub,work=pub.resolve(),work.resolve()
    if mode=='focus':
        build(pub,work)
    assert (work/'server.sha256').read_text()==hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()
    os.environ['SEALCUT_MODE']=mode
    bench.original.run('dotnet',(work/'exe.txt').read_text(),pub,work/(mode+'.json'),'wide')


def secondary(pub,work):
    # Independent one-interval controls and deliberately held inputs. Both
    # use the same candidate code and initial conditions as the paired run.
    pub,work=pub.resolve(),work.resolve()
    src=(work/'Follow.cs').read_text()
    prefix=src[:src.index('            bool extra=')]
    tail=src[src.index('            foreach (bool allyFirst'):]
    src=prefix+'''
            bool idle=mode=="idle",extra=false,focus=false;
            if ((o.StartMs switch {2628=>3,2734=>1,2750=>1,_=>-1})!=o.BurstMs.FirstOrDefault()) continue;
            for (int target=idle?405:398;target<=(idle?405:425);++target)
            foreach (int change in idle ? new[]{75} : new[]{1,33,75,100})
            foreach (int holder in idle ? new[]{1,2} : new[]{0})
            for (int repetition=0,second=idle?100:0;repetition<1;++repetition)
''' + tail
    src=bench.replace(src,'else if (i==target+1)','else if (idle && i==target+1)')
    src=bench.replace(src,'var follower=new CatchUp();',
                      'int held=0,still=0; var follower=new CatchUp();')
    src=bench.replace(src,'if (watch && rule!="native" && brake==0', '''if(idle && i>=392 && i<415)
                        {
                            Player stopped=holder==1?a:b;
                            stopped.SetInput(0,0,stopped.Yaw);
                            held++;
                            if (stopped.WalkVelocity==(0d,0d)) still++;
                        }
                        if (watch && rule!="native" && brake==0''')
    src=bench.replace(src,'rule,allyDone,finish','rule,holder,held,still,allyDone,finish')
    folder=work/'controls'
    folder.mkdir(exist_ok=True)
    (folder/'Secondary.cs').write_bytes(src.encode())
    exe=bench.original.tw.build(folder,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        folder/'Secondary.cs',QA/'loomshade_salt.cs',work/'Half.cs',QA/'sealcut_salt.cs'])
    for mode in ('single','idle'):
        os.environ['SEALCUT_MODE']=mode
        bench.original.run('dotnet',exe,pub,work/(mode+'.json'),'wide')


def pack(raw):
    for row in raw['rows']:
        first=row['results'][0]
        for r in row['results']:
            if r is not first:
                # Movement of the leader, plans, bookings, and contacts must
                # agree in all branches. Keep any differing ally outcomes.
                for k in ('bookings','end','hits','allyHits','plans','allyPlans','restore','steps','thirds'):
                    assert r[k]==first[k],(k,row['order'],r['rule'])
                    del r[k]
                if not r['follower']['brake']:
                    assert all(first[k]==r[k] for k in ('minGap','allyDone','finish','brake','resume'))
            p=r.pop('samples')
            assert not r.pop('tape') and not r['follower']['journal']
            r['checks']=p['endChecks']
            r['windows']=[[q[k] for k in ('step','elapsed','min','atMs','spans')] for q in p['windows']]
    return raw


def summarize(rows):
    result=dict(count=len(rows),contacts=sum(r['hits'] for r in rows),allyContacts=sum(r['allyHits'] for r in rows))
    for name in (*RULES,'ratio'):
        visits=[r[name] for r in rows]
        cases=[(r['half'],r[name]) for r in rows if r[name]['brake']]
        delays=[b['ally']-a['ally'] for a,b in cases]
        result[name]=dict(active=len(cases),near=sum(bool(v['ms']) for v in visits),
            totalCloseMs=sum(v['ms'] for v in visits),minGap=min(v['minimum'] for v in visits),
            minActive=min((v['minimum'] for u,v in cases),default=None),
            cleared=sum(bool(a['ms']) and not b['ms'] for a,b in cases),
            falseStops=sum(not a['ms'] for a,b in cases),
            longer=sum(b['ms']>a['ms']+1e-7 for a,b in cases),
            closer=sum(b['minimum']<a['minimum']-1e-8 for a,b in cases),
            maxAllyDelay=max(delays,default=0),sumAllyDelay=sum(delays),
            tests=sum(v['tests'] for v in visits),lowSpeedSkips=sum(v['stationary'] for v in visits))
    return result


def record(row,reference=None,base=None):
    o=row['order']
    b=row['results'][0]
    assert [r['rule'] for r in row['results']]==list(RULES)
    if reference:
        assert row['order']==reference['order'] and row['allyFirst']==reference['allyFirst']
        src=reference['results'][2]
        baseline=reference['results'][0]
        for k in ('minGap','end','thirds','steps','calls','brake','resume','probes','early','scans','allyDone'):
            assert b[k]==src[k],(k,o)
        for k in ('bookings','plans','allyPlans','hits','allyHits','restore'):
            assert b[k]==src.get(k,baseline[k])
        pre=base['probes'][0]['windows'] if base else brake.readings(baseline['windows'])
        if src['brake']:
            pre=[q for q in pre if q['step']<src['brake']]+brake.readings(src['windows'])
    else:
        pre=brake.readings(b['windows'])
    z=dict(departure=o['startMs'],slot=o['allySlot']+1,burst=o['burstMs'],target=row['target'],
           change=row['change'],second=row['second'],arrival=b['thirds']/3,
           hits=len(b['hits']),allyHits=len(b['allyHits']),crossing=b['brake'])
    variant=dict(row.get('ratio',row['results'][1]),rule='ratio')
    for r in row['results']+[variant]:
        f=r['follower']
        if f['brake']:
            assert not r['brake'] and f['resume']>f['brake'] and r['finish'] and b['finish']
            assert r['checks']==b['steps']-f['brake']+1
            windows=[w for w in pre if w['step']<f['brake']]+brake.readings(r['windows'])
        else:
            windows=pre
        windows=[q for q in windows if q['elapsed']>=8400]
        periods=spans(windows)
        minimum=min([r['minGap']]+[q['min'] for q in windows])
        assert bool(periods)==(minimum<.9)
        z[r['rule']]=dict(brake=f['brake'],resume=f['resume'],minimum=minimum,ms=sum(v-u for u,v in periods),
                          spans=periods,ally=r['finish']/3 or None,tests=f['tests'],stationary=f['stationary'])
    return z


def misses(pub,work):
    pub,work=pub.resolve(),work.resolve()
    folder=work/'detail'
    folder.mkdir(exist_ok=True)
    s=(work/'Follow.cs').read_text()
    s=s[:s.index('            bool extra=')]+'''
            if (o.StartMs!=2800 || o.BurstMs.Length!=0) continue;
            bool extra=false, focus=true;
            int repetition=0;
            foreach (var (target,change,second) in new[]{(399,75,100),(401,1,100),(401,100,1)})
''' +s[s.index('            foreach (bool allyFirst'):]
    (folder/'Detail.cs').write_bytes(s.encode())
    exe=bench.original.tw.build(folder,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        folder/'Detail.cs',QA/'loomshade_salt.cs',work/'Half.cs',QA/'sealcut_salt.cs'])
    os.environ['SEALCUT_MODE']='focus'
    bench.original.run('dotnet',exe,pub,work/'miss.json','wide')


def ratio(pub,work):
    # Replace the 2 m/s upper bound alone. Preserve the lower bound and
    # 4 m/s minimum following speed, position, and alignment tests.
    pub,work=pub.resolve(),work.resolve()
    alternative=work/'ratio'
    alternative.mkdir(exist_ok=True)
    src=(QA/'sealcut_salt.cs').read_text()
    (alternative/'Ratio.cs').write_bytes(bench.replace(src,'va>2 || vb<4','2*va>vb || vb<4').encode())
    for driver,modes in [(work/'Follow.cs',('pairs','all','edge')),
                         (work/'controls'/'Secondary.cs',('single','idle'))]:
        driver_src=bench.replace(driver.read_text(),json.dumps(RULES),'["half","fixed"]')
        (alternative/'Compare.cs').write_bytes(driver_src.encode())
        exe=bench.original.tw.build(alternative,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
            work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
            alternative/'Compare.cs',QA/'loomshade_salt.cs',work/'Half.cs',alternative/'Ratio.cs'])
        for mode in modes:
            os.environ['SEALCUT_MODE']=mode
            bench.original.run('dotnet',exe,pub,alternative/(mode+'.json'),'wide')



def residual(pub,work):
    pub,work=pub.resolve(),work.resolve()
    scratch=work/'ratio'
    source=bench.replace((work/'Follow.cs').read_text(),json.dumps(RULES),'["half","fixed"]')
    source=bench.replace(source,'bool focus=mode=="focus";',
        '''if (o.AllySlot!=5 || o.StartMs!=1700 || o.BurstMs.Length!=0) continue;
            bool focus=true;''')
    (scratch/'Residual.cs').write_bytes(source.encode())
    exe=bench.original.tw.build(scratch,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        scratch/'Residual.cs',QA/'loomshade_salt.cs',work/'Half.cs',scratch/'Ratio.cs'])
    os.environ['SEALCUT_MODE']='all'
    bench.original.run('dotnet',exe,pub,work/'residual.json','wide')


def collect(work):
    result={}
    for mode in ('pairs','all','edge','single','idle'):
        raw=pack(bench.load(work/(mode+'.json')))
        alternate=pack(bench.load(work/'ratio'/(mode+'.json')))
        for a,b in zip(raw['rows'],alternate['rows'],strict=True):
            assert b['results'][0]==a['results'][0]
            assert all(b[k]==v for k,v in a.items() if k!='results')
            if a['results'][1]!=b['results'][1]:
                a['ratio']=b['results'][1]
        result[mode]=raw
    return result


def clock_key(r):
    return (r['order']['startMs'],r['target'],r['change'],r['second'],r['allyFirst'])


def timed(timing,profile,lookup):
    assert timing['mask']==profile['mask'] and timing['mask'] and not timing['mask']&(timing['mask']-1)
    result={'affinity':timing['mask']}
    ends={k:[] for k in RULES}
    attempts={k:[] for k in RULES}
    for data,instrumented in ((timing,False),(profile,True)):
        counts={}
        for row in data['rows']:
            key=clock_key(row)
            rep=counts.get(key,0)
            counts[key]=rep+1
            for j,r in enumerate(row['results']):
                i=(rep+j)%4
                label=RULES[i]
                assert label==r['rule']
                ref=lookup[key]['results'][i]
                assert all(r[k]==ref[k] for k in ('calls','probes','brake','resume','follower'))
                if rep<4:
                    continue
                if instrumented:
                    attempts[label].append((r['ticks']*1e6/data['frequency'],r['allocated']))
                else:
                    ends[label].append((r['span']/10,r['bytes']))
        assert len(counts)==20 and set(counts.values())=={24}
    def stats(vals):
        assert len(vals)==400
        return dict(medianUs=median(t for t,b in vals),p95Us=sorted(t for t,b in vals)[379],
                    medianBytes=median(b for t,b in vals))
    for k in RULES:
        result[k]=dict(trip=stats(ends[k]),follower=stats(attempts[k]),
                       medianDeltaUs=median(a[0]-b[0] for a,b in zip(ends[k],ends['half'])))
    return result


def key_full(r):
    return clock_key(r)+(r['order']['burstMs'][0] if r['order']['burstMs'] else 0,)


def details(detail,index):
    cases=[]
    for row in detail['rows']:
        match,info=index[key_full(row)]
        output=dict(order=ORDERS[int(row['allyFirst'])],trip=info)
        for r,ref in zip(row['results'],match['results'],strict=True):
            assert r['steps']==match['results'][0]['steps']==r['samples']['endChecks']
            assert all(r[k]==ref[k] for k in ('minGap','brake','finish','calls','scans'))
            assert ref['follower']['brake']==r['follower']['brake']
            intervals=spans([x for x in r['samples']['windows'] if x['elapsed']>=8400])
            assert intervals==info[r['rule']]['spans']
            journal=r['follower']['journal']
            if journal:
                assert journal[0][2]>=.75 and journal[0][3]>=4 and journal[-1][-1]==0
                assert all(q[-1]==1 for q in journal[:-1])
                output[r['rule']]=dict(at=journal[0],release=journal[-1])
        cases.append(output)
    return cases


def analyze(groups,focus,miss,clock,profile,residual):
    saved=bench.load(reed.HERE/'changes.json.gz')
    paired=bench.load(reed.HERE/'half.json.gz')
    native={}
    for key in saved:
        rows=bench.load(brake.HERE/(key+'.json.gz'))['rows']
        for pos,updated in saved[key]:
            rows[pos]['results'][2:]=updated
        native[key]=rows
    single={(row['order']['startMs'],row['target'],row['change'],row['allyFirst']):row
            for key in ('stress','extended') for row in native[key]}
    sources=prior.previous.archive()
    rev=paired['mapRevision']
    assert all(raw['mapRevision']==rev for raw in [*groups.values(),focus,miss,clock,profile,residual])
    report=dict(server=groups['all']['server'],mapRevision=rev)
    index={}
    for side,name in enumerate(ORDERS):
        historical=prior.previous.references(sources,name)
        summary={}
        for tag,n in [('all',2735),('edge',1505),('pairs',360),('single',336),('idle',6)]:
            current=groups[tag]['rows'][side::2]
            assert len(current)==n
            scores=[]
            for j,row in enumerate(current):
                assert row['allyFirst']==bool(side)
                if tag=='single':
                    ref=single[clock_key(row)[:3]+(bool(side),)]
                elif tag=='idle':
                    ref=None
                    assert row['results'][0]['still']>=1
                elif tag=='pairs':
                    ref=paired['rows'][j*2+side]
                    assert clock_key(row)==clock_key(ref)
                else:
                    ref=native['schedules' if tag=='all' else 'extra'][j*2+side]
                value=record(row,ref,historical[j][0] if tag=='all' else None)
                scores.append(value)
                if tag=='pairs':
                    index[key_full(row)]=(row,value)
            summary[tag]=summarize(scores)
            if tag=='pairs':
                summary['skipped']=[r for r in scores if r['fixed']['ms']]
                summary['projectMiss']=min(scores,key=lambda r:r['project']['minimum'])
                summary['worstRatio']=min(scores,key=lambda r:r['ratio']['minimum'])
            if tag=='all':
                summary['simultaneous']=summarize([r for r in scores if r['departure']==2800])
        assert summary['idle']['fixed']['active']==0
        assert summary['idle']['ratio']['active']==1+side
        checked=[]
        for visit,score in zip(current,scores,strict=True):
            b=visit['results'][0]
            assert b['held']==23 and b['still']>=17
            assert all(score[k]['brake']==0 or score[k]['brake']>414 for k in (*RULES,'ratio'))
            checked.append(dict(held=b['holder'],stationarySteps=b['still'],departure=score['departure'],
                                ratioBrake=score['ratio']['brake']))
        summary['idleChecks']=checked
        assert len(summary['skipped'])==side*3
        problem,=(r for r in groups['all']['rows'][side::2] if r['order']==residual['rows'][side]['order'])
        previous=residual['rows'][side]['results']
        assert previous[1]['follower']['brake']==338 and previous[1]['follower']['resume']==353
        summary['oldVisit']={}
        for rule,trial,saved_run in zip(('half','ratio'),previous,(problem['results'][0],problem['ratio'])):
            assert all(saved_run[k]==trial[k] for k in ('finish','minGap','calls','probes'))
            series=trial['samples']['windows']
            nearest=min(series,key=lambda q:q['min'])
            summary['oldVisit'][rule]=dict(step=nearest['step'],minimum=nearest['min'],
              closestMs=nearest['elapsed']/3+nearest['atMs'],spans=spans(series),arrivalMs=trial['finish']/3)
        report[name]=summary
    report['focus']=details(focus,index)
    report['miss']=details(miss,index)
    report['timing']=timed(clock,profile,{clock_key(r):r for r in groups['pairs']['rows']})
    return report



FILES=('pairs','all','edge','single','idle')
EXTRAS=('focus','miss','timing','profile','residual')


def seal(work,out):
    out.mkdir(exist_ok=True,parents=True)
    groups=collect(work)
    groups['all']['server']=(work/'server.sha256').read_text()
    extra=[bench.load(work/(k+'.json')) for k in EXTRAS]
    report=analyze(groups,*extra)
    for name,obj in zip(FILES+EXTRAS,[groups[k] for k in FILES]+extra,strict=True):
        zipped(out/(name+'.json.gz'),obj)
    (out/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('capture','timing','seal','verify'))
    p.add_argument('paths',type=Path,nargs='*')
    p.add_argument('--out',type=Path,default=HERE)
    args=p.parse_args()
    if not __debug__:
        p.error('Enable assertions')
    if args.action=='capture':
        for mode in ('focus','pairs','all','edge'):
            capture(*args.paths,mode)
        secondary(*args.paths)
        misses(*args.paths)
        ratio(*args.paths)
        residual(*args.paths)
    elif args.action=='timing':
        for mode in ('timing','profile'):
            capture(*args.paths,mode)
    elif args.action=='seal':
        seal(*args.paths,args.out)
    else:
        def read(k):
            return bench.load(args.out/(k+'.json.gz'))
        report=analyze({k:read(k) for k in FILES},*(read(k) for k in EXTRAS))
        assert report==bench.load(args.out/'comparison.json')
        print('Verified both orders for all Salt controls, catch-up attempts, idle visits and timings.')
