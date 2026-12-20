"""Replay both Frostwheel approaches against a published game, without a browser."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from freewheel_trace import A2, C2, HERE, driver, ice, load_visit
from keelturn_smoke import QA, run


def key(row):
    if 'trial' in row:
        return row['trial']['name'], row['longMs'], row['lastMs'], row['phase']
    return ice.identity(row)


def verify(report, mode, count):
    reference = load_visit(HERE / f'before-{mode}.json.gz')
    expected = {key(r): r for r in reference['trials']}
    if len(expected) != count or len(report['trials']) != count:
        raise ValueError('Incomplete trial set')
    if mode == 'rates' and any(report[k] != reference[k] for k in ('rates', 'schedules')):
        raise ValueError('Unexpected step times')
    goals = {C2: 13803, A2: 11004}
    earlier = later = 0
    worst = 0
    for row in report['trials']:
        case = key(row)
        old = expected.pop(case)
        t, before = row.get('trial', row), old.get('trial', old)
        if not t['arrived'] or t['miss'] > .8 or t['contacts'] or t['footing']:
            raise RuntimeError(f'Arrival or contact error on {case}')
        if any(t['counts'][k] for k in ('wallX', 'wallZ', 'floorX', 'floorZ')):
            raise RuntimeError(f'Clipped movement on {case}')
        if t['plans'] != before['plans'] or len(t['plans']) != 1:
            raise RuntimeError(f'Changed cell plan on {case}')
        delta = t['elapsedMs'] - before['elapsedMs']
        earlier += delta < 0
        later += delta > 0
        worst = max(worst, delta)
        if mode == 'rates':
            if delta > 0 or (t['hz'] and delta != 0):
                raise RuntimeError(f'Unexpected arrival time on {case}')
            if case[1:] == (False, 0, 3, 0) and t['name'] in goals:
                if t['elapsedMs'] > goals.pop(t['name']):
                    raise RuntimeError(f'Late ledge turn on {case}')
    if expected or (mode == 'rates' and goals):
        raise ValueError('Missing visits or ledge turns')
    if mode == 'stress' and (later > 32 or worst > 102):
        raise RuntimeError(f'Sensitivity regression on {later} visits, up to {worst} ms')
    print(f'{mode} passed {count:,} visits. {earlier} earlier, {later} later, max delay {worst} ms.')


def check(package, folder):
    project = ElementTree.parse(QA / 'wheeltrack_checks.csproj')
    code = folder / 'Visitor.cs'
    code.write_text(driver(), encoding='utf-8')
    project.find('.//Compile').set('Include', str(code))
    build = folder / 'Visitor.csproj'
    project.write(build, encoding='utf-8')
    run('build', build, '-c', 'Release', '--artifacts-path', folder / 'obj', '-o', folder / 'bin',
        '-p:GameDir=' + str(package), '--nologo', '-v:q')
    for mode, count in (('rates', 4736), ('stress', 2992)):
        output = folder / (mode + '.json')
        run(folder / 'bin/BotNavigationChecks.dll', package, output, mode, ice.PRIOR)
        verify(load_visit(output), mode, count)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('publication', nargs='?', type=Path, help='Optional published game directory')
    publication = parser.parse_args().publication
    scratch = QA.parents[1] / '.local-check'
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix='freewheel-', dir=scratch) as tmp:
        work = Path(tmp)
        if publication is None:
            publication = work / 'game'
            run('publish', QA.parent / 'work/full-game/PrismYard.Server', '-c', 'Release',
                '-o', publication, '--nologo', '-v:q')
        check(publication.resolve(strict=True), work)
