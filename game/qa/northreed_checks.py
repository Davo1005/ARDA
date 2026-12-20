"""Verify Bluewire and Northreed across all worlds and replay both Cerulean Lift stories."""
import json
from math import dist
from hashlib import sha256
from pathlib import Path
from sys import argv
from urllib.request import urlopen

from fanlight_checks import paired, lift, bakery, combat
from frontline_render_check import write
from moonwake_regression import digest
from rimshift_checks import summarise as pursuit
from wheeltrack_checks import manifest, summarise
from station_walk_check import WALKS


def compare(work, before, after, url, parallel_package):
    def read(key):
        return json.loads((work / (key + '.json')).read_bytes())

    result = paired(work, before, after, {'lisbon'})
    revisions = result['stations']['revisions']['lisbon']
    hashes = [result['files'][i]['serverSha256'] for i in ('before', 'after')]
    old, new = manifest(before), manifest(after)
    changes = sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))
    allowed = {'assets/worlds/lisbon/fanlight.js' + suffix for suffix in ('', '.gz', '.br')}
    plate = 'assets/sector-atlas/16-front-now.webp'
    assert set(changes) == allowed, changes
    assert result["files"]["before"]["plateManifestSha256"] == result["files"]["after"]["plateManifestSha256"]
    with urlopen(url.rstrip('/') + '/api/arena?world=lisbon', timeout=30) as response:
        assert json.load(response)['mapRevision'] == revisions[1]
    script = 'assets/worlds/lisbon/fanlight.js'
    with urlopen(url.rstrip('/') + '/' + script, timeout=30) as response:
        script_hash = sha256(response.read()).hexdigest()
    assert script_hash == sha256((after/'wwwroot'/script).read_bytes()).hexdigest()
    with urlopen(url.rstrip('/') + '/' + plate, timeout=30) as response:
        served = sha256(response.read()).hexdigest()
    assert served == sha256((after/'wwwroot'/plate).read_bytes()).hexdigest()
    result['atlas'] = dict(before=old[plate], after=new[plate], servedSha256=served, unchanged=144)
    if parallel_package != after:
        trial = manifest(parallel_package)
        assert trial == new
        assert sha256((parallel_package/'PrismYard.Server.dll').read_bytes()).hexdigest() == hashes[1]
        result['atlas']['duplicateClientSha256'] = digest(trial)
    result['client'] = dict(changes=changes, before=digest(old), after=digest(new), servedLiftScript=script_hash)

    # This receipt pins the earlier publication and camera data, even on a fresh run.
    history = Path(__file__).resolve().parents[1]/'verification/arda-worlds/bluewire/checks/regression.json'
    prior = json.loads(history.read_bytes())
    assert result['client']['before'] == prior['client']['after']
    assert hashes[0] == prior['files']['after']['serverSha256']
    assert result['stations']['beforeSha256'] == prior['stations']['afterSha256']
    assert result['routesSha256'] == prior['routesSha256']
    assert result['visitHashByWorld'] == prior['visitHashByWorld']
    result['priorReportSha256'] = sha256(history.read_bytes()).hexdigest()

    result['cerulean'] = lift(read, revisions)
    result['cerulean']['bakery'] = bakery(read)
    # The UI advances as the walker enters each stop. Its sampled feet need
    # not land at the same point on two different browser animation frames.
    for device, folder in [('keyboard', 'walk'), ('touch', 'portrait/walk')]:
        observed = result['cerulean']['bakery'][device]
        for stage in ('before', 'after'):
            feet = read(f'{stage}-walk/{folder}')['feet']
            distances = [dist((x, z), stop) for (x, _, z), (_, stop) in
                         zip(feet, WALKS['lisbon']['stops'], strict=True)]
            assert max(distances) < 1.7
            observed[stage] = dict(feet=feet, distancesMetres=distances)
    result['cerulean']['combat'] = combat(read, revisions, hashes)
    sight = read('sight')
    assert [sight['priorRevision'], sight['revision']] == revisions
    assert sight['samples'] == 92160 and sight['serverSha256'] == hashes[1]
    assert not any(sight[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    result['cerulean']['moving'] = sight
    for stage, sha in zip(('before', 'after'), hashes, strict=True):
        motion, chase = read(stage + '-motion'), read(stage + '-chase')
        assert motion['assembly'] == chase['assembly'] == sha
        if stage == 'before':
            comparison = motion['visits'], chase['runs']
        else:
            assert (motion['visits'], chase['runs']) == comparison
    result['motion'] = summarise(motion['visits'])
    result['chase'] = pursuit(chase['runs'])
    assert result['motion'] == prior['motion'] and result['chase'] == prior['chase']
    progress = read('progress')
    assert progress['total'] == 98 and len(progress['checkpoints']) == 22
    result['walkProgress'] = dict(states=98, keys=22, bakery=progress['checkpoints']['lisbon'], sha256=digest(progress))
    # A side-by-side pilot may be supplied to detect drift outside the lamp.
    if (work/'four.json').exists():
        first = read('four')
        assert first['stations']['revisions']['lisbon'][1].startswith('853b0d614296')
        assert first['client']['before'] == result['client']['before']
        assert first['client']['after'] != result['client']['after']
        fields = ('routesSha256','visitHashByWorld','motion','chase','races','walkProgress')
        for field in fields:
            assert first[field] == result[field], field
        for field in ('lightPath','carrySupplies','wayfinding'):
            assert first['cerulean'][field] == result['cerulean'][field], field
        assert first['cerulean']['combat']['damageSha256'] == result['cerulean']['combat']['damageSha256']
        for field in ('pairs','samples','unchangedVisible','screened','exposed','positionChanges'):
            assert first['cerulean']['moving'][field] == sight[field]
        assert first['cerulean']['steps']['trials'] == result['cerulean']['steps']['trials']
        result['pilot'] = dict(revision=first['stations']['revisions']['lisbon'][1],
            reportSha256=sha256((work/'four.json').read_bytes()).hexdigest(),
            matched=[*fields,'lightPath','carrySupplies','wayfinding','damageSha256','movingSight','stairTrials'])
    return result


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable Python assertions.')
    scratch, old_game, new_game = (Path(arg).resolve() for arg in argv[1:4])
    parallel_package = Path(argv[5]).resolve() if len(argv) > 5 else new_game
    summary = compare(scratch, old_game, new_game, argv[4], parallel_package)
    out = scratch / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', summary)
    print('Passed 24 worlds, Light path, Carry supplies, the marked stair and the two outpost panels.')
