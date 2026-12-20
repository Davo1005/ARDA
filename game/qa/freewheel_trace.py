"""Freewheel. Frostwheel corner passage and recovery on the published bot controller."""
import gzip
import hashlib
import math
import struct
import sys
from collections import Counter
from pathlib import Path

import icebound_trace as ice
from fanlight_routes import QA, ARCH, run, check, receipt, read, save
from typebar_trace import load_visit

WORK = QA.parents[1] / '.local-check/freewheel-trace'
HERE = ARCH / 'freewheel/traces'
PHASES = ('before', 'after')
PAST = ARCH / 'icebound/traces'
FILES = ice.NAMES + ('before-stress','after-stress')
RADIUS = .075
C2 = 'c2/opposing-spawn'
A2 = 'a2/opposing-spawn'


def driver():
    # Retain Icebound's exact physics check and in-process timing loop. Add a
    # signed trace of actual inputs and every between-step encounter with a
    # waypoint whose two endpoints were outside the arrival circle.
    code = (QA/'icebound_trace.cs').read_text()
    code = code.replace('name != "c2/opposing-spawn"',
                        'name != "c2/opposing-spawn" && name != "a2/opposing-spawn"')
    code = code.replace('                actor.Yaw,','''                actor.Yaw,
                actor.Grounded,
                ms = mode == "burst" ? ms - dt : tick * 1000d / 60,
                dt = seconds * 1000,
                elapsedMs = mode == "burst" ? ms : (tick + 1) * 1000d / 60,''')
    code = code.replace('        surfaces = world.WalkSurfaces,','''        surfaces = world.WalkSurfaces,
        blocks = world.Blocks,''')
    code = code.replace('var detail = x == desiredX && z == desiredZ ? null : new', 'var detail = new')
    i = code.index('object Visit(')
    head, visit = code[:i], code[i:]
    visit = visit.replace('    var counts = new ClampCounts();','''    var counts = new ClampCounts();
    var corners = new List<object>();
    var last = BotPoint.At(actor);
    int lastMs = 0;
    using var trajectory = new MemoryStream();
    using var record = new BinaryWriter(trajectory);''')
    visit = visit.replace('        route.Steer(actor, mesh, now, fixedYaw ? 1.27 : null);','''        int cursor = route.Cursor;
        route.Steer(actor, mesh, now, fixedYaw ? 1.27 : null);
        if (cursor > 0 && cursor < route.Cells.Count)
        {
            var point = mesh.Point(route.Cells[cursor]);
            double dx = start.X - last.X;
            double dz = start.Z - last.Z;
            double length2 = dx * dx + dz * dz;
            double t = length2 == 0 ? -1 : ((point.X - last.X) * dx + (point.Z - last.Z) * dz) / length2;
            double miss = double.Hypot(point.X - last.X - t * dx, point.Z - last.Z - t * dz);
            bool outside = start.Distance(point) >= BotRoute.ArrivalRadius;
            bool passage = t > 0 && t < 1 && miss < BotRoute.ArrivalRadius &&
                last.Distance(point) >= BotRoute.ArrivalRadius;
            if (outside && (passage || route.Cursor > cursor))
            {
                var next = mesh.Point(route.Cells[Math.Min(cursor + 1, route.Cells.Count - 1)]);
                var exit = mesh.Point(route.Cells[Math.Min(route.Cursor, route.Cells.Count - 1)]);
                corners.Add(new
                {
                    tick,
                    previousMs = hz == 0 ? lastMs : (tick - 1) * 1000d / hz,
                    timeMs = hz == 0 ? ms : tick * 1000d / hz,
                    previous = last,
                    current = start,
                    point,
                    next,
                    exit,
                    index = cursor,
                    selected = route.Cursor,
                    passage,
                    miss,
                    currentY = actor.Y,
                    targetY = world.GroundHeight(point.X, point.Z),
                    exitY = world.GroundHeight(exit.X, exit.Z),
                    nextY = world.GroundHeight(next.X, next.Z),
                    toNext = mesh.CanWalk(start, next),
                    toExit = mesh.CanWalk(start, exit),
                    toTarget = mesh.CanWalk(start, point)
                });
            }
        }
        last = start;
        lastMs = ms;''')
    visit = visit.replace('        var floor = world.GroundHeight(actor.X, actor.Z);','''        record.Write(route.Cursor);
        record.Write(Inputs.Forward(actor));
        record.Write(Inputs.Strafe(actor));
        record.Write(Inputs.VelocityX(motion));
        record.Write(Inputs.VelocityZ(motion));
        record.Write(actor.X);
        record.Write(actor.Y);
        record.Write(actor.Z);
        record.Write(actor.Yaw);
        record.Write(actor.WallContactSequence);
        var floor = world.GroundHeight(actor.X, actor.Z);''')
    visit = visit.replace('        counts,','''        counts,
        corners,
        trajectory = Hash(trajectory.ToArray()),''')
    head = head.replace('if (mode == "rates")', '''if (mode == "stress")
{
    var outputRows = new List<object>();
    foreach (var (name, (team, slot, goal)) in goals)
    {
        if (name != "c2/opposing-spawn" && name != "a2/opposing-spawn")
        {
            continue;
        }
        for (int longMs = 90; longMs <= 100; longMs++)
        {
            for (int lastMs = 48; lastMs <= 64; lastMs++)
            {
                schedules[3][3] = longMs;
                schedules[3][7] = lastMs;
                for (int phase = 0; phase < 8; phase++)
                {
                    var trial = Visit(name, team, slot, goal, 0, 3, phase, false);
                    outputRows.Add(new { longMs, lastMs, phase, trial });
                }
            }
        }
    }
    Save(new { server, world.MapRevision, trials = outputRows });
    return;
}
if (mode == "rates")''')
    check('elapsedMs = mode' in head and 'outputRows.Add' in head and
          'toTarget = mesh.CanWalk' in visit and 'trajectory = Hash' in visit,
          'Icebound replay hooks')
    return head + visit


def build(tag, publication):
    folder = WORK / tag
    folder.mkdir(parents=True, exist_ok=True)
    project = folder / 'Visitor.csproj'
    source = folder / 'Freewheel.cs'
    source.write_text(driver())
    template = (QA / 'wheeltrack_checks.csproj').read_text()
    project.write_text(template.replace('wheeltrack_checks.cs', source.as_posix()))
    pub = Path(publication).resolve()
    run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj',
        '-o',folder/'bin',f'-p:GameDir={pub}','-v:q')
    for mode,suffix in [('burst','-burst'),('trace',''),('rates','-rates'),('stress','-stress')]:
        run('dotnet',folder/'bin/BotNavigationChecks.dll',pub,WORK/(tag+suffix+'.json'),mode,ice.PRIOR)
        print(tag,mode,flush=True)


def chord(a, b, point):
    x, z = point["x"] - a["x"], point["z"] - a["z"]
    dx, dz = b["x"] - a["x"], b["z"] - a["z"]
    d2 = dx*dx + dz*dz
    t = min(1., max(0., (x*dx+z*dz)/d2)) if d2 else 0.
    return dict(startMm=1000*math.hypot(x,z), endMm=1000*math.hypot(x-dx,z-dz),
                closestMm=1000*math.hypot(x-t*dx,z-t*dz), fraction=t)


def axes(a, b, point):
    bend = dict(x=b['x'], z=a['z'])
    return min(chord(a,bend,point)['closestMm'],chord(bend,b,point)['closestMm'])


def plane(a, b, point, successor):
    # At a right-angle turn, the axis perpendicular to the next run is
    # the incoming direction. Measure the offset where it meets the turn.
    k,l = ('x','z') if point['x']==successor['x'] else ('z','x')
    if point==successor or b[k]==a[k]:
        return None
    ratio = (point[k]-a[k]) / (b[k]-a[k])
    if not 0<=ratio<=1:
        return None
    return 1000*abs(a[l]+ratio*(b[l]-a[l])-point[l])


def axis_gate(a,b,point,successor):
    if point['x']==successor['x']:
        return 1000*abs(a['z']-point['z'])
    return 1000*abs(b['x']-point['x'])


def inspect_frames(tape, calendar, burst):
    trials = {t['name']: t for t in calendar['trials'] if not t['phase'] and not t['fixedYaw']
              and (t['schedule']==3 if burst else t['hz']==60)}
    check(len(tape['traces'])==(2 if burst else 26) and tape['radius']==.45, 'sample groups')
    for name, sample in tape['traces'].items():
        plan, = sample['plans']
        frames = sample['frames']
        trial = trials[name]
        check(not plan['tick'] and [receipt(plan['cells'])]==trial['plans'], 'route cells')
        check(frames[-1]['tick']==trial['tick'] and frames[-1]['target'] is None, 'last step')
        digest = hashlib.sha256()
        previous = sample['start']
        vx = vz = ms = 0.
        for i, f in enumerate(frames):
            dt = calendar['schedules'][3][i%8] if burst else 1000/60
            check(f['tick']==i and abs(f['ms']-ms)<1e-7 and abs(f['dt']-dt)<1e-9, 'clock')
            ms += dt
            check(abs(f['elapsedMs']-ms)<1e-7 and f['grounded'] and not f['contacts'], 'footing')
            d = f['detail']
            check(not d['dropX'] and not d['dropZ'] and all(
                d[axis]==previous[axis] and d['desired'+axis.upper()]==d['wall'+axis.upper()]==f[axis]
                for axis in 'xz'), 'clipped X/Z')
            check((vx,vz)==(f['vx0'],f['vz0']), 'velocity discontinuity')
            vx,vz = f['vx'],f['vz']
            check(abs(math.hypot(vx,vz)-f['speed'])<1e-10, 'speed')
            if i<len(frames)-1:
                check(plan['points'][f['cursor']]==f['target'], 'target')
            previous = f
            digest.update(struct.pack('<i8di', f['cursor'], f['forward'], f['strafe'],
                                      vx, vz, f['x'], f['y'], f['z'], f['yaw'], f['contacts']))
        check(digest.hexdigest()==trial['trajectory'] and abs(trial['elapsedMs']-ms)<1e-7, 'trajectory')


def turns(tape):
    record = {}
    for name, indices in ((C2,(7,69,100,113)),(A2,(36,))):
        visit = tape['traces'][name]
        frames = visit['frames']
        rows = []
        for index in indices:
            point = visit['plans'][0]['points'][index]
            enter = next(f for f in frames if f['cursor']==index)
            advance = next(f for f in frames if f['prev']==index and f['cursor']>index)
            tests = [(f,chord(f['detail'],f,point)) for f in frames if f['cursor']==index]
            hit, measurement = next((f,v) for f,v in tests if v['closestMm']<1000*RADIUS)
            closest_time = hit['ms']+measurement['fraction']*hit['dt']
            post = frames[advance['tick']-1]
            extra = sum(math.hypot(f['x']-f['detail']['x'], f['z']-f['detail']['z'])
                        for f,v in tests if f['tick']>hit['tick'])
            rows.append(dict(index=index, target=point, enter=enter['tick'], crossing=hit['tick'],
                             axisClosestMm=axes(hit['detail'],hit,point),
                             axisGateMm=axis_gate(hit['detail'],hit,point,advance['target']),
                             transverseMm=plane(hit['detail'],hit,point,advance['target']),
                             ms=hit['ms'], dt=hit['dt'], **measurement, closestMs=closest_time,
                             advance=advance['tick'], advanceMs=advance['ms'], nextIndex=advance['cursor'],
                             endGapMm=1000*math.hypot(post['x']-point['x'], post['z']-point['z']),
                             recoveryMs=advance['ms']-hit['elapsedMs'], extraTravelMm=1000*extra))
        ramp, deck = tape['surfaces'][5:7]
        lip = min(s['z']-s['depth']/2 for s in (ramp,deck))
        x0, x1 = ramp['x']-ramp['width']/2, deck['x']+deck['width']/2
        foot = [f for f in frames if x0<=f['x']<=x1]
        check(foot and all(f['y']==0 and f['z']<lip for f in foot), 'ledge crossing')
        record[name]=dict(steps=len(frames), elapsedMs=frames[-1]['elapsedMs'], turns=rows,
                          lipZ=lip, footMinMm=1000*min(lip-f['z'] for f in foot))
    return record


def passages(rates):
    cases = [t for t in rates['trials'] if t['corners']]
    events = [c for trial in cases for c in trial['corners']]
    taken = [c for c in events if c['selected']>c['index']]
    for trial in cases:
        for c in trial['corners']:
            q = chord(c['previous'], c['current'], c['point'])
            check(min(q['startMm'],q['endMm'])>=75, 'endpoint inside')
            if c['passage']:
                check(q['closestMm']<75 and abs(1000*c['miss']-q['closestMm'])<1e-7,
                      'unproven chord passage')
            if c['selected']>c['index']:
                check(axis_gate(c['previous'],c['current'],c['point'],c['next'])<75
                      and plane(c['previous'],c['current'],c['point'],c['next']) is not None,
                      'unproven X/Z crossing')
    def outside(c):
        return axes(c['previous'],c['current'],c['point'])>=75
    offsets = [plane(c['previous'],c['current'],c['point'],c['next']) for c in taken]
    gates = [axis_gate(c['previous'],c['current'],c['point'],c['next']) for c in taken]
    return dict(visits=len(cases), events=len(events), advanced=len(taken),
                advancedChordOutside=sum(not c['passage'] for c in taken),
                maxAxisGateMm=max(gates,default=None),
                axisOutside=sum(map(outside,events)), advancedAxisOutside=sum(map(outside,taken)),
                advancedNoPlane=sum(o is None for o in offsets),
                maxTransverseMm=max((o for o in offsets if o is not None),default=None),
                nextGrade=sum(abs(c['nextY']-c['currentY'])>1e-9 for c in events),
                advancedNextGrade=sum(abs(c['nextY']-c['currentY'])>1e-9 for c in taken),
                advancedExitGrade=sum(abs(c['exitY']-c['currentY'])>1e-9 for c in taken),
                advancedTargetGrade=sum(abs(c['targetY']-c['currentY'])>1e-9 for c in taken),
                inaccessible={key:sum(not c[key] for c in taken) for key in ('toExit','toNext','toTarget')},
                blockedDirectMerge=dict(Counter(
                    f"{t['name']}/{c['index']}-{c['selected']}" for t in cases for c in t['corners']
                    if c['selected']>c['index'] and not c['toExit'])),
                maxAcceptedMissMm=max((c['miss']*1000 for c in taken),default=None))


def compare_trials(a,b):
    changed=[]
    for x,y in zip(a['trials'],b['trials'],strict=True):
        if x['trajectory']!=y['trajectory']:
            changed.append(dict(key=list(ice.identity(x)), deltaMs=y['elapsedMs']-x['elapsedMs'],
                                before=x['tick']+1, after=y['tick']+1,
                                oldPassages=len(x['corners']), newPassages=len(y['corners'])))
    return dict(changed=len(changed), same=len(a['trials'])-len(changed),
                bySchedule=dict(Counter(str(q['key'][3]) for q in changed)),
                fromClean=sum(not q['oldPassages'] for q in changed),
                earlier=sum(q['deltaMs']<0 for q in changed), later=sum(q['deltaMs']>0 for q in changed),
                deltaMs=sum(q['deltaMs'] for q in changed),
                drivers=dict(Counter(q['key'][0] for q in changed)),
                worst=sorted(changed,key=lambda q:q['deltaMs'],reverse=True)[:6],
                best=sorted(changed,key=lambda q:q['deltaMs'])[:6])


def sensitivity(pair, calendars):
    def key(row):
        t = row['trial']
        return (t['name'],row['longMs'],row['lastMs'],row['phase'])

    def marks(t):
        return {k for k,v in t['counts'].items() if k!='steps' and v} | (
            {'air'} if t['footing'] else set()) | ({'contact'} if t['contacts'] else set())

    groups = {}
    wanted = {(name,i,j,p) for name in (A2,C2) for i in range(90,101)
              for j in range(48,65) for p in range(8)}
    for phase,group in pair.items():
        samples = group['trials']
        check(len(samples)==len(wanted) and {key(t) for t in samples}==wanted, 'stress coverage')
        signed = {(t['name'],t['phase']):t for t in calendars[phase]['trials']
                  if t['schedule']==3 and not t['fixedYaw']}
        for row in samples:
            name,i,j,p = key(row)
            trial = row['trial']
            check(trial['arrived'] and trial['miss']<=.8 and trial['phase']==p and
                  trial['plans']==signed[name,p]['plans'] and not trial['fixedYaw'] and
                  trial['counts']['steps']==trial['tick']+1, 'stress route')
            check(all(f['valid'] and not f['grounded'] and f['y']>f['floor']
                      for f in trial['footing']), 'invalid stress movement')
            if (i,j)==(100,56):
                check(trial==signed[name,p], 'stress reference mismatch')
            clock = [3,71,36,i,5,43,2,j]
            cycles,partial = divmod(trial['counts']['steps'],8)
            check(trial['elapsedMs']==cycles*sum(clock)+sum(
                clock[(n+p)%8] for n in range(partial)), 'stress duration')
        groups[phase] = {}
        for who in (C2,A2):
            seats = [q['trial'] for q in samples if key(q)[0]==who]
            counts = {k:sum(t['counts'][k] for t in seats) for k in seats[0]['counts']}
            groups[phase][who] = dict(visits=len(seats), sweeps=counts,
                episodes=sum(len(t['contacts']) for t in seats),
                airVisits=sum(bool(t['footing']) for t in seats),
                airSteps=sum(len(t['footing']) for t in seats),
                affected=sum(bool(marks(t)) for t in seats))
    changes = []
    recovered = []
    regressions = []
    retained = []
    for a,b in zip(*(pair[p]['trials'] for p in PHASES), strict=True):
        x,y = a['trial'],b['trial']
        check(key(a)==key(b) and x['plans']==y['plans'], 'stress pairing')
        if x['trajectory']!=y['trajectory']:
            changes.append(dict(key=list(key(a)),deltaMs=y['elapsedMs']-x['elapsedMs']))
        old,new = marks(x),marks(y)
        if old or new:
            incident = dict(key=list(key(a)), before=sorted(old), after=sorted(new))
            if new-old:
                regressions.append(incident)
            elif old-new:
                recovered.append(incident)
            else:
                retained.append(incident)
    return dict(cases=len(wanted), phases=groups, changed=len(changes),
                earlier=sum(q['deltaMs']<0 for q in changes),
                later=sum(q['deltaMs']>0 for q in changes),
                worst=sorted(changes,key=lambda q:q['deltaMs'],reverse=True)[:4],
                regressions=regressions,recovered=recovered,retained=retained)


def report(raw):
    calendars = {p:raw[p+'-rates'] for p in PHASES}
    rates = ice.check_rates(calendars)
    history = load_visit(PAST/'after-rates.json.gz')
    records = calendars['before']['trials']
    check(all({k:t[k] for k in past} == past for past,t in
              zip(history['trials'],records,strict=True)), 'historical rates')
    for p in PHASES:
        s = rates[p]
        check(s['events']==s['airSteps']==0 and
              all(v==0 for k,v in s['sweeps'].items() if k!='steps'), 'physical corrections')
        matching = [raw[p],raw[p+'-burst'],raw[p+'-stress']]+[r for r in raw['bench']['runs'] if r['phase']==p]
        for trial in matching:
            check(all(trial[k]==calendars[p][k] for k in ('server','mapRevision')), 'publication')
        inspect_frames(raw[p],calendars[p],False)
        inspect_frames(raw[p+'-burst'],calendars[p],True)
        for tag in (p,p+'-burst'):
            check(all(raw[tag][key]==raw['before'][key] for key in ('blocks','surfaces','radius')), 'map geometry')
    for s in ('','-burst'):
        a,b = (raw[p+s]['traces'] for p in PHASES)
        check(a.keys()==b.keys() and all(
            {k:v for k,v in a[n].items() if k!='frames'}=={k:v for k,v in b[n].items() if k!='frames'}
            for n in a), 'different seats or plan')
    old = load_visit(PAST/'after-burst.json.gz')['traces'][C2]
    baseline = raw['before-burst']['traces'][C2]
    check(old['plans']==baseline['plans'] and all(
        all(f[k]==g[k] for k in f if k!='detail') for f,g in
        zip(old['frames'],baseline['frames'],strict=True)), 'C2 Icebound tape')
    stress = sensitivity({p:raw[p+'-stress'] for p in PHASES}, calendars)
    burst = {p:turns(raw[p+'-burst']) for p in PHASES}
    before,after = (burst[p][C2] for p in PHASES)
    check(before['steps']==365 and [v['crossing'] for v in before['turns']]==[31,151,215,247],
          'C2 historical turns')
    check(after['elapsedMs']<before['elapsedMs'], 'C2 did not improve')
    survey = {p:passages(calendars[p]) for p in PHASES}
    # The distant merged point cannot be approached by a diagonal across
    # the lip. Require a reachable next cell, then check the actual path.
    survey['additional'] = passages(dict(trials=[r['trial'] for r in raw['after-stress']['trials']]))
    for label,expected in (('after',8),('additional',209)):
        measurements = survey[label]
        check(measurements['inaccessible']==dict(toTarget=0,toNext=0,toExit=expected) and
              measurements['blockedDirectMerge']=={A2+'/36-69':expected},
              'unexpected blocked turn or direct merge')
        check(not any(measurements[k] for k in ('advancedAxisOutside','advancedNoPlane',
              'advancedNextGrade','advancedExitGrade','advancedTargetGrade')), 'turn or level change')
    check(not stress['regressions'] and not stress['retained'] and
          len(stress['recovered'])==42, 'remaining variant clips or air steps')
    diff = compare_trials(calendars['before'],calendars['after'])
    check(diff['changed']==64 and diff['earlier']==34 and not diff['later'] and
          diff['bySchedule']=={'3':64}, 'unexpected main trajectory changes')
    check(sum(t['same'] for t in rates['groups'] if t['clock'].startswith('fixed'))==640,
          'changed fixed cadence')
    perf = ice.timings(raw['bench'],calendars)
    check(all(not q['peakSteerBytes'] for rows in perf.values() for q in rows), 'steer allocation')
    return dict(builds={p:{k:calendars[p][k] for k in ('server','mapRevision')} for p in PHASES},
                rates=rates,comparison=diff,burst=burst,passages=survey,timing=perf,
                stress=stress, digests={k:receipt(v) for k,v in raw.items()})


def archive(name, dest):
    dest.mkdir(parents=True, exist_ok=True)
    source = (WORK/(name+'.json')).read_bytes()
    (dest/(name+'.json.gz')).write_bytes(gzip.compress(source,compresslevel=6,mtime=0))


def seal(dest):
    rows = {key:load_visit(WORK/(key+'.json')) for key in FILES}
    result = report(rows)
    for name in FILES:
        archive(name,dest)
    save(dest/'comparison.json',result)
    print('Sealed', result['comparison'])


def verify(dest):
    result = report({key:load_visit(dest/(key+'.json.gz')) for key in FILES})
    check(result==read(dest/'comparison.json'), 'summary mismatch')
    print('Verified',result['comparison']['changed'],'changed of',result['rates']['samePlans'],'same plans')


if __name__=='__main__':
    op = sys.argv[1]
    if op in PHASES:
        build(*sys.argv[1:])
    elif op=='bench':
        ice.WORK = WORK
        ice.benchmark(*sys.argv[2:])
    elif op in ('seal','verify'):
        (seal if op=='seal' else verify)(Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
    else:
        raise ValueError(op)
