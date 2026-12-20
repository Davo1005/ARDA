"""Replay fixed and irregular Spindle Quay turns in a fresh or existing game build."""
import argparse
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from keelturn_smoke import QA, check, run


def visit_key(visit):
    return tuple(visit[key] for key in ('schedule', 'phase', 'east', 'facing', 'id'))


def verify_bursts(report, baseline):
    if report['intervals'] != baseline['intervals']:
        raise ValueError('The replay must use the reference movement intervals.')
    expected = {visit_key(v): v for v in baseline['trials']}
    if len(expected) != 2048:
        raise ValueError('Expected 2,048 distinct reference visits.')
    checked = 0
    for visit in report['trials']:
        key = visit_key(visit)
        reference = expected.pop(key, None)
        if reference is None:
            raise ValueError(f'Duplicate or unexpected visit {key}')
        if not visit['arrived'] or visit['contacts']:
            raise RuntimeError(f'Failed arrival or wall contact on {key}: {visit["contacts"]}')
        if len(visit['plans']) != 1 or visit['plans'] != reference['plans']:
            raise RuntimeError(f'Changed cell plan on {key}')
        if (visit['tick'], visit['ms']) != (reference['tick'], reference['ms']):
            raise RuntimeError(f'Changed arrival time on {key}')
        if reference['contacts']:
            checked += 1
    if expected or checked != 64:
        raise RuntimeError(f'{len(expected)} missing visits, reproduced {checked} of 64 affected starts')
    print('All 2,048 visits kept their plans and times. No contacts, including the 64 affected starts.')


def replay(publication, folder):
    # Use the original stress loop unchanged. Only its server reference differs.
    project = ElementTree.parse(QA / 'wheeltrack_checks.csproj')
    project.find('.//Compile').set('Include', str(QA / 'keelturn_traces.cs'))
    runner = folder / 'Visitor.csproj'
    project.write(runner, encoding='utf-8')
    run('build', runner, '-c', 'Release', '--artifacts-path', folder / 'build',
        '-o', folder / 'visitor', '-p:GameDir=' + str(publication), '--nologo', '-v:q')
    output = folder / 'stress.json'
    run(folder / 'visitor/BotNavigationChecks.dll', publication, output, 'stress')
    history = QA.parent / 'verification/arda-worlds/keelturn/traces/after-stress.json.gz'
    with gzip.open(history, 'rt', encoding='utf-8') as stream:
        verify_bursts(json.loads(output.read_bytes()), json.load(stream))
    check(publication, folder)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('publication', nargs='?', type=Path, help='Optional published game directory')
    package = parser.parse_args().publication
    scratch = QA.parents[1] / '.local-check'
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix='breakwater-', dir=scratch) as tmp:
        folder = Path(tmp)
        if package is None:
            package = folder / 'game'
            run('publish', QA.parent / 'work/full-game/PrismYard.Server', '-c', 'Release',
                '-o', package, '--nologo', '-v:q')
        replay(package.resolve(strict=True), folder)
