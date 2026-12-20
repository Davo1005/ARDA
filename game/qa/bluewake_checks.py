"""Pair Keelturn and Bluewake. Reject any unrelated changes to published worlds or controls."""
from hashlib import sha256
import json
from math import dist
from pathlib import Path
from sys import argv
from urllib.request import urlopen

from fanlight_checks import paired, bakery, combat, lift
from frontline_render_check import write
from keelturn_checks import sight
from moonwake_regression import digest, SUITES
from rimshift_checks import summarise as pursuit
from station_walk_check import WALKS
from wheeltrack_checks import manifest, summarise

WORLD = 'lisbon'
SIDES = ('before', 'after')


def compare(root, before, after, urls, played):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    def served(url, path):
        with urlopen(url.rstrip('/') + '/' + path, timeout=30) as response:
            return response.read()

    history = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/keelturn/checks/regression.json'
    prior = json.loads(history.read_bytes())
    result = paired(root, before, after, {WORLD})
    revisions = result['stations']['revisions']
    hashes = [result['files'][tag]['serverSha256'] for tag in SIDES]
    old, new = manifest(before), manifest(after)
    changes = sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))
    script = 'assets/worlds/lisbon/fanlight.js'
    plate = 'assets/sector-atlas/16-front-now.webp'
    allowed = {script+suffix for suffix in ('', '.br', '.gz')}
    updated = [plate] if old[plate] != new[plate] else []
    assert set(changes) == allowed | set(updated), changes
    assert (result['files']['before']['plateManifestSha256'] ==
            result['files']['after']['plateManifestSha256']) == (not updated)
    for i,(url,files) in enumerate(zip(urls,(old,new),strict=True)):
        for key,pair in revisions.items():
            assert json.loads(served(url,'api/arena?world='+key))['mapRevision'] == pair[i]
        for path in (script,plate):
            assert sha256(served(url,path)).hexdigest() == files[path]
    result['client'] = dict(changes=changes, before=digest(old), after=digest(new), servedLiftScript=new[script])
    result['atlas'] = dict(unchanged=144-len(updated), updated=updated, servedFrontSha256=new[plate])
    if played != after:
        pilot = manifest(played)
        assert {k for k in pilot.keys() | new.keys() if pilot.get(k) != new.get(k)} <= set(updated)
        assert sha256((played/'PrismYard.Server.dll').read_bytes()).hexdigest() == hashes[1]
        result['atlas']['playedClientSha256'] = digest(pilot)
    assert hashes[0] == prior['publications']['after']['serverSha256']
    assert result['client']['before'] == prior['identicalClient']['sha256']
    assert result['stations']['beforeSha256'] == prior['retainedViews']['afterSha256']
    assert result['routesSha256'] == prior['routesSha256']
    assert {k:v[0] for k,v in revisions.items()} == prior['revisions']
    result['priorReportSha256'] = sha256(history.read_bytes()).hexdigest()

    # Whole-engine control. Both publications run with their own binaries.
    for stage,sha in zip(SIDES,hashes,strict=True):
        motion, chase = read(stage+'-motion'), read(stage+'-chase')
        assert motion['assembly'] == chase['assembly'] == sha
        if stage == 'before':
            baseline = motion['visits'], chase['runs']
        else:
            assert (motion['visits'],chase['runs']) == baseline
    result['motion'] = summarise(motion['visits'])
    result['chase'] = pursuit(chase['runs'])
    assert result['motion'] == prior['visits']['after']
    assert result['chase'] == prior['pursuits']['after']
    directions = {s+'-directions':read(s+'-directions') for s in SIDES}
    # Check each lane against its own revision before comparing the raw XYZ and ray arrays.
    for i,log in enumerate(directions.values()):
        for lane in log['recordings']:
            assert lane['MapRevision'] == revisions[lane['Key']][i]
            lane['MapRevision'] = revisions[lane['Key']][0]
    a,b = (log['turns'] for log in directions.values())
    assert len(a) == len(prior['turns']['unchangedContacts']) == 27 and a == b
    result['contactTraces'] = dict(count=len(a), sha256=digest(a))
    result['movingSight'] = sight(directions.__getitem__, hashes, prior['revisions'])
    assert result['movingSight'] == prior['movingSight']
    for suite in SUITES:
        race = read('after-'+suite)
        for key,value in race['baseline'].items():
            if key.endswith('Centre'):
                assert value == race['candidate'][key]
        for sector in race['baseline']['sectors']:
            assert prior['raceHashByWorld'][sector['name']] == digest(sector)
    progress = read('progress')
    assert progress['total'] == 98 and len(progress['checkpoints']) == 22
    assert digest(progress) == prior['walkProgress']['sha256']
    result['walkProgress'] = dict(states=98, keys=22, bakery=progress['checkpoints'][WORLD], sha256=digest(progress))
    assert all(v['turnWithoutFootsteps'] for v in result['audio'].values())

    rev = revisions[WORLD]
    local = result['cerulean'] = lift(read, rev)
    local['bakery'] = bakery(read)
    for device,folder in [('keyboard','walk'),('touch','portrait/walk')]:
        for stage in SIDES:
            feet = read(stage+'-walk/'+folder)['feet']
            distances = [dist((x,z),stop) for (x,_,z),(_,stop) in zip(feet,WALKS[WORLD]['stops'],strict=True)]
            assert max(distances) < 1.7
            local['bakery'][device][stage] = dict(feet=feet, distancesMetres=distances)
    local['combat'] = combat(read,rev,hashes)
    local['visits'] = summarise([r for r in motion['visits'] if r['world']==WORLD])
    local['pursuits'] = pursuit([r for r in chase['runs'] if r['world']==WORLD])
    local['cover'] = next(row for row in read('after-routes')['worlds'] if row['world']==WORLD)
    moving = local['moving'] = read('sight')
    assert [moving['priorRevision'], moving['revision']] == rev
    assert moving['samples'] == 92160 and moving['serverSha256'] == hashes[1]
    assert not any(moving[k] for k in ('screened','exposed','positionChanges','relocatedSamples'))
    assert moving['unchangedVisible'] == sum(result['movingSight']['byLane'][WORLD+'/'+ab]['visible']
                                              for ab in ('AB','BA'))
    return result


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable Python assertions.')
    scratch, first, final = (Path(arg).resolve() for arg in argv[1:4])
    played = Path(argv[6]).resolve() if len(argv) > 6 else final
    report = compare(scratch, first, final, argv[4:6], played)
    output = scratch / 'verified'
    output.mkdir(exist_ok=True)
    write(output/'regression.json',report)
    print('Passed all 24 worlds, the Bakery walk, Light path and Carry supplies.')
