"""Check a single published build for tight-turn regressions, without a browser or a running game."""
import argparse
import gzip
import itertools
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

QA = Path(__file__).resolve().parent
LOFTS = ('sailmakers-loft', 'harbour-sail-repair-loft')
RATES = (20, 30, 40, 50, 60)


def run(*command):
    subprocess.run(['dotnet', *command], check=True)


def check(package, work):
    def replay(runner, *args):
        run('build', QA / (runner + '.csproj'), '-c', 'Release', '--artifacts-path', work / (runner + '-obj'),
            '-p:GameDir=' + str(package), '-o', work / runner, '--nologo', '-v:q')
        run(work / runner / 'BotNavigationChecks.dll', package, *args)

    data = work / 'visits.json'
    replay('tideguard_checks', data)
    rows = json.loads(data.read_bytes())['runs']
    expected = set(itertools.product(RATES, ('cyan', 'amber'), range(8), LOFTS))
    for row in rows:
        key = tuple(row[k] for k in ('hz', 'team', 'slot', 'target'))
        if key not in expected or row['plans'] != 1 or row['contacts']:
            raise RuntimeError(f"Loft turn failed for {key}, plans {row['plans']}, contacts {row['contacts']}")
        expected.remove(key)
    if expected:
        raise RuntimeError(f"Missing visits {expected}")

    replay('keelturn_turns', work, 'after')
    for turn, seat in [('station','c2'), ('spawn','a6')]:
        with gzip.open(work / (turn + '-after.json.gz'), 'rt', encoding='utf-8') as stream:
            trace = json.load(stream)['traces'][seat]
        if trace['frames'][-1]['contacts'] or len(trace['plans']) != 1:
            raise RuntimeError(f"Check the {turn} turn for {seat}")
    print('160 loft arrivals and two street turns, one plan and zero contacts per visit.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package',type=Path,nargs='?',help='Published game directory. Defaults to a fresh build.')
    package = parser.parse_args().package
    scratch = QA.parents[1] / '.local-check'
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix='keelturn-',dir=scratch) as folder:
        work = Path(folder)
        if package is None:
            package = work / 'game'
            run('publish', QA.parent / 'work/full-game/PrismYard.Server', '-c', 'Release', '-o', package,
                '--nologo', '-v:q')
        check(package.resolve(strict=True),work)
