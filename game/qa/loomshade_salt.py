"""Salt Archive. Compare reservation clearance and timed release in a private replay."""
from argparse import ArgumentParser
from pathlib import Path
from math import dist,ceil
from statistics import median
import os
import hashlib
import json
import twinfoil_salt as prior
from twinfoil_salt import QA,ORDERS,bench,horizon,zipped,spans
HERE=bench.ARCHIVE/'loomshade/salt'
RULES=('native','cell','occupied','project','radius')


def build(pub,work,stress=False):
    prior.build(pub,work)
    # Reuse the exact prior driver, clocks, native inputs, planning and recorder.
    source=(QA/'twinfoil_salt.cs').read_text(encoding='utf8')
    def swap(a,b):
        nonlocal source
        source=bench.replace(source,a,b)
    swap('Threat(Player a','Threat(Phase phase,Player a')
    swap('Threat(a,b,rule,points)','Threat(phase,a,b,rule,points)')
    swap('if (pa.Distance(cell)<=.4 && pb.Distance(cell)<=.4) return gap;',
         'if (pa.Distance(cell)<=.4 && pb.Distance(cell)<=.4) { phase.Start(cell,b); return gap; }')
    source=source.replace('(rule=="cell" || rule=="brief")','rule!="native"')
    swap('if (gap>.4) return null;', 'if (gap>(rule=="radius"?Arena.PlayerRadius:.4)) return null;')
    swap('string[] rules=mode=="edge"?["native","cell","brief"]:["native","any","cross","cell","brief"];',
         'string[] rules='+json.dumps(RULES)+';')
    swap('if (mode=="edge")','if (mode!="all")')
    swap('bool focus=mode!="edge" && o.AllySlot==5 && o.StartMs==2700 && o.BurstMs.Length==0;',
         '''bool focus=(mode=="focus" || timing) && (
                    ((o.StartMs==2734 || o.StartMs==2750) && o.BurstMs.FirstOrDefault()==1) ||
                    (!timing && (o.StartMs==2628 && o.BurstMs.FirstOrDefault()==3 ||
                        o.BurstMs.Length==0 && (o.StartMs==2700 || o.StartMs==2729 || o.StartMs==2800))));''')
    swap('double? forecast=null;', 'double? forecast=null; var phase=new Phase();')
    swap('brake=i; stop=elapsed+(rule=="brief"?390:rule=="cell"?510:630);','brake=i; stop=elapsed;')
    swap('if (elapsed<stop) a.SetInput(0,0,a.Yaw);',
         '''if (brake!=0 && resume==0 && phase.Hold(rule,a,b,world,elapsed,stop,i,focus && !timing))
                            a.SetInput(0,0,a.Yaw);''')
    swap('end=BotPoint.At(a),bookings,tape,samples,','end=BotPoint.At(a),bookings,tape,samples,phase.Decisions,phase.Probes,')
    swap('bytes,brake,calls','bytes,brake,calls,phase.Probes,resume')
    swap('var mode = Environment.GetEnvironmentVariable("TWINFOIL_MODE")',
         'var mode = Environment.GetEnvironmentVariable("LOOMSHADE_MODE")')
    if stress:
        # Replay the same absolute perturbation in every branch. The steering
        # watch cannot see this schedule or the current interval.
        swap('for(int repetition=0;', '''if (o.StartMs!=2628 && o.StartMs!=2734 && o.StartMs!=2750) continue;
            focus=false;
            for (int target=405;target<=425;++target)
            foreach (var change in new[]{1,33,75,100})
            for(int repetition=0;''')
        swap('void Ally()', 'if (i==target) dt=change*3;\n                        void Ally()')
        swap('mode=="edge" && rule=="native"','rule=="native"')
        swap('new {order=o,allyFirst,results}','new {order=o,allyFirst,target,change,results}')
    (work/'Crossing.cs').write_bytes(source.encode())
    exe=bench.original.tw.build(work,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
              work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',
              QA/'sealwake_salt.cs',work/'Crossing.cs',QA/'loomshade_salt.cs'])
    (work/'exe.txt').write_text(str(exe))


def capture(pub,work,mode):
    pub,work=pub.resolve(),work.resolve()
    if mode=='stress':
        work=work/'stress'
    if mode in ('focus','stress'):
        build(pub,work,mode=='stress')
    assert (work/'server.sha256').read_text()==hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()
    os.environ['LOOMSHADE_MODE']='focus' if mode=='stress' else mode
    bench.original.run('dotnet',(work/'exe.txt').read_text(),pub,work/(mode+'.json'),'wide')


def summarize(rows):
    result=prior.totals(rows,RULES)
    for kind in RULES[2:]:
        stats=result[kind]
        pairs=[(r['cell'],r[kind]) for r in rows]
        diff=[b['arrival']-a['arrival'] for a,b in pairs]
        stats.update(earlierVsStop=sum(d<0 for d in diff),laterVsStop=sum(d>0 for d in diff),
                     maxEarlierVsStopMs=-min(diff),maxLaterVsStopMs=max(diff),
                     totalDeltaVsStopMs=sum(diff),additionalStops=sum(not a['brake'] and bool(b['brake']) for a,b in pairs),
                     probes=sum(b['probes'] for a,b in pairs),
                     clearedVsStop=sum(a['postMs']>0==b['postMs'] for a,b in pairs),
                     newNearVsStop=sum(b['postMs']>0==a['postMs'] for a,b in pairs),
                     longerVsStop=sum(b['postMs']>a['postMs']+1e-8 for a,b in pairs),
                     closerNearVsStop=sum(b['minimum']<min(.9,a['minimum']-1e-8) for a,b in pairs))
    return result


def record(row,replay,base=None):
    assert row['order']==replay['order'] and row['allyFirst']==replay['allyFirst']
    original=prior.record(replay,base)
    outcome={k:original[k] for k in ('ally','departure','burst','hits','allyHits','native','cell')}
    first=row['results'][0]
    lookup={t['rule']:t for t in replay['results']}
    earlier=base['probes'][0]['windows'] if base else [
        dict(step=s,elapsed=e,min=d,atMs=t,spans=p) for s,e,d,t,p in first['windows']]
    for kind,c in zip(RULES,row['results'],strict=True):
        assert c['rule']==kind and not c['decisions']
        if kind in ('native','cell'):
            src=lookup[kind]
            for key,value in src.items():
                # Twinfoil recorded an extended A6 tail for the 2700 ms focus.
                if key not in ('tape','samples','finish'):
                    assert c[key]==value,(kind,row['order'],key)
            continue
        if kind!='radius':
            assert c['brake']==outcome['cell']['brake']
            assert c['forecast']==outcome['cell']['predicted']
        if not c['brake']:
            assert not c['probes'] and not c['windows'] and not c['resume']
            assert all(c[k]==first[k] for k in ('steps','thirds','end','minGap','allyDone'))
            outcome[kind]=dict(outcome['native'],calls=c['calls'],probes=0)
            continue
        assert 0<=c['forecast']<=(.45 if kind=='radius' else .4)
        assert c['checks']==c['steps']-c['brake']+1
        assert c['resume']>c['brake']>first['restore']
        assert c['resume']-c['brake']<36  # 600 ms cap never required
        if kind=='occupied':
            assert c['probes']==0
        else:
            assert c['probes']==c['resume']-c['brake']-5
        assert dist(list(c['end'].values()),list(row['order']['goal'].values()))<.5
        pre=[q for q in earlier if q['step']<c['brake'] and q['elapsed']>=8400]
        windows=pre+[dict(step=s,elapsed=e,min=d,atMs=t,spans=p) for s,e,d,t,p in c['windows']]
        periods=spans(windows)
        near=sum(b-a for a,b in periods)
        minimum=min([c['minGap']]+[q['min'] for q in windows])
        assert (near>0)==(minimum<.9)
        outcome[kind]=dict(brake=c['brake'],resume=c['resume'],predicted=c['forecast'],probes=c['probes'],
                           calls=c['calls'],arrival=c['thirds']/3,minimum=minimum,postMs=near,spans=periods,
                           allyFinished=c['allyDone']/3 or None)
    return outcome


def standalone(row):
    # Focus and perturbation captures each include their own baseline.
    first=row['results'][0]
    outcome=dict(departure=row['order']['startMs'],burst=row['order']['burstMs'],
                 hits=len(first['hits']),allyHits=len(first['allyHits']))
    if 'target' in row:
        outcome.update(step=row['target'],ms=row['change'])
    for name,r in zip(RULES,row['results'],strict=True):
        assert name==r['rule']
        if 'target' in row:
            if name!='native' and not r['brake']:
                outcome[name]=dict(outcome['native'],calls=r['calls'])
                continue
            win=[dict(step=s,elapsed=e,min=d,atMs=t,spans=p) for s,e,d,t,p in r['windows']]
            if name=='native':
                baseline=win
            else:
                assert r['checks']==r['steps']-r['brake']+1
                win=[q for q in baseline if q['step']<r['brake']]+win
        else:
            assert r['samples']['endChecks']==r['steps']
            assert len(r['tape'])==r['steps']+1
            assert all(r[k]==first[k] for k in ('bookings','hits','allyHits','plans','allyPlans','finish'))
            win=[q for q in r['samples']['windows'] if q['elapsed']>=8400]
            if r['brake']:
                seq=r['decisions']
                assert [q[0] for q in seq]==list(range(r['brake'],r['resume']+1))
                assert all(q[4]==1 for q in seq[:-1]) and seq[-1][4]==0
                if name=='cell':
                    assert len(seq)==12
                elif name=='occupied':
                    assert seq[-2][2]<.45<=seq[-1][2]
                else:
                    assert all(t[-1]<.96 for t in seq[:-1])
                    assert seq[-1][-1]>=.96
        periods=spans(win)
        minimum=min([r['minGap']]+[q['min'] for q in win])
        assert bool(periods)==(minimum<.9)
        outcome[name]=dict(brake=r['brake'],resume=r['resume'],minimum=minimum,spans=periods,
                           arrival=r['thirds']/3,postMs=sum(b-a for a,b in periods),
                           calls=r['calls'],probes=r['probes'])
        if r['decisions']:
            outcome[name].update(progressAtRelease=r['decisions'][-1][2],
                                 projectionAtRelease=r['decisions'][-1][-1])
    return outcome


def timing_cost(raw,focus):
    assert raw['mask'] and not raw['mask']&(raw['mask']-1)
    assert len(raw['rows'])==120
    entries={name:[] for name in RULES}
    for i,row in enumerate(raw['rows']):
        offset=(i//2)%5
        ref,=(r for r in focus['rows'] if row['order']==r['order'] and row['allyFirst']==r['allyFirst'])
        for name,r in zip(RULES[offset:]+RULES[:offset],row['results'],strict=True):
            baseline=ref['results'][RULES.index(name)]
            assert all(r[k]==baseline[k] for k in ('rule','brake','steps','calls','probes','resume'))
            if i%60>=10:
                entries[name].append(r)
    def stats(items):
        values=sorted(r['span']/10 for r in items)
        return dict(samples=len(items),medianUs=median(values),p95Us=values[ceil(.95*len(items))-1],
                    medianBytes=median(r['bytes'] for r in items))
    return dict(mask=raw['mask'],**{k:stats(v) for k,v in entries.items()})


def stress_summary(rows):
    samples=[standalone(row) for row in rows]
    assert [(z['departure'],z['step'],z['ms']) for z in samples]==[
        (d,s,h) for d in (2628,2734,2750) for s in range(405,426) for h in (1,33,75,100)]
    losses=[]
    for z,row in zip(samples,rows):
        r=row['results'][-1]
        if not r['brake'] or not z['radius']['postMs']:
            continue
        assert z['step']+1==r['brake']
        slot,start,distance,at,_=min(r['windows'],key=lambda q:q[2])
        resume=z['radius']['arrival']-(r['steps']-r['resume']+1)*1000/60
        assert z['radius']['spans'][-1][1]<resume
        assert r['brake']<=slot<r['resume']
        losses.append(dict(departure=z['departure'],step=z['step'],ms=z['ms'],brake=r['brake'],
                           minimum=distance,closestStep=slot,atMs=start/3+at,
                           resume=r['resume'],resumeMs=resume,periods=z['radius']['spans']))
    assert len(losses)==6 and all(z['departure']==2628 for z in losses)
    return dict(summary=summarize(samples),remaining=losses,
                worst=min(losses,key=lambda z:z['minimum']))


def analyze(data,edge,focus,timing,stress):
    revision=data['mapRevision']
    assert all(t['mapRevision']==revision for t in (edge,focus,timing,stress))
    out=dict(server=data['server'],mapRevision=revision,timing=timing_cost(timing,focus))
    old=bench.load(prior.HERE/'schedules.json.gz')
    extra=bench.load(prior.HERE/'extra.json.gz')
    assert revision==old['mapRevision']==extra['mapRevision']
    baselines=prior.previous.archive()
    for i,order in enumerate(ORDERS):
        refs=prior.previous.references(baselines,order)
        for part in (data,edge,focus,stress):
            assert all(r['allyFirst']==bool(i) for r in part['rows'][i::2])
        historical=[record(r,p,b) for r,p,(b,*_) in zip(data['rows'][i::2],old['rows'][i::2],refs,strict=True)]
        fine=[record(r,p) for r,p in zip(edge['rows'][i::2],extra['rows'][i::2],strict=True)]
        assert len(historical)==2735 and len(fine)==1505
        assert all(not z['radius']['brake'] for z in historical[725:])
        same=[z for z in historical if z['departure']==2800]
        assert len(same)==25 and all(not z['radius']['brake'] for z in same)
        profiles=[standalone(row) for row in focus['rows'][i::2]]
        assert [p['departure'] for p in profiles]==[2628,2700,2729,2734,2750,2800]
        for profile in profiles:
            expected,=(v for v in fine if v['departure']==profile['departure'] and v['burst']==profile['burst'])
            for kind in RULES:
                for key in ('brake','resume','arrival','spans','postMs','minimum'):
                    assert profile[kind][key]==expected[kind][key],(profile['departure'],kind,key)
        standard=summarize(historical)
        sweep=summarize(fine)
        assert standard['radius']['applied']==standard['radius']['cleared']==8
        assert sweep['occupied']['cleared']==sweep['project']['cleared']==555+80*i
        assert sweep['radius']['cleared']==sweep['radius']['applied']==614+80*i
        assert sweep['radius']['additionalStops']==59
        assert sweep['radius']['minApplied']>.96
        tests=stress_summary(stress['rows'][i::2])
        for stats in (standard,sweep,tests['summary']):
            for k in RULES[2:]:
                assert stats[k]['newNear']==stats[k]['longer']==stats[k]['closerNear']==0
        prior_worst=min(fine,key=lambda item:item['native']['minimum'])
        worst=min(fine,key=lambda item:item['radius']['minimum'])
        assert prior_worst['departure']==2729 and worst['departure']==2640
        out[order]=dict(controls=standard,simultaneous=summarize(same),fine=sweep,
                        tightest=prior_worst,skipped=worst,stress=tests,profiles=profiles)
    return out


def seal(work,out):
    out.mkdir(exist_ok=True,parents=True)
    data=prior.pack(bench.load(work/'all.json'))
    data['server']=(work/'server.sha256').read_text()
    assert (work/'stress'/'server.sha256').read_text()==data['server']
    edge=prior.pack(bench.load(work/'edge.json'))
    focus=bench.load(work/'focus.json')
    timing=bench.load(work/'time.json')
    stress=prior.pack(bench.load(work/'stress'/'stress.json'))
    report=analyze(data,edge,focus,timing,stress)
    for name,obj in zip(FILES,(data,edge,focus,timing,stress),strict=True):
        zipped(out/(name+'.json.gz'),obj)
    (out/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


FILES=('schedules','extra','focus','timing','stress')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('capture','timing','seal','verify'))
    p.add_argument('paths',type=Path,nargs='*')
    p.add_argument('--out',type=Path,default=HERE)
    args=p.parse_args()
    if not __debug__:
        p.error('Enable assertions')
    if args.action=='capture':
        for mode in ('focus','all','edge','stress'):
            capture(*args.paths,mode)
    elif args.action=='timing':
        capture(*args.paths,'time')
    elif args.action=='seal':
        seal(*args.paths,args.out)
    else:
        report=analyze(*(bench.load(args.out/(name+'.json.gz')) for name in FILES))
        assert report==bench.load(args.out/'comparison.json')
        print('Verified 2,735 controls, 1,505 A6 departures and 252 clock changes per planning order.')
