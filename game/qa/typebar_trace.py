"""Typebar. Both teams' deck turn on the published Ink Junction map."""
import gzip
import json
import math
import sys
from collections import Counter
from pathlib import Path
from statistics import median
import icebound_trace as ice
from fanlight_routes import QA, ARCH, run, check, save, read, receipt

WORK = QA.parents[1] / '.local-check/typebar-trace'
PHASES = ('before', 'after')
HERE = ARCH / 'typebar/traces'
FOCUS = 'a5/frontline-deck'
FILES = ('before','after','before-rates','after-rates','before-offsets','after-offsets','bench')


def load_visit(file):
    # System.Text.Json writes IEEE negative zero as "-0". Preserve that
    # sign to verify the packed native motion samples bit for bit.
    raw = file.read_bytes()
    if file.suffix == '.gz':
        raw = gzip.decompress(raw)
    return json.loads(raw,parse_int=lambda s: -0.0 if s == '-0' else int(s))


def driver():
    # Reuse the independently integrated X / Z sweep and cadence controls.
    text = (QA/'icebound_trace.cs').read_text().replace('"montreal"', '"melbourne"')
    a = text.index('using var previous')
    b = text.index('int[][] schedules')
    text = text[:a] + '''var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY == s.EndY);
foreach (string team in new[] { "cyan", "amber" })
{
    for (int slot = 0; slot < 8; slot++)
    {
        goals.Add($"{team[0]}{slot + 1}/frontline-deck", (team, slot, new BotPoint(deck.X, deck.Z)));
    }
}

''' + text[b:]
    a = text.index('    // Compare the unaffected')
    b = text.index('    int[] rates',a)
    text = text[:a] + text[b:]
    text = text.replace('"c2/opposing-spawn"', '"a5/frontline-deck"')
    text = text.replace('var detail = x == desiredX && z == desiredZ ? null : new', 'var detail = new')
    text = text.replace('                actor.Yaw,', '''                actor.Yaw,
                elapsedMs = mode == "burst" ? ms : 1000d * (tick + 1) / 60,
                actor.Grounded,''')
    text = text.replace('        surfaces = world.WalkSurfaces,','''        surfaces = world.WalkSurfaces,
        blocks = world.Blocks,''')
    # Hash the actual inputs and response on every cadence. Hold all segments
    # at the expanded north and south ends of the case, including crossings.
    start = text.index('object Visit(')
    prefix, rates = text[:start], text[start:]
    # Offsets are an extra fixture. The normal spawn never calls the device step.
    a = prefix.index('if (mode == "rates")')
    b = prefix.index('    int[] rates',a)
    prefix = prefix[:a] + '''if (mode is "rates" or "offsets")
{
    if (mode == "offsets")
    {
        foreach (var key in goals.Keys.Where(s => s != "a5/frontline-deck").ToArray())
        {
            goals.Remove(key);
        }
    }
''' + prefix[b:]
    a = prefix.index('        foreach (bool fixedYaw')
    b = prefix.index('    }\n    Save(new',a)
    body = prefix[a:b].replace('fixedYaw));','fixedYaw, offsetMm));')
    prefix = prefix[:a] + '''        int[] shifts = mode == "rates" ? [0] : [-50, -25, -10, 10, 25, 50];
        foreach (int offsetMm in shifts)
        {
''' + ''.join('    '+line+'\n' for line in body.splitlines()) + '        }\n' + prefix[b:]
    rates = rates.replace('int phase, bool fixedYaw)','int phase, bool fixedYaw, int offsetMm)')
    rates = rates.replace('    actor.Respawn(world);','''    actor.Respawn(world);
    if (offsetMm != 0)
    {
        double entry = actor.X;
        actor.MoveByDevice(Math.CopySign(Math.PI / 2, offsetMm), Math.Abs(offsetMm) / 1000d, world);
        if (Math.Abs(actor.X - entry - offsetMm / 1000d) > 1e-10)
        {
            throw new InvalidDataException("Offset did not fit");
        }
    }
    var origin = BotPoint.At(actor);''')
    rates = rates.replace('        fixedYaw,','''        fixedYaw,
        origin,
        offsetMm,''')
    rates = rates.replace('    var counts = new ClampCounts();','''    var counts = new ClampCounts();
    var edge = new List<object>();
    var box = world.Blocks[51];
    var span = box.D / 2 + Arena.PlayerRadius;
    using var trajectory = new MemoryStream();
    using var record = new BinaryWriter(trajectory);''')
    rates = rates.replace('        var floor = world.GroundHeight(actor.X, actor.Z);','''        record.Write(route.Cursor);
        record.Write(Inputs.Forward(actor));
        record.Write(Inputs.Strafe(actor));
        record.Write(Inputs.VelocityX(motion));
        record.Write(Inputs.VelocityZ(motion));
        record.Write(actor.X);
        record.Write(actor.Y);
        record.Write(actor.Z);
        record.Write(actor.Yaw);
        record.Write(actor.WallContactSequence);
        if (name == "a5/frontline-deck" &&
            Math.Min(start.Z, actor.Z) <= box.Z + span &&
            Math.Max(start.Z, actor.Z) >= box.Z - span)
        {
            edge.Add(new { tick, start, actor.X, actor.Y, actor.Z });
        }
        var floor = world.GroundHeight(actor.X, actor.Z);''')
    rates = rates.replace('        counts,','''        counts,
        edge,
        trajectory = Hash(trajectory.ToArray()),''')
    text = prefix + rates
    return text


def build(tag, publication):
    folder = WORK / tag
    folder.mkdir(parents=True, exist_ok=True)
    project = folder / 'Visitor.csproj'
    source = folder / 'Typebar.cs'
    source.write_text(driver())
    template = (QA/'wheeltrack_checks.csproj').read_text()
    project.write_text(template.replace('wheeltrack_checks.cs', source.as_posix()))
    pub = Path(publication).resolve()
    run('dotnet', 'build', project, '-c', 'Release', '--artifacts-path', folder/'obj',
        '-o', folder/'bin', f'-p:GameDir={pub}', '-v:q')
    for mode, suffix in [('trace',''), ('rates','-rates'), ('offsets','-offsets')]:
        run('dotnet', folder/'bin/BotNavigationChecks.dll', pub, WORK/(tag+suffix+'.json'), mode)
        print(tag,mode,flush=True)


def clearance(trial, box, radius):
    """Transverse X margin over the full expanded Z interval of wall #51."""
    east = box['x'] + box['w']/2 + radius
    lo,hi = box['z']-box['d']/2-radius,box['z']+box['d']/2+radius
    axis, chord, samples = [], [], []
    edges = trial['edge']
    check(edges[0]['start']['z']>hi and edges[-1]['z']<lo, 'edge endpoints')
    for i, e in enumerate(edges):
        x0,z0 = e['start']['x'],e['start']['z']
        x,z = e['x'],e['z']
        if i:
            p = edges[i-1]
            check((p['tick']+1,p['x'],p['z'])==(e['tick'],x0,z0),'gap in history')
        check(z<z0 and z0>=lo and z<=hi and e['y']==0, 'invalid passage')
        # X is swept at the old Z. Z is then swept at the new X.
        if lo <= z0 <= hi:
            axis.append((x0-east,e['tick']))
        axis.append((x-east,e['tick']))
        if lo <= z <= hi:
            samples.append((x-east,e['tick']))
        for at in [min(z0,hi),max(z,lo)]:
            xp = x0 + (x-x0)*((at-z0)/(z-z0))
            chord.append((xp-east,e['tick']))
    def mm(values):
        return round(min(values)[0]*1000,9)
    return dict(first=edges[0]['tick'],last=edges[-1]['tick'],steps=len(edges),
                axisMm=mm(axis),axisAt=min(axis)[1],sampleMm=mm(samples),
                chordMm=mm(chord),chordAt=min(chord)[1])


def history(tape, rates):
    import hashlib, struct
    regular = {v['name']:v for v in rates['trials'] if v['hz']==60 and not v['fixedYaw']}
    frames = tape['traces']
    check(len(frames)==16 and frames.keys()==regular.keys(), 'missing team or seat')
    for key,trace in frames.items():
        visit = regular[key]
        plan, = trace['plans']
        check(visit['plans']==[receipt(plan['cells'])], 'route mismatch')
        check(trace['model']=='fitter' and trace['activeSlot']==19, 'unexpected model or equipment')
        digest = hashlib.sha256()
        x, z = trace['start']['x'], trace['start']['z']
        vx = vz = 0.0
        for i,q in enumerate(trace['frames']):
            prev = q['detail']
            check(q['tick']==i and (prev['x'],prev['z'],q['vx0'],q['vz0'])==(x,z,vx,vz), 'frame continuity')
            check(q['grounded'] and q['elapsedMs']==(i+1)*1000/60, 'clock and footing')
            if q['target'] is not None:
                check(q['target']==plan['points'][q['cursor']], 'selected grid point')
            x,z,vx,vz = (q[k] for k in ['x','z','vx','vz'])
            check(prev['desiredX']==prev['wallX']==x and prev['desiredZ']==prev['wallZ']==z,
                  'lost axis movement')
            check(abs(math.hypot(vx,vz)-q['speed'])<1e-10, 'velocity replay')
            digest.update(struct.pack('<i8di',q['cursor'],q['forward'],q['strafe'],vx,vz,
                                      x,q['y'],z,q['yaw'],q['contacts']))
        check(visit['trajectory']==digest.hexdigest(), 'independent rates mismatch')
    return sum(len(v['frames']) for v in frames.values())


def measure_clock(raw):
    results = {}
    for burst in (False, True):
        measurements = []
        for expected,batch in zip(ice.ORDER,raw['bench']['runs'],strict=True):
            check(expected==batch['phase'] and batch['server']==raw[expected]['server'] and
                  batch['mapRevision']==raw[expected]['mapRevision'], 'timed package')
            settings = raw[expected+'-rates']['trials']
            trials = [q for q in settings if not q['fixedYaw'] and q['phase']==0 and
                      (q['schedule']==3 if burst else q['hz']==60)]
            steps = sum(v['tick']+1 for v in trials)
            events = sum(len(v['contacts']) for v in trials)
            rows = [v for v in batch['batches'] if v['burst']==burst]
            check([q['round'] for q in rows]==list(range(13)), 'rounds')
            check(len(trials)==16 and all(q['steps']==steps and q['contacts']==events for q in rows),
                  'timed visits')
            def ns(key):
                return median(q[key] for q in rows)*1e9/batch['frequency']
            measurements.append(dict(stage=expected,steps=steps,contacts=events,
                planUs=round(ns('plan')/16000,3), steerNs=round(ns('steer')/steps,3),
                steerUsPerVisit=round(ns('steer')/16000,3),moveNs=round(ns('move')/steps,3),
                steerBytes=max(v['allocated'] for v in rows),
                planBytes=median(v['planBytes'] for v in rows)))
        results['burst' if burst else 'regular'] = measurements
    return results


def heading(frames, cells, radius, box):
    # The trace records the centre of the grid cell. Independently recover the
    # steering point from each forward request, projected to the same Z plane.
    step = frames[65]
    z = step['target']['z']
    x = step['target']['x']
    active = [f for f in frames if f['cursor']==step['cursor']]
    east = box['x']+box['w']/2+radius
    low,high = box['z']-box['d']/2-radius,box['z']+box['d']/2+radius
    intercepts = []
    for sample in active:
        d = sample['detail']
        check(sample['forward']>0 and sample['strafe']==0 and math.cos(sample['yaw'])<0,
              'unexpected heading or input')
        aim = d['x']+(z-d['z'])*math.tan(sample['yaw'])
        intercepts.append(aim)
    check(max(intercepts)-min(intercepts)<1e-9, 'aim changed along run')
    adjacent = [q for q in frames if low<=q['z']<=high and q['y']<box['h']]
    return dict(entryCell=cells[0], endCell=cells[step['cursor']],cellCentre=step['target'],
                aimAtExitX=round(median(intercepts),9),exitOffsetMm=round(1000*(median(intercepts)-x),9),
                first=active[0]['tick'],last=active[-1]['tick'],alongside=len(adjacent),
                minSampleMm=min((q['x']-east)*1000 for q in adjacent),
                maxSampleMm=max((q['x']-east)*1000 for q in adjacent),
                eventTicks=[q['tick'] for p,q in zip(frames,frames[1:]) if p['contacts']!=q['contacts']])


def scan(raw):
    old,new = (raw[k] for k in PHASES)
    left,right = (raw[k+'-rates'] for k in PHASES)
    box = old['blocks'][51]
    check(old['radius']==new['radius']==.45 and old['blocks']==new['blocks']
          and old['surfaces']==new['surfaces'], 'changed collision')
    check(box==dict(x=4,z=15,w=3.1,d=1.2,h=1.3),'block 51')
    check(left['rates']==right['rates']==[20,30,40,50,60] and
          left['schedules']==right['schedules'] and len(left['schedules'])==4,'calendar')
    steps = {}
    for stage in PHASES:
        tape,rates = raw[stage],raw[stage+'-rates']
        check(all(tape[k]==rates[k] for k in ('mapRevision','server')),'mixed packages')
        steps[stage] = history(tape,rates)
    focus = []
    keys = set()
    affected = []
    for a,b in zip(left['trials'],right['trials'],strict=True):
        label = ice.identity(a)
        check(label==ice.identity(b) and label not in keys, 'repeat condition')
        keys.add(label)
        check(len(a['plans'])==1 and a['plans']==b['plans'], 'route changed')
        check(a['origin']==b['origin']==old['traces'][a['name']]['start']
              and a['offsetMm']==b['offsetMm']==0, 'altered start')
        check(all(q['arrived'] and q['miss']<.8 and q['y']==1.25 and not q['footing'] and
                  q['counts']['steps']==q['tick']+1 for q in (a,b)), 'arrival or floor')
        if a['name'] != FOCUS:
            if a!=b:
                affected.append(label)
            continue
        check(len(a['contacts'])==1 and a['contacts'][0]['blocks']==[51], 'expected event')
        focus.append(dict(clock=list(label[1:]), before=clearance(a,box,.45),
                          after=clearance(b,box,.45), contacts=len(b['contacts']),
                          tickDelta=b['tick']-a['tick'],msDelta=round(b['elapsedMs']-a['elapsedMs'],6)))
    check(len(keys)==1184 and len(focus)==74,'incomplete deck visits')
    for name in old['traces']:
        p,q=(state['traces'][name] for state in (old,new))
        check(all(p[k]==q[k] for k in ('plans','team','slot','start','goal')), 'different plan')
    a,b = (t['traces'][FOCUS]['frames'] for t in (old,new))
    check((a[64]['contacts'],a[65]['contacts'],a[-1]['tick'])==(0,1,365),'control missed')
    check(a[65]['cursor']==22 and a[65]['x']==6 and all(q['before']['axisMm']==0 for q in focus),'tangent')
    def stats(data):
        entries = data['trials']
        clamps = sum((Counter(t['counts']) for t in entries),Counter())
        return dict(steps=clamps['steps'],wallX=clamps['wallX'],wallZ=clamps['wallZ'],
                    floorX=clamps['floorX'],floorZ=clamps['floorZ'],
                    contacts=sum(len(t['contacts']) for t in entries), maxMiss=max(t['miss'] for t in entries))
    def group(rows):
        return dict(visits=len(rows), events=sum(r['contacts'] for r in rows),
                    minAxisMm=min(r['after']['axisMm'] for r in rows),
                    minSampleMm=min(r['after']['sampleMm'] for r in rows),
                    minChordMm=min(r['after']['chordMm'] for r in rows),
                    earlier=sum(r['tickDelta']<0 for r in rows),later=sum(r['tickDelta']>0 for r in rows),
                    same=sum(r['tickDelta']==0 for r in rows),
                    minMs=min(r['msDelta'] for r in rows),maxMs=max(r['msDelta'] for r in rows))
    rates = {str(hz):group([row for row in focus if row['clock'][1]==hz]) for hz in [20,30,40,50,60,0]}
    regular = next(v for v in focus if v['clock']==[False,60,-1,0])
    first = next((i for i,(p,q) in enumerate(zip(a,b)) if p!=q),None)
    aim = {k:heading(raw[k]['traces'][FOCUS]['frames'],raw[k]['traces'][FOCUS]['plans'][0]['cells'],
                     old['radius'],box) for k in PHASES}
    distances = [1000*math.hypot(p['x']-q['x'],p['z']-q['z']) for p,q in zip(a,b)]
    largest = distances.index(max(distances))
    planar = dict(peakMm=max(distances),peakTick=largest,finalMm=distances[-1],
                  cursorChanges=sum(p['cursor']!=q['cursor'] for p,q in zip(a,b)),
                  maxHeightDifferenceM=max(abs(p['y']-q['y']) for p,q in zip(a,b)))
    return dict(steps=steps, visits=len(keys), changedControls=affected,aim=aim,
                before=stats(left),after=stats(right), focus=group(focus), regular=regular,
                changedFromTick=first, planar=planar, lastTick=[a[-1]['tick'],b[-1]['tick']], byRate=rates, samples=focus)


def probes(raw):
    old,new = [raw[phase+'-offsets'] for phase in PHASES]
    box = raw['before']['blocks'][51]
    for stage in PHASES:
        check(all(raw[stage+'-offsets'][key]==raw[stage+'-rates'][key] for key in
                  ['mapRevision','server','schedules','rates']), 'wrong probe package')
    results = []
    for mm in [-50,-25,-10,10,25,50]:
        groups = [[q for q in data['trials'] if q['offsetMm']==mm] for data in (old,new)]
        check(all(len(rows)==74 for rows in groups), 'probe calendar')
        conditions = set()
        for a,b in zip(*groups,strict=True):
            check(a['name']==b['name']==FOCUS and ice.identity(a)==ice.identity(b), 'probe mismatch')
            conditions.add(ice.identity(a))
            check(a['origin']==b['origin']==dict(x=6+mm/1000,z=22), 'probe start')
            check(len(a['plans'])==1 and a['plans']==b['plans'], 'changed probe plan')
            for q in (a,b):
                check(q['arrived'] and q['miss']<=.8 and not q['footing'] and q['y']==1.25, 'invalid probe')
        check(len(conditions)==74, 'duplicated probe')
        row = dict(offsetMm=mm,same=sum(a==b for a,b in zip(*groups)))
        for stage, group in zip(PHASES,groups):
            margins = [clearance(t,box,.45) for t in group]
            row[stage] = dict(visits=len(group),events=sum(len(q['contacts']) for q in group),
                               steps=sum(q['counts']['steps'] for q in group),
                               clips=sum(v for q in group for k,v in q['counts'].items() if k!='steps'),
                               minAxisMm=min(r['axisMm'] for r in margins),
                               minChordMm=min(r['chordMm'] for r in margins))
        results.append(row)
    return results


def report(raw):
    result = scan(raw)
    result['offsets'] = probes(raw)
    result['builds'] = {tag:{key:raw[tag][key] for key in ('server','mapRevision')} for tag in PHASES}
    result['timings'] = measure_clock(raw)
    result['digests'] = {key:receipt(data) for key,data in raw.items()}
    check(raw['before']['mapRevision']==raw['after']['mapRevision'] and
          raw['before']['server']!=raw['after']['server'], 'published builds')
    for tag,expected in zip(PHASES,[74,0]):
        stage = result[tag]
        check(stage['steps']==454974 and stage['contacts']==expected and
              not any(stage[k] for k in ['wallX','wallZ','floorX','floorZ']),'motion or contact')
    focus = result['focus']
    check(not result['changedControls'] and focus['same']==74 and not focus['events'],'controls or timing')
    check(focus['minAxisMm']>6.7 and focus['minChordMm']>6.7 and focus['minSampleMm']>6.7,
          'insufficient transverse clearance')
    check(result['aim']['after']['exitOffsetMm']==10 and result['lastTick']==[365,365] and
          result['planar']['cursorChanges']==0 and result['planar']['peakMm']<10,'60 Hz route geometry')
    for entry in result['offsets']:
        visit = entry['after']
        check(entry['same']==74 and not (visit['clips'] or visit['events']) and
              min(visit['minAxisMm'],visit['minChordMm'])>0,'displaced probe')
    for rows in result['timings'].values():
        check(all(not b['steerBytes'] for b in rows) and len({b['planBytes'] for b in rows})==1,
              'allocation change')
    return result


def verify(dest):
    records = {key:load_visit(dest/(key+'.json.gz')) for key in FILES}
    data = report(records)
    check(data==read(dest/'comparison.json'),'summary differs')
    print('Verified',data['visits'],data['focus'],data['after'])


def finalise(dest):
    records = {key:load_visit(WORK/(key+'.json')) for key in FILES}
    data = report(records)
    dest.mkdir(parents=True,exist_ok=True)
    for key in FILES:
        raw = (WORK/(key+'.json')).read_bytes()
        (dest/(key+'.json.gz')).write_bytes(gzip.compress(raw,compresslevel=6,mtime=0))
    save(dest/'comparison.json',data)
    verify(dest)


if __name__ == '__main__':
    action = sys.argv[1]
    if action in PHASES:
        build(*sys.argv[1:])
    elif action=='bench':
        # Use the exact same CPU pinning, tier settings and ABBA driver as Icebound.
        ice.WORK = WORK
        ice.benchmark(*sys.argv[2:])
    elif action=='seal':
        finalise(Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
    elif action=='verify':
        verify(Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
    elif action=='inspect':
        data = {k:load_visit(WORK/(k+'.json')) for k in FILES[:-1]}
        detail = scan(data)
        detail.pop('samples')
        print(detail)
        print(probes(data))
    else:
        raise ValueError(action)
