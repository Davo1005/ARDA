"""Replay the two-way Coalclay walk and its physical limits on a published game."""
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
FILES = ('walk.json','thread.json','probes.json','grazing.json','return.json')
STOPS = ('East foot','Deck','Cold kilns','West foot','Market turn','Gate','Tailor','Mended jar turn',
         'Mended jar','Drying yard','Rack inspection')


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


def inspect(raw, before, after):
    walk, signs, probes, grazing, old = [json.loads(raw[n]) for n in FILES]
    check(old['revision']==walk['mapRevision'] and old['serverSha256']==walk['serverSha256'], 'Wrong game')
    check(len(old['seats'])==32 and all(len(s['doors'])==7 and not s['seen'] and not s['reached']
                                        for s in old['seats']), 'Door or spawn change')
    check(len(old['bots'])==2 and all(len(s['legs'])==30 for s in old['bots']), 'Bot circuit')
    check(len(old['trips'])==4 and all(len(v['crossing']['kilnShutters'])==3 for v in old['trips']),
          'Cold kiln deck')
    check(len(walk['tracks'])==len(signs['tracks'])==8 and len(walk['seats'])==4, 'Tracks')
    windows_by_route={}
    samples=0
    for t,s in zip(walk['tracks'],signs['tracks']):
        key='/'.join([t['team'],'low' if t['crouch'] else 'up',t['direction']])
        check(key not in windows_by_route and all(t[k]==s[k] for k in ('team','crouch','direction')), key)
        f=t['frames']
        check(len(f)==len(s['frames']) and t['bumps']==0, key+' collision')
        samples+=len(f)
        order=list(range(11))
        if t['direction']=='back':
            order.reverse()
        check([a['leg'] for a in t['arrivals']]==order[1:] and all(a['error']<=.002 for a in t['arrivals']),
              'Stop order')
        for i,(point,plate) in enumerate(zip(f,s['frames'])):
            check(point['tick']==plate['tick']==i and 0<=point['y']<=1.401, key+' tick')
            if i:
                check(distance(f[i-1],point)<=(.050001 if t['crouch'] else .100001), 'Step')
        windows_by_route[key]=dict(
            feather=windows(f,lambda v:v['clear']), bowl=windows(f,lambda v:v['bowlClear']),
            signs={name:windows(s['frames'],lambda v:v[name]['front'] and v[name]['clear'])
                   for name in ('east','west','eastLow','eastHigh','westLow','westHigh')})
    bot_trials={}
    for outside in (False, True):
        trials=[q for q in probes['bots'] if q['outside']==outside]
        bumps=sum(q['bumps'] for q in trials)
        check(len(trials)==42 and bumps==(0 if outside else 4) and
              all(v['error']<.3 and v['plans']==1+v['bumps'] for v in trials), 'Bot recovery')
        bot_trials['control' if outside else 'signed']=dict(goals=len(trials),retries=bumps,
                                                           ticks=sum(q['ticks'] for q in trials))
    shots=grazing+probes['shots']
    check(len(shots)==88 and sum(q['clear'] for q in shots)==44, 'Room coverage')
    check(len(probes['limits'])==4 and all(abs(v['edge']['x']+25.55)<.0001 and
          abs(v['step']-.25)<.003 and v['bumps']==1 for v in probes['limits']), 'Boundary')
    orig,final=json.loads(before),json.loads(after)
    check(orig['bounds'] is None and final['bounds']==[1.29,2.33], 'Placement')
    check(orig['shots']==[dict(s,lowered=None) for s in final['shots']], 'Changed triangle')
    check(len(final['shots'])==len(shots), 'Missing shots')
    misses=[]
    for i,(ray,trial) in enumerate(zip(final['shots'],shots)):
        check(ray['clear']==trial['clear']==trial['visible']==bool(trial['victim']), 'Shot')
        if ray['clear']:
            check(ray['current'] is None, 'New intersection')
        elif ray['current'] is None:
            misses.append(i)
    check(len(misses)==2 and all(shots[i]['index']==47 and shots[i]['z']==-24.74 for i in misses),
          'Unexpected missing contact')
    check(all(sum(r['clear'] for r in t['fan'])==936 for t in [orig,final]), 'Grazing control')
    return dict(samplesPerTarget=samples, ticks=samples-8, sideBySideDoors=224, coldShutters=12,
                archivedBotLegs=60, waypointBots=bot_trials, shots=len(shots), clear=44,
                missingStaticContacts=misses, tangentProbes=936,
                lowPrototypeIntersections=sum(t['loweredIntersections'] for t in final['fan']),
                affectedSuccessfulShots=sum(bool(s['clear'] and s['lowered']) for s in final['shots']),
                ticksInclusive=windows_by_route)


def phase_files(path):
    return {name: (path/name).read_bytes() for name in FILES}


def play(phase, game, work):
    output = work/phase
    binary = work/('bin-'+phase)
    subprocess.run(['dotnet','build',str(HERE/'sunplume_routes.csproj'),'-c','Release',
                    '--artifacts-path',str(work/('obj-'+phase)), '-o',str(binary),
                    f'-p:GameDir={game}','-v:q'],cwd=ROOT,check=True)
    subprocess.run(['dotnet',str(binary/'BotNavigationChecks.dll'),str(game),str(output)],cwd=ROOT,check=True)
    subprocess.run(['node',str(HERE/'sunplume_routes.mjs'),str(game),str(output),phase],cwd=ROOT,check=True)


def receipt(raw):
    walk = json.loads(raw['walk.json'])
    return dict(mapRevision=walk['mapRevision'], serverSha256=walk['serverSha256'],
                files={name:hashlib.sha256(body).hexdigest() for name,body in raw.items()})


def baseline_bytes(after, report):
    # Two files record publication identifiers.
    result = dict(after)
    for key in ('mapRevision','serverSha256'):
        for name in ('walk.json','return.json'):
            result[name]=result[name].replace(report['after'][key].encode(),report['before'][key].encode(),1)
    return result


def seal(work, dest):
    before, after = (phase_files(work/phase) for phase in ('before','after'))
    a,b=((work/p/'triangles.json').read_bytes() for p in ('before','after'))
    report = dict(before=receipt(before),after=receipt(after),stops=STOPS,measurements=inspect(after,a,b))
    check(before == baseline_bytes(after,report), 'Changed native route, contact, cover or bot trace')
    dest.mkdir(parents=True,exist_ok=True)
    for phase,body in (('before',a),('after',b)):
        report[phase]['triangles']=hashlib.sha256(body).hexdigest()
        (dest/(phase+'-triangles.json.gz')).write_bytes(gzip.compress(body,mtime=0))
    for name, data in after.items():
        (dest/(name+'.gz')).write_bytes(gzip.compress(data,mtime=0))
    (dest/'comparison.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
    verify(dest)


def verify(dest):
    report = json.loads((dest/'comparison.json').read_bytes())
    raw = {name:gzip.decompress((dest/(name+'.gz')).read_bytes()) for name in FILES}
    pair=[]
    for p in ('before','after'):
        body=gzip.decompress((dest/(p+'-triangles.json.gz')).read_bytes())
        check(hashlib.sha256(body).hexdigest()==report[p].pop('triangles'), 'Triangle hash')
        pair.append(body)
    check(receipt(raw)==report['after'] and receipt(baseline_bytes(raw,report))==report['before'], 'Trace hash')
    check(list(STOPS)==report['stops'] and inspect(raw,*pair)==report['measurements'], 'Evidence mismatch')
    print('Verified both releases, 8 tracks, 88 room shots, 936 near-tangent rays and 84 bot goals.')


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
