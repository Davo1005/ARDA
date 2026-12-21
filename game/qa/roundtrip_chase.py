"""Reproduce the Stride pursuit digest and measure contact recovery in the current rooms."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from subprocess import run

from moonwake_regression import digest

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'verification/arda-worlds/stride/movement/movement.json'


def check(publication, scratch):
    scratch.mkdir(parents=True, exist_ok=True)

    def replay(name, *inputs):
        output = scratch / (name + '.json')
        run(['dotnet', 'build', HERE / (name + '.csproj'), '-c', 'Release', '-v:q',
             '--artifacts-path', scratch / (name + '-obj'), '-p:GameDir=' + str(publication),
             '-o', scratch / name], check=True)
        run(['dotnet', scratch / name / 'BotNavigationChecks.dll', publication, *inputs, output], check=True)
        return json.loads(output.read_bytes())

    pursuit = replay('rimshift_checks')
    baseline = json.loads(BASE.read_bytes())['chase']
    rows = pursuit['runs']
    assert sha256((publication / 'PrismYard.Server.dll').read_bytes()).hexdigest() == pursuit['assembly']
    assert len(rows) == 384 and digest(rows) == baseline['sha256']
    assert all(r['arrived'] and not r['emptyPlans'] and r['miss'] <= 1.35 for r in rows)

    result = replay('roundtrip_chase', scratch / 'rimshift_checks.json')
    assert result['assembly'] == pursuit['assembly']
    assert len(result['rows']) == 12
    for hz, expected in [(20, 3), (60, 6)]:
        probes = [r for r in result['rows'] if r['hz'] == hz]
        contacts = [c for r in probes for c in r['contacts']]
        assert len(probes) == 6 and len(contacts) == expected
        assert all(0 < c['progress'] <= hz / 2 and c['slow'] <= .15 * hz for c in contacts)
    rooms = result['rooms']
    assert len(rooms) == 30 and all(r['shots'] > 0 for r in rooms)
    assert {r['world'] for r in rooms if r['hz'] == 20 and r['mode'] == 'classic'} == {r['world'] for r in rows}
    focused = {r['world'] for r in result['rows']}
    assert all(not room['events'] for room in rooms if room['world'] in focused)
    events = [event for room in rooms for event in room['events']]
    assert all(0 < e['progress'] <= room['hz'] / 2 for room in rooms for e in room['events'])
    result.update(pursuit=baseline, roomTicks=sum(r['ticks'] for r in rooms), roomContacts=len(events))
    return result


def compare(before, after, scratch):
    base = before.pop('assembly')
    current = after.pop('assembly')
    assert before == after, 'Check each edition’s roundtrip_chase.json for changes.'
    result = dict(assemblies={'before': base, 'after': current}, **after)
    target = scratch / 'chase.json'
    target.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(f"Matched {result['pursuit']['arrived']} pursuits. {len(result['rooms'])} full rounds "
          f"with {result['roomContacts']} separate contacts.")


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('scratch', type=Path)
    args = parser.parse_args()
    root = args.scratch.resolve()
    compare(check(args.before.resolve(), root / 'before'), check(args.after.resolve(), root / 'after'), root)
