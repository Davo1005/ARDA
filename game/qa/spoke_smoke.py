"""Replay Frostwheel's opposite approaches on the larger set of simulation clocks."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import gzip
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from freewheel_smoke import verify as verify_freewheel
from freewheel_trace import A2, C2, driver, ice
from keelturn_smoke import QA, run

HERE = QA.parent / 'verification/arda-worlds/spoke'
OUT = HERE / 'intervals'
LONG = range(79, 101)
LAST = range(40, 76)


def read(path):
    content = path.read_bytes()
    return json.loads(gzip.decompress(content) if path.suffix == '.gz' else content)


def program():
    code = driver()
    # Preserve the released movement and hash instrumentation, vary only the clocks and gaze.
    for previous, replacement in [
        ('longMs = 90; longMs <= 100', f'longMs = {min(LONG)}; longMs <= {max(LONG)}'),
        ('lastMs = 48; lastMs <= 64', f'lastMs = {min(LAST)}; lastMs <= {max(LAST)}'),
        ('for (int phase = 0; phase < 8; phase++)\n                {\n'
         '                    var trial = Visit(name, team, slot, goal, 0, 3, phase, false);',
         'for (int phase = 0; phase < 8; phase++)\n'
         '                foreach (bool face in new[] { false, true })\n                {\n'
         '                    var trial = Visit(name, team, slot, goal, 0, 3, phase, face);')
    ]:
        if code.count(previous) != 1:
            raise RuntimeError('Freewheel visitor changed at ' + previous)
        code = code.replace(previous, replacement)
    return code


def capture(pub, folder):
    pub = pub.resolve(strict=True)
    folder.mkdir()
    source = folder / 'Visitor.cs'
    source.write_text(program(), encoding='utf-8')
    project = ElementTree.parse(QA / 'wheeltrack_checks.csproj')
    project.find('.//Compile').set('Include', str(source))
    build = folder / 'Visitor.csproj'
    project.write(build, encoding='utf-8')
    run('build', build, '-c', 'Release', '--artifacts-path', folder / 'obj',
        '-p:GameDir=' + str(pub), '-o', folder / 'bin', '--nologo', '-v:q')
    for mode in ('rates', 'stress'):
        result = folder / (mode + '.json')
        run(folder / 'bin/BotNavigationChecks.dll', pub, result, mode, ice.PRIOR)
        data = read(result)
        if mode == 'rates':
            verify_freewheel(data, mode, 4736)
            if data['trials'] != read(HERE / 'traces/after-rates.json.gz')['trials']:
                raise ValueError('Standard Frostwheel trials changed')
        else:
            return data


def key(row):
    trial = row['trial']
    return trial['name'], row['longMs'], row['lastMs'], row['phase'], trial['fixedYaw']


def safe(trial):
    return (trial['arrived'] and trial['miss'] <= .8 and len(trial['plans']) == 1
            and not trial['contacts'] and not trial['footing']
            and all(trial['counts'][k] == 0 for k in ('wallX', 'wallZ', 'floorX', 'floorZ')))


def compare(before, after):
    if before['mapRevision'] != after['mapRevision']:
        raise ValueError('Different Frostwheel maps')
    expected = set(product((C2, A2), LONG, LAST, range(8), (False, True)))
    total = len(expected)
    shifts = Counter()
    bearings = Counter()
    changed = 0
    for old, new in zip(before['trials'], after['trials'], strict=True):
        k = key(old)
        if k != key(new) or k not in expected:
            raise ValueError(f'Missing, duplicated or mismatched clock {k}')
        expected.remove(k)
        a, b = old['trial'], new['trial']
        if not safe(a) or not safe(b) or a['plans'] != b['plans']:
            raise ValueError(f'Changed plan, missed goal, contact or fall at {k}')
        if k[0] == C2 and a != b:
            raise ValueError(f'C2 changed at {k}')
        delta = b['elapsedMs'] - a['elapsedMs']
        shifts[delta] += 1
        changed += a != b
        if delta < 0:
            bearings['fixed' if k[-1] else 'follow'] += 1
        if k == (A2, 99, 54, 0, False) and (a['elapsedMs'], b['elapsedMs']) != (11271, 11169):
            raise ValueError('Frostwheel A2 99/54')
    if expected or max(shifts) > 0:
        raise ValueError(f'Missing {len(expected)} trials, largest change {max(shifts)} ms')
    return dict(builds=[before['server'], after['server']], mapRevision=after['mapRevision'],
                longMs=[min(LONG), max(LONG)], lastMs=[min(LAST), max(LAST)], visits=total,
                identical=total-changed, c2Unchanged=total//2, earlier=total-shifts[0],
                earlierByHeading=dict(bearings), same=shifts[0], later=0,
                differencesMs={str(k): v for k, v in sorted(shifts.items())})


def report(before, after):
    summary = compare(before, after)
    check_overlap(before, after)
    OUT.mkdir(exist_ok=True)
    for name, data in [('before', before), ('after', after)]:
        content = json.dumps(data, separators=(',', ':')).encode()
        (OUT / f'{name}.json.gz').write_bytes(gzip.compress(content, compresslevel=6, mtime=0))
    (OUT / 'comparison.json').write_bytes((json.dumps(summary, indent=2)+'\n').encode())


def check_overlap(before, after):
    for tag, result in [('before', before), ('after', after)]:
        narrow = read(HERE / 'traces' / f'{tag}-stress.json.gz')
        common = [r for r in result['trials'] if not r['trial']['fixedYaw']
                  and 90 <= r['longMs'] <= 100 and 48 <= r['lastMs'] <= 64]
        if len(common) != 2992 or dict(result, trials=common) != narrow:
            raise ValueError(f'Original clock replay differs for {tag}')


def verify():
    before, after = (read(OUT / f'{tag}.json.gz') for tag in ('before', 'after'))
    summary = compare(before, after)
    if read(OUT / 'comparison.json') != summary:
        raise ValueError('Extended interval results changed')
    check_overlap(before, after)
    print('Verified both teams, both headings, all eight phases and the 2,992 shared visits.')
    print(summary)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('package', type=Path, nargs='?', help='Published game, defaults to a fresh build')
    cli.add_argument('--before', type=Path, help='Regenerate the comparison with this earlier publication')
    cli.add_argument('--verify', action='store_true', help='Check only the saved evidence')
    args = cli.parse_args()
    if args.verify:
        if args.package or args.before:
            cli.error('--verify takes no publications')
        verify()
    else:
        scratch = QA.parents[1] / '.local-check'
        scratch.mkdir(exist_ok=True)
        with TemporaryDirectory(prefix='spoke-', dir=scratch) as tmp:
            work = Path(tmp)
            package = args.package
            if package is None:
                package = work / 'game'
                run('publish', QA.parent / 'work/full-game/PrismYard.Server', '-c', 'Release',
                    '-o', package, '--nologo', '-v:q')
            if args.before:
                with ThreadPoolExecutor(max_workers=2) as pool:
                    old = pool.submit(capture, args.before, work / 'before')
                    new = pool.submit(capture, package, work / 'after')
                    report(old.result(), new.result())
                verify()
            else:
                result = capture(package, work / 'after')
                report_data = compare(read(OUT / 'before.json.gz'), result)
                if result['trials'] != read(OUT / 'after.json.gz')['trials']:
                    raise ValueError('Candidate no longer matches the recorded trajectories')
                print('Frostwheel', report_data['visits'], 'clock variations passed.')
