"""Check the Ink Junction deck approach and reflected wall fixtures on one publication."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from keelturn_smoke import QA, run
from typebar_trace import FOCUS, HERE, clearance, driver, load_visit


def key(row):
    return tuple(row[k] for k in ('name', 'fixedYaw', 'hz', 'schedule', 'phase', 'offsetMm'))


def verify(report, mode, count, tape):
    reference = load_visit(HERE / f'before-{mode}.json.gz')
    expected = {key(r): r for r in reference['trials']}
    if len(expected) != count or report['schedules'] != reference['schedules']:
        raise ValueError('Unexpected reference or schedule')
    gaps = []
    steps = 0
    for row in report['trials']:
        case = key(row)
        old = expected.pop(case)
        if not row['arrived'] or row['contacts'] or row['footing']:
            raise RuntimeError(f'Check footing, arrival and contact data for {case}')
        if row['plans'] != old['plans'] or len(row['plans']) != 1 or row['tick'] != old['tick']:
            raise RuntimeError(f'Check cells and arrival time for {case}')
        if any(row['counts'][k] for k in ('wallX', 'wallZ', 'floorX', 'floorZ')):
            raise RuntimeError(f'Clipped motion on {case}')
        if row['name'] == FOCUS and mode == 'rates':
            gap = clearance(row, tape['blocks'][51], tape['radius'])
            gaps.append(min(gap['axisMm'], gap['chordMm']))
        elif row['trajectory'] != old['trajectory']:
            raise RuntimeError(f'Control trajectory changed on {case}')
        steps += row['counts']['steps']
    if expected:
        raise ValueError(f'Missing {len(expected)} visits')
    if mode == 'rates':
        if len(gaps) != 74 or min(gaps) < 6:
            raise RuntimeError('Expected at least 6 mm clearance on all 74 tangent approaches')
        print(f'Minimum clearance {min(gaps):.3f} mm')
    print(f'{mode} passed {count:,} visits and {steps:,} steps.')


def check(package, folder):
    project = ElementTree.parse(QA / 'wheeltrack_checks.csproj')
    item = project.find('.//Compile')
    code = folder / 'Visitor.cs'
    code.write_text(driver().replace('var mode = args[2];', '''var mode = args[2];
if (mode == "trace") await TypebarGeometry.Check(Path.Combine(publication, "wwwroot"));'''), encoding='utf8')
    item.set('Include', str(code) + ';' + str(QA / 'typebar_geometry.cs'))
    build = folder / 'Visitor.csproj'
    project.write(build, encoding='utf-8')
    run('build', build, '-c', 'Release', '--artifacts-path', folder / 'obj', '-o', folder / 'bin',
        '-p:GameDir=' + str(package), '--nologo', '-v:q')

    def replay(mode):
        output = folder / (mode + '.json')
        run(folder / 'bin/BotNavigationChecks.dll', package, output, mode)
        return load_visit(output)

    tape = replay('trace')
    verify(replay('rates'), 'rates', 1184, tape)
    verify(replay('offsets'), 'offsets', 444, tape)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('publication', nargs='?', type=Path, help='Optional published game directory')
    publication = parser.parse_args().publication
    scratch = QA.parents[1] / '.local-check'
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix='typebar-', dir=scratch) as tmp:
        work = Path(tmp)
        if publication is None:
            publication = work / 'game'
            run('publish', QA.parent / 'work/full-game/PrismYard.Server', '-c', 'Release',
                '-o', publication, '--nologo', '-v:q')
        check(publication.resolve(strict=True), work)
