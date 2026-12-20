"""Compare the two builds, including both approaches to the Resonance workshop."""
import json
from pathlib import Path
from sys import argv

from frontline_render_check import write
from goldspoke_checks import paired
from moonwake_regression import digest, fields
from rimshift_checks import summarise as pursuit
from wheeltrack_checks import manifest, summarise


WORLD = 'rio-de-janeiro'


def verify(root, before, after):
    def read(name):
        return json.loads((root/(name+'.json')).read_bytes())

    def match(suffix, key):
        a,b = [read(stage+'-'+suffix)[key] for stage in ('before','after')]
        assert a == b, (suffix,key)
        return a

    report = paired(root,before,after,{WORLD})
    original, latest = manifest(before), manifest(after)
    changes = sorted(k for k in original.keys() | latest.keys() if original.get(k) != latest.get(k))
    assert changes and all(k.startswith('assets/worlds/'+WORLD+'/') for k in changes), changes
    report['client'] = dict(before=digest(original), after=digest(latest), changes=changes)

    arrivals = read('native/sealed/comparison')
    rev = report['stations']['revisions'][WORLD]
    damage, sight = read('damage'), read('sight')
    assert [sight['priorRevision'], sight['revision']] == rev
    assert sight['samples'] == 92160 and not any(sight[k] for k in (
        'screened','exposed','positionChanges','relocatedSamples'))
    assert sight['serverSha256'] == report['files']['after']['serverSha256']
    assert damage['comparison']['passed'] and damage['world'] == WORLD and len(damage['aims']) == 109
    assert damage['before']['damage'] == damage['after']['damage']
    assert damage['before']['fixtures'] == damage['after']['fixtures']
    live = {}
    for stage, edition, revision in zip(('before','after'), arrivals['publications'], rev, strict=True):
        identity = report['files'][stage]['serverSha256']
        assert edition['world'] == WORLD and edition['mapRevision'] == revision
        assert damage[stage]['acceptedShots'] == 129056 and damage[stage]['mapRevision'] == revision
        assert edition['serverSha256'] == damage[stage]['serverSha256'] == identity
        assert read(stage+'-motion')['assembly'] == read(stage+'-chase')['assembly'] == identity
        assert read(stage+'-workshop')['revision'] == revision
        shelter = read(stage+'-shelter')
        assert shelter['revision'] == revision and shelter['serverSha256'] == identity
        rooms = read(stage+'-encounters')
        assert rooms['serverSha256'] == identity
        results = rooms['observations']
        assert len(results) == 4 and {(r['mode'],r['sample']) for r in results} == {
            (mode,idx) for mode in ('classic','gun-game') for idx in (1,2)}
        assert all(r['MapRevision'] == revision and r['snapshots'] and r['deviceUsers'] and
                   r['botToBotImpacts'] and len(r['activity']) == 3 for r in results)
        live[stage] = [fields(r,'mode','sample','snapshots','deviceUsers','botToBotImpacts','firstObservedSeconds')
                       for r in results]
    fixed = summarise(match('motion','visits'))
    pursuers = match('chase','runs')
    assert all(p['arrived'] and p['calls'] > 1 and p['miss'] <= 1.35 and
               0 <= p['acquired'] <= p['tick'] for p in pursuers)
    moving = pursuit(pursuers)
    assert fixed['visits'] == 2368 and moving['arrived'] == 384
    report.update(identicalVisits=fixed, identicalPursuits=moving)
    floor = match('workshop','floor')
    tests = match('workshop','results')
    counts = {}
    for place, rows in tests.items():
        masks = [v for row in rows for v in row['samples']]
        assert all(len(r['visibleHash']) == len(r['fullHash']) == 64 for r in masks)
        hidden = sum(r['visible']==0 for r in masks)
        full = sum(r['visible']==r['silhouette'] for r in masks)
        counts[place] = dict(masks=len(masks),hidden=hidden,full=full,partial=len(masks)-hidden-full)
    assert sum(row['masks'] for row in counts.values()) == 792
    report['workshop'] = dict(depth=counts, floorPoints=len(floor), floorSha256=digest(floor),
                              masksSha256=digest(tests))
    assert arrivals['routeCount'] == 32 and arrivals['samples'] == 15594
    shots = arrivals['exposure']['roomShots']
    assert sum(r['accepted'] for r in shots.values()) == 7808
    shelters, motion = match('shelter','shelters'), match('shelter','motion')
    assert len(shelters) == len(motion) == 8
    report['resonance'] = dict(
        **fields(arrivals,'routeCount','samples','arrivalFirsts','physical','patrolLegs','equalities'),
        shots=shots, directedMovingSight=sight['samples'], clearMovingSight=sight['unchangedVisible'],
        shelterWalks=len(shelters), motionPairs=len(motion),
        shelterSha256=digest(shelters), motionSha256=digest(motion), encounters=live,
        spawnShots=damage['after']['acceptedShots'], hitSha256=digest(damage['after']['damage']),
        fixtures=[fields(f,'fixture','acceptedShots','damagingShots','interveningHits')
                  for f in damage['after']['fixtures']])
    return report


if __name__ == '__main__':
    root, before, after = map(Path, argv[1:])
    result = verify(root,before,after)
    out = root/'verified'
    out.mkdir(parents=True,exist_ok=True)
    write(out/'regression.json', result)
    print(result['workshop'], result['resonance']['fixtures'])
