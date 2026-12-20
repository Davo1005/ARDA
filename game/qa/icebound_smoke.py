"""Test the Frostwheel approaches on one published server without a browser."""
import argparse
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from keelturn_smoke import QA, run

ARCHIVE = QA.parent / 'verification/arda-worlds'
TRACE = ARCHIVE / 'icebound/traces'
PRIOR = ARCHIVE / 'keelturn/checks/regression.json'


def key(row):
    return tuple(row[k] for k in ('name', 'fixedYaw', 'hz', 'schedule', 'phase'))


def verify(report):
    with gzip.open(TRACE / 'before-rates.json.gz', 'rt', encoding='utf8') as source:
        before = json.load(source)
    if any(report[field] != before[field] for field in ('rates', 'schedules')):
        raise ValueError('The reference and current movement intervals differ.')
    expected = {key(row): row for row in before['trials']}
    if len(expected) != 4736:
        raise ValueError('Expected all 4,736 distinct reference visits.')
    steps = 0
    for visit in report['trials']:
        case = key(visit)
        reference = expected.pop(case, None)
        if reference is None:
            raise RuntimeError(f'Unexpected or repeated visit {case}')
        if not visit['arrived'] or visit['contacts'] or visit['footing']:
            raise RuntimeError(f'Check arrival, contacts or support on {case}')
        if len(visit['plans']) != 1 or visit['plans'] != reference['plans']:
            raise RuntimeError(f'The planned cells changed on {case}')
        counts = visit['counts']
        if any(counts[k] for k in ('wallX', 'wallZ', 'floorX', 'floorZ')):
            raise RuntimeError(f'Movement was clipped on {case}: {counts}')
        if visit['hz'] == 60 and visit['tick'] > reference['tick'] + 3:
            raise RuntimeError(f'Arrival exceeded the three-step allowance on {case}')
        steps += counts['steps']
    if expected:
        raise RuntimeError(f'Missing {len(expected)} visits')
    print(f'Frostwheel passed 4,736 visits and {steps:,} steps with no wall or floor clips.')


def check(package, folder):
    project = ElementTree.parse(QA / 'wheeltrack_checks.csproj')
    project.find('.//Compile').set('Include', str(QA / 'icebound_trace.cs'))
    driver = folder / 'Visitor.csproj'
    project.write(driver, encoding='utf-8')
    run('build', driver, '-c', 'Release', '--artifacts-path', folder / 'obj', '-o', folder / 'bin',
        '-p:GameDir=' + str(package), '--nologo', '-v:q')
    output = folder / 'rates.json'
    run(folder / 'bin/BotNavigationChecks.dll', package, output, 'rates', PRIOR)
    verify(json.loads(output.read_bytes()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('publication', nargs='?', type=Path, help='Optional published game directory')
    publication = parser.parse_args().publication
    scratch = QA.parents[1] / '.local-check'
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix='icebound-', dir=scratch) as tmp:
        work = Path(tmp)
        if publication is None:
            publication = work / 'game'
            run('publish', QA.parent / 'work/full-game/PrismYard.Server', '-c', 'Release',
                '-o', publication, '--nologo', '-v:q')
        check(publication.resolve(strict=True), work)
