"""Check both Spindle Quay lofts on a fresh build, a publication or the archived interval sweep."""
import argparse
from collections import Counter
import gzip
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from caprail_trace import HERE, REFERENCE, check, gz, harness
from keelturn_smoke import QA, run

SWEEP = HERE.parent / 'sweep'
STEPS = (16, 36, 50, 70, 71, 80, 90, 99, 100, 17, 33, 75, 82, 86, 94, 97)
CLOCKS = [[3, ms, 36, 100, 5, 43, 2, 56] for ms in STEPS]


def replay(package, folder, tag):
    package = package.resolve(strict=True)
    folder.mkdir()
    project = folder / 'Visitor.csproj'
    spec = (QA / 'wheeltrack_checks.csproj').read_text()
    project.write_text(spec.replace('wheeltrack_checks.cs', 'Visitor.cs'))
    source = harness()
    anchor = 'intervals=[[3,90,36,100,5,43,2,56]];'
    check(source.count(anchor) == 1 and source.count('"all90"') == 2, 'Visitor clock driver changed')
    source = source.replace(anchor, 'intervals=' + json.dumps(CLOCKS) + ';').replace('"all90"', '"sweep"')
    (folder / 'Visitor.cs').write_text(source, encoding='utf8')
    run('build', project, '-c', 'Release', '--artifacts-path', folder / 'obj',
        '-o', folder / 'bin', '-p:GameDir=' + str(package), '--nologo', '-v:q')
    clock = folder / 'bluewake.json'
    clock.write_bytes(gzip.decompress((REFERENCE / 'before-stress.json.gz').read_bytes()))
    for mode in ('stress', 'vary', 'sweep'):
        output = folder / (mode + '.json')
        run(folder / 'bin/BotNavigationChecks.dll', package, output, mode, *([clock] if mode == 'vary' else []))
        data = json.loads(output.read_bytes())
        if mode == 'sweep':
            return data
        # Compare every visit including the single-step substitutions, regardless of DLL build ID.
        reference = gz(HERE / f'{tag}-{mode}.json.gz')
        for key in data.keys() | reference.keys():
            if key != 'server':
                check(data[key] == reference[key], f'{tag} {mode} mismatch in {key}')
        print(tag, mode, 'matched', flush=True)


def compare(before, after):
    seats = [f'{team}{i}' for team in 'ca' for i in range(1, 9)]
    expected = set(product(range(len(CLOCKS)), range(8), (False, True), (False, True), seats))
    check(before['intervals'] == after['intervals'] == CLOCKS, 'Step table changed')
    check(before['mapRevision'] == after['mapRevision'], 'Map revisions differ')
    walls = Counter()
    saved = unaffected = 0
    deltas = []
    for old, new in zip(before['trials'], after['trials'], strict=True):
        key = tuple(old[k] for k in ('schedule', 'phase', 'east', 'facing', 'id'))
        check(key in expected and key == tuple(new[k] for k in ('schedule', 'phase', 'east', 'facing', 'id')),
              f'Missing, duplicate or reordered run {key}')
        expected.remove(key)
        check(old['plans'] == new['plans'] and len(new['plans']) == 1, f'Plan changed {key}')
        check(old['arrived'] and new['arrived'] and not new['contacts'] and new['miss'] < .32
              and new['maxDead'] <= 56, f'Visit failed {key}')
        if not new['east'] or STEPS[key[0]] == 71:
            check(old == new, f'Control changed {key}')
        delta = new['ms'] - old['ms']
        if old['contacts']:
            saved += 1
            walls.update(str(b) for c in old['contacts'] for b in c['blocks'])
        else:
            check(delta == 0, f'Clean arrival changed {key}')
            unaffected += int(old == new)
        deltas.append(dict(step=STEPS[key[0]], phase=key[1], east=key[2], facing=key[3], seat=key[4],
                           before=old['ms'], after=new['ms'], change=delta))
    check(not expected and saved == 3140 and sum(walls.values()) == 5536, 'Incomplete baseline')
    changes = [d['change'] for d in deltas]
    check(max(changes) <= 645, 'Arrival delay increased')
    return dict(builds=[before['server'], after['server']], mapRevision=after['mapRevision'],
                intervals=CLOCKS, visits=len(changes), wallsBefore=dict(sorted(walls.items())),
                affectedBefore=saved, contactsAfter=0, identicalCleanVisits=unaffected,
                cleanClocksPreserved=len(changes)-saved, earlier=sum(t < 0 for t in changes),
                same=changes.count(0), later=sum(t > 0 for t in changes),
                mostDelayedMs=deltas[changes.index(max(changes))], mostGainedMs=deltas[changes.index(min(changes))])


def archive(data, path):
    path.write_bytes(gzip.compress(json.dumps(data, separators=(',', ':')).encode(), compresslevel=6, mtime=0))


def verify():
    data = [gz(SWEEP / f'{name}.json.gz') for name in ('before', 'after')]
    summary = compare(*data)
    check(summary == json.loads((SWEEP / 'comparison.json').read_bytes()), 'Sweep summary changed')
    for tag, source in zip(('before', 'after'), data):
        control = gz(HERE / f'{tag}-all90.json.gz')
        matching = [dict(row, schedule=0) for row in source['trials'] if STEPS[row['schedule']] == 90]
        check(control['server'] == source['server'] and matching == control['trials'], '90 ms overlap')
    print('Verified 8,192 pairs, 3,140 visits cleared, 5,536 contacts removed. Slowest change',
          summary['mostDelayedMs'])


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('package', type=Path, nargs='?', help='Published game directory, defaults to a fresh build')
    cli.add_argument('--before', type=Path, help='Rebuild the archive with this earlier publication and package')
    cli.add_argument('--verify', action='store_true', help='Check archived evidence only')
    args = cli.parse_args()
    if args.verify:
        if args.package or args.before:
            cli.error('--verify takes no publications')
        verify()
    else:
        scratch = QA.parents[1] / '.local-check'
        scratch.mkdir(exist_ok=True)
        with TemporaryDirectory(prefix='caprail-', dir=scratch) as temp:
            work = Path(temp)
            package = args.package
            if package is None:
                package = work / 'game'
                run('publish', QA.parent / 'work/full-game/PrismYard.Server', '-c', 'Release',
                    '-o', package, '--nologo', '-v:q')
            before = (replay(args.before, work / 'before', 'before') if args.before
                      else gz(SWEEP / 'before.json.gz'))
            after = replay(package, work / 'after', 'after')
            result = compare(before, after)
            if args.before:
                SWEEP.mkdir(exist_ok=True)
                archive(before, SWEEP / 'before.json.gz')
                archive(after, SWEEP / 'after.json.gz')
                (SWEEP / 'comparison.json').write_bytes((json.dumps(result, indent=2) + '\n').encode())
                verify()
            else:
                check(after['trials'] == gz(SWEEP / 'after.json.gz')['trials'], 'Sweep results changed')
            print('2,048 standard, 3,456 varied and 8,192 sweep visits checked. Sets overlap.')
