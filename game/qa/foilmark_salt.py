"""Test a current-input proximity forecast against the private Salt Archive pilot."""
from argparse import ArgumentParser
from collections import Counter
import hashlib
import json
from math import dist
from pathlib import Path

import latchmark_salt as previous
from latchmark_salt import QA, bench, prior, ORDERS, BRANCHES

HERE = bench.ARCHIVE/'foilmark/salt'


def traffic():
    code = previous.harness()
    def swap(anchor, text):
        nonlocal code
        code = bench.replace(code,anchor,text)
    anchor = '            yield return new("traffic", "amber", 0, shelf, false, 2250, 550, burst, false, ally, delay, target);'
    swap(anchor,anchor+'''
        for (int ms = 2100; ms <= 2300; ++ms)
        foreach (var burst in clocks)
            yield return new("fine", "amber", 0, shelf, false, 2250, 550, burst, false, 1, ms, new BotPoint(16,5));''')
    swap('bool trace = order.AllySlot==1', 'bool trace = order.Group=="traffic" && order.AllySlot==1')
    swap('            bool measure = false;', '''            bool measure = false;
            int record = -1;
            List<Gap.Pair>[] paths = [[], [], []];
            Gap.World = world;
            Gap.Test = false;
            Gap.Decision = null;''')
    # Exact departure within a regular step. Keep all original step boundaries
    # including the decision at 2,250 ms and restoration at 2,800 ms.
    swap('                    Forecast.Step = 0;', '''                    if (order.Group == "fine" && elapsed < start)
                    {
                        dt = 50 - elapsed % 50;
                        if (elapsed < order.StartMs*3)
                            dt = Math.Min(dt, order.StartMs*3 - elapsed);
                    }
                    Forecast.Step = 0;''')
    swap('                    route.Steer(actor, mesh, now, facing);','''                    Gap.Other = ally!;
                    route.Steer(actor, mesh, now, facing);''')
    swap('                    if (count != actor.WallContactSequence) hits.Add(i);','''                    if (record >= 0)
                        paths[record].Add(new Gap.Pair(Gap.Feet.Of(actor,route.Cursor),
                            Gap.Feet.Of(ally!,allyRoute.Cursor)));
                    if (count != actor.WallContactSequence) hits.Add(i);''')
    swap('if (until == 0) samples[pilot ? 1 : 0].Add(separation);',
         'if (until == 0 && !Gap.Test) samples[pilot ? 1 : 0].Add(separation);')
    swap('''            var original = Visit(false);
            var side = Visit(true);''','''            record = 0;
            var original = Visit(false);
            record = 1;
            var side = Visit(true);
            record = 2;
            measure = false;
            Gap.Test = true;
            var gated = Visit(true);
            bool matchOriginal = paths[2].SequenceEqual(paths[0]);
            bool matchSide = paths[2].SequenceEqual(paths[1]);
            if (!matchOriginal && !matchSide)
                throw new InvalidDataException("Unmatched gated visit");''')
    swap('rows.Add(new {order, original, side, probes, samples',
         'rows.Add(new {order, original, side, gated, matchOriginal, matchSide, decision = Gap.Decision, probes, samples')
    return code


def capture(pub, work):
    pub,work = pub.resolve(),work.resolve()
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
    (work/'Separation.cs').write_bytes(measure.encode())
    (work/'Traffic.cs').write_bytes(traffic().encode())
    exe = bench.original.tw.build(work,pub,[trial,replay,QA/'undertow_forecast.cs',
                                         work/'Traffic.cs',work/'Separation.cs',QA/'foilmark_salt.cs'])
    bench.original.run('dotnet',exe,pub,work/'traffic.json','wide')
    (work/'server.sha256').write_text(hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest())


def window_summary(r, key):
    v = r[key]
    p = r['probes'][BRANCHES.index(key)]
    stop = min(r[k]['steps'] for k in BRANCHES)
    wins = [q for q in p['windows'] if q['step']<=stop]
    post = [q for q in wins if q['elapsed']>=8400]
    minimum = min(post,key=lambda z:z['min'])
    periods = previous.spans(wins)
    return dict(postMs=sum(b-max(a,2800) for a,b in periods if b>2800),
                totalMs=sum(b-a for a,b in periods), minimum=minimum['min'],
                atMs=minimum['elapsed']/3+minimum['atMs'], steps=v['steps'],
                arrivalMs=v['thirds']/3, hits=len(v['hits']), spans=periods)


def point(order,r):
    o = r['order']
    a,b = (window_summary(r,k) for k in BRANCHES)
    d = r['decision']
    apply = bool(d and not d['withhold'])
    return dict(order=order, departureMs=o['startMs'], burstMs=o['burstMs'],
        original=a,side=b,gated=b if apply else a,
        predicted=d['minimum'] if d else None, predictedAtMs=d['atMs'] if d else None,
        initial=r['original']['traffic']['atTurn']['distance'], applied=apply,
        proposed=bool(d), goal=o['allyGoal'], ally=o['allySlot']+1)


def digest(obj):
    canonical = json.dumps(obj,sort_keys=True,separators=(',',':')).encode()
    return hashlib.sha256(canonical).hexdigest()


def original_record(v):
    return dict(v,traffic={k:q for k,q in v['traffic'].items() if k!='matched'})


def pack(row):
    """Retain the native result once when the third visit duplicated a branch."""
    d = row['decision']
    applied = d is not None and not d['withhold']
    g = row.pop('gated')
    assert g==row['side' if applied else 'original']
    row['result'] = digest(g)
    samples = row.pop('samples')
    stop = min(len(a) for a in samples)
    for key,arr in zip(BRANCHES,samples,strict=True):
        v = row[key]
        t = v['traffic']
        offset = v['restore']
        assert len(arr)==v['steps']-offset+1
        assert min(arr)==t['nearest'] and arr.index(min(arr))+offset==t['closest']
        assert sum(d<.9 for d in arr)==t['close']
        hit = min(arr[:stop])
        t['matched'] = dict(minimum=hit,step=offset+arr.index(hit),
                            below=[i for i,d in enumerate(arr[:stop],offset) if d<.9])
    return row


def controls(raw):
    old = bench.load(previous.HERE/'orders.json.gz')
    assert old['mapRevision']==raw['mapRevision'] and old['diameter']==raw['diameter']==.9
    return old


def prepare(work):
    raw = dict(server=(work/'server.sha256').read_text())
    for order,name in zip(ORDERS,('traffic.json','traffic.reverse.json')):
        data = bench.load(work/name)
        for k in ('mapRevision','diameter'):
            assert raw.setdefault(k,data[k])==data[k]
        if order==ORDERS[0]:
            old = controls(raw)
        control = []
        for r,ref in zip(data['rows'][:725],old[order],strict=True):
            row = pack(r)
            assert all(row[k]==v for k,v in ref.items())
            # Reuse the exact prior records, including both sets of physics
            # windows. Store the digest of this run as a cross-check.
            control.append({k:v for k,v in row.items() if k not in ref})
        raw[order]=dict(priorHash=digest(old[order]),control=control,
                        fine=[pack(r) for r in data['rows'][725:]])
    return raw


def check_schedule(r):
    o = r['order']
    regular = o['group']=='traffic'
    command = 3*o['startMs']
    extra = int(command%50!=0)
    assert regular or (o['allySlot']==1 and prior.xy(o['allyGoal'])==(16,5))
    restore = 169 + extra
    for k,p in zip(BRANCHES,r['probes'],strict=True):
        v = r[k]
        assert v['restore']==restore and v['arrived'] and v['steps']==p['endChecks']
        assert v['traffic']['allyPlans'][0]==(command+49)//50+1
        assert v['thirds']==(v['steps']-extra-len(o['burstMs']))*50 + 3*sum(o['burstMs'])
        t = v['traffic']
        assert t['routes'][0]['step']==restore
        assert t['remaining']==len(set(t['routes'][0]['allyCells']))
        assert t['shared']==len(t['routes'][0]['shared'])
        for q in t['routes']:
            assert q['shared']==[c for c in q['cells'] if c in q['allyCells']]
        last = 0
        for q in p['windows']:
            i,dt = q['step'],q['dt']
            assert last<i<=v['steps']
            last = i
            if extra and i==command//50+1:
                begin,length = (i-1)*50,command%50
            elif extra and i==command//50+2:
                begin,length = command,50-command%50
            else:
                begin,length = previous.timing(o,i-int(extra and i>command//50+2))
            assert (q['elapsed'],dt)==(begin,length)
            assert q['n']==16*((dt+2)//3) and 0<=q['atMs']<=dt/3+1e-10
            assert bool(q['spans'])==(q['min']<.9)==bool(q['counts'][2])
            assert all(0<=a<b<=dt/3+1e-10 for a,b in q['spans'])
            if i>min(r[b]['steps'] for b in BRANCHES):
                assert not q['spans']
    a,b = (r[k] for k in BRANCHES)
    assert a['forecast']==b['forecast'] and a['response']==0
    assert a['traffic']['routes'][0]==b['traffic']['routes'][0]
    assert a['traffic']['atTurn']==b['traffic']['atTurn']
    d = r['decision']
    eligible = bool(a['traffic']['remaining'] and not a['traffic']['shared'] and a['forecast']['danger'])
    assert bool(d)==eligible==bool(b['response'])
    if d:
        assert d['now']==a['traffic']['atTurn']['distance'] and 0<=d['minimum']<=d['now']
        assert 0<=d['atMs']<=100 and d['withhold']==(d['minimum']<.9)
        assert b['response']==restore and b['hits']==a['hits'][:-1] and b['plans']==a['plans'][:-1]
        assert b['thirds']<a['thirds']
    else:
        assert a==b and r['probes'][0]==r['probes'][1]
    applied = d and not d['withhold']
    assert r['matchOriginal']==(not applied) and r['matchSide']==(not d or bool(applied))
    assert r['result']==digest(original_record(b if applied else a))


def summarize(points):
    size = len(points)
    counts = Counter(visits=size)
    for z in points:
        a,b,g = (z[k] for k in ('original','side','gated'))
        t = a['postMs']
        prev = b['postMs']
        next_time = g['postMs']
        proposed = z['proposed']
        veto = proposed and not z['applied']
        close_soon = any(s<2900 and e>2800 for s,e in b['spans'])
        counts.update(proposed=int(proposed),withheld=int(veto),applied=int(z['applied']),
            shorterArrival=int(g['arrivalMs']<a['arrivalMs']),laterArrival=int(g['arrivalMs']>a['arrivalMs']),
            contactsSaved=a['hits']-g['hits'], originalNear=int(t>0),priorNear=int(prev>0),gatedNear=int(next_time>0),
            introduced=int(next_time>0 and t==0),avoided=int(next_time==0 and t>0),
            longerBeforeGate=int(prev>t+1e-7), longer=int(next_time>t+1e-7), shorter=int(next_time<t-1e-7),
            lowerMinimumWhileNear=int(g['minimum']<.9 and g['minimum']<a['minimum']-1e-8),
            missedWithin100=int(z['applied'] and close_soon),falseAlarmWithin100=int(veto and not close_soon),
            withheldShorter=int(veto and prev<t-1e-7))
    summary = dict(counts=counts)
    for key in ('original','side','gated'):
        values = [p[key] for p in points]
        summary[key] = dict(minimum=min(x['minimum'] for x in values),
                            maxPostMs=max(x['postMs'] for x in values),
                            maxTotalMs=max(x['totalMs'] for x in values),
                            aggregatePostMs=sum(x['postMs'] for x in values))
    near = [z for z in points if z['gated']['minimum']<.9]
    if near:
        summary['worstChangeWhileNear']=min(near,key=lambda z:z['gated']['minimum']-z['original']['minimum'])
    return summary


def analyze(raw):
    old = controls(raw)
    report = {k:raw[k] for k in ('server','mapRevision','diameter')}
    plot = []
    for order in ORDERS:
        group = raw[order]
        assert group['priorHash']==digest(old[order])
        control = [dict(ref,**g) for ref,g in zip(old[order],group['control'],strict=True)]
        fine = group['fine']
        assert len(control)==725 and len(fine)==1005
        assert [(r['order']['startMs'],tuple(r['order']['burstMs'])) for r in fine]==[
            (ms,b) for ms in range(2100,2301) for b in prior.BURSTS]
        all_rows = control+fine
        events = {}
        for r in all_rows:
            check_schedule(r)
            o = r['order']
            # Choice is made before the first uneven interval. The five
            # subsequent clocks must therefore produce the same prediction.
            event = (o['allySlot'],prior.xy(o['allyGoal']),o['startMs'])
            assert events.setdefault(event,r['decision'])==r['decision']
        base = [point(order,r) for r in control]
        grid = [point(order,r) for r in fine]
        simultaneous = [z for z in base if z['departureMs']==2800]
        assert len(simultaneous)==25
        assert [z for z in grid if z['departureMs']%100==0]==[
            z for z in base if 2100<=z['departureMs']<=2300 and prior.xy(z['goal'])==(16,5)]
        plot.extend(grid)
        groups = dict(control=summarize(base),simultaneous=summarize(simultaneous),fine=summarize(grid))
        for g in groups.values():
            c = g['counts']
            assert c['laterArrival']==c['longer']==c['introduced']==0
            assert c['contactsSaved']==c['shorterArrival']==c['applied']
        assert groups['control']['counts']['longerBeforeGate']==7
        assert groups['control']['counts']['applied']==(420 if order=='a1First' else 440)
        assert groups['fine']['counts']['longerBeforeGate']==437
        assert groups['fine']['counts']['missedWithin100']==48
        assert groups['fine']['counts']['lowerMinimumWhileNear']==166
        assert all(z['applied']==(z['departureMs']>2250) for z in grid)
        origin = prior.xy(fine[0]['original']['forecast']['origin'])
        report[order]=dict(**groups,
            maxRestorationShift=max(dist(origin,prior.xy(r['original']['forecast']['origin'])) for r in fine),
            matchedUpdates=sum(p['endChecks'] for r in all_rows for p in r['probes']),
            prefixIntervals=sum(win['n'] for r in all_rows for p in r['probes'] for win in p['windows']),
            priorHash=group['priorHash'])
    return report,plot


def seal(work,out):
    raw = prepare(work)
    report,plot = analyze(raw)
    out.mkdir(parents=True,exist_ok=True)
    previous.zipped(out/'orders.json.gz',raw)
    previous.zipped(out/'plot.json.gz',plot)
    (out/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','seal','verify'))
    parser.add_argument('paths',type=Path,nargs='*')
    parser.add_argument('--out',type=Path,default=HERE)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable Python assertions')
    if args.action=='capture':
        capture(*args.paths)
    elif args.action=='seal':
        seal(*args.paths,args.out)
    else:
        report,plot = analyze(bench.load(args.out/'orders.json.gz'))
        assert report==bench.load(args.out/'comparison.json')
        assert plot==bench.load(args.out/'plot.json.gz')
        print('Verified both orders, each with 725 original schedules and 1,005 exact A2 departures.')
