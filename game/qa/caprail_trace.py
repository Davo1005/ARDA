"""Caprail. Replay the Bluewake contact clocks on two published Spindle Quay servers."""
from collections import Counter
from pathlib import Path
import gzip
import math
import sys

import breakwater_trace as b
import keelturn_traces as k
from keelturn_traces import QA, ARCH, check, gz, read, receipt, save, run

WORK = QA.parents[1] / '.local-check/caprail-trace'
HERE = ARCH / 'caprail/traces'
REFERENCE = ARCH / 'breakwater/traces'
PHASES = b.PHASES
DETAIL = (16, 36, 90)


def harness():
    source = b.harness()
    split = source.index('int[] intervalsMs=')
    prefix, body = source[:split], source[split:]
    edits = [
        ('var traces=', '''var replacement = int.Parse(args[2]);
using var clock = JsonDocument.Parse(File.ReadAllText(args[3]));
var changedTicks = clock.RootElement.GetProperty("trials").EnumerateArray()
    .Where(r => !r.GetProperty("facing").GetBoolean() && r.GetProperty("phase").GetInt32()==0 &&
                r.GetProperty("contacts").GetArrayLength()==2)
    .ToDictionary(r=>r.GetProperty("id").GetString()!,r=>r.GetProperty("contacts")[1].GetProperty("tick").GetInt32()-2);
var traces='''),
        ('var actor=new Player', '''var seat = team[0].ToString()+(slot+1);
    if (!changedTicks.TryGetValue(seat, out var change)) continue;
    if (intervalsMs[change%8]!=71) throw new InvalidDataException("Wrong interval");
    var actor=new Player'''),
        ('int dt=intervalsMs[tick%8];', '''int dt=intervalsMs[tick%8];
        if (dt==71 && (replacement==90 || tick==change)) dt=replacement;'''),
        ('goal,intervalsMs,traces','goal,intervalsMs,replacement,changedTicks,traces')
    ]
    for old, new in edits:
        check(body.count(old)==1, 'Changed trace driver')
        body = body.replace(old, new)
    # The four original visitors represent only part of the traffic.
    # Repeat the 90 ms schedule at every seat, loft, heading and phase.
    prefix = prefix.replace('args[2]=="stress"', '(args[2]=="stress" || args[2]=="all90")')
    prefix = prefix.replace('var trials=new List<object>();',
                            'if (args[2]=="all90") intervals=[[3,90,36,100,5,43,2,56]];\n    '
                            'var trials=new List<object>();')
    # Keep both historical benchmark cadences. The third batch exercises
    # exactly the changed corners in the clock with all 71s replaced.
    for old, new in (
        ('foreach(bool burst in new[]{false,true})', 'foreach(int cadence in new[]{0,71,90})'),
        ('int dt=benchmarkIntervals[tick%8];', '''int dt=benchmarkIntervals[tick%8];
                if (dt==71) dt=cadence;'''),
        ('var now=burst?', 'var now=cadence>0?'),
        ('var seconds=burst?', 'var seconds=cadence>0?'),
        ('new{round,east,burst,', 'new{round,east,cadence,'),
    ):
        check(prefix.count(old)==1, 'Changed benchmark driver')
        prefix = prefix.replace(old, new)
    return prefix + body


def build(phase, publication):
    pub = Path(publication).resolve(strict=True)
    check_geometry(pub)
    folder = WORK / phase
    folder.mkdir(parents=True, exist_ok=True)
    project = folder / 'Visitor.csproj'
    spec = (QA / 'wheeltrack_checks.csproj').read_text()
    project.write_text(spec.replace('wheeltrack_checks.cs', 'Visitor.cs'))
    (folder / 'Visitor.cs').write_text(harness(), encoding='utf8')
    run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj',
        '-o',folder/'bin',f'-p:GameDir={pub}','-v:q')
    # The event clock is the same for both releases. Neither currently
    # hits walls on the base schedule, so use the original Bluewake tape.
    frozen = folder / 'bluewake.json'
    frozen.write_bytes(gzip.decompress((REFERENCE / 'before-stress.json.gz').read_bytes()))
    for mode in (*DETAIL, 'regular', 'stress', 'vary', 'all90'):
        output = WORK / f'{phase}-{mode}.json'
        args = [frozen] if mode in (*DETAIL, 'vary') else []
        run('dotnet',folder/'bin/BotNavigationChecks.dll',pub,output,str(mode),*args)
        print(phase, mode, flush=True)


def bench(before, after, core='4'):
    import os
    import psutil
    import subprocess

    process = psutil.Process()
    core = int(core)
    check(core in process.cpu_affinity(), 'unavailable logical CPU')
    process.cpu_affinity([core])
    runs = []
    for i, phase in enumerate(k.ORDER):
        pub = Path(before if phase=='before' else after).resolve(strict=True)
        output = WORK / f'time-{i}.json'
        subprocess.run(['dotnet',WORK/phase/'bin/BotNavigationChecks.dll',pub,output,'bench'],
                       env=dict(os.environ,DOTNET_TieredCompilation='0',DOTNET_PROCESSOR_COUNT='1'),
                       check=True)
        runs.append(dict(label=phase,**read(output)))
    result = dict(core=core,order=list(k.ORDER),runs=runs)
    save(WORK/'bench.json', result)
    print('Timed four processes on core', core)


def cpu(raw):
    data = raw['bench']
    phases = {}
    for cadence, name in [(0,'fixed60'), (71,'original'), (90,'whole90')]:
        filtered = [dict(r,batches=[row for row in r['batches'] if row['cadence']==cadence])
                    for r in data['runs']]
        stats = k.performance(dict(data,runs=filtered))
        for i, phase in enumerate(k.ORDER):
            for east, label in [(True,'east'), (False,'west')]:
                result = stats[label][i]
                hist = [s for s in filtered[i]['batches'] if s['east']==east]
                check(all(s['n']==result['ticksPerBatch'] and s['hits']==result['contactsPerBatch']
                          for s in hist), 'nondeterministic timing route')
                check(result['maxSteerBytes']==0, 'steering allocated')
                if cadence:
                    suffix = '-stress' if cadence==71 else '-all90'
                    rows = [r for r in raw[phase+suffix]['trials'] if r['east']==east
                            and r['phase']==0 and not r['facing'] and r['schedule']==(3 if cadence==71 else 0)]
                    check(result['ticksPerBatch']==sum(r['tick']+1 for r in rows)
                          and result['contactsPerBatch']==sum(len(r['contacts']) for r in rows), 'burst timing')
                if cadence==0:
                    expected = 20554 if east else 12401
                    check(result['ticksPerBatch']==expected and result['contactsPerBatch']==0,
                          'fixed timing')
        phases[name] = stats
    return phases


def desired(row):
    """Integrate the two components of a walk before the X and Z sweeps."""
    vx, vz = row['vx0'], row['vz0']
    f, s, yaw = row['forward'], row['strafe'], row['yaw']
    speed = 6 / max(1, math.hypot(f,s))
    dx = (f*math.sin(yaw) + s*math.cos(yaw))*speed - vx
    dz = (f*math.cos(yaw) - s*math.sin(yaw))*speed - vz
    tau = math.hypot(dx,dz) / (30 if f or s else 60)
    seconds = row['dt'] / 1000
    ramp = min(seconds,tau)
    fraction = ramp/tau if tau else 1
    return tuple(v*seconds + d*fraction*(seconds-ramp/2) for v,d in ((vx,dx),(vz,dz)))


# Bounds come from the archived sailmaker's stair rail and two walls.
# Expand in each axis by the player radius, as Arena.SweepPlayerAxis does.
WALLS = {26: (22.25,16.8125,.10,2.625,6.46), 20: (21,14.22,6,.24,8.4),
         22: (23.88,17,.24,5.8,8.4)}
RADIUS = .45


def check_geometry(pub):
    blocks = read(pub/'wwwroot/assets/maps/cape-town.json')['blocks']
    for wall,box in WALLS.items():
        check(tuple(blocks[wall][key] for key in ('x','z','w','d','h'))==box, 'different wall bounds')


def clearance(start, row, wall):
    """Centimetre-scale gaps are measured against both actual sweep legs."""
    x,z,w,d,h = WALLS[wall]
    check(row['y'] < h, 'pass above obstacle')
    def distance(a,b,mid,size):
        return max(0, min(a,b)-mid-size/2-RADIUS, mid-max(a,b)-size/2-RADIUS)
    along_x = math.hypot(distance(start['x'],row['x'],x,w),distance(start['z'],start['z'],z,d))
    along_z = math.hypot(distance(row['x'],row['x'],x,w),distance(start['z'],row['z'],z,d))
    gap = 1000*min(along_x,along_z)
    return 0 if gap<1e-8 else gap


def verify_path(trace, seat, run):
    """Match the detailed movement tape to an independently replayed visit."""
    tape = trace['traces'][seat]
    route, = tape['plans']
    frames = tape['frames']
    check(route['tick']==0 and run['plans']==[receipt(route['cells'])], 'cell plan')
    check(tape['model']=='fitter' and tape['activeSlot']==19, 'loadout')
    check(seat==tape['team'][0]+str(tape['slot']+1), 'seat')
    ms = cursor = 0
    previous = tape['start']
    vx = vz = 0.
    hits = []
    gaps = {w:(math.inf,None) for w in WALLS}
    change, replacement = trace['changedTicks'][seat], trace['replacement']
    for i,row in enumerate(frames):
        dt = b.BURST[i%8]
        if dt==71 and (replacement==90 or i==change):
            dt = replacement
        check((row['tick'],row['ms'],row['dt'])==(i,ms,dt), 'changed clock')
        check((row['vx0'],row['vz0'],row['prev'])==(vx,vz,cursor), 'movement history')
        check(abs(math.hypot(row['vx'],row['vz'])-row['speed'])<1e-10, 'speed')
        cursor = row['cursor']
        check(row['target']==(route['points'][cursor] if cursor<len(route['cells']) else None),
              'waypoint target')
        for wall in WALLS:
            gaps[wall] = min(gaps[wall],(clearance(previous,row,wall),i))
        dx,dz = desired(row)
        x,z = row['x']-previous['x'],row['z']-previous['z']
        if row['contacts']!=len(hits):
            event = run['contacts'][len(hits)]
            check(row['contacts']==len(hits)+1 and
                  all(event[k]==row[k] for k in ('tick','ms','dt','x','z','cursor')), 'contact witness')
            wall, = event['blocks']
            check(clearance(previous,row,wall)<1e-8, 'wall geometry')
            if wall==20:
                check(abs(dx-x)<1e-10 and row['vz']>=0, 'south clip')
                speed, request, actual = -vz,-dz,-z
            else:
                check(abs(dz-z)<1e-10 and row['vx']<=0, 'east clip')
                speed, request, actual = vx,dx,x
            check(request>actual, 'blocked direction')
            hits.append(dict(wall=wall,tick=i,entrySpeed=speed,requestedMm=request*1000,
                             travelMm=actual*1000,clippedMm=(request-actual)*1000))
        else:
            check(abs(dx-x)+abs(dz-z)<1e-10, 'unreported movement correction')
        ms += dt
        previous = row
        vx,vz = row['vx'],row['vz']
    goal = trace['goal']
    miss = math.hypot(previous['x']-goal['x'], previous['z']-goal['z'])
    check(abs(miss-run['miss'])<1e-10 and len(frames)==run['tick']+1 and ms==run['ms']
          and len(hits)==len(run['contacts']) and cursor==len(route['cells']), 'arrival')
    brakes = [dict(tick=f['tick'],ms=f['ms'],dt=f['dt'],target=f['target'],
                   speedIn=math.hypot(f['vx0'],f['vz0']),speedOut=f['speed'])
              for f in frames if f['target'] and f['forward']==f['strafe']==0]
    return dict(steps=len(frames),elapsedMs=ms,cells=cursor,contacts=hits,neutralSteps=brakes,
                minimum={str(w):dict(gapMm=v,tick=i) for w,(v,i) in gaps.items()})


def detail(raw, cases, source):
    changed = {r['id']:r['contacts'][1]['tick']-2 for r in source['trials']
               if r['contacts'] and not r['facing'] and r['phase']==0}
    check(changed==dict(c4=625,c6=593,a2=329,a8=329), 'reference steps')
    result = {}
    for ms in DETAIL:
        tapes = {phase:raw[f'{phase}-{ms}'] for phase in PHASES}
        for tape in tapes.values():
            check(tape['replacement']==ms and tape['changedTicks']==changed and
                  tape['traces'].keys()==changed.keys() and tuple(tape['intervalsMs'])==b.BURST,
                  'recorded schedule')
        seats = result[str(ms)] = {}
        for seat in changed:
            reports = {}
            for phase,tape in tapes.items():
                visit = cases[phase][(seat,0,False), 'whole71' if ms==90 else 'second71', ms]
                reports[phase] = verify_path(tape,seat,visit)
            old,new = (tape['traces'][seat] for tape in tapes.values())
            check(all(old[k]==new[k] for k in old if k!='frames'), 'different runner or plan')
            first = next((i for i,(x,y) in enumerate(zip(old['frames'],new['frames'])) if x!=y),None)
            seats[seat] = dict(firstChange=first,**reports)
    for n in ('16','36'):
        for seat,tick in (('c4',626),('a2',330)):
            pair = result[n][seat]
            check(pair['firstChange']==tick and pair['after']['neutralSteps'][0]['tick']==tick
                  and pair['before']['elapsedMs']==pair['after']['elapsedMs'], 'isolated turn')
    return result


def summarize_variations(before,after):
    summary = []
    check(before.keys()==after.keys(), 'different variation keys')
    for window,interval in dict.fromkeys((window,d) for _,window,d in before):
        pairs = [(v,after[k]) for k,v in before.items() if k[1:]==(window,interval)]
        check(len(pairs)==64, 'condition count')
        old,new = zip(*pairs)
        diff = [y['ms']-x['ms'] for x,y in pairs]
        extra = Counter(w for x,y in pairs for w in b.counts([y]).keys()-b.counts([x]).keys())
        summary.append(dict(case=window,ms=interval,before=b.counts(old),after=b.counts(new),
                            newWallByVisit=dict(extra),unchanged=sum(x==y for x,y in pairs),
                            cleared=sum(bool(x['contacts']) and not y['contacts'] for x,y in pairs),
                            earlier=sum(d<0 for d in diff),later=sum(d>0 for d in diff),
                            minDeltaMs=min(diff),maxDeltaMs=max(diff)))
    check(not any(r['newWallByVisit'] for r in summary), 'new wall')
    delta = Counter(after[key]['ms']-v['ms'] for key,v in before.items())
    return dict(original=b.counts(before.values()),candidate=b.counts(after.values()),
                samePlans=len(before),steps=[sum(t['tick']+1 for t in v.values()) for v in (before,after)],
                cleared=sum(bool(v['contacts']) and not after[k]['contacts']
                                                 for k,v in before.items()),
                stillTouched=sum(bool(r['contacts']) for r in after.values()),
                earlier=sum(n for d,n in delta.items() if d<0),later=sum(n for d,n in delta.items() if d>0),
                differencesMs={str(dt):n for dt,n in sorted(delta.items())},grid=summary)


def archive(stem, dest=HERE):
    dest.mkdir(parents=True,exist_ok=True)
    payload = (WORK / (stem + '.json')).read_bytes()
    (dest / (stem + '.json.gz')).write_bytes(gzip.compress(payload, compresslevel=6, mtime=0))


def all_seats(raw,cases):
    # The original variations cover only the four seats that touched a
    # wall on Bluewake. Check the 90 ms clock across all sixteen too.
    def key(t):
        return (t['east'],*b.label(t))
    trials = {}
    for phase in PHASES:
        data = raw[phase+'-all90']
        check(data['intervals']==[[3,90,36,100,5,43,2,56]], 'extra schedule')
        seats = {key(t):t for t in data['trials']}
        normal = {key(t):t for t in raw[phase+'-stress']['trials'] if t['schedule']==3}
        check(len(data['trials'])==len(seats)==512 and normal.keys()==seats.keys(), 'all seats')
        matches = 0
        for k,t in seats.items():
            check(t['arrived'] and t['miss']<=.8 and t['plans']==normal[k]['plans'], 'extra destination')
            if t['east'] and (b.label(t),'whole71',90) in cases[phase]:
                case = cases[phase][b.label(t),'whole71',90]
                check(all(t[n]==case[n] for n in ('tick','ms','miss','maxDead','plans')), 'extra route')
                check(case['contacts']==[{name:value for name,value in c.items() if name!='from'} for c in t['contacts']],
                      'different contacts on repeated clock')
                matches += 1
        check(matches==64, 'expected 64 repeated visits')
        trials[phase] = seats
    result = {}
    a,c = (trials[p] for p in PHASES)
    for east,name in ((True,'east'),(False,'west')):
        subset = [k for k in a if k[0]==east]
        old,new = [a[k]for k in subset],[c[k]for k in subset]
        check(len(subset)==256, 'extra loft')
        if not east:
            check(old==new and not any(t['contacts']for t in new), 'west control')
        def team(rows):
            return dict(steps=sum(t['tick']+1 for t in rows),walls=b.counts(rows),
                        affected=sum(bool(t['contacts']) for t in rows))
        extra = Counter(w for k in subset for w in b.counts([c[k]]).keys()-b.counts([a[k]]).keys())
        delta = Counter(c[k]['ms']-a[k]['ms'] for k in subset)
        result[name] = dict(visits=len(subset),before=team(old),after=team(new),
                            newWallByVisit=dict(extra),differencesMs={str(n):delta[n] for n in sorted(delta)})
    return result


def clocks(runs):
    """Rebuild the elapsed time and event steps independently of the visitor."""
    phases = b.BURST
    for r in runs:
        phase = r['phase']
        for spec in r['sets'].values():
            at,old = spec['at'], spec['original']
            offset = (phases.index(old) - phase) % len(phases)
            check(at==-1 or at%len(phases)==offset, 'replacement tick')
            for entry in spec['results']:
                dt = entry['replacement']
                def elapsed(ticks):
                    cycles, tail = divmod(ticks,len(phases))
                    count = cycles + int(tail>offset) if at<0 else int(at<ticks)
                    return (cycles*sum(phases) + sum((phases+phases)[phase:phase+tail]) +
                            count*(dt-old))
                check(entry['ms']==elapsed(entry['tick']+1), 'recorded interval sum')
                for hit in entry['contacts']:
                    tick = hit['tick']
                    check(hit['blocks'] and hit['ms']==elapsed(tick) and
                          hit['dt']==elapsed(tick+1)-hit['ms'], 'contact clock')


def report(raw):
    reference = gz(ARCH/'keelturn/traces/after.json.gz')
    bluewake = gz(REFERENCE/'before-stress.json.gz')
    builds = {}
    cases = {}
    for phase in PHASES:
        stress,vary = raw[phase+'-stress'],raw[phase+'-vary']
        identity = builds[phase] = {k:stress[k] for k in ('server','mapRevision')}
        docs = [vary,raw[phase+'-all90']]+[raw[f'{phase}-{ms}'] for ms in DETAIL]
        docs += [t for t in raw['bench']['runs'] if t['label']==phase]
        check(all(all(d[k]==v for k,v in identity.items()) for d in docs), 'mixed publications')
        check(receipt(dict(reference,**identity))==raw['regular'][phase], '60 Hz receipt')
        if phase=='before':
            for mode,data in [('stress',stress),('vary',vary)]:
                previous = gz(REFERENCE/f'after-{mode}.json.gz')
                check(data==dict(previous,**identity), 'historical '+mode)
        clocks(vary['runs'])
        cases[phase] = b.variations(vary,stress,bluewake)
    check(builds['before']['mapRevision']==builds['after']['mapRevision'], 'different layouts')
    check(builds['before']['server']!=builds['after']['server'], 'identical servers')
    a,c = raw['before-stress'],raw['after-stress']
    groups = k.jitter(a,c)
    check(all((old['tick'],old['ms'])==(new['tick'],new['ms']) and not new['contacts']
              for old,new in zip(a['trials'],c['trials'],strict=True)), 'main clock or contact')
    summary = summarize_variations(cases['before'],cases['after'])
    check(summary['original']=={'20':240,'22':468,'26':198}, 'baseline walls')
    check(summary['cleared']==532 and summary['stillTouched']==0 and not summary['candidate'],
          'unresolved interval visits')
    seats = all_seats(raw,cases)
    check(seats['east']['before']['walls']=={'20':170,'22':256,'26':112}
          and seats['east']['after']['affected']==0, 'all-seat interval contacts')
    main = dict(visits=len(a['trials']),steps=sum(t['tick']+1 for t in a['trials']),
                sameArrivalClocks=len(a['trials']),sameCellPlans=len(a['trials']),
                contacts=b.counts(c['trials']),
                identicalResults=sum(i==j for i,j in zip(a['trials'],c['trials'],strict=True)))
    return dict(builds=builds,main=main,regular=b.regular([reference]),jitter=groups,perturbation=summary,
                phaseZero=detail(raw,cases,bluewake),all90=seats,cpu=cpu(raw),
                bluewakeSha256=receipt(bluewake),digests={k:receipt(v) for k,v in raw.items()})


STEMS = [f'{tag}-{mode}' for tag in PHASES for mode in (*DETAIL,'stress','vary','all90')] + ['bench']


def seal(dest):
    data = {name:read(WORK/f'{name}.json') for name in STEMS}
    fixed = {p:read(WORK/f'{p}-regular.json') for p in PHASES}
    b.regular(list(fixed.values()))
    data['regular'] = {p:receipt(r) for p,r in fixed.items()}
    result = report(data)
    for name in STEMS:
        archive(name,dest)
    save(dest/'regular.json',data['regular'])
    save(dest/'comparison.json',result)
    verify(dest)


def verify(dest):
    data = {name:gz(dest/f'{name}.json.gz') for name in STEMS}
    data['regular'] = read(dest/'regular.json')
    result = report(data)
    check(result==read(dest/'comparison.json'), 'archived summary mismatch')
    p = result['perturbation']
    print('2,048 main, 3,456 varied, 512 all-seat, 24 full tapes, 20,554 fixed steps, four CPU passes')
    print(p['original'], 'to', p['candidate'], 'elapsed differences', p['differencesMs'])


if __name__=='__main__':
    action = sys.argv[1]
    if action in PHASES:
        build(action,sys.argv[2])
    elif action=='bench':
        bench(*sys.argv[2:])
    elif action in ('seal','verify'):
        (seal if action=='seal' else verify)(Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
    else:
        raise ValueError(action)
