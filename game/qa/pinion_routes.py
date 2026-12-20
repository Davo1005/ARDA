"""Replay the two-way Rosevault walk and its physical limits on a published game."""
import argparse
import gzip
import hashlib
import itertools
import json
import math
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ('walk.json', 'clock.json', 'probes.json')
STOPS = ('Platform', 'Platform exit', 'Market approach', 'Market door', 'Inside the shop',
         'Clockmaker bench', 'Side door', 'Tower corner', 'West turn', 'Tiled jug',
         'End of wall', 'Wicket', 'Yard', 'Workshop corner', 'Potters lane')


def check(value, message):
    if not value:
        raise ValueError(message)


def distance(a, b):
    return math.hypot(a['x']-b['x'], a['z']-b['z'])


def windows(frames, accept):
    result = []
    for passing, group in itertools.groupby(frames, key=accept):
        if passing:
            points = list(group)
            result.append([points[0]['tick'], points[-1]['tick']])
    return result


def flight(frames, wall, sign):
    # Only the positive face of a marker can present its motif. Native cover
    # alone can also clear the space immediately behind a mounted panel.
    axis, at = ('x', -38.293) if sign == 'jug' else ('z', 35.41)
    opens = windows(frames, lambda f: wall[f['tick']]['clear'])
    usable = windows(frames, lambda f: wall[f['tick']]['clear'] and f[axis] > at)
    check(usable, 'No front-side line to '+sign)
    row = frames[usable[0][0]]
    return dict(coverOnly=opens, frontSide=usable,
                first=dict(tick=row['tick'], leg=STOPS[row['leg']], x=row['x'], z=row['z']))


def inspect(raw):
    walk, clock, probes = [json.loads(raw[name]) for name in FILES]
    check(walk['hz'] == 60 and len(walk['tracks']) == len(clock['tracks']) == 8, 'Missing tracks')
    check(walk['stops'][1] == {'x':-2, 'z':27} and walk['stops'][5] == {'x':-15.85, 'z':32.55}
          and walk['stops'][-1] == {'x':-37.1, 'z':57.15}, 'Station landmarks changed')
    check(len(walk['seats']) == 4 and all(not r['replans'] and distance(r['spawn'],r['returned']) <= .002
          for r in walk['seats']), 'Spawn return')
    endpoints = {}
    runs = {}
    samples = 0
    for route, face in zip(walk['tracks'], clock['tracks']):
        key = '/'.join([route['team'], 'low' if route['crouch'] else 'up', route['direction']])
        check(key not in runs and all(route[k] == face[k] for k in ('team','crouch','direction')), key)
        frames = route['frames']
        samples += len(frames)
        check(len(frames) == len(face['lines']) and not route['bumps'], key+' collision')
        for tick, (point, line) in enumerate(zip(frames, face['lines'])):
            check(point['tick'] == line['tick'] == tick and abs(point['y']) < .001, key+' step')
            check(abs(point['torsoY'] - (.83 if route['crouch'] else 1.21)) < 1e-6, key+' stance')
            if tick:
                limit = .05 if route['crouch'] else .10
                check(distance(point,frames[tick-1]) <= limit+1e-6, key+' speed')
        legs = list(range(len(STOPS)))
        if route['direction'] == 'back':
            legs.reverse()
        check([v['leg'] for v in route['arrivals']] == legs[1:], key+' destinations')
        for stop in route['arrivals']:
            check(stop['error'] <= .002 and not stop['bumps'], key+' end')
            check(distance(frames[stop['tick']],walk['stops'][stop['leg']]) <= .002, key+' stop')
        if route['direction'] == 'out':
            endpoints[key.rsplit('/',1)[0]] = frames[-1]
        else:
            check(distance(endpoints[key.rsplit('/',1)[0]],frames[0]) == 0, 'Moved between walks')
        runs[key] = dict(ticks=len(frames)-1, jug=flight(frames,frames,'jug'),
                         clock=flight(frames,face['lines'],'clock'))
    doors = probes['doors']
    check(len(doors) == 80 and sum(row['open'] for row in doors) == 48, 'Missing threshold samples')
    for row in doors:
        check(row['bumps'] == int(not row['open']) and distance(row['origin'],row['returned']) < .004,
              'Threshold release')
        check(abs(row['width'] - (1.6 if row['door']=='market' else .84)) < 1e-6, 'Door clearance')
    fixtures = probes['casework']
    check(len(fixtures)==8 and all(row['stopped'] and row['bumps']==1 and
          distance(row['origin'],row['returned']) < .004 for row in fixtures), 'Cabinet contact')
    bots = probes['bots']
    check(len(bots)==58 and all(b['plans']==1 and b['bumps']==0 and b['error']<.31 for b in bots),
          'Bot goal, steering or wall contact')
    views = probes['views']
    check(len(views)==16 and sum(row['open'] for row in views)==12, 'Inspection clearances')
    check(all(abs(row['forward']-.25)<.004 if row['open'] else row['name']=='Rejected bird position'
              for row in views), 'Blocked inspection')
    arrivals = [mark for route in walk['tracks'] for mark in route['arrivals']]
    return dict(
        lineChecksPerTarget=samples, steps=sum(v['ticks'] for v in runs.values()),
        signedStops=len(arrivals), bumps=sum(row['bumps'] for row in arrivals),
        nearestBenchMetres=min(row['minBench'] for row in arrivals),
        nearestRegulatorMetres=min(row['minCase'] for row in arrivals),
        clearances={row['name']:row['closest'] for row in views}, through=48, stopped=32,
        deliberateFurnitureContacts=len(fixtures), botGoals=len(bots),
        botTicks=sum(row['ticks'] for row in bots), maxBotGoalDistance=max(row['error'] for row in bots),
        inclusiveTicks=runs)


def phase_files(path):
    return {name: (path/name).read_bytes() for name in FILES}


def play(phase, game, work):
    output = work/phase
    binary = work/('bin-'+phase)
    subprocess.run(['dotnet','build',str(HERE/'pinion_routes.csproj'),'-c','Release',
                    '--artifacts-path',str(work/('obj-'+phase)), '-o',str(binary),
                    f'-p:GameDir={game}','-v:q'],cwd=ROOT,check=True)
    subprocess.run(['dotnet',str(binary/'BotNavigationChecks.dll'),str(game),str(output)],cwd=ROOT,check=True)
    inspect(phase_files(output))
    if phase == 'after':
        subprocess.run(['node',str(HERE/'pinion_routes.mjs'),str(game),str(output)],cwd=ROOT,check=True)


def receipt(raw):
    walk = json.loads(raw['walk.json'])
    return dict(mapRevision=walk['mapRevision'], serverSha256=walk['serverSha256'],
                files={name:hashlib.sha256(body).hexdigest() for name,body in raw.items()})


def baseline_bytes(after, report):
    # Only the first two fields in walk.json identify the package.
    result = dict(after)
    for key in ('mapRevision','serverSha256'):
        result['walk.json'] = result['walk.json'].replace(
            report['after'][key].encode(), report['before'][key].encode(), 1)
    return result


def seal(work, dest):
    before, after = (phase_files(work/phase) for phase in ('before','after'))
    report = dict(before=receipt(before), after=receipt(after), stops=STOPS, measurements=inspect(after))
    check(before == baseline_bytes(after,report), 'Changed native route, contact, cover or bot trace')
    dest.mkdir(parents=True,exist_ok=True)
    flight = (work/'after/flight.json').read_bytes()
    report['flight'] = json.loads(flight)['report']
    report['flightSha256'] = hashlib.sha256(flight).hexdigest()
    (dest/'flight.json.gz').write_bytes(gzip.compress(flight,mtime=0))
    for name, data in after.items():
        (dest/(name+'.gz')).write_bytes(gzip.compress(data,mtime=0))
    (dest/'comparison.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
    verify(dest)


def verify(dest):
    report = json.loads((dest/'comparison.json').read_bytes())
    raw = {name:gzip.decompress((dest/(name+'.gz')).read_bytes()) for name in FILES}
    check(receipt(raw)==report['after'] and receipt(baseline_bytes(raw,report))==report['before'], 'Trace hash')
    check(list(STOPS)==report['stops'] and inspect(raw)==report['measurements'], 'Evidence mismatch')
    raw_flight = gzip.decompress((dest/'flight.json.gz').read_bytes())
    check(hashlib.sha256(raw_flight).hexdigest()==report['flightSha256'], 'Flight hash')
    model = json.loads(raw_flight)
    check(model['report']==report['flight'] and report['flight']['mapRevision']==report['after']['mapRevision'],
          'Mismatched publication for ornament')
    samples = model['frames']
    check(len(samples)==171 and [f['ms'] for f in samples if f['stage']=='flight']==list(range(0,4721,40)),
          'Missing flight sample')
    check(all(f['signedGap']>.415 and f['centreGap']>=.136 and not f['overlapAtStandingTorso']
              for f in samples), 'Changed moving clearance')
    print('Verified both releases, 8 walks, 80 doorway checks, 8 furniture contacts and 58 bot stops.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(required=True,dest='command')
    for phase in ('before','after'):
        cmd = sub.add_parser(phase)
        cmd.add_argument('publication',type=Path)
        cmd.add_argument('work',type=Path)
    cmd = sub.add_parser('seal')
    cmd.add_argument('work',type=Path)
    cmd.add_argument('dest',type=Path)
    sub.add_parser('verify').add_argument('dest',type=Path)
    args = parser.parse_args()
    if args.command=='seal':
        seal(args.work,args.dest)
    elif args.command=='verify':
        verify(args.dest)
    else:
        play(args.command,args.publication.resolve(),args.work.resolve())
