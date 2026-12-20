"""Frostwheel two-team replay and isolated Amber 2 interval changes."""
from collections import Counter
from itertools import product
from pathlib import Path
import json
import sys

import runout_sweep as runout
from runout_sweep import (
    A2, C2, ARCH, PHASES, QA, check, ice, f, prior, read, save, receipt, run,
    load_visit, pack, focus, geometry, identify, wide
)

WORK = QA.parents[1]/'.local-check/fallboard-sweep'
HERE = ARCH/'fallboard/sweep'
ice.WORK = WORK
CLOCK = [3,71,36,100,5,43,2,63]
DURATIONS = [1,2,3,5,16,33,36,43,54,56,60,63,70,71,80,90,99,100]
OFFSETS = {'exit':list(range(-12,10)), 'finish':list(range(-9,-1))}
MODES = ('rates','stress','probe')
# Exit steering decision and last steering update in each of Runout's
# eight starting phases. Verify both arrays against its archived visits.
EXITS = [156,155,154,153,152,157,158,157]
FINISHES = [272,271,270,269,268,271,274,273]


def driver():
    code = runout.driver()
    probes = '''if (mode == "probe")
{
    var trials = new List<object>();
    string name = "a2/opposing-spawn";
    var (team, slot, goal) = goals[name];
    schedules[3] = CLOCK;
    int[] exits = EXITS;
    int[] finishes = FINISHES;
    for (int phase = 0; phase < 8; phase++)
    foreach (bool face in new[] { false, true })
    foreach (string window in new[] { "exit", "finish" })
    {
        int basis = window=="exit" ? exits[phase] : finishes[phase];
        int[] offsets = window=="exit" ? EXIT_OFFSETS : FINISH_OFFSETS;
        foreach (int offset in offsets)
        foreach (int replacement in new int[] DURATIONS)
        {
            int at = basis + offset;
            var trial = Visit(name, team, slot, goal, 0, 3, phase, face, at, replacement);
            trials.Add(new { window, offset, at, replacement, trial });
        }
    }
    Save(new { server, world.MapRevision, trials });
    return;
}

'''
    for key,values in (('CLOCK',CLOCK),('EXITS',EXITS),('FINISHES',FINISHES),
                       ('EXIT_OFFSETS',OFFSETS['exit']),('FINISH_OFFSETS',OFFSETS['finish']),
                       ('DURATIONS','{'+','.join(map(str,DURATIONS))+'}')):
        probes = probes.replace(key,values if isinstance(values,str) else json.dumps(values))
    edits = [
        ('if (mode == "stress")', probes+'if (mode == "stress")'),
        ('int phase, bool fixedYaw)', 'int phase, bool fixedYaw, int at = -1, int replacement = 0)'),
        ('int dt = hz == 0 ? schedules[schedule][(tick + phase) % 8] : 0;',
         'int dt = tick == at ? replacement : hz == 0 ? schedules[schedule][(tick + phase) % 8] : 0;'),
        ('group<6;', 'group<8;'),
        ('var routes = goals.Values.ToArray();',
         'int[] shifted = '+json.dumps(CLOCK[5:]+CLOCK[:5])+';\n    var routes = goals.Values.ToArray();'),
        ('group<4 ? focus : second;', 'group<4 ? focus : group<6 ? second : shifted;')
    ]
    for old,new in edits:
        check(code.count(old)==1, 'visitor changed '+old)
        code = code.replace(old,new)
    return code


def build(phase,publication,modes=MODES):
    folder = WORK/phase
    folder.mkdir(parents=True,exist_ok=True)
    pub = Path(publication).resolve(strict=True)
    project = folder/'Visitor.csproj'
    template = (QA/'wheeltrack_checks.csproj').read_text()
    project.write_text(template.replace('wheeltrack_checks.cs','Visitor.cs'))
    (folder/'Visitor.cs').write_text(driver(),encoding='utf8')
    run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj',
        '-o',folder/'bin',f'-p:GameDir={pub}','-v:q')
    for mode in modes:
        run('dotnet',folder/'bin/BotNavigationChecks.dll',pub,WORK/f'{phase}-{mode}.json',mode,ice.PRIOR)
        print(phase,mode,flush=True)


def reference(mode):
    # Runout stores Tiller plus complete replacement rows. The current
    # archived witnesses must still match those records after a new publish.
    doc = load_visit(runout.HERE/f'before-{mode}.json.gz')
    for i,row in load_visit(runout.HERE/'changes.json.gz')[mode]['rows']:
        doc['trials'][i] = row
    return doc


def probes(doc,matrix):
    records = {}
    unchanged = 0
    for row in doc['trials']:
        trial = row['trial']
        phase,face = trial['phase'],trial['fixedYaw']
        base = matrix[A2,100,63,phase,face]
        window,offset,dt = row['window'],row['offset'],row['replacement']
        key = phase,face,window,offset,dt
        at = (EXITS if window=='exit' else FINISHES)[phase]+offset
        check(at==row['at'] and 0<=at<=trial['tick'], 'unreached probe interval')
        check(trial['name']==A2 and trial['schedule']==3 and not trial['hz'] and
              trial['plans']==base['plans'], 'probe route')
        check(key not in records, 'duplicate probe')
        diff = dt-CLOCK[(at+phase)%8]
        def elapsed(ticks):
            expected = runout.elapsed((A2,100,63,phase,face),ticks)
            return expected+(diff if ticks>at else 0)
        check(elapsed(trial['tick']+1)==trial['elapsedMs'], 'probe clock')
        for turn in trial['gates']:
            check(elapsed(turn['tick'])==turn['ms'], 'probe turn clock')
        if diff==0:
            check(base==trial, 'unchanged interval')
            unchanged += 1
        records[key] = trial
    cases = {(p,b,w,o,d) for w in OFFSETS for p,b,o,d in
             product(range(8),(False,True),OFFSETS[w],DURATIONS)}
    check(records.keys()==cases and len(records)==8640 and unchanged==480, 'probe coverage')
    return records


def history(matrix):
    doc = load_visit(f.HERE/'before-stress.json.gz')
    before,after = matrix.values()
    delta = {phase:Counter() for phase in PHASES}
    prior_delay = []
    for row in doc['trials']:
        key = wide.key(row)
        old = row['trial']
        check(before[key]['plans']==after[key]['plans']==old['plans'], 'Typebar plan')
        for phase,results in matrix.items():
            delta[phase][results[key]['elapsedMs']-old['elapsedMs']] += 1
        if old['elapsedMs']<before[key]['elapsedMs']:
            prior_delay.append((key,old))
    check(len(doc['trials'])==2992 and len(prior_delay)==1, 'Typebar visit count')
    key,old = prior_delay[0]
    check(key==(A2,100,63,5,False) and old['elapsedMs']==10977 and before[key]['elapsedMs']==10982,
          'remaining Typebar delay')
    def stats(values):
        return dict(earlier=sum(n for d,n in values.items() if d<0),tied=values[0],
                    later=sum(n for d,n in values.items() if d>0))
    return dict(visits=2992,key=list(key),typebarMs=old['elapsedMs'],typebarTick=old['tick'],
                before=stats(delta['before']),after=stats(delta['after']))


def changes(before,after):
    check(before.keys()==after.keys(), 'visit identity')
    elapsed,turns = Counter(),Counter()
    by_heading = Counter()
    changed = 0
    for key,x in before.items():
        y = after[key]
        check(x['plans']==y['plans'], 'plan change')
        if x['name']!=A2:
            check(x==y,'changed control visit')
        else:
            check(x['gates'][0]==y['gates'][0], 'different entry to ledge')
            turns[y['gates'][1]['ms']-x['gates'][1]['ms']] += 1
        dt = y['elapsedMs']-x['elapsedMs']
        check(dt<=0, 'delayed arrival')
        elapsed[dt] += 1
        changed += x!=y
        if dt<0:
            by_heading['fixed' if x['fixedYaw'] else 'follow'] += 1
    def summary(counts):
        return dict(earlier=sum(n for d,n in counts.items() if d<0),tied=counts[0],
                    later=sum(n for d,n in counts.items() if d>0),
                    minMs=min(counts),maxMs=max(counts))
    return dict(total=len(before),changed=changed,arrival=summary(elapsed),
                earlierByHeading=dict(by_heading),exit=summary(turns),
                durationsMs={str(d):elapsed[d] for d in sorted(elapsed)})


def compare(data):
    rates = {p:data[p+'-rates'] for p in PHASES}
    ids = {p:prior.identity(rates[p]) for p in PHASES}
    check(ids['before']['mapRevision']==ids['after']['mapRevision'], 'different map')
    check(ids['before']['server']!=ids['after']['server'], 'same assembly')
    for mode in ('rates','stress'):
        check(data['before-'+mode]==dict(reference(mode),**ids['before']), 'Runout baseline')
    matrix,extra,measures = {},{},{}
    for p in PHASES:
        for mode in MODES:
            check(prior.identity(data[p+'-'+mode])==ids[p], 'mixed release')
        m = matrix[p] = identify(data[p+'-stress'])
        q = extra[p] = probes(data[p+'-probe'],m)
        controls = [t for t in rates[p]['trials'] if t['name'] in (A2,C2)
                    and not t['hz'] and t['schedule']==3]
        check(len(controls)==32 and all(m[t['name'],100,56,t['phase'],t['fixedYaw']]==t for t in controls),
              'standard clock overlap')
        measures[p] = dict(main=geometry(rates[p]['trials']),matrix=geometry(list(m.values())),
                           probes=geometry(list(q.values())))
    main = ice.check_rates(rates)
    standard = {p:{ice.identity(t):t for t in d['trials']} for p,d in rates.items()}
    check(sum(row['same'] for row in main['groups'] if row['clock'].startswith('fixed'))==640,
          'fixed-rate controls')
    samples = {}
    for key,x in matrix['before'].items():
        seat,long,last,phase,face = key
        y = matrix['after'][key]
        if (long,last) in ((94,60),(99,54)):
            check(x==y,'control interval changed')
        if (seat,long,last)==(A2,100,63):
            check([x['gates'][1]['tick'],x['tick']]==[EXITS[phase],FINISHES[phase]], 'reference steps')
        if not face and (long,last,phase) in ((100,63,5),(99,54,0),(94,60,0)):
            samples[f'{seat[:2]}-{long}-{last}-p{phase}'] = dict(before=focus(x),after=focus(y))
    windows = {w:changes(*({k:v for k,v in s.items() if k[2]==w} for s in extra.values()))
               for w in OFFSETS}
    changedIntervals = {}
    for window,offsets in OFFSETS.items():
        anchors = EXITS if window=='exit' else FINISHES
        def replacements(rows):
            return {key:v for key,v in rows.items() if key[2]==window and
                    key[4]!=CLOCK[(anchors[key[0]]+key[3]+key[0])%8]}
        subset = changes(*(replacements(rows) for rows in extra.values()))
        check(subset['total']==len(offsets)*8*2*(len(DURATIONS)-1), 'replacement count')
        changedIntervals[window] = subset
    result = dict(builds=ids,geometry=measures,main=main,standard=changes(*standard.values()),
                  regularChanges=f.compare_trials(*rates.values()),matrix=changes(*matrix.values()),
                  probes=changes(*extra.values()),windows=windows,replacements=changedIntervals,
                  focus=samples,typebar=history(matrix))
    return result,rates,matrix


def timing(data,rates,matrix):
    from statistics import median
    stats = runout.timings(data,rates,matrix)
    for phase,run_ in zip(ice.ORDER,data['runs'],strict=True):
        for group,seat in ((6,A2),(7,C2)):
            samples = [s for s in run_['batches'] if s['group']==group]
            check([s['round'] for s in samples]==list(range(13)), 'timed rounds')
            steps = 16*matrix[phase][seat,100,63,5,False]['counts']['steps']
            check(all(s['steps']==steps and not s['contacts'] and not s['allocated'] for s in samples),
                  'phase five route')
            def metric(key,scale,total):
                return round(median(s[key] for s in samples)*scale/run_['frequency']/total,3)
            batch = dict(planUs=metric('plan',1e6,16),steerNs=metric('steer',1e9,steps),
                         steerUsPerVisit=metric('steer',1e6,16),moveNs=metric('move',1e9,steps),
                         planBytesPerBatch=median(s['planBytes'] for s in samples),
                         peakSteerBytes=0,steps=steps,contacts=0)
            stats.setdefault(seat[:2]+'-100-63-p5',[]).append(batch)
    return stats


def report(data):
    result,rates,matrix = compare(data)
    result['timing'] = timing(data['bench'],rates,matrix)
    result['digests'] = {k:receipt(v) for k,v in data.items()}
    return result


def raw():
    return {k:read(WORK/(k+'.json')) for k in
            [p+'-'+m for p in PHASES for m in MODES]+['bench']}


def seal(dest):
    data = raw()
    result = report(data)
    dest.mkdir(parents=True,exist_ok=True)
    pack(dest/'before-probe.json.gz',data['before-probe'])
    pack(dest/'bench.json.gz',data['bench'])
    delta = {}
    for mode in MODES:
        before,after = (data[p+'-'+mode] for p in PHASES)
        check(dict(before,trials=after['trials'],**prior.identity(after))==after, 'schema changed')
        rows = [[i,y] for i,(x,y) in enumerate(zip(before['trials'],after['trials'],strict=True))
                if x!=y]
        delta[mode] = dict(**prior.identity(after),rows=rows)
    pack(dest/'changes.json.gz',delta)
    save(dest/'comparison.json',result)
    del data,before,after,delta,rows
    verify(dest)


def verify(dest):
    data = {'bench':load_visit(dest/'bench.json.gz')}
    delta = load_visit(dest/'changes.json.gz')
    base = load_visit(dest/'before-probe.json.gz')
    for mode in MODES:
        if mode=='probe':
            earlier = base
        else:
            earlier = dict(reference(mode),**prior.identity(base))
        data['before-'+mode] = earlier
        rows = earlier['trials'].copy()
        last = -1
        for i,trial in delta[mode]['rows']:
            check(last<i<len(rows) and rows[i]!=trial, 'duplicate or unchanged row')
            rows[i] = trial
            last = i
        data['after-'+mode] = dict(earlier,trials=rows,**prior.identity(delta[mode]))
    result = report(data)
    check(result==read(dest/'comparison.json'), 'archive drift')
    for key in ('standard','matrix','probes'):
        print(key,result[key]['total'],result[key]['arrival'])
    print('Typebar',result['typebar']['after'])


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
