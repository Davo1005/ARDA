"""Salt Archive, A2 edge. Compare held motion with subsequent real steering."""
from argparse import ArgumentParser
from collections import Counter
from math import dist, hypot
import hashlib
import json
import os
from pathlib import Path

import goldtrace_salt as horizon
from goldtrace_salt import QA, ORDERS, foil, bench, previous

HERE = bench.ARCHIVE/'tuglight/salt'


def capture(pub,work):
    pub,work=pub.resolve(),work.resolve()
    horizon.build(pub,work)
    def edit(path,old,new):
        file=work/path
        file.write_bytes(bench.replace(file.read_text(encoding='utf8'),old,new).encode())
    edit('Traffic.cs','for (int ms = 2100; ms <= 2300; ++ms)',
         'foreach (var ms in Enumerable.Range(2100,201).Concat(Enumerable.Range(2400,201)))')
    edit('Traffic.cs','            bool measure = false;',
         '''            TurnLog.Current = !Horizon.Measure && order.Group=="fine" && order.StartMs>=2400
                ? new TurnLog() : null;
            bool measure = false;''')
    edit('Gap.cs','        if (Decision != null)', '''        TurnLog.Current?.Proposal(actor,Other);
        if (Decision != null)''')
    edit('Traffic.cs','                    if (!allyFirst) PrepareAlly();',
         '''                    if (!allyFirst) PrepareAlly();
                    if (record==1)
                        TurnLog.Current?.Update(actor,ally!,elapsed-start,dt,route.Cursor,allyRoute.Cursor);''')
    edit('Traffic.cs','rows.Add(new {order, extended, veto, original,',
         'rows.Add(new {order, turns=TurnLog.Current, extended, veto, original,')
    exe = bench.original.tw.build(work,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
                    work/'Traffic.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'tuglight_salt.cs'])
    (work/'server.sha256').write_text(hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest())
    (work/'exe.txt').write_text(str(exe))
    os.environ['GOLDTRACE_TIME']='0'
    bench.original.run('dotnet',exe,pub,work/'traffic.json','wide')


def gap(frame):
    return dist(frame[1:3],frame[3:5])


def heading_change(moves, vector, start):
    # First native update boundary at least 45 degrees from the initial
    # heading. A stationary vector has no direction.
    speed = hypot(*vector)
    if speed<1e-8:
        return None
    for m in moves:
        vx,vz=m[start:start+2]
        s = hypot(vx,vz)
        if s>1e-8 and (vx*vector[0]+vz*vector[1]) <= .5**.5*speed*s:
            return m[0]/3
    return None


def point(order,base,rule,log):
    data = horizon.point(order,base,rule)
    held,actual,moves = (log[k] for k in ('held','actual','moves'))
    if 'a2' in log:
        moves = [m[:2]+actual[0][1:]+[None,None]+m[2:4]+[None,None]+m[4:6]+[None,m[6]]
                 for m in log['a2']]
    samples = {f[0]:f for f in actual}
    projected = {f[0]:f for f in held}
    assert actual[0][0]==moves[0][0]==0
    assert actual[0][1:]==moves[0][2:6]
    assert abs(gap(actual[0])-data['initial'])<1e-12
    assert all(x[0]+x[1]==y[0] for x,y in zip(moves,moves[1:]))
    assert moves[-1][0]+moves[-1][1]>=1500
    assert all(m[1]==dt for m,dt in zip(moves,[3*i for i in data['burstMs']]+[50]*len(moves)))
    if held:
        assert data['proposed'] and held[0]==actual[0]
        assert data['predicted'] <= gap(projected[100])+1e-10
        if data['terminal']:
            assert abs(data['predicted']-gap(projected[100]))<1e-10
            assert data['predicted150']<=gap(projected[150])+1e-10
    # The 10 ms comparison samples can fall between the finer native samples.
    assert all(gap(f)>=data['side']['minimum']-1e-6 for f in actual)
    command = log['inputs'][2:] if held else moves[0][12:14]
    data.update(held100=gap(projected[100]) if held else None,
                held150=gap(projected[150]) if held else None,
                actual100=gap(samples[100]),actual150=gap(samples[150]),
                commandTurnMs=heading_change(moves,command,12),
                velocityTurnMs=heading_change(moves,moves[0][8:10],8),
                nextCellMs=next((m[0]/3 for m in moves if m[-1]!=moves[0][-1]),None))
    return data


def shrink(log,full):
    if full:
        return log
    # Keep native spacing, A2 velocity, desired vector and cursor for
    # every step, plus synchronized positions at both horizons.
    a2 = [q[:2]+q[8:10]+q[12:14]+[q[15]] for q in log['moves']]
    return dict(inputs=log['inputs'],moves=[],a2=a2,
                **{key:[f for f in log[key] if f[0] in (0,100,150)] for key in ('held','actual')})


def select(path,order,old,earlier):
    data = bench.load(path)
    assert data['diameter']==.9 and len(data['rows'])==2735
    refs = horizon.combined(old,order)
    rules = earlier[order]['cases']
    assert foil.digest(refs)==earlier[order]['controls']
    # Replay both earlier families and compare the whole stored record,
    # including movement prefixes, before retaining only the new visits.
    for native,ref,rule in zip(data['rows'][:1730],refs,rules,strict=True):
        assert native.pop('turns') is None
        assert horizon.pack(native)==(ref,rule)
    selected = []
    for native in data['rows'][1730:]:
        log = native.pop('turns')
        base,rule = horizon.pack(native)
        p = point(order,base,rule,log)
        compact = shrink(log,base['order']['startMs'] in (2500,2533))
        assert point(order,base,rule,compact)==p
        selected.append([base,rule,compact])
    return dict(mapRevision=data['mapRevision'],prior=foil.digest([refs,rules]),cases=selected)


def timing_stats(samples,rows):
    from itertools import permutations
    from math import ceil
    from statistics import median
    permutations_flat = [k for p in permutations((0,1,2)) for k in p]
    series = {}
    masks = set()
    for order in ORDERS:
        regular = [p for p in rows[order] if not p['burstMs']]
        assert len(regular)==547
        for i,(r,p) in enumerate(zip(samples[order]['rows'],regular,strict=True)):
            o,t = r['order'],r['timing']
            assert o['startMs']==p['departureMs'] and o['allySlot']+1==p['ally'] and o['allyGoal']==p['goal']
            assert not o['burstMs'] and bool(t)==p['proposed']
            if not t:
                continue
            masks.add(t['core'])
            assert [q[0] for q in t['costs']]==permutations_flat
            for j,k in enumerate(('gated','extended','veto')):
                q = t['expected'][j]
                assert q['firstMinimum']==p['predicted'] and q['terminal']==p['terminal']
                assert q['minimum']==p['predicted150' if j==1 else 'predicted']
                assert q['extraSamples']==(p['extraSamples'] if j==1 else 0)
                assert q['withhold']!=p['applied' if j==0 else k+'Applied']
                group = ('previous' if i<346 else 'edge')+('Terminal' if p['terminal'] else 'Other')
                result = series.setdefault(group,{}).setdefault(k,[])
                for mode,ticks,allocation in t['costs']:
                    if mode==j:
                        assert ticks>0 and allocation>=0
                        result.append((ticks*1e6/t['frequency'],allocation))
    def summarize(values):
        times=sorted(x for x,_ in values)
        return dict(calls=len(times),medianUs=median(times),p95Us=times[ceil(.95*len(times))-1],
                    medianBytes=median(v for _,v in values))
    return dict(affinity=sorted(masks),calls=sum(len(seq) for d in series.values() for seq in d.values()),
                **{family:{k:summarize(seq) for k,seq in d.items()} for family,d in series.items()})


def analyze(data,costs):
    old = bench.load(foil.HERE/'orders.json.gz')
    earlier = bench.load(horizon.HERE/'decisions.json.gz')
    assert data['a1First']['mapRevision']==data['allyFirst']['mapRevision']
    report = dict(server=data['server'],mapRevision=data['a1First']['mapRevision'])
    plot,focus,main,rows = [],[],[],{}
    for order in ORDERS:
        assert costs[order]['mapRevision']==report['mapRevision']
        records = data[order]
        refs = horizon.combined(old,order)
        assert records['prior']==foil.digest([refs,earlier[order]['cases']])
        prior = horizon.forecast_rows(order,refs,earlier[order])
        assert len(records['cases'])==1005
        edge = []
        for i,(raw,rule,log) in enumerate(records['cases']):
            foil.check_schedule(raw)
            z = point(order,raw,rule,log)
            assert z['departureMs']==2400+i//5 and tuple(z['burstMs'])==foil.prior.BURSTS[i%5]
            edge.append(z)
            if z['departureMs']==2500:
                focus.append(dict(z,**log))
            if z['departureMs']==2533 and z['burstMs'][:1]==[100]:
                main.append(dict(z,**log))
        assert all(z['proposed'] for z in edge)
        assert all([z[k] for k in ('gated','original','extended','veto')]==
                   [p[k] for k in ('gated','original','extended','veto')]
                   for z,p in zip([q for q in edge if q['departureMs']==2500],
                                  [q for q in prior[:725] if q['departureMs']==2500 and q['ally']==2
                                   and q['goal']['x']==16],strict=True))
        groups = dict(control=horizon.metrics(prior[:725]),fine=horizon.metrics(prior[725:]),
                      simultaneous=horizon.metrics([q for q in prior[:725] if q['departureMs']==2800]),
                      edge=horizon.metrics(edge))
        closer=[z for z in edge if z['veto']['minimum']<min(.9,z['original']['minimum']-1e-8)]
        assert len(closer)==34
        assert {(z['departureMs'],z['burstMs'][0]) for z in closer}=={
            (ms,burst) for ms in range(2517,2534) for burst in (100,54)}
        assert groups['edge']['extended']['closerWhenNear']==(100 if order=='a1First' else 134)
        groups['residual']=dict(first=min(z['departureMs'] for z in closer),last=max(z['departureMs'] for z in closer),
           immediateCommandTurns=sum(z['commandTurnMs']==0 for z in closer),
           worst=min(closer,key=lambda z:z['veto']['minimum']-z['original']['minimum']))
        rows[order]=prior+edge
        report[order]=groups
        plot.extend(edge)
    report['timing']=timing_stats(costs,rows)
    return report,plot,focus,main


def seal(work,out):
    old=bench.load(foil.HERE/'orders.json.gz')
    previous_records=bench.load(horizon.HERE/'decisions.json.gz')
    data=dict(server=(work/'server.sha256').read_text())
    costs={}
    for order,suffix in zip(ORDERS,('.json','.reverse.json')):
        data[order]=select(work/('traffic'+suffix),order,old,previous_records)
        costs[order]=bench.load(work/('cost'+suffix))
    report,plot,focus,main=analyze(data,costs)
    out.mkdir(exist_ok=True,parents=True)
    for name,obj in (('orders',data),('timing',costs),('plot',plot)):
        previous.zipped(out/(name+'.json.gz'),obj)
    for name,obj in (('focus',focus),('residual',main)):
        (out/(name+'.json')).write_bytes((json.dumps(obj,separators=(',',':'))+'\n').encode())
    (out/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','timing','seal','verify'))
    parser.add_argument('paths',type=Path,nargs='*')
    parser.add_argument('--out',type=Path,default=HERE)
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='capture':
        capture(*args.paths)
    elif args.action=='timing':
        horizon.timing(*args.paths)
    elif args.action=='seal':
        seal(*args.paths,args.out)
    else:
        report,plot,focus,main=analyze(bench.load(args.out/'orders.json.gz'),bench.load(args.out/'timing.json.gz'))
        for name,obj in [('comparison.json',report),('plot.json.gz',plot),
                         ('focus.json',focus),('residual.json',main)]:
            assert obj==bench.load(args.out/name)
        print('Verified 725 controls and both 1,005-visit departure sweeps in each order.')
