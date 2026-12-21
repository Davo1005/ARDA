"""Run paired Coalclay openings on one verified player extraction."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from subprocess import run

HERE = Path(__file__).resolve().parent
RECEIPT = HERE.parents[1] / 'verification/arda-worlds/threshold/player.json'
TACTICS = ('push', 'guard', 'wave', 'rally')
TEAMS = ('cyan', 'amber')
FLAGS = (True, False)


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def capture(publication, out, receipt):
    # The DLL and world files are read from the same verified extraction.
    assert digest(publication / 'PrismYard.Server.dll') == receipt['serverSha256']
    inventory = publication / 'SHA256SUMS'
    assert digest(inventory) == receipt['inventorySha256']
    for line in inventory.read_text('utf-8').splitlines():
        expected, name = line.split('  ', 1)
        assert digest(publication / name) == expected, name
    dest = out / 'bin'
    run(['dotnet', 'build', HERE / 'CoalclayOpenings.csproj', '-c', 'Release',
         '--artifacts-path', out / 'obj', '-o', dest, f'-p:GameDir={publication}', '-v:q'], check=True)
    for folder in (out, out / 'repeat'):
        print('Capturing', folder.name, flush=True)
        run(['dotnet', dest / 'BotNavigationChecks.dll', publication, folder], check=True)
        run(['dotnet', dest / 'BotNavigationChecks.dll', publication, folder/'rotate', '--rotate'], check=True)


def compare(row, key):
    def metric(side):
        if isinstance(key, int):
            return side['arrivals'][key]
        if key == 'win':
            return -side['score']
        hit = side[key]
        return hit['tick'] if hit else float('inf')
    c, a = [metric(row[team]) for team in TEAMS]
    if c is None or a is None or c == a == float('inf'):
        return 'censored'
    return 'cyan' if c < a else 'amber' if a < c else 'tie'


def validate(row):
    n, hz, end = row['size'], row['hz'], row['tick']
    assert 0 < end <= hz * 24
    assert row['phase'] == 'finished' or (row['phase'] == 'playing' and end == hz * 24)
    for team in TEAMS:
        side = row[team]
        seats = side['seats']
        assert [a['seat'] for a in seats] == [team[0].upper()+str(i+1) for i in range(n)]
        times = sorted(a['arrival'] for a in seats if a['arrival'] is not None)
        assert side['arrivals'] == [times[i] if i < len(times) else None for i in (0, 2, 4)]
        for a in seats:
            assert a['shots'] and a['metres'] > 0
            assert a['death'] is None or 0 < a['death'] <= end
            assert a['arrival'] is None or 0 < a['arrival'] <= (a['death'] or end)
        assert bool(side['score']) == bool(side['firstScore'])
        for event in (side['firstDamage'], side['firstScore']):
            if event:
                assert event['source'][0] == team[0].upper() != event['target'][0]
                assert event['lost'] > 0 and hz < event['tick'] <= end
        if side['firstScore']:
            assert side['firstDamage']['tick'] <= side['firstScore']['tick']
        if row['tactic'] == 'rally':
            assert all(t and t < hz * 17 for t in side['arrivals'])
            assert not side['firstDamage'] or side['firstDamage']['tick'] >= hz * 17


def summarize(out, receipt):
    files = ['rooms.json', 'camera.json', 'push.json', 'wave.json', 'rally.json']
    hashes = {name: digest(out / name) for name in files}
    for name in files:
        assert hashes[name] == digest(out / 'repeat' / name), f'Non-repeatable {name}'
    data = read(out / 'rooms.json')
    assert data['mapRevision'] == receipt['worlds']['gyumri']
    assert data['serverSha256'] == receipt['serverSha256']
    rows = data['results']
    keys = ('size', 'hz', 'tactic', 'cyanA', 'cyanLead', 'mixed')
    matrix = set(product((5, 8), (20, 60), TACTICS, FLAGS, FLAGS, FLAGS))
    assert len(matrix) == len(rows) == 128
    assert {tuple(row[k] for k in keys) for row in rows} == matrix
    for row in rows:
        validate(row)

    def counts(group, key):
        return dict(Counter(compare(row, key) for row in group))
    groups = []
    for tactic, size in product(TACTICS, [5, 8]):
        group = [r for r in rows if r['tactic'] == tactic and r['size'] == size]
        groups.append(dict(tactic=tactic, size=size, rooms=len(group), firstDamage=counts(group, 'firstDamage'),
                           firstScore=counts(group, 'firstScore'), win=counts(group, 'win'),
                           deck=[counts(group, key) for key in (0, 1, 2)]))
    seats = [s for r in rows for t in TEAMS for s in r[t]['seats']]
    result = dict(commit=receipt['commit'], archiveSha256=receipt['sha256'], serverSha256=data['serverSha256'],
                  mapRevision=data['mapRevision'], rooms=len(rows), exactReplays=len(rows),
                  seatStarts=len(seats), exposed=0, minimumMetres=min(s['metres'] for s in seats),
                  minimumShots=min(s['shots'] for s in seats), deckRanks=[1, 3, 5], groups=groups, sha256=hashes)
    (out / 'summary.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf8', newline='\n')
    print(f"PASS {len(rows)} matching room pairs and {len(seats)} active seats.")


def rotated(out,receipt):
    """Separate control. Reassign the same ring of five seats to both teams."""
    raw=out/'rotate/rooms.json'
    assert digest(raw)==digest(out/'repeat/rotate/rooms.json')
    source=read(out/'rooms.json')
    data=read(raw)
    assert data['mapRevision']==source['mapRevision']
    assert data['serverSha256']==source['serverSha256']
    controls={r['scenario']:r for r in source['results']}
    rows=data['results']
    expected=set(product(range(8),FLAGS,FLAGS))
    assert len(rows)==len(expected)==32
    assert {(r['offset'],r['cyanA'],r['cyanLead']) for r in rows}==expected
    for row in rows:
        validate(row)
        assert (row['size'],row['hz'],row['tactic'],row['mixed'])==(5,60,'push',False)
        if row['offset']==0:
            assert row==dict(controls[row['scenario']],offset=0)
    def counts(group,metric):
        return dict(Counter(compare(r,metric) for r in group))
    samples=[]
    for i in range(8):
        group=[r for r in rows if r['offset']==i]
        samples.append(dict(offset=i,seats=[(i+j)%8+1 for j in range(5)],win=counts(group,'win'),
                           firstDamage=counts(group,'firstDamage'),
                           scores=[[r['cyan']['score'],r['amber']['score']] for r in group]))
    gaps=[(r['cyan']['firstDamage']['tick']-r['amber']['firstDamage']['tick'])/60 for r in rows
          if r['cyan']['firstDamage'] and r['amber']['firstDamage']]
    summary=dict(commit=receipt['commit'],serverSha256=data['serverSha256'],mapRevision=data['mapRevision'],
                 evidenceSha256=digest(raw),scenarios=len(rows),replayed=len(rows),exposed=0,
                 win=counts(rows,'win'),firstDamage=counts(rows,'firstDamage'),matchedDamage=len(gaps),
                 amberDamageLeadSeconds=[round(min(gaps),4),round(max(gaps),4)] if gaps else [],
                 scoreOrder='Cyan A first, A second, B first, B second. Scores are cyan then amber.',
                 samples=samples)
    (out/'rotation.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8',newline='\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('publication', type=Path)
    ap.add_argument('output', type=Path)
    ap.add_argument('--receipt', type=Path, default=RECEIPT)
    if not __debug__:
        ap.error('Run with assertions enabled.')
    args = ap.parse_args()
    out, receipt = args.output.resolve(), read(args.receipt)
    out.mkdir(parents=True, exist_ok=True)
    capture(args.publication.resolve(), out, receipt)
    summarize(out, receipt)
    rotated(out, receipt)


if __name__ == '__main__':
    main()
