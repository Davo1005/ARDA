"""Replay one extra 50 ms separation forecast in Salt Archive and time the predictors."""
from argparse import ArgumentParser
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
from statistics import median

import foilmark_salt as foil
from foilmark_salt import QA, bench, previous, ORDERS

HERE = bench.ARCHIVE/'goldtrace/salt'


def harness():
    code = foil.traffic()
    def swap(anchor, replacement):
        nonlocal code
        code = bench.replace(code,anchor,replacement)
    swap('List<Gap.Pair>[] paths = [[], [], []];',
         '''List<Gap.Pair>[] paths = [[], [], [], [], []];
            Horizon.Mode = 0;
            Horizon.Observation = null;
            Horizon.Timing = null;''')
    swap('            Visit(false);\n            Visit(true);','''            if (Horizon.Measure)
            {
                if (order.BurstMs.Length!=0) continue;
                Gap.Test = true;
                Horizon.Mode = 1;
                Visit(true);
                rows.Add(new { order, Horizon.Timing });
                continue;
            }
            Visit(false);
            Visit(true);''')
    swap('            bool matchOriginal = paths[2].SequenceEqual(paths[0]);','''            object RunRule(int mode)
            {
                record = 2+mode;
                Horizon.Mode = mode;
                Horizon.Observation = null;
                var visit = Visit(true);
                bool sameOriginal = paths[record].SequenceEqual(paths[0]);
                bool sameSide = paths[record].SequenceEqual(paths[1]);
                if (!sameOriginal && !sameSide)
                    throw new InvalidDataException("No matching native branch");
                return new { visit, prediction = Horizon.Observation, sameOriginal, sameSide };
            }
            var extended = RunRule(1);
            var veto = RunRule(2);
            bool matchOriginal = paths[2].SequenceEqual(paths[0]);''')
    swap('rows.Add(new {order, original, side, gated, matchOriginal,',
         'rows.Add(new {order, extended, veto, original, side, gated, matchOriginal,')
    return code


def build(pub,work):
    bench.build(pub,work)
    replay = work/'Replay.cs'
    replay.write_bytes(bench.replace(replay.read_text(encoding='utf8'),'Matrix.Run(', 'Traffic.Run(').encode())
    trial = work/'TrialRoute.cs'
    code = trial.read_text(encoding='utf8')
    anchor = '        Forecast.Test(bot, mesh, waypoint, ref movementYaw, ref speed, Cursor, firstRun,'
    code = bench.replace(code,anchor,'''        var usualSpeed = speed;
        var usualHeading = movementYaw;
'''+anchor)
    anchor = '        bot.SetInput(speed * Math.Cos(movementYaw - yaw), speed * Math.Sin(movementYaw - yaw), yaw);'
    code = bench.replace(code,anchor,anchor+'''
        if (Forecast.Responded && Gap.Withhold(bot))
        {
            bot.SetInput(usualSpeed*Math.Cos(usualHeading-yaw), usualSpeed*Math.Sin(usualHeading-yaw), yaw);
            Forecast.Responded = false;
        }''')
    trial.write_bytes(code.encode())
    measure = (QA/'latchmark_salt.cs').read_text(encoding='utf8')
    measure = bench.replace(measure,'    private State endA, endB;', '''    internal static BotPoint Project(Player p, WorldDefinition world, double seconds)
        => Sample(p,world,seconds).Feet;
    private State endA, endB;''')
    feature = (QA/'foilmark_salt.cs').read_text(encoding='utf8')
    feature = bench.replace(feature,'if (!Test) return false;', '''if (!Test) return false;
        if (Horizon.Mode!=0) return Horizon.Decide(actor);''')
    (work/'Separation.cs').write_bytes(measure.encode())
    (work/'Traffic.cs').write_bytes(harness().encode())
    (work/'Gap.cs').write_bytes(feature.encode())
    return bench.original.tw.build(work,pub,[trial,replay,QA/'undertow_forecast.cs',
                      work/'Traffic.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs'])


def capture(pub,work):
    pub,work = pub.resolve(),work.resolve()
    exe = build(pub,work)
    (work/'server.sha256').write_text(hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest())
    (work/'exe.txt').write_text(str(exe))
    os.environ['GOLDTRACE_TIME']='0'
    bench.original.run('dotnet',exe,pub,work/'traffic.json','wide')


def timing(pub,work):
    pub,work = pub.resolve(),work.resolve()
    assert hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()==(work/'server.sha256').read_text()
    os.environ.update(GOLDTRACE_TIME='1',DOTNET_TieredCompilation='0')
    bench.original.run('dotnet',Path((work/'exe.txt').read_text()),pub,work/'cost.json','wide')


def combined(prior, order):
    source = prior[order]
    group = foil.controls(prior)[order]
    return [dict(a,**b) for a,b in zip(group,source['control'],strict=True)] + source['fine']


def pack(row):
    rules = {k:row.pop(k) for k in ('extended','veto')}
    for k,v in rules.items():
        branch = v.pop('visit')
        v['visitHash']=foil.digest(branch)
        assert branch==row['side' if branch['response'] else 'original']
    return foil.pack(row),rules


def point(order,row,rules):
    result = foil.point(order,row)
    g = row['decision']
    terminal = bool(g and g['minimum']<1.10 and abs(g['atMs']-100)<1e-8)
    for k in ('extended','veto'):
        evidence = rules[k]
        p = evidence['prediction']
        assert bool(p)==bool(g)
        if p:
            assert p['firstMinimum']==g['minimum'] and abs(p['firstAtMs']-g['atMs'])<1e-8
            assert p['terminal']==terminal
            extended = k=='extended' and terminal
            assert p['extraSamples']==(200 if extended else 0)
            assert 0<=p['minimum']<=g['minimum'] and 0<=p['atMs']<=150
            if p['minimum']<g['minimum']:
                assert extended and p['atMs']>100
            else:
                assert abs(p['atMs']-g['atMs'])<1e-8
            assert p['withhold']==(p['minimum']<.9 or (k=='veto' and terminal))
        applied = bool(p and not p['withhold'])
        assert evidence['sameOriginal']==(not applied) and evidence['sameSide']==(not g or applied)
        key = 'side' if applied else 'original'
        assert evidence['visitHash']==foil.digest(foil.original_record(row[key]))
        result[k]=result[key]
        result[k+'Applied']=applied
    prediction = rules['extended']['prediction']
    result.update(terminal=terminal,extraSamples=200 if terminal else 0,
        predicted150=prediction['minimum'] if prediction else None,
        predictedAt150Ms=prediction['atMs'] if prediction else None)
    return result


def select(work,order,filename,old):
    raw = bench.load(work/filename)
    assert raw['diameter']==old['diameter']==.9
    rules = []
    refs = combined(old,order)
    for r,ref in zip(raw['rows'],refs,strict=True):
        base,evidence = pack(r)
        assert base==ref, (order,r['order'])
        rules.append(evidence)
    return dict(controls=foil.digest(refs),mapRevision=raw['mapRevision'],cases=rules)


def forecast_rows(order,refs,evidence):
    assert evidence['controls']==foil.digest(refs)
    rows = [point(order,r,t) for r,t in zip(refs,evidence['cases'],strict=True)]
    assert len(rows)==1730
    return rows


def metrics(rows):
    summary = dict(visits=len(rows),proposed=sum(z['proposed'] for z in rows),
                   terminal=sum(z['terminal'] for z in rows),
                   terminalAlreadyBlocked=sum(z['terminal'] and not z['applied'] for z in rows))
    for branch in ('original','gated','extended','veto'):
        duration = []
        counts = Counter()
        for z in rows:
            a,b = z['original'],z[branch]
            duration.append(b['postMs'])
            applied = z.get(dict(gated='applied',extended='extendedApplied',
                                 veto='vetoApplied').get(branch,''),False)
            counts.update(applied=int(applied),earlier=int(b['arrivalMs']<a['arrivalMs']),
                          later=int(b['arrivalMs']>a['arrivalMs']),wallContacts=b['hits'],
                          savedContacts=a['hits']-b['hits'],near=int(b['postMs']>0),
                          newlyNear=int(a['postMs']==0<b['postMs']),
                          closerWhenNear=int(b['minimum']<.9 and b['minimum']<a['minimum']-1e-8),
                          shorter=int(b['postMs']<a['postMs']-1e-7),
                          longer=int(b['postMs']>a['postMs']+1e-7))
            if branch!='original' and z['proposed']:
                for ms in (100,150):
                    soon = any(s<2800+ms and e>2800 for s,e in z['side']['spans'])
                    counts[f'missed{ms}']+=int(applied and soon)
                    counts[f'withheldClear{ms}']+=int(not applied and not soon)
        assert counts['later']==counts['longer']==counts['newlyNear']==0
        assert counts['savedContacts']==counts['earlier']==counts['applied']
        summary[branch] = dict(**counts, minimum=min(z[branch]['minimum'] for z in rows),
                  maxPostMs=max(duration), sumPostMs=sum(duration),
                  aggregateGainMs=sum(z['original']['arrivalMs']-z[branch]['arrivalMs'] for z in rows))
    summary['projectionPairs'] = dict(standard=400*summary['proposed'],
        extra=200*summary['terminal'],redundant=200*summary['terminalAlreadyBlocked'])
    return summary


def summary(data,prior):
    assert data['priorMapRevision']==prior['mapRevision']
    assert data[ORDERS[0]]['mapRevision']==data[ORDERS[1]]['mapRevision']
    report = dict(server=data['server'],priorMapRevision=prior['mapRevision'],
                  mapRevision=data[ORDERS[0]]['mapRevision'])
    plot,edge,empty = [],[],{}
    for name in ORDERS:
        rows = forecast_rows(name,combined(prior,name),data[name])
        control,fine = rows[:725],rows[725:]
        serial = [z for z in control if z['departureMs']==2800]
        assert len(serial)==25
        assert all(z['extended']==z['veto']==z['original'] for z in fine)
        assert all(z['veto']==z['extended']==z['gated'] for z in serial)
        relevant = [z for z in control if z['extendedApplied']!=z['vetoApplied']]
        assert len(relevant)==5 and all(z['departureMs']==2500 and z['ally']==2 for z in relevant)
        assert all(z['extended']==z['gated'] and z['veto']==z['original'] for z in relevant)
        seen = {}
        for z in rows:
            event = (z['ally'],z['goal']['x'],z['goal']['z'],z['departureMs'])
            prediction = [z[k] for k in ('terminal','predicted','predicted150','predictedAt150Ms')]
            assert seen.setdefault(event,prediction)==prediction
        groups = dict(control=metrics(control),fine=metrics(fine),simultaneous=metrics(serial))
        assert groups['fine']['terminal']==835 and groups['fine']['terminalAlreadyBlocked']==585
        assert groups['fine']['gated']['missed100']==48
        assert groups['control']['extended']['closerWhenNear']==2
        assert groups['control']['veto']['closerWhenNear']==0
        assert groups['control']['extended']['applied']==(410 if name==ORDERS[0] else 430)
        report[name]=groups
        plot.extend(fine)
        edge.extend(relevant)
        empty[name]=[r for r in rows if not r['burstMs']]
    return report,plot,edge,empty


def compare_costs(samples,empty):
    from itertools import permutations
    from math import ceil
    expected_order = [i for p in permutations((0,1,2)) for i in p]
    samples_by_key = {k:{name:[] for name in ('gated','extended','veto')} for k in ('terminal','other')}
    cpus = set()
    for order in ORDERS:
        assert len(empty[order])==346
        for d,z in zip(samples[order]['rows'],empty[order],strict=True):
            o,t = d['order'],d['timing']
            assert not o['burstMs'] and o['startMs']==z['departureMs']
            assert o['allyGoal']==z['goal'] and o['allySlot']+1==z['ally']
            assert bool(t)==z['proposed']
            if not t:
                continue
            cpus.add(t['core'])
            assert [r[0] for r in t['costs']]==expected_order
            assert t['frequency']>0
            for i,key in enumerate(('gated','extended','veto')):
                q = t['expected'][i]
                assert q['firstMinimum']==z['predicted'] and q['terminal']==z['terminal']
                assert q['minimum']==z['predicted150' if i==1 else 'predicted']
                assert q['extraSamples']==(z['extraSamples'] if i==1 else 0)
                chosen = z['applied' if i==0 else key+'Applied']
                assert q['withhold']!=chosen
                bucket = samples_by_key['terminal' if z['terminal'] else 'other'][key]
                for mode,ticks,allocated in t['costs']:
                    if mode==i:
                        assert ticks>0 and allocated>=0
                        bucket.append((ticks*1_000_000/t['frequency'],allocated))
    def stats(items):
        times = sorted(t for t,b in items)
        return dict(calls=len(items),medianUs=median(times),p95Us=times[ceil(.95*len(items))-1],
                    medianAllocatedBytes=median(b for t,b in items))
    return dict(affinityMasks=sorted(cpus),calls=sum(len(x) for d in samples_by_key.values() for x in d.values()),
                **{cat:{rule:stats(vals) for rule,vals in cat_data.items()}
                  for cat,cat_data in samples_by_key.items()})


def analyze(data,costs):
    prior = bench.load(foil.HERE/'orders.json.gz')
    report,plot,edge,empty = summary(data,prior)
    assert all(costs[k]['mapRevision']==report['mapRevision'] for k in ORDERS)
    report['timing']=compare_costs(costs,empty)
    return report,plot,edge


def seal(work,out):
    old = bench.load(foil.HERE/'orders.json.gz')
    data = dict(server=(work/'server.sha256').read_text(),priorMapRevision=old['mapRevision'])
    costs = {}
    for order,suffix in zip(ORDERS,('.json','.reverse.json')):
        data[order]=select(work,order,'traffic'+suffix,old)
        costs[order]=bench.load(work/('cost'+suffix))
    report,plot,edge = analyze(data,costs)
    out.mkdir(parents=True,exist_ok=True)
    for filename,obj in (('plot',plot),('decisions',data),('timing',costs)):
        previous.zipped(out/(filename+'.json.gz'),obj)
    for filename,obj in (('comparison',report),('edge',edge)):
        (out/(filename+'.json')).write_bytes((json.dumps(obj,indent=2)+'\n').encode())


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','timing','seal','verify'))
    parser.add_argument('paths',nargs='*',type=Path)
    parser.add_argument('--out',type=Path,default=HERE)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='capture':
        capture(*args.paths)
    elif args.action=='timing':
        timing(*args.paths)
    elif args.action=='seal':
        seal(*args.paths,args.out)
    else:
        report,plot,edge = analyze(bench.load(args.out/'decisions.json.gz'),bench.load(args.out/'timing.json.gz'))
        assert report==bench.load(args.out/'comparison.json')
        assert plot==bench.load(args.out/'plot.json.gz') and edge==bench.load(args.out/'edge.json')
        print('Verified 725 controls and 1,005 fine visits per order, plus matched forecast timings.')
