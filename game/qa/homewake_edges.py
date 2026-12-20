"""Reproduce the 1 mm Saffron locker intervals with 60 Hz room movement."""
import argparse
import gzip
import hashlib
import json
import subprocess
from collections import Counter
from itertools import groupby
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BOOK = ROOT/'game/verification/arda-worlds/bookcloth'
FILES = ('native.json', 'static.json', 'geometry.json', 'poses.json', 'extra-poses.json')


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def play(phase, publication, work):
    out = work/phase
    out.mkdir(parents=True, exist_ok=True)
    for i, (project, dest) in enumerate((('fernspring_edges.csproj', out/'static.json'),
                                         ('homewake_edges.csproj', out))):
        binary = work/f'bin{i}-{phase}'
        subprocess.run(['dotnet', 'build', str(HERE/project), '-c', 'Release',
                        '--artifacts-path', str(work/f'obj{i}-{phase}'), '-o', str(binary),
                        f'-p:GameDir={publication}', '-v:q'], cwd=ROOT, check=True)
        subprocess.run(['dotnet', str(binary/'BotNavigationChecks.dll'), str(publication), str(dest)],
                       cwd=ROOT, check=True)
    subprocess.run(['node', str(HERE/'homewake_edges.mjs'), str(publication), str(out)],
                   cwd=ROOT, check=True)
    inspect({name: json.loads((out/name).read_bytes()) for name in FILES})


def ranges(samples):
    """Inclusive millimetres."""
    result = []
    for _, rows in groupby(enumerate(sorted(samples)), key=lambda pair: pair[0]-pair[1]):
        values = [mm for _, mm in rows]
        result.append([values[0], values[-1]])
    return result


def summary(lanes):
    samples = [shot for group in lanes.values() for shot in group.values()]
    return dict(samples=len(samples), clear=sum(s['pulse'] for s in samples),
                blockedBy=dict(Counter(str(s['block']) for s in samples if not s['pulse'])),
                unmarkedBy=dict(Counter(str(s['block']) for s in samples if not s['pulse'] and not s['mesh'])),
                fullRoom=dict(Counter(s['victim'] or 'none' for s in samples)),
                withoutA5=dict(Counter(s['withoutA5'] or 'none' for s in samples)))


def inspect(data):
    native, fixed, geometry, cameras, extra = [data[name] for name in FILES]
    lines = json.loads((BOOK/'intervals.json').read_bytes())['worlds']['saffron-tideworks']['lanes']
    control = json.loads(gzip.decompress((BOOK/'saffron/native/after-saffron-readability.json.gz').read_bytes()))
    for group in (fixed, cameras, extra):
        check(group['revision'] == native['mapRevision'], 'Mismatched publication')
    for key, pose in control['poses'].items():
        check(cameras['poses'][key] == pose, 'Original pose changed at '+key)
        check(all(cameras['labels'][key][k] == v for k, v in control['labels'][key].items()), key)
    check(len(control['poses']) == 230, 'Incomplete original control')
    check(len(native['tracks']) == 100 and native['accepted'] == 44040, 'Missing native room commands')
    check(len(fixed['trials']) == len(geometry['fixed']) == 113, 'Static count')
    for row in fixed['trials']:
        check(bool(row['actualRecipient']) == (not geometry['fixed'][row['id']]), row['id'])
    c8 = [row for row in fixed['trials'] if row['id'].startswith('c8>a7/')]
    check(len(c8) == 34 and all(s['actualRecipient'] == 'a7' for s in c8), 'C8 damage')
    lanes = {}
    for track in native['tracks']:
        for frame in track['frames']:
            mm = frame['offsetMm']
            if mm is None:
                check(not frame['shots'], 'Shots in pre-roll')
                continue
            check(mm == (frame['tick']-11)*50+track['phase'], 'Offset outside the signed walk')
            for lane, shot in frame['shots'].items():
                key = f'{lane}/{mm}'
                group = lanes.setdefault(lane, {})
                check(mm not in group, 'Duplicate '+key)
                mesh = geometry['hits'][key]
                check(not (mesh and shot['pulse']), 'Opaque hit before direct opening '+key)
                check((shot['stop'] is None) == (shot['block'] is None) == shot['pulse'], key)
                group[mm] = dict(shot, mesh=mesh)
    check(len(lanes) == 20 and len(geometry['hits']) == 22020, 'Aim count')
    windows = {}
    prior_forward, prior_reverse = {}, {}
    for lane, shots in sorted(lanes.items()):
        check(sorted(shots) == list(range(-550, 551)), 'Partial sweep '+lane)
        def where(test):
            return ranges(mm for mm, s in shots.items() if test(s))
        windows[lane] = row = dict(
            direct=where(lambda s: s['pulse']),
            blockedWithoutTriangle=where(lambda s: not s['pulse'] and not s['mesh']),
            damage={seat: where(lambda s: s['victim'] == seat)
                    for seat in sorted(set(x['victim'] for x in shots.values())-{None})},
            damageWithoutA5={seat: where(lambda s: s['withoutA5'] == seat)
                             for seat in sorted(set(x['withoutA5'] for x in shots.values())-{None})})
        if lane not in lines:
            continue
        check(row['direct'] == lines[lane]['open'], 'Bookcloth opening '+lane)
        check(row['blockedWithoutTriangle'] == lines[lane]['remaining'], 'Changed gaps '+lane)
        check(all(s['victim'] == s['withoutA5'] == ('c5' if s['pulse'] else None)
                  for s in shots.values()), 'Forward interception '+lane)
        reverse = lane.replace('a7>c5', 'c5>a7').replace('/CS/', '/SC/')
        residual = [mm for lo, hi in lines[lane]['remaining'] for mm in range(lo, hi+1)]
        prior_forward[lane] = {mm: shots[mm] for mm in residual}
        prior_reverse[reverse] = {mm: lanes[reverse][mm] for mm in residual}
    for pack, n in ((cameras, 1284), (extra, 190)):
        check(len(pack['poses']) == n and set(pack['labels']) == set(pack['poses']), 'Camera set')
        for key, label in pack['labels'].items():
            lane, mm = key.rsplit('/', 1)
            shot = lanes[lane][int(mm)]
            pose = pack['poses'][key]
            check(pose['camera']['yaw'] == shot['yaw'] and len(pose['actors']) == 15, 'Angle '+key)
            check(all(label[field] == shot[field] for field in ('pulse','victim','withoutA5','block')), key)
            if pack is extra:
                check(lane.startswith('c5>') and not shot['mesh'] and not shot['pulse'], key)
    forward = summary({lane: lanes[lane] for lane in lines})
    reverse = summary({lane: shots for lane, shots in lanes.items() if lane not in lines})
    check(forward['unmarkedBy'] == {'19': 186, '20': 188}, 'Forward coverage')
    check(reverse['unmarkedBy'] == {'20': 190}, 'Reverse coverage')
    check(reverse['fullRoom'] == {'a3': 768, 'a5': 1758, 'none': 8484}, 'Reverse damage')
    check(reverse['withoutA5'] == {'a3': 768, 'a7': 1758, 'none': 8484}, 'A5 control')
    return dict(triangles=geometry['triangles'], movingCommands=native['accepted'],
                staticCommands=len(fixed['trials']), c8Hits=len(c8), c8Damage=sum(r['damage'] for r in c8),
                bookclothPoses=230, forward=forward, reverse=reverse,
                originalResidual=dict(forward=summary(prior_forward), reverse=summary(prior_reverse)),
                inclusiveMm=windows)


def seal(work, dest):
    records = {}
    for phase in ('before', 'after'):
        raw = {name: (work/phase/name).read_bytes() for name in FILES}
        data = {name: json.loads(content) for name, content in raw.items()}
        measured = inspect(data)
        native = data['native.json']
        records[phase] = dict(mapRevision=native['mapRevision'], serverSha256=native['serverSha256'],
                              files={name: sha(body) for name, body in raw.items()})
        # Compare every stored sample, including native stop distances and the first rendered face.
        for name, contents in data.items():
            if name == 'native.json':
                del contents['serverSha256'], contents['mapRevision']
            elif name != 'geometry.json':
                del contents['revision']
        if phase == 'before':
            reference = data
        else:
            check(reference == data, 'Before and after have different controls')
    dest.mkdir(parents=True, exist_ok=True)
    records['sameBeyondReleaseIds'] = True
    records['measurements'] = measured
    for name, body in raw.items():
        (dest/(name+'.gz')).write_bytes(gzip.compress(body, mtime=0))
    (dest/'comparison.json').write_text(json.dumps(records, indent=2)+'\n', encoding='utf-8', newline='\n')
    verify(dest)


def verify(dest):
    report = json.loads((dest/'comparison.json').read_bytes())
    raw = {name: gzip.decompress((dest/(name+'.gz')).read_bytes()) for name in FILES}
    for phase in ('before','after'):
        # Field equality allowed sharing a single archive. Recover each publication's
        # original byte stream and independently check both recorded digests.
        for name, body in raw.items():
            for field in ('mapRevision','serverSha256'):
                body = body.replace(report['after'][field].encode(), report[phase][field].encode())
            check(sha(body) == report[phase]['files'][name], phase+' hash '+name)
    measured = inspect({name:json.loads(body) for name,body in raw.items()})
    check(report['sameBeyondReleaseIds'] and measured == report['measurements'], 'Archive mismatch')
    print('Both publications verified:', measured['movingCommands'], 'moving attempts,',
          measured['staticCommands'], 'stationary attempts,', measured['c8Hits'], 'C8 hits each.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(required=True, dest='command')
    for phase in ('before', 'after'):
        cmd = sub.add_parser(phase)
        cmd.add_argument('publication', type=Path)
        cmd.add_argument('work', type=Path)
    cmd = sub.add_parser('seal')
    cmd.add_argument('work', type=Path)
    cmd.add_argument('dest', type=Path)
    sub.add_parser('verify').add_argument('dest', type=Path)
    args = parser.parse_args()
    if args.command == 'verify':
        verify(args.dest)
    elif args.command == 'seal':
        seal(args.work, args.dest)
    else:
        play(args.command, args.publication.resolve(), args.work.resolve())
