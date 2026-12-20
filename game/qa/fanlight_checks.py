"""Check two served releases, including both Cerulean Lift stories and room recipients."""
import json
import math
from pathlib import Path
from sys import argv

from frontline_render_check import write
from goldspoke_checks import stations
from hashlib import sha256
from imprint_checks import active_rooms
from punchmark_checks import modules
import sunplume_checks as prior
from urllib.request import urlopen
from moonwake_regression import digest, fields
from rimshift_checks import summarise as pursuit
from wheeltrack_checks import manifest, summarise


# Goldspoke's paired suite, allowing only the single new atlas photo verified below.
def paired(root, before, after, changed):
    def read(key):
        return json.loads((root/(key+'.json')).read_bytes())

    nav, builds, stages, rooms = {}, {}, {}, {}
    for edition, folder in [('before', before), ('after', after)]:
        data=read(edition+'-nav')
        rows=nav[edition]={r['world']:r for r in data['results']}
        assert not data['errors'] and len(rows)==24 and set(rows)=={r['world'] for r in data['liveRooms']}
        assert all(r['reachableCover'] and r['deckTraces'] and all(v['arrived'] for v in r['visits']) for r in rows.values())
        assert all(r['stalledRouteReplans'] and r['alternateLaneCells'] and r['deckTraces']==4 for r in rows.values())
        assert len(data['pulseGeometry'])==22 and data['pulseGeometry']==read('before-nav')['pulseGeometry']
        rooms[edition]=active_rooms(data)
        builds[edition]=dict(
            serverSha256=sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest(),
            rendererSha256=sha256((folder/'wwwroot/world-renderer.js').read_bytes()).hexdigest())
        stages[edition]=prior.package(folder, builds[edition])
        stages[edition]['serverSha256']=builds[edition]['serverSha256']
        for name in ('depot-renderer','world-renderer'):
            stages[edition][name]=sha256((folder/'wwwroot'/(name+'.js')).read_bytes()).hexdigest()
    assert stages['before']['layoutSha256']==stages['after']['layoutSha256']
    assert stages['before']['mapManifestSha256']==stages['after']['mapManifestSha256']
    assert all(stages['before'][key]==stages['after'][key] for key in ('world-renderer','depot-renderer'))
    assert stages['before']['plates']==stages['after']['plates']==144
    assert [fields(r,'world','mode','botCount') for r in rooms['before']]==[
        fields(r,'world','mode','botCount') for r in rooms['after']]
    race={}
    revisions={e:{v['geometryRevision'] for v in table.values()} for e,table in nav.items()}
    for suite in prior.SUITES:
        paired = read('after-'+suite)
        assert paired['baseline']==read('before-'+suite)['baseline']
        for stage, side in zip(nav,['baseline','candidate']):
            assert paired[side]['serverSha256'] == builds[stage]['serverSha256']
        assert paired['candidateBotGameplay']['navReportSha256']==sha256((root/'after-nav.json').read_bytes()).hexdigest()
        for a,b in zip(paired['baseline']['sectors'],paired['candidate']['sectors'],strict=True):
            assert all(a[k]==b[k] for k in ('name','summary','sides','legs'))
            assert a['mapRevision'] in revisions['before'] and b['mapRevision'] in revisions['after']
            name=a['name']
            row=dict(**fields(a['summary'],'races','cyanFirstEntries','amberFirstEntries','tiedEntries',
                              'medianFirstContactSeconds','medianFirstDeckSeconds'),
                     outcomeSha256=digest(fields(a,'name','summary','sides','legs')))
            assert race.setdefault(name,row)==row
    assert len(race)==24 and sum(r['races'] for r in race.values())==3072
    def match(key):
        a,b = [read(e+'-'+key) for e in nav]
        assert a==b,key
        return b
    def both(label):
        return [read(e+'-'+label) for e in nav]
    visits = {k:r['visits'] for k,r in nav['after'].items()}
    assert visits == {k:r['visits'] for k,r in nav['before'].items()}
    assert sum(map(len,visits.values()))==2368
    assert set(v['team'] for rows in visits.values() for v in rows)=={'cyan','amber'}
    assert all(len({(r['team'],r['slot']) for r in rows})==16 for rows in visits.values())
    route = match('routes')
    assert all([t['spawnSlots'] for t in w['teams']]==[8,8] for w in route['worlds'])
    assert len(route['worlds'])==24 and sum(w['coverCount'] for w in route['worlds'])==150
    assert len(read('balance'))==24 and all(r['baseLines']==r['sectorLines'] for r in read('balance'))
    paths = read('paths')
    assert len(paths)==286 and sum(p['matchingFrames'] for p in paths)==196788
    for key in ('exit','walks'):
        assert (root/f'before-{key}.txt').read_bytes() == (root/f'after-{key}.txt').read_bytes()
    walks = (root/'after-walks.txt').read_bytes()
    assert '22 walks, 76 stops, 9002 matching camera frames' in walks.decode('utf-16' if walks.startswith(b'\\xff\\xfe') else 'utf-8-sig')
    assert len(match('direct'))==24
    audio = dict(zip(nav,both('audio')))
    for stage, v in audio.items():
        assert v['defaults']==dict(bed=False,steps=False) and v['persisted'] and v['mutedMixStops']
        assert v['stepsOnlyHasNoBedSources'] and not v['hiddenOnNavigation']['sources'] and not v['pageErrors']
        assert v['waitingRoom']['roomAfterClosingExplore']=='silent'
    fixed=read('static')['sectors']
    lights=read('lighting')['worlds']
    assert len(lights)==len(fixed)==24 and not any(r['differences'] for r in fixed)
    assert all(h['culledPixelDifferences']==h['cachedPixelDifferences']==0 for r in lights for h in r['headings'])
    return dict(worlds=24, starts=384, routesSha256=digest(route), cover=150, visits=2368,
                visitHashByWorld={k:digest(v) for k,v in visits.items()}, races=race,
                maximumOffsetM=max(v['missMetres'] for rows in visits.values() for v in rows),
                liveRooms=rooms, files=stages, audio=audio, staticFrames=sum(r['frames'] for r in fixed),
                floorChecks=sum(r['floorSamples'] for r in fixed), lightingHeadings=sum(len(r['headings']) for r in lights),
                guidedWalks=22, stops=76, guidedFrames=9002, directedPaths=286, pairedFrames=196788,
                storyExits=24, stations=stations(read,nav,changed),
                deckRays=sum(v['deckTraces'] for v in nav['after'].values()),
                coverChecks=read('after-nav')['pulseGeometry'], walkModulesSha256=modules(before,after))


def visits(read, stage_index, script, count):
    records = read('before-' + script), read('after-' + script)
    assert records[0] == records[1], script
    assert {r['width'] for r in records[0]} == {320, 1120}
    summary = []
    for row in records[0]:
        stops = row['visits']
        assert not row['errors'] and len(stops) == count
        assert row['touchEmulation'] == (row['width'] == 320)
        assert min(v['sceneHeight'] for v in stops) >= 120
        steps = [v['step'] for v in stops]
        assert set(steps) == set(stage_index)
        details = dict(width=row['width'], touch=row['touchEmulation'], steps=steps,
                       visits=count, transcriptSha256=digest(stops))
        if 'edges' in row:
            assert row['edges'] == 22
            assert {v['still'] for v in stops if 'still' in v} == {False, True}
            details.update(edges=row['edges'], reduced=[v['step'] for v in stops if v['reduced']])
        else:
            assert [v['stage'] for v in stops].count('delivered') == 2
            details.update(stages=[v['stage'] for v in stops])
        walks = [v['walk'] for v in stops if 'walk' in v]
        assert min(v['clearance'] for v in walks) > .45
        details.update(minClearance=min(v['clearance'] for v in walks), groundProbes=len(walks))
        summary.append(details)
    return summary


def lift(read, revisions):
    light = visits(read, 'corner red gold retry moon sun wait alarm ride hint home'.split(), 'light/wickglass', 42)
    supplies = visits(read, 'pack brake drum steps stairs hook half top sent'.split(), 'lift/handline', 27)
    stairs = read('stairs')
    assert [stairs['before'], stairs['after']] == revisions and len(stairs['trials']) == 18
    assert abs(stairs['lampContactZ'] - 17.43) < .001 and stairs['bypassZ'] > 19.9
    way = read('before-way/explore-walk')
    assert way == read('after-way/explore-walk')
    assert len(way['to-stair']['walked']) == len(way['to-shelter']['walked']) == 16
    panels = {}
    for scene in ('clinic-pulleys', 'brake-drum'):
        rows = [read(side + '-panels/' + scene) for side in ('before', 'after')]
        assert len(rows[0]) == 2 and {v['width'] for v in rows[0]} == {320, 1120}
        panels[scene] = []
        for a, b in zip(*rows, strict=True):
            assert [a.pop('revision'), b.pop('revision')] == revisions
            # Forward input is held until the browser detects 18 cm of motion.
            # The interaction suite verifies each exact returned camera in its own run.
            moved = 'restoredMovedCrew' if scene == 'clinic-pulleys' else 'restoredMovedMachine'
            origin = a[moved.replace('Moved', 'Magnified')]
            endpoints = [pair.pop(moved) for pair in (a, b)]
            distances = []
            for p in endpoints:
                dx, dz = p['x'] - origin['x'], p['z'] - origin['z']
                assert not p['zoom'] and not p['crouch']
                assert abs(p['yaw'] - origin['yaw']) < 1e-10
                assert abs(dx*math.cos(p['yaw']) - dz*math.sin(p['yaw'])) < 1e-8
                distance = dx*math.sin(p['yaw']) + dz*math.cos(p['yaw'])
                assert distance > .18
                distances.append(round(distance, 6))
            assert a == b and a['world'] == 'lisbon' and not a['pageErrors']
            assert a['scenicReturn'] and a['directOutpostReturn'] and a['directTourExit']
            assert a['travel']['clearance'] > .45
            controls = fields(a, 'width', 'touch', 'travel', 'viewpoint', 'postcard',
                              'scenicReturn', 'directOutpostReturn', 'directTourExit')
            panels[scene].append(dict(**controls, inputMetres=distances))
    return dict(lightPath=light, carrySupplies=supplies, panels=panels, steps=stairs, wayfinding=way)


def combat(read, revisions, hashes):
    report = read('damage')
    assert len(report['aims']) == 109 and report['comparison']['passed']
    assert not report['comparison']['newlyDamagingSamples']
    sections = ['before', 'after']
    a, b = [report[side] for side in sections]
    assert a['acceptedShots'] == b['acceptedShots'] == 137776
    assert a['damage'] == b['damage'] and a['fixtures'] == b['fixtures']
    assert [a['mapRevision'], b['mapRevision']] == revisions
    assert [a['serverSha256'], b['serverSha256']] == hashes
    groups = [fields(t, 'fixture', 'acceptedShots', 'damagingShots', 'intendedHits', 'interveningHits')
              for t in b['fixtures']]
    assert [t['acceptedShots'] for t in groups] == [55808, 55808, 23544, 2616]
    live = {}
    for tag, revision, sha in zip(sections, revisions, hashes, strict=True):
        observed = read(tag + '-rooms')
        assert observed['serverSha256'] == sha
        rows = observed['observations']
        assert len(rows) == 4 and {(r['mode'], r['sample']) for r in rows} == {
            ('classic', 1), ('classic', 2), ('gun-game', 1), ('gun-game', 2)}
        live[tag] = []
        for r in rows:
            assert r['MapRevision'] == revision and r['elapsedSeconds'] >= 90 and r['snapshots'] > 0
            assert r['deviceUsers'] and r['botToBotImpacts']
            live[tag].append(fields(r, 'mode', 'sample', 'elapsedSeconds', 'snapshots', 'deviceUsers',
                                    'botToBotImpacts', 'firstObservedSeconds'))
    return dict(rooms=live, method=report['method'], limits=report['limits'],
                damageSha256=digest(a['damage']), shots=a['acceptedShots'], fixtures=groups,
                newDamage=report['comparison']['newlyDamagingSamples'])


def bakery(read):
    runs = {}
    for folder, device in (('walk', 'keyboard'), ('portrait/walk', 'touch')):
        for stage in ('before', 'after'):
            r = read(f'{stage}-walk/{folder}')
            flags = ('hiddenAndReopened', 'resumedFromFirstStop', 'reloadedCompleted',
                     'replayed', 'restoredLegacyYerevanCheckpoint')
            assert r['world'] == 'lisbon' and r['input'] == device and not r['browserErrors']
            assert all(r[k] for k in flags) and len(r['stops']) == 3
            controls = fields(r, 'input', 'stops', 'finishClue', *flags)
            assert runs.setdefault(device, controls) == controls
    return runs


def compare(work, before, after, url, played):
    def read(key):
        return json.loads((work / (key + '.json')).read_bytes())

    result = paired(work, before, after, {'lisbon'})
    revisions = result['stations']['revisions']['lisbon']
    hashes = [result['files'][i]['serverSha256'] for i in ('before', 'after')]
    old, new = manifest(before), manifest(after)
    changes = sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))
    plate = 'assets/sector-atlas/16-front-now.webp'
    allowed = {f'assets/worlds/lisbon/{name}.js{ext}' for name in ['fanlight', 'wickglass']
               for ext in ('', '.gz', '.br')}
    assert set(changes) == allowed | {plate}, changes
    with urlopen(url.rstrip('/') + '/' + plate, timeout=30) as response:
        served = sha256(response.read()).hexdigest()
    assert served == sha256((after / 'wwwroot' / plate).read_bytes()).hexdigest()
    result['atlas'] = dict(before=old[plate], after=new[plate], servedSha256=served, unchanged=143)
    if played != after:
        # The recorded gameplay probes preceded a one-file atlas refresh.
        trial = manifest(played)
        assert [k for k in trial.keys() | new.keys() if trial.get(k) != new.get(k)] == [plate]
        assert trial[plate] == old[plate]
        assert sha256((played/'PrismYard.Server.dll').read_bytes()).hexdigest() == hashes[1]
        result['atlas']['playedClientSha256'] = digest(trial)
    result['client'] = dict(changes=changes, before=digest(old), after=digest(new))
    result['cerulean'] = lift(read, revisions)
    result['cerulean']['bakery'] = bakery(read)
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
    progress = read('progress')
    assert progress['total'] == 98 and len(progress['checkpoints']) == 22
    result['walkProgress'] = dict(states=98, keys=22, bakery=progress['checkpoints']['lisbon'], sha256=digest(progress))
    return result


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable Python assertions.')
    scratch, old_game, new_game = (Path(arg).resolve() for arg in argv[1:4])
    played = Path(argv[5]).resolve() if len(argv) > 5 else new_game
    summary = compare(scratch, old_game, new_game, argv[4], played)
    out = scratch / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', summary)
    print('Passed 24 worlds, Light path, Carry supplies, the marked stair and the two outpost panels.')
