"""Repeat occupied-room first-contact trials against the Threshold or Sightline player archive."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
from subprocess import run
import gzip
import json

HERE = Path(__file__).resolve().parent
REPORTS = HERE.parents[1] / 'verification/arda-worlds'
VARIANTS = ('crossing', 'cold', 'slow', '20Hz', 'ramps', 'centre', 'far', 'third', 'react', 'yard', 'pottery')


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def capture(publication, out, receipt):
    assert digest(publication / 'PrismYard.Server.dll') == receipt['serverSha256']
    files = publication / 'SHA256SUMS'
    assert digest(files) == receipt['inventorySha256']
    for row in files.read_text(encoding='utf8').splitlines():
        expected, name = row.split('  ', 1)
        assert digest(publication / name) == expected, name
    dest = out / 'bin'
    run(['dotnet', 'build', HERE / 'CoalclayContact.csproj', '-c', 'Release',
         '--artifacts-path', out / 'obj', '-o', dest, f'-p:GameDir={publication}', '-v:q'], check=True)
    for name in ('contact', 'repeat'):
        run(['dotnet', dest / 'BotNavigationChecks.dll', publication, out / (name + '.json')], check=True)
    assert digest(out / 'contact.json') == digest(out / 'repeat.json'), 'Trial replay changed'


def result(row):
    c, a = [row[t]['hit'] for t in 'ca']
    assert c is not None or a is not None
    if c is None or a is None:
        return 'amber' if c is None else 'cyan'
    return 'tie' if c == a else 'cyan' if c < a else 'amber'


def stats(rows):
    leads = Counter(map(result, rows))
    gaps = [(r['c']['hit'] - r['a']['hit']) / r['hz'] for r in rows
            if r['c']['hit'] is not None and r['a']['hit'] is not None]
    return dict(rooms=len(rows), **{k: leads[k] for k in ('cyan', 'amber', 'tie')},
                oneSided=len(rows)-len(gaps), bothHitGapSeconds=[round(f(gaps), 4) for f in (min, max)])


def summarize(publication, out, receipt):
    raw = out / 'contact.json'
    data = read(raw)
    assert data['server'] == receipt['serverSha256']
    assert data['mapRevision'] == receipt['worlds']['gyumri']
    blocks = read(publication / 'wwwroot/assets/maps/gyumri.json')['blocks']
    assert data['blocks'] == [[b[k] for k in ('x', 'z', 'w', 'd')] for b in blocks]
    rows = data['rows']
    key = lambda r: tuple(r['trial'][k] for k in ('variant', 'c', 'a', 'mark', 'lead', 'swap'))
    choices = [True, False]
    matrix = {(v, c, a, m, lead, swap) for v, c, a, m, lead, swap in
              product(VARIANTS, range(8), range(8), [-1, 0, 1], choices, choices)
              if (c == a or v == 'crossing') and ((m == 0) == (v == 'centre'))}
    by_key = {key(r): r for r in rows}
    assert matrix == set(by_key) and len(matrix) == len(rows) == 1120
    original = [r for r in rows if not r['trial']['swap']]
    for r in original:
        mirror = by_key[(*key(r)[:-1], True)]
        assert all(r[k] == mirror[k] for k in ('c', 'a', 'tick', 'retry', 'hz'))
        assert r['c']['sight'] == r['a']['sight'] > r['hz']
        for t in 'ca':
            side = r[t]
            shot = side['shot']
            assert shot['centred'] and side['sight'] <= shot['tick'] <= r['tick']
            assert side['hit'] is None or shot['tick'] <= side['hit'] <= r['tick']
            phase = data['pattern'].index(shot['yawOffset'])
            assert shot['spread'] == bool(shot['phaseMask'] & (1 << phase))

    crossing = [r for r in original if r['trial']['variant'] == 'crossing']
    # Require the original logged damage ticks even across packaged builds.
    prior = json.loads(gzip.decompress((REPORTS / 'crossing/rotated.json.gz').read_bytes()))
    assert prior['serverSha256'] == read(REPORTS / 'threshold/player.json')['serverSha256']
    assert len(prior['results']) == 32
    for old in prior['results']:
        i = old['offset']
        fresh = by_key['crossing', i, i, -1 if old['cyanA'] else 1, old['cyanLead'], False]
        for side in ('cyan', 'amber'):
            hit = old[side]['firstDamage']
            assert fresh[side[0]]['hit'] == hit['tick']
            assert fresh[side[0]]['pair'] == '-'.join(p[0]+str((int(p[1:])-1+i)%8+1)
                                                      for p in (hit['source'], hit['target']))

    rays = [s for r in crossing for s in (r['c']['shot'], *r['c']['additional'])]
    assert len(crossing) == 256 and all(result(r) == 'amber' for r in crossing)
    assert all(not s['spread'] and s['reflected'] and not s['victim'] and s['blocker']
               and s['blocker']['id'] >= 0 and s['phaseMask'] & 1 for s in rays)
    walls = Counter(blocks[s['blocker']['id']]['id'] for s in rays)
    assert set(walls) == {'pottery-east', 'pottery-street-east'}
    assert all(r['a']['shot']['victim'] and r['a']['hit'] == r['a']['sight'] for r in crossing)
    groups = {v: stats([r for r in original if r['trial']['variant'] == v and r['trial']['c'] == r['trial']['a']])
              for v in VARIANTS}
    assert groups['cold']['amber'] == 0
    packed = out / 'contact.json.gz'
    packed.write_bytes(gzip.compress(raw.read_bytes(), mtime=0))
    report = dict(commit=receipt['commit'], serverSha256=data['server'], mapRevision=data['mapRevision'],
                  rawSha256=digest(raw), rooms=len(rows), repeated=len(rows), mirroredPairs=len(original),
                  matchesCrossing=32, sameFirstVisibility=len(original), exposure=0, pattern=data['pattern'],
                  independentWindows=stats(crossing), cyanOpeningRays=len(rays), blockedBy=dict(walls),
                  clearWithReflectedSpread=len(rays), clearWithFirstPhase=len(rays), matchedWindows=groups,
                  example=crossing[0])
    (out / 'summary.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf8', newline='\n')
    print(f"PASS {len(rows)} exact repeats, {len(original)} side swaps, {len(rays)} opening rays.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('publication', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--checkpoint', choices=('threshold', 'sightline'), default='threshold')
    if not __debug__:
        parser.error('Enable Python assertions.')
    args = parser.parse_args()
    publication, out = args.publication.resolve(), args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    receipt = read(REPORTS / args.checkpoint / 'player.json')
    capture(publication, out, receipt)
    if args.checkpoint == 'sightline':
        baseline = REPORTS / 'sightline/coalclay/contact.json.gz'
        old = json.loads(gzip.decompress(baseline.read_bytes()))
        assert old['server'] == read(REPORTS / 'threshold/player.json')['serverSha256']
        assert read(out / 'contact.json') == dict(old, server=receipt['serverSha256'])
    summarize(publication, out, receipt)


if __name__ == '__main__':
    main()
