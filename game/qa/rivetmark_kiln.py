"""Millimetre A6 movement at two fixed C7 positions in an occupied Kiln Arcade room."""
import argparse
import gzip
import json
import math
from pathlib import Path

import potsherd_kiln as source

OUT = source.OUT.parents[1] / 'rivetmark/kiln'
FIXTURES = ((0, 0), (227, 80))
POSITIONS = (79, 340)


def capture(pub, work):
    if work == pub or pub in work.parents or work in pub.parents:
        raise ValueError('Choose independent scratch and publication directories')
    board = next(row for row in source.k.read(pub / 'wwwroot' / source.k.MAP)['blocks']
                 if row['id'] == 'glaze-greenware-board')
    assert board == dict(id='glaze-greenware-board', kind='furniture',
                         x=14, z=21.8, w=3.2, d=1.05, h=1.1)
    source.build(pub, work)
    project = work / 'rig'
    program = project / 'src/Reply.cs'
    code = program.read_text(encoding='utf8')
    # Keep the established movement, roster, direction and stance loops.
    # Scan only the proposed C7 stops, with A6 moving in 1 mm steps.
    code = code.replace('for (int a = -200; a <= 200; a += 50)', 'for (int a = -400; a <= 400; ++a)')
    code = code.replace('for (int c = -200; c <= 400; c += 50)', 'foreach (int c in new[] { 79, 340 })')
    code = code[:code.index('            // Single-seat extension')] + '        }\n    }\n}\n'
    # At the right end of the new sweep the board can also limit A6's outgoing ray.
    code = code.replace('if (reverse) Bracket(board);',
                        'Bracket(reverse ? board : Math.Max(Cross(12.4, 21.275), Cross(12.4, 22.325)));')
    assert all(code.count(token) == 1 for token in
               ('a = -400', '79, 340', 'Bracket(reverse ? board', 'Emit(new { offsets, trials })'))
    program.write_bytes(code.encode())
    source.k.check('dotnet', 'build', project / 'Kiln.csproj', '-c', 'Release', '-v:q',
                   '-o', project / 'run', '-p:GameDir=' + str(pub))
    source.capture(pub, work, FIXTURES)


def prior():
    path = source.OUT / 'trials.json.gz'
    assert source.k.digest(path) == source.k.read(source.OUT / 'comparison.json')['sha256']
    return json.loads(gzip.decompress(path.read_bytes()))


def pack(work):
    old = prior()
    groups = []
    for index, (x, d) in enumerate(FIXTURES):
        group, controls = source.group(work / f'{x}-{d}')
        server = controls['routes']['serverSha256']
        assert source.signature(controls) == group['controlsSha256']
        previous = old['trials'][index]
        # Compare the complete release controls with the original study. The server
        # assembly also contains web manifest data from later art publications.
        controls['routes']['serverSha256'] = old['controls']['routes']['serverSha256']
        assert controls == old['controls']
        if x:
            assert group['moving']['serverSha256'] == server
            group['moving']['serverSha256'] = previous['moving']['serverSha256']
        payload = group.pop('rays')
        assert dict(group, controlsSha256=previous['controlsSha256']) == {
            k: v for k, v in previous.items() if k != 'rays'}
        groups.append(dict(server=server, controls=group['controlsSha256'], rays=payload))
    return groups


def bounds(a, c, reverse, x, d):
    low, high = source.envelope(a, c, reverse, x, d)
    if not reverse:
        sx = 12 + a * .001
        low = max(1e6 * (-50 * (12.4 - sx) - (c-a) * .001 * (z-25)) / math.hypot(12.4-sx, z-25)
                  for z in (21.275, 22.325))
    return low, high


def samples(row, x, d):
    a, c, reverse, n, extra, bands = row
    assert n == 8 and isinstance(reverse, bool)
    assert extra == sorted(set(extra) - source.COMMON)
    aims = sorted(source.COMMON.union(extra))
    assert len(bands) <= 1 and all(0 <= lo <= hi < len(aims) for lo, hi in bands)
    low, high = bounds(a, c, reverse, x, d)
    for edge in (low, high):
        if abs(edge) < 450000:
            assert min(abs(v-edge) for v in aims) <= .501
    hits = [v for lo, hi in bands for v in aims[lo:hi+1]]
    # Retain the result returned by the engine at exact corner tangencies.
    diff = set(hits) ^ {v for v in aims if low < v < high}
    assert all(min(abs(v-low), abs(v-high)) < 1e-5 for v in diff), (a, c, reverse, diff)
    return dict(accepted=n*len(aims), damage=n*len(hits), tangents=len(diff),
                centre=0 in hits, bandUm=[hits[0], hits[-1]] if hits else None)


def interval(values):
    if not values:
        return None
    start, end = min(values), max(values)
    assert sorted(values) == list(range(start, end + 1))
    return dict(firstMm=start, lastMm=end, count=len(values), spanMm=end-start)


def compare(groups):
    baseline = prior()
    controls = baseline['controls']
    release = source.k.read(OUT.parent / 'checks/regression.json')
    server = release['assemblies']['after']
    revision = release['stations']['revisions']['kiln-arcade'][1]
    assert revision == baseline['trials'][0]['header']['mapRevision']
    assert len(controls['tracks']) == 32 and all(not t['contacts'] for t in controls['tracks'])
    assert source.k.access(controls['visits'], controls['visits']) == []
    assert len(controls['positions']) == 364 and len(source.COMMON) == 29
    controls['routes']['serverSha256'] = server
    controls_hash = source.signature(controls)
    labels = ('original', 'shallow')
    editions = {}
    for i, ((x, d), group, name) in enumerate(zip(FIXTURES, groups, labels, strict=True)):
        ref = baseline['trials'][i]
        source.shape(ref, x, d)
        assert ref['deck']['summary']['races'] == 128
        assert group['server'] == server and group['controls'] == controls_hash
        rays = {}
        for row in group['rays']:
            a, c, reverse = row[:3]
            key = a, c, reverse
            assert key not in rays and c in POSITIONS and -400 <= a <= 400
            rays[key] = samples(row, x, d)
        assert len(rays) == 3204
        positions = {}
        for c in POSITIONS:
            pairs = {a: [rays[a, c, reverse] for reverse in (False, True)] for a in range(-400, 401)}
            assert all(outgoing['bandUm'] for outgoing, reply in pairs.values())
            hits = interval([a for a, (outgoing, reply) in pairs.items() if reply['bandUm']])
            mutual = interval([a for a, pair in pairs.items() if all(t['centre'] for t in pair)])
            assert all(outgoing['centre'] == reply['centre'] for outgoing, reply in pairs.values())
            start = {(0,79): -33, (0,340): -400, (227,79): None, (227,340): -46}[x,c]
            expected = interval(list(range(start, 401))) if start is not None else None
            assert hits == expected and mutual == (expected if x == 0 and c == 340 else None)
            # Every row uses the same eight model and stance cases. Counts include
            # all eight, and the extra offsets around limiting edges vary by row.
            def total(field, direction):
                return sum(pair[direction][field] for pair in pairs.values())

            examples = {-400, -1, 0, 1, 400}
            if start is not None and start > -400:
                examples.update([start - 1, start])
            positions[str(c)] = dict(
                a6CanHit=801, c7Reply=hits, bothCentres=mutual,
                A6={field: total(field, 0) for field in ('accepted', 'damage', 'tangents')},
                C7={field: total(field, 1) for field in ('accepted', 'damage', 'tangents')},
                examples=[dict(a6Mm=a, a6HitUm=pairs[a][0]['bandUm'], c7HitUm=pairs[a][1]['bandUm'])
                          for a in sorted(examples)])
        # The A6 = 0 boundary must reproduce the exact recorded single-mover result.
        original = source.k.read(source.OUT / 'comparison.json')['variants'][i]
        assert rays[0, original['replyMm'], True]['bandUm'] == original['firstBandUm']
        editions[name] = dict(mapRevision=ref['header']['mapRevision'], extensionMm=x, depthMm=d,
                              movingSamplesScreened=ref.get('moving', {}).get('screened', 0),
                              accepted=sum(t['accepted'] for t in rays.values()),
                              damaging=sum(t['damage'] for t in rays.values()),
                              tangentDifferences=sum(t['tangents'] for t in rays.values()),
                              positions=positions)
    assert sum(e['accepted'] for e in editions.values()) == 1676376
    assert sum(e['damaging'] for e in editions.values()) == 542000
    return dict(server=server, revision=revision, study='KILN-BOARD-REPLY',
                controlsSha256=controls_hash, referenceSha256=source.k.digest(source.OUT / 'trials.json.gz'),
                editions=editions, recommendation='Keep the original screen.')


def seal(work):
    groups = pack(work)
    result = compare(groups)
    archive = OUT / 'trials.json.gz'
    OUT.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(groups, separators=(',', ':')).encode()
    archive.write_bytes(gzip.compress(payload, compresslevel=6, mtime=0))
    summary = dict(result, sha256=source.k.digest(archive))
    (OUT / 'comparison.json').write_bytes((json.dumps(summary, indent=2) + '\n').encode())


def verify():
    path = OUT / 'trials.json.gz'
    report = compare(json.loads(gzip.decompress(path.read_bytes())))
    assert dict(report, sha256=source.k.digest(path)) == source.k.read(OUT / 'comparison.json')
    for name, result in report['editions'].items():
        print(name, result['accepted'], 'accepted shots', result['damaging'], 'damaging')
        for c, pair in result['positions'].items():
            print('C7', c, 'mm, replying at A6', pair['c7Reply'], 'both centres', pair['bothCentres'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('capture', 'seal', 'verify'))
    parser.add_argument('publication', type=Path, nargs='?')
    parser.add_argument('scratch', type=Path, nargs='?')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable Python assertions')
    if args.action != 'verify':
        if not args.publication or not args.scratch:
            parser.error('Supply a publication and an independent scratch directory')
        pub, folder = args.publication.resolve(), args.scratch.resolve()
        if args.action == 'capture':
            capture(pub, folder)
        seal(folder)
    verify()
