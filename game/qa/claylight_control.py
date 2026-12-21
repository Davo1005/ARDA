"""Replay post-entry deck occupancy using an existing publication, entirely offline."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import groupby
import json
import math
from pathlib import Path
import shutil
from statistics import median
import subprocess
from tempfile import TemporaryDirectory


QA = Path(__file__).resolve().parent
GALLERY = QA.parent / 'verification/arda-worlds'
EVIDENCE = GALLERY / 'claylight/control'
CANONICAL = GALLERY / 'amberfold/starts/races.json'
NAMES = ('Rosevault', 'Breakwater', 'Rime Ferry')
STATES = {'C': 'cyanOnly', 'A': 'amberOnly', 'X': 'both', '-': 'neither'}
INTERVALS = 300


def read(path):
    return json.loads(path.read_bytes())


def digest(value):
    return sha256(json.dumps(value, separators=(',', ':'), sort_keys=True).encode()).hexdigest()


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def capture(publication, folder):
    folder.mkdir(exist_ok=True, parents=True)
    build = folder / 'project'
    build.mkdir()
    project = build / 'Presence.csproj'
    # The published server grants the existing BotNavigationChecks test assembly
    # access to movement and zone internals. Its project references the selected DLL.
    shutil.copyfile(QA / 'RosevaultStep/Step.csproj', project)
    shutil.copyfile(QA / 'BotNavigationChecks/OpeningRaces.cs', build / 'OpeningRaces.cs')
    shutil.copyfile(QA / 'claylight_control.cs', build / 'Presence.cs')
    subprocess.run(['dotnet', 'build', project, '-c', 'Release', '--artifacts-path', folder / 'obj',
                    '-o', folder / 'bin', f'-p:GameDir={publication}', '-v:q'], check=True)
    raw = folder / 'traces.json'
    subprocess.run(['dotnet', folder / 'bin/BotNavigationChecks.dll', publication, raw], check=True)
    return read(raw)


def predicted(cyan_tick, amber_tick):
    # A falsifiable control. This would be wrong after a departure or fall.
    gap = min(INTERVALS, abs(cyan_tick - amber_tick))
    first = 'C' if cyan_tick < amber_tick else 'A'
    return first * gap + 'X' * (INTERVALS-gap)


def predict_from_archive(sector):
    cyan, amber = [side['seats'] for side in sector['sides']]
    result = {}
    for left, right in (('A','B'), ('B','A')):
        for c in cyan:
            for a in amber:
                key = f"{left}/{c['slot']}/{a['slot']}"
                result[key] = predicted(c['mark'+left+'DeckTicks'], a['mark'+right+'DeckTicks'])
    return result


def measure(sector, signed):
    original = sector['reference']
    name = sector['name']
    comparable = lambda record: {k: v for k, v in record.items() if k != 'mapRevision'}
    check(comparable(original) == comparable(signed), f'{name} differs from signed openings')
    seats = {side['team']: side['seats'] for side in original['sides']}
    legs = {leg['cyanMark']: leg['contactTicksByStartingSeat'] for leg in original['legs']}
    totals, starts = Counter(), Counter()
    longest = Counter()
    samples = []
    exclusive, contested = [], []
    full_window_late = Counter()
    observations = {}
    with_both = with_flip = with_empty = overlap = overlap_both = overlap_races = 0
    seen = set()
    for row in sector['races']:
        mark = row['mark']
        c, a = row['cyanSeat'], row['amberSeat']
        key = (mark, c, a)
        check(key not in seen and 1 <= c <= 8 and 1 <= a <= 8, key)
        seen.add(key)
        opposite = 'B' if mark == 'A' else 'A'
        ct, at = row['cyanTick'], row['amberTick']
        check(ct == seats['cyan'][c-1]['mark'+mark+'DeckTicks'], key)
        check(at == seats['amber'][a-1]['mark'+opposite+'DeckTicks'], key)
        check(row['contact'] == legs[mark][c-1][a-1], key)
        first = 'C' if ct < at else 'A' if at < ct else 'X'
        starts[first] += 1
        trace = row['trace']
        check(len(trace) == INTERVALS and set(trace) <= STATES.keys() and trace[0] == first, key)
        observations[f'{mark}/{c}/{a}'] = trace
        if trace in ('C'*INTERVALS, 'A'*INTERVALS):
            full_window_late['a'+str(a) if first=='C' else 'c'+str(c)] += 1
        totals.update(trace)
        spans = [(s, len(list(run))) for s, run in groupby(trace)]
        for state, length in spans:
            longest[state] = max(longest[state], length)
        if first != 'X':
            exclusive.append(trace.count(first))
            with_flip += ('A' if first == 'C' else 'C') in trace
        with_both += 'X' in trace
        with_empty += '-' in trace
        contested.append(trace.count('X'))
        overlap += row['overlaps']
        overlap_both += row['bothOverlaps']
        overlap_races += row['overlaps'] > 0
        samples.append((trace.count('C')+trace.count('A'), key, ct, at, spans))
    check(len(seen) == 128 and sum(totals.values()) == 128*INTERVALS, name)
    check([starts[k] for k in 'CAX'] == [original['summary'][k] for k in
          ('cyanFirstEntries', 'amberFirstEntries', 'tiedEntries')], 'First entries changed')
    _, (mark, c, a), ct, at, spans = max(samples, key=lambda r: r[0])
    guess = predict_from_archive(signed)
    return dict(name=name, revision=original['mapRevision'], traceSha256=digest(sector['races']),
                measuredPresenceSha256=digest(observations),
                racesDifferingFromContinuousOccupancy=sum(v != guess[key] for key,v in observations.items()),
                checkedRaces=len(seen), firstEntries=dict(cyan=starts['C'], amber=starts['A'], tie=starts['X']),
                ticks={label: totals[k] for k, label in STATES.items()},
                longestRunTicks={label: longest[k] for k, label in STATES.items()},
                medianExclusiveTicksForFirstEntrant=median(exclusive), medianBothTicks=median(contested),
                racesWithBoth=with_both, racesWithNeither=with_empty, racesWithOtherSideAloneAfterLead=with_flip,
                lateSeatsInFiveSecondSoloLeads=dict(full_window_late),
                racesWithProjectedOverlap=overlap_races, projectedOverlapTicks=overlap,
                projectedOverlapTicksWithBoth=overlap_both,
                mostSoleOccupancy=dict(cyanMark=mark, cyanSeat=c, amberSeat=a, cyanEntryTick=ct, amberEntryTick=at,
                                       intervals=[[STATES[state], n] for state, n in spans]))


def seat_six(tracks, reference):
    result = {}
    check(set(tracks) == {'a6-A','a6-B','c6-A','c6-B'}, 'Missing seat six track')
    for key, rows in tracks.items():
        mark = key[-1]
        signed = reference['sides'][0 if key[0]=='c' else 1]['seats'][5]
        check(rows[-1]['tick'] == signed['mark'+mark+'DeckTicks'] and
              round(rows[-1]['metres'],3) == signed['mark'+mark+'DeckMetres'], 'Isolated replay diverged')
        check(all(p['tick']==i for i,p in enumerate(rows)), 'Missing tick')
        limits = [0] + [next(p['tick'] for p in rows if p['metres']>=d) for d in (4,8,12,16,20)]
        limits += [next(p['tick'] for p in rows if p['y']>0),rows[-1]['tick']]
        check(limits==sorted(set(limits)), 'Route stages changed')
        start, end = limits[1:3]
        steps = list(zip(rows[start:end], rows[start+1:end+1], strict=True))
        result[key] = dict(horizontalMetres=round(rows[-1]['metres'],3),
                           wallEvents=rows[-1]['wallContactSequence']-rows[0]['wallContactSequence'],
                           stageTicks=[b-a for a,b in zip(limits, limits[1:])],
                           firstRiseMetres=round(rows[limits[-2]]['metres'],3),
                           segment4to8=dict(
                               fromXZ=[round(rows[start][k],3) for k in ('x','z')],
                               toXZ=[round(rows[end][k],3) for k in ('x','z')],
                               headingChangesOver45Deg=sum(abs(math.remainder(b['yaw']-a['yaw'], math.tau))
                                                           > math.pi/4 for a,b in steps),
                               ticksAtLeast5Mps=sum((b['metres']-a['metres'])*60>=5 for a,b in steps)))
    return dict(stagesEndAt=['4m','8m','12m','16m','20m','first rise','deck'], tracks=result)


def summarise(raw):
    prior = read(CANONICAL)['candidate']['sectors']
    check(raw['rate'] == 60 and tuple(s['name'] for s in raw['sectors']) == NAMES, 'Incomplete study')
    sectors = [measure(s, old) for s, old in zip(raw['sectors'], prior, strict=True)]
    return dict(serverSha256=raw['server'], tickRate=raw['rate'], intervalsPerRace=INTERVALS,
                totalIntervals=sum(sum(s['ticks'].values()) for s in sectors),
                sectors=sectors, breakwaterSix=seat_six(raw['dock'],prior[1]), scoringBoundary=raw['clock'])


def verify(report):
    signed = read(CANONICAL)['candidate']['sectors']
    check(report['tickRate'] == 60 and report['intervalsPerRace'] == INTERVALS, 'Different clock')
    check(report['totalIntervals'] == 115200, 'Incomplete deck study')
    for row, prior in zip(report['sectors'], signed, strict=True):
        check(row['name'] == prior['name'] and row['checkedRaces'] == 128, 'Different sector')
        first = row['firstEntries']
        check([first['cyan'], first['amber'], first['tie']] ==
              [prior['summary'][k] for k in ('cyanFirstEntries','amberFirstEntries','tiedEntries')],
              'Different entry counts')
        check(sum(row['ticks'].values()) == 38400, row['name'])
        guess = predict_from_archive(prior)
        check(row['racesDifferingFromContinuousOccupancy'] == 0 and digest(guess)==row['measuredPresenceSha256'],
              'Measured presence no longer follows first entries')
        predicted_counts = Counter(''.join(guess.values()))
        check({label:predicted_counts[k] for k,label in STATES.items()} == row['ticks'], 'Timing totals')
    cases = report['scoringBoundary']['cases']
    check({(s['team'], s['interruptMs']) for s in cases} ==
          {(team, t) for team in ('cyan', 'amber') for t in (999, 1000, 1001)}, 'Boundary cases')
    for s in cases:
        check([s['earnedAtContest'], s['earnedDuringContest'], s['after999'], s['after1000']] ==
              [s['interruptMs']//1000, 0, 0, 1], 'Zone scoring boundary')
    for key, track in report['breakwaterSix']['tracks'].items():
        seat = signed[1]['sides'][0 if key[0]=='c' else 1]['seats'][5]
        check(sum(track['stageTicks']) == seat['mark'+key[-1]+'DeckTicks'] and
              track['horizontalMetres']==seat['mark'+key[-1]+'DeckMetres'], 'Seat six totals')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('publication', type=Path, nargs='?', help='Published folder for a fresh native replay')
    parser.add_argument('--scratch', type=Path, help='A new directory outside the publication to keep full traces')
    args = parser.parse_args()
    expected = read(EVIDENCE / 'presence.json')
    verify(expected)
    if args.publication:
        pub = args.publication.resolve()
        if args.scratch:
            folder = args.scratch.resolve()
            check(not folder.exists() and not folder.is_relative_to(pub), 'Choose a new scratch directory')
            actual = summarise(capture(pub, folder))
            (folder / 'presence.json').write_bytes((json.dumps(actual, indent=2)+'\n').encode())
        else:
            with TemporaryDirectory() as directory:
                actual = summarise(capture(pub, Path(directory)))
        verify(actual)
        check(actual == expected, 'Results differ. Use --scratch to inspect per-tick occupancy.')
        print('Reproduced all 384 races and the Opal Viaduct clock checks.')
    else:
        check(args.scratch is None, 'A new trace requires a publication')
        print('Archived totals, earlier entry counts and six clock boundaries agree.')


if __name__ == '__main__':
    main()
