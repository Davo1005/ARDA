"""Summarize the two publications' matched deck races, sight traces and static room shots."""
from base64 import b64decode
from collections import Counter
from pathlib import Path
import json
import sys


def exposure(sector, recordings):
    rows = {}
    for leg in sector['legs']:
        mark = leg['cyanMark']
        record, = (v for v in recordings if v['MapRevision'] == sector['mapRevision']
                   and v['cyanAtA'] == (mark == 'A'))
        rays = b64decode(record['rays'], validate=True)
        assert len(rays) == 360 * 64 and set(rays) == {0, 3}  # No one-way samples here.
        incoming = Counter()
        first = {}
        for i, contacts in enumerate(leg['contactTicksByStartingSeat']):
            for j, tick in enumerate(contacts):
                pair = rays[8*i+j::64]
                assert pair.find(3) == (tick if tick is not None and tick < 360 else -1)
                c, a = f'C{i+1}', f'A{j+1}'
                incoming[c] += pair[:120].count(3)
                incoming[a] += pair[:120].count(3)
                first[f'{c}-{a}'] = tick
        earliest = min(t for t in first.values() if t is not None)
        rows[mark] = dict(earliestTick=earliest, pairs=[p for p,t in first.items() if t == earliest],
                          incomingOpponentTicks=dict(sorted(incoming.items())))
    assert rows['A'] == rows['B']
    return rows['A']


def shots(name, rows, reports):
    old, new = rows
    for row, sector in zip(rows, reports, strict=True):
        assert row['mapRevision'] == sector['mapRevision']
    omit = {'mapRevision', 'serverSha256'}
    assert {k:v for k,v in old.items() if k not in omit} == {k:v for k,v in new.items() if k not in omit}
    if name == 'Rime Ferry':
        results = ''.join(new['spawn'].values())
        assert len(results) == 167424 and set(results) == {'.'} and new['offsets'].count(0) == 1
        return dict(attempts=len(results), centreAttempts=len(new['spawn']), centreDamage=0, damaging=0)
    rose = name == 'Rosevault'
    hits = [v for v in new['damage'] if v['pose'].get('interceptorState', 'uniform') == 'uniform']
    victims = Counter(v['victim'] for v in hits for _ in v['aimIndices'])
    centres = [v for v in hits if 8 in v['aimIndices']]
    attempts = new['uniformShots'] if rose else new['acceptedShots']
    result = dict(attempts=attempts, centreAttempts=attempts // (21 if rose else 109),
                  centreDamage=len(centres), damaging=victims.total(), byVictim=dict(sorted(victims.items())))
    if rose:
        assert len(centres) == 24
        assert all(h['pose']['source'] in ('c1','c5') and h['pose']['target']=='a7'
                   and h['victim']=='a3' for h in centres)
        result['additionalCentreTrials'] = new['focalShots']
        result['aimAtA7'] = {v['source']+'/'+v['interceptorState']:v['outcomes']
                             for v in new['focalRecipients']}
    else:
        assert not centres
    return result


def summarize(root):
    def read(key):
        return json.loads((root / (key+'.json')).read_bytes())

    race = read('after-openings')
    directions = [read(k+'-directions') for k in ('before','after')]
    versions = [race['baseline'], race['candidate']]
    assert race['tickRate']==60 and versions[0]==read('before-openings')['baseline']
    rose, quay = read('frontier-rose'), read('frontier-break')
    assert rose['offsetsMetres'][8]==quay['aims'][8]['metres']==0
    assert not rose['comparison']['passed'] and rose['comparison']['newOrTransferredSamples']==0
    assert quay['comparison']['passed']
    worlds = {
        'Rosevault': [rose['before'],rose['after']],
        'Breakwater': [quay['before'],quay['after']],
        'Rime Ferry': [read('frontier-rime-old-damage'),read('frontier-rime-damage')],
    }
    hashes = [v['serverSha256'] for v in versions]
    assert hashes == [d['assembly'] for d in directions]
    result = dict(serverSha256=hashes, tickRate=60, exposureTicks=120, worlds={})
    for name, rows in worlds.items():
        assert hashes == [v['serverSha256'] for v in rows]
        sectors = [next(s for s in version['sectors'] if s['name']==name) for version in versions]
        before, after = sectors
        assert all(before[k]==after[k] for k in ('summary','sides','legs'))
        assert all(seat['opponentsWithSight']==0 for side in after['sides'] for seat in side['seats'])
        readings = [exposure(s,d['recordings']) for s,d in zip(sectors,directions)]
        assert readings[0] == readings[1]
        result['worlds'][name] = dict(
            revisions=[s['mapRevision'] for s in sectors],
            races={k:v for k,v in after['summary'].items() if k!='worstExposedSeats'},
            spawnCentreSight=0, bothMarks=readings[1], shots=shots(name,rows,sectors))
    result['worlds']['Rosevault']['allCentresPassed'] = rose['comparison']['passed']
    return result


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    folder = Path(sys.argv[1])
    (folder/'openings.json').write_bytes((json.dumps(summarize(folder),indent=2)+'\n').encode())
