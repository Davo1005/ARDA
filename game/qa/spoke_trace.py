"""Spoke. Trace the 99/54 ms Frostwheel return and the original opposite approach."""
from collections import Counter
from pathlib import Path
import gzip
import math
import sys

import freewheel_trace as f
from freewheel_trace import A2, C2, PHASES, QA, ARCH, ice, run, check, receipt, read, save, load_visit

WORK = QA.parents[1] / '.local-check/spoke-trace'
HERE = ARCH / 'spoke/traces'
HISTORICAL = ('typebar', 'freewheel')
FOCUS = [3,71,36,99,5,43,2,54]


def driver():
    source = f.driver()
    marker = 'if (mode is "trace" or "burst")'
    check(source.count(marker)==1, 'unexpected visitor')
    source = source.replace(marker, '''if (mode=="99")
{
    schedules[3][3] = 99;
    schedules[3][7] = 54;
    mode = "burst";
}
''' + marker)
    # Preserve the original 26-route batches and add a matched batch
    # of sixteen independent visits for each seat under the 99/54 clock.
    head, bench = source.split('if (mode == "bench")')
    edits = [
        ('var batches = new List<object>();', '''var batches = new List<object>();
    int[] focus = [3,71,36,99,5,43,2,54];
    var routes = goals.Values.ToArray();
    var amber = Enumerable.Repeat(goals["a2/opposing-spawn"],16).ToArray();
    var cyan = Enumerable.Repeat(goals["c2/opposing-spawn"],16).ToArray();'''),
        ('foreach (bool burst in new[] { false, true })', 'for (int group=0; group<4; group++)'),
        ('long plan = 0;', '''bool burst = group!=0;
            var clock = group<2 ? schedules[3] : focus;
            var seats = group<2 ? routes : group==2 ? amber : cyan;
            long plan = 0;'''),
        ('in goals.Values)', 'in seats)'),
        ('int dt = schedules[3][tick % 8];', 'int dt = clock[tick % 8];'),
        ('                    burst,','                    burst, group,'),
    ]
    for old,new in edits:
        check(bench.count(old)==1, 'benchmark hooks')
        bench = bench.replace(old,new)
    return head+'if (mode == "bench")'+bench


def archive(stem, dest=HERE):
    dest.mkdir(parents=True,exist_ok=True)
    payload = (WORK/(stem+'.json')).read_bytes()
    (dest/(stem+'.json.gz')).write_bytes(gzip.compress(payload,compresslevel=6,mtime=0))


def build(tag, publication):
    folder = WORK / tag
    folder.mkdir(parents=True, exist_ok=True)
    project = folder / 'Visitor.csproj'
    (folder/'Visitor.cs').write_text(driver(), encoding='utf-8')
    template = (QA / 'wheeltrack_checks.csproj').read_text()
    project.write_text(template.replace('wheeltrack_checks.cs','Visitor.cs'))
    pub = Path(publication).resolve(strict=True)
    run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj',
        '-o',folder/'bin',f'-p:GameDir={pub}','-v:q')
    for mode in (['99'] if tag in HISTORICAL else ['99','burst','rates','stress']):
        run('dotnet',folder/'bin/BotNavigationChecks.dll',pub,WORK/f'{tag}-{mode}.json',mode,ice.PRIOR)
        print(tag,mode,flush=True)


def identity(doc):
    return {key:doc[key] for key in ('server','mapRevision')}


def selected(stress):
    trials = [row['trial'] for row in stress['trials']
              if (row['longMs'],row['lastMs'],row['phase'])==(99,54,0)]
    check(len(trials)==2 and {trial['name'] for trial in trials}=={A2,C2}, 'focus seats')
    return dict(trials=trials, schedules=[None]*3+[FOCUS])


def return_leg(tape):
    """Measure A2 on entering and leaving the run from point 36 to point 69."""
    route = tape['traces'][A2]
    plan, = route['plans']
    start, finish = (plan['points'][k] for k in (36,69))
    check((start['x'],finish['x'],start['z'],finish['z'])==(5.2,-8,8,8), 'different ledge')
    frames = route['frames']
    leg = [v for v in frames if v['cursor']==69]
    entry = leg[0]
    leave = frames[leg[-1]['tick']+1]
    check(entry['prev']==36 and leave['cursor']==136, 'different legs')
    ramp,deck = tape['surfaces'][5:7]
    west = ramp['x']-ramp['width']/2
    east = deck['x']+deck['width']/2
    lip = min(s['z']-s['depth']/2 for s in (ramp,deck))
    # X is resolved first. Check both the old and the new Z while under
    # the raised edge, including a step starting or ending outside it.
    gaps = []
    for v in leg:
        a = v['detail']
        if max(a['x'],v['x'])>=west and min(a['x'],v['x'])<=east:
            check(a['y']==v['y']==0, 'unexpected height at ledge')
            gaps.append(lip-a['z'])
        if west<=v['x']<=east:
            gaps.append(lip-v['z'])
    check(gaps and min(gaps)>0, 'unprotected ledge')
    closest = min(leg, key=lambda v:v['x'])
    last = leg[-1]
    first_line = next((v for v in leg if abs(v['x']-finish['x'])<=f.RADIUS), None)
    # Velocity can still carry the runner sideways when yaw returns to
    # the ledge axis. Report the requested direction independently.
    aim = [v['tick'] for v in leg if v['detail']['x']<west
           and math.isclose(v['yaw'],math.atan2(finish['x']-v['detail']['x'],
                                                finish['z']-v['detail']['z']),abs_tol=1e-10)]
    def snapshot(v):
        return dict(tick=v['tick'],ms=v['ms'],elapsedMs=v['elapsedMs'],forward=v['forward'],
                    x=v['x'],z=v['z'],vx=v['vx'],vz=v['vz'],gapMm=1000*math.hypot(
                        v['x']-finish['x'],v['z']-finish['z']))
    return dict(steps=len(frames),arrivalTick=frames[-1]['tick'],elapsedMs=frames[-1]['elapsedMs'],
                entryTick=entry['tick'],entryMs=entry['ms'],exitTick=leave['tick'],exitMs=leave['ms'],
                ledgeMs=leave['ms']-entry['ms'],finalLegMs=frames[-1]['elapsedMs']-leave['ms'],
                minimumLipGapMm=1000*min(gaps),maxOvershootMm=1000*max(0,finish['x']-closest['x']),
                firstAligned=snapshot(first_line) if first_line else None,firstInput=entry['forward'],
                exitInput=leave['forward'],furthestWest=snapshot(closest),last=snapshot(last),
                aimingAtExit=aim,
                quarterSpeed=[v['tick'] for v in leg if v['forward']==.25])


def histories(raw, stress):
    historical = {edition:load_visit(f.HERE/f'{tag}-stress.json.gz')
                  for edition,tag in zip(HISTORICAL, PHASES, strict=True)}
    samples = {}
    before = raw['before-99']
    for name,grid in {**historical,**stress}.items():
        tape = raw[name+'-99']
        check(identity(tape)==identity(grid), '99/54 publication')
        f.inspect_frames(tape,selected(grid),True)
        check(all(before[k]==tape[k] for k in ('blocks','surfaces','radius')), 'different geometry')
        for key in (A2,C2):
            a,c = before['traces'][key],tape['traces'][key]
            check(all(a[k]==c[k] for k in a if k!='frames'), 'different start, plan or goal')
        samples[name] = return_leg(tape)
    check(samples['before']['aimingAtExit']==[158,159,*range(164,170)] and
          samples['after']['aimingAtExit']==list(range(158,164)), '99/54 steering')
    check(before['traces']==raw['freewheel-99']['traces'], 'Caprail differs from Freewheel')
    check((samples['typebar']['elapsedMs'],samples['before']['elapsedMs'])==(11169,11271),
          '102 ms delay not reproduced')
    check(samples['after']['entryMs']==samples['before']['entryMs'] and
          samples['after']['exitMs']<samples['before']['exitMs'] and
          samples['after']['last']['gapMm']<=1000*f.RADIUS and
          samples['after']['minimumLipGapMm']>=samples['before']['minimumLipGapMm'],
          '99/54 exit or ledge clearance')
    check(samples['after']['elapsedMs']<=samples['typebar']['elapsedMs'], 'A2 delay remains')
    for n in (*HISTORICAL,*PHASES):
        sample = raw[n+'-99']['traces'][C2]
        check(sample['frames']==before['traces'][C2]['frames'], 'C2 reference differs')
    for past,now in (('typebar','freewheel'),('before','after')):
        a,c = (raw[n+'-99']['traces'][A2]['frames'] for n in (past,now))
        samples[now]['firstDifference'] = next((i for i,(u,v) in enumerate(zip(a,c)) if u!=v),None)
    return samples, historical


def variation_times(old,new,base):
    """Compare every stress clock with its predecessor and the Typebar run."""
    def select(group):
        return {(r['trial']['name'],r['longMs'],r['lastMs'],r['phase']):r['trial']
                for r in group['trials']}
    a,c,t = map(select,(old,new,base))
    check(a.keys()==c.keys()==t.keys(), 'stress identities')
    by_release = {}
    for label,first,second in [('beforeVsTypebar',t,a),('afterVsBefore',a,c),('afterVsTypebar',t,c)]:
        delta = Counter()
        for key,trial in first.items():
            check(trial['plans']==second[key]['plans'], 'different historical plan')
            delta[second[key]['elapsedMs']-trial['elapsedMs']] += 1
        by_release[label] = dict(earlier=sum(n for d,n in delta.items() if d<0),same=delta[0],
                                 later=sum(n for d,n in delta.items() if d>0),minimumMs=min(delta),
                                 maximumMs=max(delta),differencesMs={str(d):n for d,n in sorted(delta.items())})
    delays = []
    for key,old_trial in a.items():
        elapsed = t[key]['elapsedMs']
        if old_trial['elapsedMs']>elapsed:
            delays.append(dict(key=list(key),beforeMs=old_trial['elapsedMs']-elapsed,
                               afterMs=c[key]['elapsedMs']-elapsed))
    check(len(delays)==32 and all(d['key'][0]==A2 for d in delays), 'historical delays')
    return dict(**by_release,originalDelays=delays)


def cpu(data,calendars,tapes):
    from statistics import median
    reference = [dict(r,batches=[s for s in r['batches'] if s['group']<2]) for r in data['runs']]
    result = ice.timings(dict(data,runs=reference),calendars)
    for group,seat in ((2,A2),(3,C2)):
        samples = result[seat] = []
        for phase,run_ in zip(ice.ORDER,data['runs'],strict=True):
            series = [s for s in run_['batches'] if s['group']==group]
            check([r['round']for r in series]==list(range(13)), 'timed rounds')
            steps = 16*len(tapes[phase+'-99']['traces'][seat]['frames'])
            check(all(s['steps']==steps and not s['contacts'] for s in series), 'timing route')
            def metric(key,scale,total):
                return round(median(s[key] for s in series)*scale/run_['frequency']/total,3)
            samples.append(dict(planUs=metric('plan',1e6,16),steerNs=metric('steer',1e9,steps),
                                steerUsPerVisit=metric('steer',1e6,16),moveNs=metric('move',1e9,steps),
                                planBytesPerBatch=median(r['planBytes']for r in series),
                                peakSteerBytes=max(s['allocated']for s in series),steps=steps,contacts=0))
    check(all(not x['peakSteerBytes'] for runs in result.values() for x in runs), 'steering allocation')
    return result


def report(raw):
    runs = {p:raw[p+'-rates'] for p in PHASES}
    stress = {p:raw[p+'-stress'] for p in PHASES}
    for key in ('rates','stress','burst'):
        reference = load_visit(f.HERE/f'after-{key}.json.gz')
        fresh = raw['before-'+key]
        check(fresh==dict(reference,**identity(fresh)), 'changed Freewheel baseline '+key)
    check(runs['before']['mapRevision']==runs['after']['mapRevision'], 'changed map')
    check(runs['before']['server']!=runs['after']['server'], 'same publication')
    rates = ice.check_rates(runs)
    variants = f.sensitivity(stress,runs)
    for phase in PHASES:
        docs = [raw[f'{phase}-{tag}'] for tag in ('burst','99','stress')]
        docs += [sample for sample in raw['bench']['runs'] if sample['phase']==phase]
        check(all(identity(doc)==identity(runs[phase]) for doc in docs), 'mixed publications')
        totals = rates[phase]
        check(totals['events']==totals['airSteps']==0 and
              not any(n for k,n in totals['sweeps'].items() if k!='steps'), 'main corrections')
        check(all(not group['affected'] for group in variants['phases'][phase].values()),
              'stress corrections')
        f.inspect_frames(raw[phase+'-burst'],runs[phase],True)
        for key in ('blocks','surfaces','radius'):
            check(raw[phase+'-burst'][key]==raw['before-99'][key], 'geometry')
        for seat in (A2,C2):
            path = raw[phase+'-burst']['traces'][seat]
            check(all(val==raw[phase+'-99']['traces'][seat][k]
                      for k,val in path.items() if k!='frames'), 'route metadata')
    main = f.compare_trials(runs['before'],runs['after'])
    check(runs['before']['trials']==runs['after']['trials'], 'main trial changed')
    for old,new in zip(stress['before']['trials'],stress['after']['trials'],strict=True):
        if old!=new:
            check(new['trial']['name']==A2, 'changed C2 control')
            check(new['trial']['elapsedMs']<=old['trial']['elapsedMs'], 'slower variation')
    check(sum(group['same'] for group in rates['groups'] if group['clock'].startswith('fixed'))==640,
          'fixed-rate trajectories')
    focus,history = histories(raw,stress)
    times = variation_times(stress['before'],stress['after'],history['typebar'])
    turns = {phase:f.turns(raw[phase+'-burst']) for phase in PHASES}
    old_clock = load_visit(f.HERE/'before-burst.json.gz')['traces'][C2]['frames'][-1]['elapsedMs']
    check(old_clock==14435 and turns['after'][C2]['elapsedMs']<=old_clock-632, 'lost C2 recovery')
    survey = {}
    for name,data in [('main',runs['after']),('stress',dict(trials=[s['trial'] for s in stress['after']['trials']]))]:
        checks = survey[name] = f.passages(data)
        check(not any(checks[k] for k in ('advancedAxisOutside','advancedNoPlane','advancedNextGrade',
                                           'advancedExitGrade','advancedTargetGrade')), 'unsafe transition')
        check(not checks['inaccessible']['toNext'] and not checks['inaccessible']['toTarget'],
              'unsafe turn or next step')
        check(set(checks['blockedDirectMerge'])<={A2+'/36-69'}, 'unexpected blocked merge')
    return dict(builds={p:identity(raw[p+'-99']) for p in (*HISTORICAL,*PHASES)},
                ninetyNine=focus,intervalsMs=FOCUS,standard=turns,passages=survey,
                unchangedC2Ms=raw['before-99']['traces'][C2]['frames'][-1]['elapsedMs'],
                rates=rates,comparison=main,sensitivity=variants,times=times,
                timing=cpu(raw['bench'],runs,raw),digests={k:receipt(v) for k,v in raw.items()})


STEMS = [p+'-99' for p in HISTORICAL] + [
    f'{phase}-{name}' for phase in PHASES for name in ('99','burst','rates','stress')] + ['bench']


def seal(dest):
    data = {name:read(WORK/f'{name}.json') for name in STEMS}
    result = report(data)
    for name in STEMS:
        archive(name,dest)
    save(dest/'comparison.json',result)
    verify(dest)


def verify(dest):
    data = {name:load_visit(dest/f'{name}.json.gz') for name in STEMS}
    result = report(data)
    check(result==read(dest/'comparison.json'), 'archive changed')
    print('Verified 4,736 main visits, 2,992 variations, four releases, four pinned runs.')
    print('99/54 A2', {p:q['elapsedMs'] for p,q in result['ninetyNine'].items()})
    print('Stress vs Caprail',result['times']['afterVsBefore'])


if __name__=='__main__':
    op = sys.argv[1]
    if op in (*PHASES,*HISTORICAL):
        build(op,sys.argv[2])
    elif op=='bench':
        ice.WORK = WORK
        ice.benchmark(*sys.argv[2:])
    elif op in ('seal','verify'):
        (seal if op=='seal' else verify)(Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
    else:
        raise ValueError(op)
