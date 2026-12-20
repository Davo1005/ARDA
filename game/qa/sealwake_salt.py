"""Salt Archive paired trial of same-update steering and the terminal clearance threshold."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from statistics import median
from math import ceil
import hashlib
import json
import os

from latchmark_salt import zipped
import tuglight_salt as previous
from tuglight_salt import QA, ORDERS, foil, horizon, bench

HERE = bench.ARCHIVE/'sealwake/salt'
POLICIES = ('available','updated','wider','combined')


def adapt(work):
    def edit(path,old,new):
        file=work/path
        file.write_bytes(bench.replace(file.read_text(encoding='utf8'),old,new).encode())
    edit('Traffic.cs','for (int ms = 2100; ms <= 2300; ++ms)',
         'foreach (var ms in Enumerable.Range(2100,201).Concat(Enumerable.Range(2400,201)))')
    edit('TrialRoute.cs','        if (Forecast.Responded && Gap.Withhold(bot))',
         '''        if (Forecast.Responded && TurnCheck.Active)
            TurnCheck.Stage(bot,usualSpeed,usualHeading,yaw);
        else if (Forecast.Responded && Gap.Withhold(bot))''')
    edit('Traffic.cs','''                    if (Forecast.Responded) response = i;
                    if (!allyFirst) PrepareAlly();''','''                    if (!allyFirst) PrepareAlly();
                    if (TurnCheck.Active && Forecast.Responded) TurnCheck.Finish(actor);
                    if (Forecast.Responded) response = i;''')
    edit('Traffic.cs','List<Gap.Pair>[] paths = [[], [], [], [], []];',
         'List<Gap.Pair>[] paths = [[], [], [], [], [], []];')
    edit('Traffic.cs','''                Horizon.Mode = 1;
                Visit(true);
                rows.Add(new { order, Horizon.Timing });''','''                int offset=rows.Count%4;
                int[] sequence=[1,2,4,3];
                var measured=new object[4];
                for (int j=0; j<4; ++j)
                {
                    int mode=sequence[(offset+j)%4];
                    TurnCheck.Start(mode);
                    Visit(true);
                    measured[mode-1]=TurnCheck.Report();
                }
                rows.Add(new { order, measured });''')
    edit('Traffic.cs','            var veto = RunRule(2);','''            var veto = RunRule(2);
            var policies = new List<object>();
            for (int mode=1;mode<=4;mode++)
            {
                record=5;
                paths[record].Clear();
                TurnCheck.Start(mode);
                var visit=Visit(true);
                bool originalPath=paths[5].SequenceEqual(paths[0]);
                bool lateralPath=paths[5].SequenceEqual(paths[1]);
                if (!originalPath && !lateralPath)
                    throw new InvalidDataException("New movement did not reproduce either branch");
                policies.Add(new { visit, originalPath, lateralPath, decision=TurnCheck.Report() });
            }''')
    edit('Traffic.cs','rows.Add(new {order, extended, veto, original,',
         'rows.Add(new {order, policies, extended, veto, original,')


def capture(pub,work):
    pub,work=pub.resolve(),work.resolve()
    horizon.build(pub,work)
    adapt(work)
    exe=bench.original.tw.build(work,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
                    work/'Traffic.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs'])
    (work/'server.sha256').write_text(hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest())
    (work/'exe.txt').write_text(str(exe))
    os.environ['GOLDTRACE_TIME']='0'
    bench.original.run('dotnet',exe,pub,work/'traffic.json','wide')



def archive():
    return (bench.load(foil.HERE/'orders.json.gz'),bench.load(horizon.HERE/'decisions.json.gz'),
            bench.load(previous.HERE/'orders.json.gz'))


def references(sources,order):
    earlier,held,late=sources
    original=horizon.combined(earlier,order)
    gates=held[order]['cases']
    assert held[order]['controls']==foil.digest(original)
    assert late[order]['prior']==foil.digest([original,gates])
    return list(zip(original,gates,[None]*len(gates),strict=True))+late[order]['cases']


def select(source,refs):
    native=bench.load(source)
    assert native['diameter']==.9 and len(native['rows'])==2735
    policies=[]
    for r,(base,decisions,_) in zip(native['rows'],refs,strict=True):
        records=r.pop('policies')
        assert horizon.pack(r)==(base,decisions),r['order']
        # The entire result and per-update trajectories must match one of
        # the two prior branches before we reuse its native gap measurements.
        tested=[]
        for trial in records:
            visit=trial.pop('visit')
            key='side' if visit['response'] else 'original'
            assert visit==foil.original_record(base[key])
            assert trial['decision']['timing'] is None
            record=[trial['decision']['result'],trial['originalPath'],trial['lateralPath'],foil.digest(visit)]
            tested.append(record)
        policies.append(tested)
    return dict(baseline=foil.digest(refs),revision=native['mapRevision'],policies=policies)


def point(order,reference,trials):
    base,decisions,log=reference
    if log is None:
        z=horizon.point(order,base,decisions)
    else:
        z=previous.point(order,base,decisions,log)
    for index,(name,trial) in enumerate(zip(POLICIES,trials,strict=True)):
        decision,first,second,digest=trial
        assert bool(decision)==z['proposed']
        if decision:
            threshold=1.10 if index<2 else 1.20
            d,t=decision['minimum'],decision['atMs']
            assert 0<=d<=z['initial'] and 0<=t<=100
            assert decision['withhold']==(d<.9 or (t==100 and d<threshold))
            if index%2==0 or order=='allyFirst':
                assert d==z['predicted'] and abs(t-z['predictedAtMs'])<1e-8
            if index>=2:
                other=trials[index-2][0]
                assert all(decision[k]==other[k] for k in ('minimum','atMs','heading'))
        use=bool(decision and not decision['withhold'])
        assert first==(not use) and second==(not decision or use)
        key='side' if use else 'original'
        assert digest==foil.digest(foil.original_record(base[key]))
        z[name]=z[key]
        z[name+'Applied']=use
    assert z['available']==z['veto']
    if order=='allyFirst':
        assert z['available']==z['updated'] and z['wider']==z['combined']
    for name,test in zip(('available','updated'),trials):
        result=test[0]
        for field,attr in (('Minimum','minimum'),('AtMs','atMs'),('Yaw','heading')):
            z[name+field]=result[attr] if result else None
    return z


def dataset(data,sources):
    assert data['a1First']['revision']==data['allyFirst']['revision']
    groups={}
    for order in ORDERS:
        refs=references(sources,order)
        assert data[order]['baseline']==foil.digest(refs)
        rows=[point(order,r,t) for r,t in zip(refs,data[order]['policies'],strict=True)]
        assert len(rows)==2735
        assert [r['departureMs'] for r in rows[1730:]]==[ms for ms in range(2400,2601) for _ in range(5)]
        groups[order]=rows
    return groups


def metrics(rows):
    out = dict(visits=len(rows),proposed=sum(z['proposed'] for z in rows))
    for name in ('original',*POLICIES):
        total = Counter()
        values = []
        for p in rows:
            b,a = p[name],p['original']
            use=p.get(name+'Applied',False)
            near=b['postMs']>0
            assert near==(b['minimum']<.9)
            total.update(earlier=int(b['arrivalMs']<a['arrivalMs']),later=int(b['arrivalMs']>a['arrivalMs']),
                         applied=int(use),wallContacts=b['hits'],contactsSaved=a['hits']-b['hits'],
                         near=int(near),newNear=int(near and not a['postMs']),
                         closer=int(b['minimum']<a['minimum']-1e-8),
                         closerNear=int(near and b['minimum']<a['minimum']-1e-8),
                         shorter=int(b['postMs']<a['postMs']-1e-7),
                         longer=int(b['postMs']>a['postMs']+1e-7))
            values.append(b)
        assert total['applied']==total['contactsSaved']==total['earlier']
        assert total['later']==total['newNear']==total['longer']==0
        out[name]=dict(**total,minGap=min(v['minimum'] for v in values),
                       totalPostMs=sum(v['postMs'] for v in values),
                       maxPostMs=max(v['postMs'] for v in values),
                       arrivalGainMs=sum(p['original']['arrivalMs']-p[name]['arrivalMs'] for p in rows))
    return out


def timing_report(cost,groups,data):
    series={k:[] for k in POLICIES}
    masks=set()
    for order,rows in groups.items():
        source=cost[order]
        assert source['mapRevision']==data[order]['revision']
        test_rows=[(r,d) for r,d in zip(rows,data[order]['policies'],strict=True) if not r['burstMs']]
        assert len(test_rows)==547
        for r,(z,decisions) in zip(source['rows'],test_rows,strict=True):
            o=r['order']
            assert o['startMs']==z['departureMs'] and o['allyGoal']==z['goal']
            assert o['allySlot']+1==z['ally'] and not o['burstMs']
            for policy,ref,measured in zip(POLICIES,decisions,r['measured'],strict=True):
                assert measured['result']==ref[0]
                timing=measured['timing']
                assert len(timing['data'])==(4 if z['proposed'] else 0)
                for ticks,b in timing['data']:
                    masks.add(timing['affinity'])
                    assert timing['frequency']>0 and ticks>0 and b>=0
                    series[policy].append((ticks*1e6/timing['frequency'],b))
    def summarize(rows):
        samples=sorted(value for value,b in rows)
        return dict(count=len(rows),medianUs=median(samples),p95Us=samples[ceil(.95*len(rows))-1],
                    medianBytes=median(b for t,b in rows))
    return dict(calls=sum(len(x) for x in series.values()),affinityMasks=sorted(masks),
                **{k:summarize(v) for k,v in series.items()})


def sensitivity(rows):
    # Rescore held predictions only. These intermediate thresholds do
    # not represent extra game runs.
    outcomes=[]
    for threshold in (1.10,1.15,1.20,1.25,1.30):
        counts=Counter()
        for z in rows:
            for input_name in ('available','updated'):
                minimum=z[input_name+'Minimum']
                at=z[input_name+'AtMs']
                applied=z['proposed'] and minimum>=.9 and (at!=100 or minimum>=threshold)
                if threshold in (1.10,1.20):
                    key=input_name if threshold==1.10 else ('wider' if input_name=='available' else 'combined')
                    assert z[key+'Applied']==applied
                counts[input_name+'Applied']+=int(applied)
                counts[input_name+'CloserNear']+=int(applied and
                    z['side']['minimum']<min(.9,z['original']['minimum']-1e-8))
        outcomes.append(dict(meters=threshold,**counts))
    return outcomes


def analyze(data,costs):
    sources=archive()
    groups=dataset(data,sources)
    report=dict(server=data['server'],mapRevision=data['a1First']['revision'])
    plot,focus=[],[]
    for order,rows in groups.items():
        control,previous_fine,edge=rows[:725],rows[725:1730],rows[1730:]
        concurrent=[r for r in control if r['departureMs']==2800]
        assert len(concurrent)==25
        summaries={k:metrics(v) for k,v in [('control',control),('first',previous_fine),
                                          ('edge',edge),('simultaneous',concurrent)]}
        assert summaries['control']['combined']['applied']==(405 if order=='a1First' else 425)
        assert summaries['first']['combined']['applied']==0
        assert summaries['edge']['combined']['applied']==335
        assert summaries['edge']['available']['closerNear']==summaries['edge']['updated']['closerNear']==34
        assert summaries['edge']['wider']['closerNear']==(34 if order=='a1First' else 0)
        for stats in summaries.values():
            assert stats['combined']['closerNear']==0
        assert all(z['availableApplied']==(z['departureMs']>=2517) for z in edge)
        assert all(z['combinedApplied']==(z['departureMs']>=2534) for z in edge)
        # Predicted input and all four decisions must be independent of
        # the five future update clocks for each starting state.
        events={}
        for z in rows:
            identity=(z['ally'],z['goal']['x'],z['goal']['z'],z['departureMs'])
            signature=([z[k] for k in ('availableMinimum','updatedMinimum','availableYaw','updatedYaw')],
                       [z[k+'Applied'] for k in POLICIES])
            assert events.setdefault(identity,signature)==signature
        filtered=[z for z in edge if z['availableApplied'] and not z['combinedApplied']]
        assert len(filtered)==85
        newest = [z for z in edge if z['combinedApplied']]
        report[order]=dict(**summaries, sensitivity=sensitivity(edge),
                    maxRejected=max(z['updatedMinimum'] for z in filtered),
                    minAccepted=min(z['updatedMinimum'] for z in newest),
                    firstEncounter=min(s for z in newest for s,e in z['combined']['spans'])-2800,
                    lostArrivalMs=sum(z['combined']['arrivalMs']-z['available']['arrivalMs'] for z in filtered),
                    exposureChangeMs=sum(z['combined']['postMs']-z['available']['postMs'] for z in filtered),
                    priorHash=data[order]['baseline'])
        plot.extend(edge)
        focus.extend(z for z in edge if z['departureMs']==2533 and z['burstMs']==[100,1,100,1])
    assert len(focus)==2
    assert focus[0]['updatedMinimum']==focus[1]['updatedMinimum']
    assert all(z['combined']==z['original'] and z['updated']==z['side'] for z in focus)
    # Retain the unresolved closest control with its actual native time,
    # separately from the nearest complete update boundary.
    leads=[]
    for order,rows in groups.items():
        i=min(range(725),key=lambda i:rows[i]['combined']['minimum'])
        z=rows[i]
        source=foil.controls(sources[0])[order][i]
        v=source['original']
        traffic=v['traffic']
        sample=min((q for q in source['probes'][0]['windows'] if q['step']>=169),key=lambda q:q['min'])
        assert not z['proposed'] and z['combined']==z['original']
        assert sample['min']==z['combined']['minimum']
        leads.append(dict(ally=z['ally'],goal=z['goal'],departureMs=z['departureMs'],
                         burstMs=z['burstMs'],reserved=traffic['remaining'],
                         shared=[[q['step'],q['shared']] for q in traffic['routes']],
                         endSampleStep=traffic['matched']['step'],endMinimum=traffic['matched']['minimum'],
                         nativeStep=sample['step'],offsetMs=sample['atMs'],visit=z['combined']))
    assert leads[0]==leads[1]
    report['closestUnchanged']=leads[0]
    report['timing']=timing_report(costs,groups,data)
    return report,plot,focus


def seal(work,out):
    sources=archive()
    data=dict(server=(work/'server.sha256').read_text())
    costs={}
    for name,suffix in zip(ORDERS,('.json','.reverse.json')):
        data[name]=select(work/('traffic'+suffix),references(sources,name))
        costs[name]=bench.load(work/('cost'+suffix))
    report,plot,focus=analyze(data,costs)
    out.mkdir(exist_ok=True,parents=True)
    for name,obj in [('decisions',data),('timing',costs),('plot',plot)]:
        zipped(out/(name+'.json.gz'),obj)
    for name,obj in [('comparison',report),('focus',focus)]:
        (out/(name+'.json')).write_bytes((json.dumps(obj,indent=2)+'\n').encode())


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('capture','timing','seal','verify'))
    p.add_argument('paths',type=Path,nargs='*')
    p.add_argument('--out',type=Path,default=HERE)
    args=p.parse_args()
    if not __debug__:
        p.error('Enable assertions')
    if args.action=='capture':
        capture(*args.paths)
    elif args.action=='timing':
        horizon.timing(*args.paths)
    elif args.action=='seal':
        seal(*args.paths,args.out)
    else:
        report,plot,focus=analyze(bench.load(args.out/'decisions.json.gz'),bench.load(args.out/'timing.json.gz'))
        assert report==bench.load(args.out/'comparison.json')
        assert plot==bench.load(args.out/'plot.json.gz')
        assert focus==bench.load(args.out/'focus.json')
        print('Verified four private decisions for 2,735 Salt Archive schedules in each planning order.')
