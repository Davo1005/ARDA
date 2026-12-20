"""Compare native movement prefixes under both reservation orders on Salt Archive."""
from argparse import ArgumentParser
from collections import Counter
import gzip
import hashlib
import json
from math import dist
from pathlib import Path

import chalkline_salt as prior
import undertow_routes as bench

HERE = bench.ARCHIVE/'latchmark/salt'
QA = Path(__file__).resolve().parent
ORDERS = ('a1First','allyFirst')
BRANCHES = ('original','side')


def harness():
    """Reuse Chalkline's paired controls, leaving each player's movement until both steer."""
    code = (QA/'chalkline_salt.cs').read_text(encoding='utf8')
    def swap(anchor,text):
        nonlocal code
        code = bench.replace(code,anchor,text)
    swap('Capture(world, mesh, file, false);', 'Capture(world, mesh, file, true, false);')
    swap('Path.ChangeExtension(file, ".disjoint.json"), true);',
         'Path.ChangeExtension(file, ".reverse.json"), true, true);')
    swap('string file, bool requireDisjoint)', 'string file, bool requireDisjoint, bool allyFirst)')
    swap('int[] stops = new int[2];', '''int[] stops = new int[2];
            bool measure = false;
            Separation[] probes = [new(), new()];
            bool trace = order.AllySlot==1 && (
                (order.AllyGoal!.Value.X==16 && ((order.StartMs==2100 && order.BurstMs.FirstOrDefault()==3)
                    || (order.StartMs==2200 && order.BurstMs.FirstOrDefault()==100)))
                || (order.StartMs==2800 && order.BurstMs.Length==0));''')
    # Move only the ally's planning and steer block. GameRoom also plans and
    # steers in actor order before applying the movement of either player.
    start = code.index('                    bool allyPlan = false, allyHit = false;')
    stop = code.index('                        int prev = ally.WallContactSequence;',start)
    preparation = code[start:stop]
    swap(preparation,'''                    if (measure) probes[pilot ? 1 : 0].Observe(actor, ally!, world, i, elapsed, dt, trace);
                    if (ally != null)
                    {
                        var feet = BotPoint.At(ally);
''')
    swap('                    bool plan = route.NeedsPlan(now, target);',
         preparation.replace('                    if (ally != null)', '                    void PrepareAlly()') +
         '''                    }
                    if (allyFirst) PrepareAlly();
                    bool plan = route.NeedsPlan(now, target);''')
    swap('var feet = BotPoint.At(ally);\n                        if (elapsed >=',
         'var feet = BotPoint.At(ally!);\n                        if (elapsed >=')
    swap('allyRoute.Steer(ally, mesh, now, null);','allyRoute.Steer(ally!, mesh, now, null);')
    swap('if (Forecast.Responded) response = i;',
         'if (Forecast.Responded) response = i;\n                    if (!allyFirst) PrepareAlly();')
    swap('                    Check(actor, world);\n                    if (!pilot)',
         '                    Check(actor, world);\n                    if (measure) probes[pilot ? 1 : 0].Confirm(actor, ally!);\n                    if (!pilot)')
    swap('rows.Add(new {order, original, side, samples', 'rows.Add(new {order, original, side, probes, samples')
    swap('            var original = Visit(false);','''            Visit(false);
            Visit(true);
            var cutoff = samples.Min(s => s.Count);
            for (var i = 0; i < 2; ++i)
            {
                probes[i].Ceiling = samples[i].Take(cutoff).Min();
                samples[i].Clear();
            }
            measure = true;
            var original = Visit(false);''')
    return code


def capture(pub, work):
    pub, work = pub.resolve(),work.resolve()
    bench.build(pub,work)
    replay = work/'Replay.cs'
    replay.write_bytes(bench.replace(replay.read_text(encoding='utf8'),'Matrix.Run(', 'Traffic.Run(').encode())
    traffic = work/'Traffic.cs'
    traffic.write_bytes(harness().encode())
    exe = bench.original.tw.build(work,pub,[work/'TrialRoute.cs',replay,QA/'undertow_forecast.cs',
                                         traffic,QA/'latchmark_salt.cs'])
    bench.original.run('dotnet',exe,pub,work/'traffic.json','wide')
    (work/'server.sha256').write_text(hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest())


def spans(windows):
    result = []
    for window in windows:
        for a,b in window['spans']:
            start,end = window['elapsed']/3+a,window['elapsed']/3+b
            if result and abs(start-result[-1][1])<1e-8:
                result[-1][1] = end
            else:
                result.append([start,end])
    return result


def metrics(row,key,include_track=False):
    stop = min(row[b]['steps'] for b in BRANCHES)
    probe = row['probes'][BRANCHES.index(key)]
    windows = [w for w in probe['windows'] if w['step']<=stop]
    periods = spans(windows)
    nearest = min((w for w in windows if w['step']>=169), key=lambda w:w['min'])
    post = sum(b-max(a,2800) for a,b in periods if b>2800)
    duration = sum(b-a for a,b in periods)
    result = dict(spans=periods,postMs=post,totalMs=duration,minimum=nearest['min'],
                  atMs=nearest['elapsed']/3+nearest['atMs'],steps=row[key]['steps'],
                  endCount=len(row[key]['traffic']['matched']['below']))
    if include_track:
        result['track'] = probe['track']
    return result


def focus(rows):
    selected = []
    for row in rows:
        o = row['order']
        if not row['probes'][0]['track'] or o['startMs']==2800:
            continue
        point = dict(departureMs=o['startMs'],burstMs=o['burstMs'])
        for k in BRANCHES:
            point[k] = metrics(row,k,True)
        selected.append(point)
    assert [r['departureMs'] for r in selected] == [2100,2200]
    return selected


def zipped(path,obj):
    payload = json.dumps(obj,separators=(',',':')).encode()
    path.write_bytes(gzip.compress(payload,mtime=0))


def check_chalkline(rows):
    baseline = bench.load(prior.HERE/'visits.json.gz')
    comparison = prior.compare_disjoint(baseline)
    assert comparison == bench.load(prior.HERE/'disjoint.json')
    traffic = [r for r in baseline['rows'] if r['order']['group']=='traffic']
    for r,ref in zip(rows,traffic,strict=True):
        assert r['order'] == ref['order']
        t = ref['original']['traffic']
        eligible = t['remaining'] and not t['shared']
        for k in BRANCHES:
            expected = ref[k] if eligible else ref['original']
            actual = r[k]
            if not eligible:
                # The old comparison window ended at the unguarded pilot's
                # arrival. Its cached end-point summary can differ in length.
                actual = dict(actual,traffic=dict(actual['traffic'],matched=expected['traffic']['matched']))
            assert actual == expected
    return comparison


def timing(o,step):
    burst = o['burstMs']
    i = max(0,min(step-169,len(burst)))
    start = (step-1-i)*50+sum(burst[:i])*3
    dt = 3*burst[i] if step>=169 and i<len(burst) else 50
    return start,dt


def check_intervals(r,key,totals,errors):
    o = r['order']
    v = r[key]
    cutoff = min(r[b]['steps'] for b in BRANCHES)
    p = r['probes'][BRANCHES.index(key)]
    assert p['endChecks'] == v['steps']
    assert timing(o,v['steps']+1)[0] == v['thirds']
    t = v['traffic']
    assert [x['step'] for x in t['routes']] == [i for i in v['plans'] if i>=169]
    first = t['routes'][0]
    assert len(set(first['allyCells'])) == t['remaining']
    assert len(first['shared']) == t['shared']
    for plan in t['routes']:
        assert plan['shared'] == [c for c in plan['cells'] if c in plan['allyCells']]
    assert t['allyPlans'][0] == o['startMs']*3//50+1
    assert v['arrived'] and dist(prior.xy(v['goal']),prior.xy(v['end'])) < .5
    totals.update(fullUpdates=p['endChecks'])
    last = 0
    estimates = [0.,0.,0.]
    for win in p['windows']:
        i, dt, n = win['step'],win['dt'],win['n']
        assert last < i <= v['steps'] and timing(o,i) == (win['elapsed'],dt)
        last = i
        assert n == 16*((dt+2)//3) and 0<=win['atMs']<=dt/3+1e-10
        assert (win['min']<.9) == bool(win['spans']) == (win['counts'][-1]>0)
        previous = -1
        for start,end in win['spans']:
            assert previous<start<end<=dt/3+1e-10
            previous = end
        totals.update(prefixIntervals=n)
        if 169<=i<=cutoff:
            for j,stride in enumerate((16,4,1)):
                count = win['counts'][j]
                assert 0<=count<=2*(n//stride)
                estimates[j]+=count*dt*stride/(6*n)
    m = metrics(r,key)
    assert m['minimum'] <= t['matched']['minimum']+1e-12
    assert (m['minimum']<.9) == (m['postMs']>0) == (m['endCount']>0)
    for i,value in enumerate(estimates):
        errors[i] = max(errors[i],abs(value-m['postMs']))
    if p['track']:
        track = p['track']
        assert track[0][1]==2000 and track[-1][1]>=3600
        assert all(0 < b[1]-a[1] <= 1+1e-9 for a,b in zip(track,track[1:]))
        for step,ms,*coords in track:
            begin,duration = timing(o,step)
            assert begin-1e-8<=ms*3<=begin+duration+1e-8
            if ms>=2800 and ms<3600:
                assert dist(coords[:2],coords[2:]) >= m['minimum']-1e-9
    return m


def report_order(rows,ally_first):
    totals, simultaneous, longer = Counter(), [], []
    errors = [0.,0.,0.]
    assert len(rows) == 725
    for r in rows:
        o = r['order']
        a,b = (r[k] for k in BRANCHES)
        assert o['group']=='traffic' and a['restore']==b['restore']==169 and a['response']==0
        t,u = a['traffic'],b['traffic']
        assert t['routes'][0]==u['routes'][0] and a['forecast']==b['forecast']
        eligible = t['remaining']>0 and t['shared']==0
        applied = eligible and b['forecast']['danger']
        assert b['response'] == (169 if applied else 0)
        if applied:
            assert a['plans'][:-1]==b['plans'] and a['hits'][:-1]==b['hits'] and b['thirds']<a['thirds']
        else:
            assert a==b and r['probes'][0]==r['probes'][1]
        ma,mb = (check_intervals(r,k,totals,errors) for k in BRANCHES)
        # Both branches have the same motion before restoring the shelf order.
        assert abs((ma['totalMs']-ma['postMs'])-(mb['totalMs']-mb['postMs'])) < 1e-7
        x,y = ma['postMs'],mb['postMs']
        delta = y-x
        totals.update(visits=1,eligible=int(eligible),applied=int(applied),
                      earlier=int(b['thirds']<a['thirds']),later=int(b['thirds']>a['thirds']),
                      contactsSaved=len(a['hits'])-len(b['hits']),
                      originalNear=int(x>0),sideNear=int(y>0),
                      introduced=int(x==0 and y>0),avoided=int(y==0 and x>0),
                      longer=int(delta>1e-7),shorter=int(delta< -1e-7),
                      additionalEndSamples=int(mb['endCount']>ma['endCount']))
        if delta>1e-7:
            assert o['allySlot']==1 and prior.xy(o['allyGoal'])==(16,5) and o['startMs'] in (2100,2200)
            longer.append(dict(departureMs=o['startMs'],burstMs=o['burstMs'],original=ma,side=mb,deltaMs=delta))
        if o['startMs']==2800:
            assert bool(t['remaining'])==ally_first
            simultaneous.append(dict(ally=o['allySlot']+1,goal=o['allyGoal'],burstMs=o['burstMs'],
                remaining=t['remaining'],shared=t['shared'],applied=applied,
                originalMs=x,sideMs=y,originalMin=ma['minimum'],sideMin=mb['minimum'],
                originalSteps=ma['steps'],sideSteps=mb['steps']))
    assert len(simultaneous)==25 and sum(s['applied'] for s in simultaneous)==(15 if ally_first else 0)
    assert totals['applied']==(450 if ally_first else 430)
    assert totals['introduced']==totals['later']==0 and len(longer)==7 and totals['additionalEndSamples']==2
    assert errors[-1]<.0625
    return dict(counts=totals,maxGridErrorMs=errors,simultaneous=simultaneous),longer


def analyze(raw):
    assert raw['diameter']==.9 and raw['mapRevision']==bench.load(prior.HERE/'comparison.json')['mapRevision']
    prior_results = check_chalkline(raw['a1First'])
    assert [r['order'] for r in raw['a1First']]==[r['order'] for r in raw['allyFirst']]
    normal,losses = report_order(raw['a1First'],False)
    reverse,other = report_order(raw['allyFirst'],True)
    assert losses == other
    assert all(normal['counts'][k]==v for k,v in prior_results['counts'].items())
    tracks = focus(raw['a1First'])
    assert tracks == focus(raw['allyFirst'])
    for point in tracks:
        a,b = point['original']['track'],point['side']['track']
        assert [f[:2] for f in a]==[f[:2] for f in b]
        assert [f[4:] for f in a]==[f[4:] for f in b]
        assert [f for f in a if f[1]<=2800]==[f for f in b if f[1]<=2800]
    report = dict(server=raw['server'], mapRevision=raw['mapRevision'], diameter=raw['diameter'],
                  priorSelections=prior_results['selectionsSha256'], a1First=normal,
                  allyFirst=reverse, longer=losses)
    return report,tracks


def seal(work,out):
    raw = dict(server=(work/'server.sha256').read_text())
    for key,filename in zip(ORDERS,('traffic.json','traffic.reverse.json')):
        d = bench.load(work/filename)
        assert raw.setdefault('mapRevision',d['mapRevision'])==d['mapRevision']
        assert raw.setdefault('diameter',d['diameter'])==d['diameter']
        if key=='a1First':
            # Includes a fresh replay of each gated pair. This also compacts
            # the full arrays of step-end distances into prior's summaries.
            assert prior.compare_disjoint(bench.load(prior.HERE/'visits.json.gz'),d)==bench.load(prior.HERE/'disjoint.json')
        else:
            prior.compact(d)
        raw[key]=d['rows']
    report,tracks = analyze(raw)
    out.mkdir(parents=True,exist_ok=True)
    zipped(out/'focus.json.gz',tracks)
    zipped(out/'orders.json.gz',raw)
    (out/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['capture','seal','verify'])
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
        result,tapes = analyze(bench.load(args.out/'orders.json.gz'))
        assert result==bench.load(args.out/'comparison.json')
        assert tapes==bench.load(args.out/'focus.json.gz')
        print('Verified 725 matched Salt Archive traffic schedules in each planning order.')
