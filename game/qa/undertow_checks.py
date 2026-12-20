"""Run Salt Archive controls on the public Glasswing binary, without steering substitutions."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
from statistics import median
import subprocess
import sys

import nightferry_routes as nf
from nightferry_routes import ss, tw, read, unpack
import sailframe_checks as suite
from frontline_render_check import write
from moonwake_regression import digest

ARCHIVE = nf.ARCHIVE
GLASS = ARCHIVE / 'glasswing/checks/regression.json'
LEAF = ARCHIVE / 'leafpress'
WORLD = 'salt-archive'


def collect(pub, root):
    root.mkdir(parents=True, exist_ok=True)
    sealed = root / 'sealed'
    suite.invoke(sys.executable, '-B', suite.QA / 'ParallaxArrivals/run.py',
                 'before', pub, root, 'Glasswing', '--world', 'salt')
    ss.WORK = tw.WORK = root
    ss.LEDGER = tw.LEDGER = sealed
    ss.boundaries(pub)
    for name in ('shelf', 'wellmark_arrivals', 'drawell_rooms', 'single', 'early', 'approach'):
        ss.driver(name, 'before', pub)
    tw.impact('before', pub)
    for key, project in [('city', suite.ROUTES), ('wheeltrack', suite.QA / 'wheeltrack_checks.csproj'),
                         ('rimshift', suite.QA / 'rimshift_checks.csproj'), ('bot', suite.QA / 'BotNavigationChecks')]:
        folder = root / key
        suite.invoke('dotnet', 'build', project, '-c', 'Release', '--artifacts-path', root / (key + '-obj'),
                     '-p:GameDir=' + str(pub), '-o', folder, '-v:q')
        if key == 'city':
            suite.invoke('dotnet', folder / 'CityDistrictRoutes.dll', '--frontlines', pub, root / 'access.json')
        elif key == 'bot':
            shutil.copyfile(pub / 'PrismYard.Server.dll', folder / 'PrismYard.Server.dll')
            bot = folder / 'BotNavigationChecks.dll'
            suite.invoke('dotnet', bot, '--salt-room-damage', pub, pub, root / 'damage.json')
            suite.invoke('dotnet', bot, '--moving-sight', WORLD, pub, pub, root / 'sight.json')
        else:
            suite.invoke('dotnet', folder / 'BotNavigationChecks.dll', pub, root / (key + '.json'))
    with suite.serve(pub, root, 7275) as url:
        suite.run('frontline_audio_check', url, '--output', root / 'audio.json', '--waiting-room')
        suite.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', root / 'walk')
        suite.run('nightferry_checks_masks', url, sealed, 'before', root / 'masks.json', '2')


def clock(pub, root):
    exe = tw.build(root / 'clock', pub, [suite.QA / 'undertow_checks.cs'])
    subprocess.run(['dotnet', exe, pub, root / 'clock.json'], check=True,
                   env=dict(os.environ, DOTNET_TieredCompilation='0'))


def timings(doc, revision, binding):
    assert doc['mapRevision'] == revision and doc['assembly'] == binding
    assert {(r['hz'], r['order']) for r in doc['reports']} == {
        (20, 'direct'), (60, 'direct'), (20, 'return'), (60, 'return'), (60, 'shelf'), (60, 'east24')}
    prior = unpack(LEAF / 'routes/anchor.json.gz')['cases']
    for row in doc['reports']:
        hz = row['hz']
        assert row['contacts'] == 1 and row['touchedAt'] == [16 if hz == 20 else 47]
        if row['order'] in ('shelf', 'east24'):
            assert row['steps'] == 606 and row['plannedAt'] == [0, 120]
        elif row['order'] == 'return':
            base = next(c for c in prior if c['hz'] == hz and c['gaze'] == 'east'
                        and c['ms'] == 1300 and c['gap'] == 50)['runs'][0]
            assert not base['held'] and base['rule'] == 'original' and not base['expire']
            assert row['steps'] == base['ticks'] and row['trace'] == base['routeHash']
            assert row['plannedAt'] == base['plans'] and row['touchedAt'] == base['hits']
        else:
            assert row['steps'] == {20: 178, 60: 593}[hz]
            assert row['plannedAt'] == [0, {20: 36, 60: 107}[hz]]
        batches = row['batches']
        assert len(batches) == 11 and all(not t['allocated'] for t in batches)
        scale = 1 / (16 * doc['frequency'])
        row['medianSteerNs'] = round(median(t['steer'] for t in batches) * scale * 1e9 / row['steps'], 2)
        row['medianPlanUs'] = round(median(t['plan'] for t in batches) * scale * 1e6 / row['plans'], 2)
    return doc


def verify(pub, root):
    def load(name):
        return read(root / (name + '.json'))

    glass = read(GLASS)
    binding = sha256((pub / 'PrismYard.Server.dll').read_bytes()).hexdigest()
    rev = glass['stations']['revisions'][WORLD][1]
    assert binding == glass['assemblies']['after'] and digest(suite.manifest(pub)) == glass['client']['after']
    old = read(LEAF / 'routes/comparison.json')['salt']
    previous = read(LEAF / 'checks/regression.json')
    revision_change = read(ARCHIVE / 'pinwing/checks/regression.json')
    assert revision_change['stations']['revisions'][WORLD] == [old['publications'][1]['mapRevision'], rev]
    assert 'depot-renderer.js' in revision_change['client']['changes']
    deck = load('sealed/before-salt')
    assert (deck['serverSha256'], deck['mapRevision']) == (binding, rev)
    assert deck['fingerprints'] == old['fingerprints'] and deck['samples'] == old['samples']
    assert len(deck['changedWhenHeld']) == 4 and deck['stoppedDelayTicks'] == {'0': 128}
    assert deck['oneTickOpenings'] == 6 and sum(deck['patrolLegs'].values()) == 98
    signatures = {}
    for name in nf.REFERENCE:
        data = load('sealed/before-' + name)
        assert data['serverSha256'] == binding and data.get('mapRevision', data.get('revision')) == rev
        signatures[name] = nf.payload(data)
        assert old['comparisons'][name] == [signatures[name]] * 2, name

    access = load('access')
    assert digest(access) == glass['routesSha256']
    cover = next(r for r in access['worlds'] if r['world'] == WORLD)
    returns = load('sealed/before-salt-returns')
    trips = returns['trips']
    assert {(r['team'], r['crouch']) for r in trips} == {(t, c) for t in ('amber', 'cyan') for c in (True, False)}
    movement = {key: sum(len(t[key]) for t in trips) for key in ('routes', 'rooms', 'crossings', 'sight')}
    movement.update(doorReturns=len(returns['doorReturns']), maxError=max(t['spawnError'] for t in trips))
    shelf = load('sealed/before-shelf')
    a1 = next(t for t in shelf['bots'] if t['redirects'])
    legs = [v for t in shelf['bots'] for v in t['legs']]
    orders = dict(count=len(legs), contacts=sum(t['contacts'] for t in legs), plans=sum(t['plans'] for t in legs),
                  rays=len(shelf['rays']), first=a1['legs'][0], events=a1['redirects'])
    assert (a1['team'], a1['seat'], orders['contacts'], orders['count']) == ('amber', 1, 1, 256)
    assert orders['first']['ticks'] == 606 and [event['tick'] for event in orders['events']] == [47, 121]
    walking, chasing = load('wheeltrack'), load('rimshift')
    assert walking['assembly'] == chasing['assembly'] == binding
    assert suite.summarise(walking['visits']) == glass['motion'] and suite.pursuit(chasing['runs']) == glass['chase']
    motion = suite.summarise([v for v in walking['visits'] if v['world'] == WORLD])
    chase = suite.pursuit([v for v in chasing['runs'] if v['world'] == WORLD])
    masks = load('masks')
    history = previous['salt']
    assert masks['revision'] == rev and len(masks['rows']) == 1015
    assert masks['poseSha256'] == history['masks']['poseSha256']
    assert digest(masks['rows']) == history['masks']['resultsSha256']
    sight = load('sight')
    assert sight == dict(history['sight'], priorRevision=rev, revision=rev, serverSha256=binding)
    damage = load('damage')
    assert damage['comparison']['passed'] and damage['before'] == damage['after']
    part = damage['after']
    assert part['serverSha256'] == binding and part['mapRevision'] == rev
    assert digest(part['damage']) == history['damageSha256'] and part['acceptedShots'] == 124696
    shots = [{k: f[k] for k in history['shots'][0]} for f in part['fixtures']]
    assert shots == history['shots']
    walks = {}
    for device, path in [('keyboard', 'walk/walk'), ('touch', 'walk/portrait/walk')]:
        trip = load(path)
        assert trip['world'] == WORLD and not trip['browserErrors']
        for k in ('hiddenAndReopened', 'resumedFromFirstStop', 'reloadedCompleted', 'replayed', 'resumedFromJournal'):
            assert trip[k]
        walks[device] = {k: trip[k] for k in previous['tours']['salt'][device]}
    assert walks == previous['tours']['salt']
    audio = load('audio')
    flags = ('defaults', 'persisted', 'stepsOnlyHasNoBedSources', 'mutedMixStops', 'turnWithoutFootsteps')
    assert not audio['pageErrors'] and audio['waitingRoom']['roomAfterClosingExplore'] == 'silent'
    assert not audio['hiddenOnNavigation']['sources'] and audio['defaults'] == dict(bed=False, steps=False)
    assert all(audio[k] == glass['audio']['after'][k] for k in flags)
    report = dict(assembly=binding, revision=rev, priorRevision=old['publications'][1]['mapRevision'],
                  referenceSha256=sha256(GLASS.read_bytes()).hexdigest(), comparisons=signatures,
                  deck={k: v for k, v in deck.items() if k not in ('examples', 'windowEdges')},
                  access=cover, movement=movement, shelf=orders, motion=motion,
                  chase=chase, moving=sight, masks=history['masks'], damageSha256=history['damageSha256'],
                  shots=shots, walks=walks, audio={k: audio[k] for k in (*flags, 'browser')},
                  timings=timings(load('clock'), rev, binding))
    write(root / 'regression.json', report)
    print('Verified Salt Archive', binding, rev)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep Python assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('publication', type=Path)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('--stage', choices=('all', 'capture', 'clock', 'verify'), default='all')
    args = parser.parse_args()
    directory, scratch = args.publication.resolve(), args.scratch.resolve()
    if args.stage in ('all', 'capture'):
        collect(directory, scratch)
    if args.stage in ('all', 'clock'):
        clock(directory, scratch)
    if args.stage in ('all', 'verify'):
        verify(directory, scratch)
