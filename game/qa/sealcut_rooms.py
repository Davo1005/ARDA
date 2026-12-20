"""Cross the two published assemblies and Coil Market trees at fixed Classic room clocks."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import itertools
import json
from pathlib import Path
import subprocess

from reedwax_rooms import NATIVE, PHASES, QA, STEPS as ORIGINAL, build, digest


REGRESSION = QA.parent / 'verification/arda-worlds/sealcut/checks/regression.json'
ART = 'assets/worlds/tokyo/shelter.js'
# One diagnostic case selected from a 128-pattern Reedwax-only search for two device users.
STEPS = ORIGINAL + [[48, 49, 44, 43, 49, 43, 52, 43, 47]]
NATIVE = NATIVE.replace('gyumri', 'tokyo').replace('thread-sign.js', 'shelter.js')
NATIVE = NATIVE.replace('coalclay-qa', 'coil-qa').replace('gun-game', 'classic')
NATIVE = NATIVE.replace(
    'var id = state.GetProperty("gunGame").GetProperty("winnerId").GetString();\n'
    '                winner = Seat(ids[id!]);',
    'winner = state.GetProperty("winner").GetString();')
assert 'gunGame' not in NATIVE and 'mode: "classic"' in NATIVE


def compare(publications, scratch, record):
    scratch.mkdir(parents=True, exist_ok=True)
    server = record['assemblies']
    revisions = dict(zip(PHASES, record['stations']['revisions']['tokyo'], strict=True))
    scripts = dict(zip(PHASES, record['client']['changed'][ART], strict=True))
    source = scratch / 'rooms.cs'
    source.write_text(NATIVE, encoding='utf8', newline='\n')
    intervals = scratch / 'steps.json'
    intervals.write_text(json.dumps(STEPS), encoding='utf8')

    def compile_server(key):
        pub = publications[key]
        assert sha256((pub / 'PrismYard.Server.dll').read_bytes()).hexdigest() == server[key]
        return build(scratch / key, pub, [source])

    def run(pair):
        binary, web = pair
        output = scratch / f'{binary}-{web}.json'
        subprocess.run(['dotnet', compiled[binary], publications[web], intervals, output], check=True)
        rows = json.loads(output.read_bytes())
        assert rows.pop('server') == server[binary]
        assert rows.pop('mapRevision') == revisions[web] and rows.pop('sign') == scripts[web]
        assert [r['steps'] for r in rows['tests']] == STEPS
        return rows

    with ThreadPoolExecutor(max_workers=4) as workers:
        compiled = dict(zip(PHASES, workers.map(compile_server, PHASES), strict=True))
        pairs = list(itertools.product(PHASES, repeat=2))
        datasets = list(workers.map(run, pairs))

    # Includes every end-of-tick tape, winner, hit time and shooter / target pair.
    source_rows = datasets[0]
    assert all(rows == source_rows for rows in datasets)
    live = {tag: [row for row in record['coil']['encounters'][tag] if row['mode'] == 'classic']
            for tag in PHASES}
    compact = []
    for test in source_rows['tests']:
        assert test['playing'] > 0 and test['ticks'] > 0 and test['users'] > 0
        assert len(test['events']) == test['botHits'] + test['hostHits']
        compact.append([test[k] for k in ('steps', 'playing', 'botHits', 'hostHits', 'users',
                                          'firstImpact', 'finished', 'winner')])
    return dict(
        reference=sha256(REGRESSION.read_bytes()).hexdigest(), server=server, sign=scripts,
        revisions=revisions, map=source_rows['map'], layout=source_rows['layout'],
        live=live, windows=len(datasets)*len(STEPS),
        crosses=[dict(server=binary, web=web, replaySha256=digest(data))
                 for (binary, web), data in zip(pairs, datasets, strict=True)],
        fields=['repeatingIntervalsMs', 'playingSnapshots', 'botHits', 'hostHits', 'deviceUsers',
                'firstBotImpactMs', 'finishMs', 'winningTeam'],
        schedules=compact,
        method=('The native Classic room had one stationary Cyan host and three bots. '
                'GameRoom.Tick ran at zero and at the listed intervals until victory or 90 seconds. '
                'The two published assemblies each ran in separate processes against each content tree. '
                'The hashes cover all four players at every tick including position, yaw, armour, HP, '
                'active slot, pulse count, spawn sequence and all observed impact times and seat pairs. '
                'Only unique opponent impacts in playing states count, matching EncounterChecks. '
                'The final state identifies the winner. A winning hit seen only there is excluded.'),
        limits=('The earlier live jobs did not record every timer interval. '
                'These repeatable schedules test sensitivity to timing. They cannot recover the exact live clocks.'))


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (*PHASES, 'scratch'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    root = args.scratch.resolve()
    publications = {tag: getattr(args, tag).resolve() for tag in PHASES}
    report = compare(publications, root, json.loads(REGRESSION.read_bytes()))
    (root / 'rooms.json').write_text(json.dumps(report, allow_nan=False, separators=(',', ':')) + '\n',
                                     encoding='utf8', newline='\n')
    print('Matched', report['windows'], 'rooms across four combinations')
    print('Impacts to bots and host by clock', [(r[0], r[2:4]) for r in report['schedules']])


if __name__ == '__main__':
    main()
