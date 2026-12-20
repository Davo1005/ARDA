"""Runout · independent Frostwheel interval, turn and steering measurements."""
from collections import Counter
from itertools import product
from pathlib import Path
import gzip
import json
import math
import sys

import spoke_trace as prior
import spoke_smoke as wide
from spoke_trace import QA, ARCH, A2, C2, PHASES, check, save, read, load_visit, run, receipt, f, ice

WORK = QA.parents[1]/'.local-check/runout-sweep'
HERE = ARCH/'runout/sweep'
ice.WORK = WORK
FOCUS = [(99,54),(94,60)]


def driver():
    # Retain the published visitor's trajectory, plans and axis diagnostics.
    # The expanded matrix gives both approaches all phases and gaze choices.
    code = prior.driver()
    widths = wide.program()
    start,end = 'if (mode == "stress")','if (mode == "rates")'
    code = code[:code.index(start)] + widths[widths.index(start):widths.index(end)] + code[code.index(end):]
    edits = [
        ('int[] focus = [3,71,36,99,5,43,2,54];',
         'int[] focus = [3,71,36,99,5,43,2,54], second = [3,71,36,94,5,43,2,60];'),
        ('group<4;', 'group<6;'),
        ('group<2 ? schedules[3] : focus;', 'group<2 ? schedules[3] : group<4 ? focus : second;'),
        ('group==2 ? amber : cyan;', 'group%2==0 ? amber : cyan;'),
        ('var corners = new List<object>();', '''var corners = new List<object>();
    var gates = new List<object>();'''),
        ('bool outside = start.Distance(point) >= BotRoute.ArrivalRadius;', '''bool outside = start.Distance(point) >= BotRoute.ArrivalRadius;
            if (name=="a2/opposing-spawn" && (cursor==36 || cursor==69) && route.Cursor>cursor)
                gates.Add(new { tick, ms, cursor, selected=route.Cursor, last, start, point });'''),
        ('        trajectory = Hash(trajectory.ToArray()),', '''        gates,
        arrival = new { last, target=mesh.Point(route.Cells[^1]), radius=BotRoute.ArrivalRadius },
        trajectory = Hash(trajectory.ToArray()),'''),
    ]
    for old,new in edits:
        check(code.count(old)==1, 'visitor changed '+old)
        code = code.replace(old,new)
    return code


def build(phase,publication):
    folder = WORK/phase
    folder.mkdir(parents=True,exist_ok=True)
    pub = Path(publication).resolve(strict=True)
    project = folder/'Visitor.csproj'
    template = (QA/'wheeltrack_checks.csproj').read_text()
    project.write_text(template.replace('wheeltrack_checks.cs','Visitor.cs'))
    (folder/'Visitor.cs').write_text(driver(),encoding='utf8')
    run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj',
        '-o',folder/'bin',f'-p:GameDir={pub}','-v:q')
    for mode in ('rates','stress'):
        run('dotnet',folder/'bin/BotNavigationChecks.dll',pub,WORK/f'{phase}-{mode}.json',mode,ice.PRIOR)
        print(phase,mode,flush=True)


def distance(a,b):
    return math.hypot(a['x']-b['x'],a['z']-b['z'])


def fingerprint(doc,mode):
    # Remove the two extra measurements without touching the original
    # trajectory or its positions, wall counters, plans and crossings.
    def original(trial):
        return {k:v for k,v in trial.items() if k not in ('arrival','gates')}
    if mode=='rates':
        return [original(t) for t in doc['trials']]
    return [dict(row,trial=original(row['trial'])) for row in doc['trials']]


def final_gap(t):
    p = t['arrival']
    check(p['radius']==.075, 'arrival radius changed')
    return 1000*distance(p['last'],p['target'])


def gate_measure(row):
    current = 1000*distance(row['start'],row['point'])
    closest = f.axes(row['last'],row['start'],row['point'])
    check(current<75 or closest<75, 'no X then Z arrival')
    return dict(tick=row['tick'],ms=row['ms'],endpointMm=current,closestMm=closest,
                swept=current>=75)


def geometry(trials):
    # Test final arrival before the last movement update. The engine
    # compares feet to the planned cell centre, which can differ from the goal.
    check(all(wide.safe(t) and t['tick']+1==t['counts']['steps'] for t in trials), 'route failure')
    end = [final_gap(t) for t in trials]
    check(max(end)<75, 'arrival outside the last cell disk')
    crossings = f.passages(dict(trials=trials))
    check(not any(crossings[k] for k in ('advancedAxisOutside','advancedNoPlane',
                                        'advancedNextGrade','advancedExitGrade','advancedTargetGrade')),
          'invalid swept passage')
    check(not crossings['inaccessible']['toNext'] and not crossings['inaccessible']['toTarget'],
          'invalid approach')
    check(set(crossings['blockedDirectMerge'])<={A2+'/36-69'}, 'unexpected blocked merge')
    turns = {'entry':[], 'exit':[]}
    for t in trials:
        if t['name']!=A2:
            check(not t['gates'], 'foreign gate')
            continue
        check(len(t['gates'])==2, 'wrong number of A2 turns')
        for tag,g,at,x in zip(turns,t['gates'],[(36,69),(69,136)],[5.2,-8],strict=True):
            check((g['cursor'],g['selected'])==at and g['point']==dict(x=x,z=8), 'different turn')
            record = gate_measure(g)
            if record['swept']:
                check(any(c['tick']==g['tick'] and c['index']==g['cursor'] and c['selected']==g['selected']
                          and c['previous']==g['last'] and c['current']==g['start'] and c['point']==g['point']
                          for c in t['corners']), 'missing gate witness')
            turns[tag].append(record)
    def describe(records):
        return dict(accepted=len(records),swept=sum(r['swept'] for r in records),
                    maxSampleMm=max(r['endpointMm'] for r in records if not r['swept']),
                    maxSweptMm=max((r['closestMm'] for r in records if r['swept']),default=None))
    return dict(visits=len(trials),steps=sum(t['counts']['steps'] for t in trials),
                maxFinalMm=max(end),maxGoalDistanceM=max(t['miss'] for t in trials),contacts=0,
                crossings=crossings,turns={k:describe(v) for k,v in turns.items()})


def elapsed(key,ticks):
    _,i,j,phase,_ = key
    timing = [3,71,36,i,5,43,2,j]
    cycles,tail = divmod(ticks,8)
    return cycles*sum(timing)+sum((timing*2)[phase:phase+tail])


def identify(doc):
    samples = {wide.key(r):r['trial'] for r in doc['trials']}
    expected = set(product((A2,C2),wide.LONG,wide.LAST,range(8),(False,True)))
    check(samples.keys()==expected and len(doc['trials'])==len(expected)==25344, 'matrix coverage')
    for k,t in samples.items():
        check(t['phase']==k[3] and t['hz']==0 and t['schedule']==3 and
              elapsed(k,t['tick']+1)==t['elapsedMs'], 'simulation clock')
        for g in t['gates']:
            check(elapsed(k,g['tick'])==g['ms'], 'turn clock')
    return samples


def focus(t):
    out = dict(elapsedMs=t['elapsedMs'],tick=t['tick'],finalGapMm=final_gap(t),trajectory=t['trajectory'])
    if t['name']==A2:
        out['entry'],out['exit'] = map(gate_measure,t['gates'])
        out['ledgeMs'] = out['exit']['ms']-out['entry']['ms']
        out['finalLegMs'] = out['elapsedMs']-out['exit']['ms']
    return out


def compare_clocks(before,after):
    check(before.keys()==after.keys(), 'different clocks')
    delta,by_heading = Counter(),Counter()
    changed = 0
    for k,a in before.items():
        b = after[k]
        check(a['plans']==b['plans'], 'different route')
        if k[0]==C2 or k[1:3]==(99,54):
            check(a==b, 'control changed')
        check(a['gates']==b['gates'], 'earlier turn changed')
        change = b['elapsedMs']-a['elapsedMs']
        check(change<=0, 'slower visit')
        delta[change] += 1
        changed += a!=b
        if change:
            by_heading['fixed' if k[-1] else 'follow'] += 1
    sample = {}
    for i,j in FOCUS:
        for seat in (A2,C2):
            k = seat,i,j,0,False
            sample[f'{seat[:2]}-{i}-{j}'] = dict(before=focus(before[k]),after=focus(after[k]))
    return dict(total=len(before),changed=changed,earlier=sum(by_heading.values()),later=0,
                tied=delta[0],earlierByHeading=dict(by_heading),maxGainMs=-min(delta),
                shifts={str(ms):delta[ms] for ms in sorted(delta)},phaseZero=sample)


def history(before,after):
    # The older archive covers only the 90–100, 48–64 follow-heading subset.
    past = load_visit(f.HERE/'before-stress.json.gz')['trials']
    rows,old,new = [],Counter(),Counter()
    for sample in past:
        key = wide.key(sample)
        t = sample['trial']
        check(t['plans']==before[key]['plans'], 'Typebar plan change')
        x = before[key]['elapsedMs']-t['elapsedMs']
        y = after[key]['elapsedMs']-t['elapsedMs']
        old[x] += 1
        new[y] += 1
        if x>0 or y>0:
            rows.append(dict(key=list(key),typebarMs=t['elapsedMs'],beforeMs=x,afterMs=y))
    check(len(past)==2992 and sum(n for d,n in old.items() if d>0)==21,'prior delays')
    residual = [r for r in rows if r['afterMs']>0]
    check(len(residual)==1 and residual[0]['key']==[A2,100,63,5,False], 'remaining delay')
    k = tuple(residual[0]['key'])
    old_trial = next(r['trial'] for r in past if wide.key(r)==k)
    check(before[k]==after[k] and old_trial['tick']+1==after[k]['tick'] and
          old_trial['elapsedMs']==elapsed(k,old_trial['tick']+1)==10977 and
          after[k]['elapsedMs']==10982, '100/63 continuation')
    witness = dict(key=list(k),typebarTick=old_trial['tick'],typebarMs=old_trial['elapsedMs'],
                   current=focus(after[k]))
    return dict(visits=len(past),priorDelays=rows,residual=witness,same=new[0],
                earlier=sum(n for d,n in new.items() if d<0),later=sum(n for d,n in new.items() if d>0))


def timings(data,rates,samples):
    from statistics import median
    baseline = [dict(r,batches=[s for s in r['batches'] if s['group']<2]) for r in data['runs']]
    result = ice.timings(dict(data,runs=baseline),rates)
    for phase,run_ in zip(ice.ORDER,data['runs'],strict=True):
        check(prior.identity(rates[phase])==prior.identity(run_), 'timing identity')
        for group,(i,j,seat) in enumerate([(i,j,seat) for i,j in FOCUS for seat in (A2,C2)],2):
            series = [s for s in run_['batches'] if s['group']==group]
            check([s['round'] for s in series]==list(range(13)), 'timed rounds')
            steps = 16*samples[phase][seat,i,j,0,False]['counts']['steps']
            check(all(r['steps']==steps and r['contacts']==0 for r in series), 'timed route')
            def measure(key,scale,total):
                return round(median(s[key] for s in series)*scale/run_['frequency']/total,3)
            record = dict(planUs=measure('plan',1e6,16),steerNs=measure('steer',1e9,steps),
                          steerUsPerVisit=measure('steer',1e6,16),moveNs=measure('move',1e9,steps),
                          planBytesPerBatch=median(r['planBytes'] for r in series),
                          peakSteerBytes=max(r['allocated'] for r in series),steps=steps,contacts=0)
            result.setdefault(f'{seat[:2]}-{i}-{j}',[]).append(record)
    check(all(x['peakSteerBytes']==0 for runs in result.values() for x in runs), 'steering allocation')
    return result


MODES = ('rates','stress')
NAMES = [f'{p}-{mode}'for p in PHASES for mode in MODES]


def report(raw):
    rates = {p:raw[p+'-rates'] for p in PHASES}
    clocks = {p:raw[p+'-stress'] for p in PHASES}
    samples = {p:identify(doc) for p,doc in clocks.items()}
    versions = {p:prior.identity(rates[p]) for p in PHASES}
    check(versions['before']['mapRevision']==versions['after']['mapRevision'], 'different map')
    check(versions['before']['server']!=versions['after']['server'], 'same assembly')
    for mode,path in [('rates',prior.HERE/'after-rates.json.gz'),('stress',wide.OUT/'after.json.gz')]:
        doc = raw['before-'+mode]
        reference = load_visit(path)
        check(dict(doc,trials=fingerprint(doc,mode))==dict(reference,**versions['before']),
              'Tiller differs from Spoke '+mode)
    result = {}
    for p in PHASES:
        check(prior.identity(clocks[p])==versions[p], 'mixed builds')
        # Every base 100/56 clock, in either heading, occurs in both inputs.
        included = 0
        for t in rates[p]['trials']:
            if t['name'] in (A2,C2) and t['schedule']==3 and not t['hz']:
                check(samples[p][t['name'],100,56,t['phase'],t['fixedYaw']]==t, '100/56 overlap')
                included += 1
        check(included==32, 'base clock count')
        result[p] = dict(main=geometry(rates[p]['trials']),matrix=geometry(list(samples[p].values())))
    main = ice.check_rates(rates)
    check(sum(q['same'] for q in main['groups'] if q['clock'].startswith('fixed'))==640,
          'fixed movements changed')
    changes = f.compare_trials(*rates.values())
    check(not changes['later'], 'standard visit delayed')
    return dict(builds=versions,geometry=result,main=main,regularChanges=changes,
                matrix=compare_clocks(*samples.values()),typebar=history(*samples.values()),
                timing=timings(raw['bench'],rates,samples),
                digests={k:receipt(raw[k]) for k in NAMES+['bench']})


def pack(path,data):
    path.write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),
                                   compresslevel=6,mtime=0))


def seal(dest):
    raw = {name:read(WORK/f'{name}.json') for name in NAMES+['bench']}
    result = report(raw)
    dest.mkdir(parents=True,exist_ok=True)
    # The unchanged records, including final positions and trajectory hashes,
    # are identical. Keep the complete replacement rows for every difference.
    delta = {}
    for mode in MODES:
        a,b = (raw[p+'-'+mode] for p in PHASES)
        pack(dest/f'before-{mode}.json.gz',a)
        check(dict(b,trials=a['trials'],**prior.identity(a))==a, 'schema difference')
        rows = [[i,y]for i,(x,y) in enumerate(zip(a['trials'],b['trials'],strict=True)) if x!=y]
        delta[mode] = dict(**prior.identity(b),rows=rows)
    pack(dest/'changes.json.gz',delta)
    pack(dest/'bench.json.gz',raw['bench'])
    save(dest/'comparison.json',result)
    # Release the large trial tables before reloading them from the archive.
    del raw,a,b,delta,rows
    verify(dest)


def verify(dest):
    delta = load_visit(dest/'changes.json.gz')
    raw = dict(bench=load_visit(dest/'bench.json.gz'))
    for mode in MODES:
        a = raw['before-'+mode] = load_visit(dest/f'before-{mode}.json.gz')
        rows = a['trials'].copy()
        last = -1
        for i,row in delta[mode]['rows']:
            check(last<i<len(rows) and row!=rows[i], 'duplicate or unchanged row')
            rows[i] = row
            last = i
        raw['after-'+mode] = dict(a,trials=rows,**prior.identity(delta[mode]))
    result = report(raw)
    check(result==read(dest/'comparison.json'), 'comparison drift')
    print('Verified 4,736 regular and 25,344 interval trials with two headings.')
    print('Earlier regular',result['regularChanges']['earlier'],'matrix',result['matrix']['earlier'])

if __name__=='__main__':
    op = sys.argv[1]
    if op in PHASES:
        build(op,sys.argv[2])
    elif op=='bench':
        ice.benchmark(*sys.argv[2:])
    elif op in ('seal','verify'):
        (seal if op=='seal' else verify)(Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
    else:
        raise ValueError(op)
