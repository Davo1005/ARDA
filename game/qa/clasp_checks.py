"""Compare released Coalclay routes, actor coverage and the Clasp build."""
import gzip
from hashlib import sha256
import json
from pathlib import Path
from sys import argv

from coalclay_motion_check import MODES, capture, cases, load, native, write
from moonwake_regression import digest
import sunplume_checks as prior

ARCHIVE = prior.ARCHIVE
WORLD = prior.WORLD


def van_routes(data):
    routes = [r for r in data['routes'] if r['lane'] in ('van-east', 'van-west')]
    assert len(routes) == 16 and all(len(r['frames']) == 28 for r in routes)
    return routes


def van(edition, publication, url, work):
    work.mkdir(parents=True,exist_ok=True)
    native(publication, work, edition)
    data = load(work/f'{edition}-native.json')
    data['routes'] = van_routes(data)
    with gzip.open(ARCHIVE/'inputs/after-cover.json.gz') as f:
        assert data['routes'] == van_routes(json.load(f))
    for mode in MODES:
        capture(url, data, work, edition, mode)


def edge(edition, url, nav, work):
    seated = load(nav/'van.json')
    probes = load(nav/'probes.json')['shots']
    approached = [probes[i] for i in (0,1,2,3,20,21,22,23)]
    assert len(seated) == 132 and all(p['index'] == 47 for p in approached)
    frames = []
    for shot in [*seated,*approached]:
        assert shot['clear'] == shot['visible'] == (shot['victim'] == shot['to'])
        def pose(key, ident):
            team = 'cyan' if shot[key] == 'c1' else 'amber'
            target = key=='to'
            point = shot['target' if target else 'origin']
            return dict(**point, y=0, id=ident, team=team, modelId=shot.get('model','wayfinder'),
                        yaw=shot['yaw']+(3.141592653589793 if target else 0), grounded=True,
                        crouching=shot['low'], activeSlot=19, spawnSequence=1, walkAmount=0, walkPhase=0)
        frames.append(dict(tick=0,camera=pose('from','observer'),actor=pose('to','rival'),pulseReaches=shot['clear']))
    data=load(work/f'van/{edition}-native.json')
    data['routes']=[dict(lane='nose',dir='paired',posture='matched',frames=frames)]
    folder=work/'nose'
    folder.mkdir(exist_ok=True)
    write(folder/f'{edition}.json',frames)
    for mode in ('360-off','360-on'):
        capture(url,data,folder,edition,mode)


def verify_nose(root):
    a, b = [load(root/f'nose/{stage}.json') for stage in ('before','after')]
    assert a == b and len(a)==140
    modes = {}
    for mode in ('360-off','360-on'):
        before, after = [load(root/f'nose/{stage}/{mode}.json')['nose/paired/matched']
                         for stage in ('before','after')]
        values = []
        for i,(f,x,y) in enumerate(zip(a,before,after,strict=True)):
            assert x['unobstructed']==y['unobstructed']>0
            values.append(dict(index=i,pulse=f['pulseReaches'],was=x['body'],now=y['body'],
                               changed=x['bodyHash']!=y['bodyHash'],lost=bool(x['onBody'] and not y['onBody'])))
        assert all(r['now'] > 0 and not r['lost'] for r in values if r['pulse'])
        modes[mode]=dict(masks=len(a), pulses=sum(r['pulse'] for r in values),
                         visible=sum(r['now']>0 for r in values),
                         minVisibleOnPulse=min(r['now'] for r in values if r['pulse']),
                         changed=sum(r['changed'] for r in values),
                         reductions=sum(r['was']>r['now'] for r in values),
                         lost=[r['index'] for r in values if r['lost'] or r['was']>0 and not r['now']],
                         beforeHash=digest(before),afterHash=digest(after),edges=values[-8:])
    return dict(modes=modes, inputsSha256=digest(a))


def verify_van(root, info):
    a,b = [load(root/f'van/{stage}-native.json') for stage in info]
    for stage, data in zip(info, [a,b]):
        assert data['revision'] == info[stage]['revision'] and data['serverSha256'] == info[stage]['serverSha256']
    assert van_routes(a) == van_routes(b)
    labels = {name: r['frames'] for name,r in cases(a).items() if name.startswith('van-')}
    assert len(labels) == 16
    modes = {}
    for mode in MODES:
        before, after = [load(root/f'van/{e}/{mode}.json') for e in info]
        assert set(before) == set(after) == set(labels)
        mask = {}
        for name, frames in labels.items():
            for f,x,y in zip(frames,before[name],after[name],strict=True):
                assert x['unobstructed'] == y['unobstructed'] > 0
                mask[f"{name}/{f['tick']}"] = dict(pulse=f['pulseReaches'], before=x, after=y)
        changed = [dict(key=k, pulse=r['pulse'], was=r['before']['body'], now=r['after']['body'])
                   for k,r in mask.items() if r['before']['bodyHash'] != r['after']['bodyHash']]
        natural = [k for k,r in mask.items() if r['before']['colourDeltaHash'] != r['after']['colourDeltaHash']]
        drops = [k for k,r in mask.items() if r['before']['onBody'] and not r['after']['onBody']]
        assert len(mask)==448 and len(changed)==55
        assert all(not v['pulse'] or v['after']['body'] and v['after']['onBody'] for v in mask.values())
        modes[mode] = dict(frames=len(mask), pulses=sum(r['pulse'] for r in mask.values()),
                           occupied=sum(r['after']['body']>0 for r in mask.values()),
                           visibleOnPulse=sum(r['pulse'] and r['after']['body']>0 for r in mask.values()),
                           lostActorColour=drops, changes=changed, colourChanges=natural, sha256=digest(mask))
    return dict(routes=len(labels), nativeSha256=digest(labels), modes=modes)


def check_stations(read, nav):
    a, b = [read(e+'-views') for e in nav]
    assert set(a)==set(b)==set(nav['before'])==set(nav['after']) and len(a)==24
    assert {k for k in a if a[k]['revision']!=b[k]['revision']} == {WORLD}
    changed = []
    for world in a:
        x,y = a[world],b[world]
        for entry,stage in zip((x,y),nav):
            assert entry['revision']==nav[stage][world]['geometryRevision']
        for name in ('actor','rigs','color'):
            assert x[name] == y[name]
        for rig, choice in zip(y['rigs'],prior.RIVALS,strict=True):
            assert (rig['team'],rig['model'],rig['slot'])==choice
            assert len(rig['samples'])==6
            assert {(s['tier'],s['crouching']) for s in rig['samples']}=={
                (tier, low) for tier in [0,.5,1] for low in [True,False]}
            assert all(0<s['visible']<=s['silhouette'] and len(s['visibleHash'])==len(s['fullHash'])==64
                       for s in rig['samples'])
        frames = y['color']['frames']
        assert set(frames)=={'WebGL','Canvas'} and all(len(set(v))==len(v)==2 for v in frames.values())
        for stop in ('crew','cover','machine'):
            first,second = x[stop],y[stop]
            assert {k:v for k,v in first.items() if k!='hashes'}=={k:v for k,v in second.items() if k!='hashes'}
            assert second['clearance']>.45 and second['moved']>=.75 and len(second['hashes'])==2
            for i,(old,new) in enumerate(zip(first['hashes'],second['hashes'],strict=True)):
                if old!=new:
                    changed.append(dict(world=world, stop=stop, zoom=i+1, before=old, after=new))
    assert [(p['world'],p['stop'],p['zoom']) for p in changed]==[(WORLD,'crew',1),(WORLD,'crew',2)]
    return dict(places=len(a)*3, unchangedRgba=len(a)*6-len(changed), changedRgba=changed,
                resolution=[800,450], maskResolution=[480,270], rigs=prior.RIVALS,
                actorMasks=len(a)*len(prior.RIVALS)*6, referenceMasks=len(a)*len(prior.RIVALS)*6,
                naturalFramesPerRenderer=len(a)*2, beforeSha256=digest(a), afterSha256=digest(b))


def verify(root, before, after, out):
    def read(key):
        return load(root/(key+'.json'))

    nav, builds, stages, rooms = {}, {}, {}, {}
    for edition, folder in [('before', before), ('after', after)]:
        data=read(edition+'-nav')
        rows=nav[edition]={r['world']:r for r in data['results']}
        assert not data['errors'] and len(rows)==24 and set(rows)=={r['world'] for r in data['liveRooms']}
        assert all(r['reachableCover'] and r['deckTraces'] and all(v['arrived'] for v in r['visits']) for r in rows.values())
        rooms[edition] = len(data['liveRooms'])
        builds[edition]=dict(revision=rows[WORLD]['geometryRevision'],
            serverSha256=sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest(),
            rendererSha256=sha256((folder/'wwwroot/world-renderer.js').read_bytes()).hexdigest())
        stages[edition]=prior.package(folder, builds[edition])
    assert stages['before']['layoutSha256']==stages['after']['layoutSha256']
    assert stages['before']['mapManifestSha256']==stages['after']['mapManifestSha256']
    assert builds['before']['rendererSha256']==builds['after']['rendererSha256']
    race={}
    for suite in prior.SUITES:
        paired = read('after-'+suite)
        assert paired['baseline']==read('before-'+suite)['baseline']
        for stage, side in zip(nav,['baseline','candidate']):
            assert paired[side]['serverSha256'] == builds[stage]['serverSha256']
        for a,b in zip(paired['baseline']['sectors'],paired['candidate']['sectors'],strict=True):
            assert all(a[k]==b[k] for k in ('name','summary','sides','legs'))
            race[a['name']]=b['summary']['races']
    assert len(race)==24 and sum(race.values())==3072
    def match(key):
        a,b = [read(e+'-'+key) for e in nav]
        assert a==b,key
        return b
    def both(label):
        return [read(e+'-'+label) for e in nav]
    visits = {k:r['visits'] for k,r in nav['after'].items()}
    assert visits == {k:r['visits'] for k,r in nav['before'].items()}
    assert sum(map(len,visits.values()))==2368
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
    for a in ('walk/walk','walk/portrait/walk'):
        for v in both(a):
            assert v['resumedFromFirstStop'] and v['replayed'] and v['reloadedCompleted'] and not v['browserErrors']
        assert both(a)[0]['stops']==both(a)[1]['stops']
    audio = dict(zip(nav,both('audio')))
    for stage, v in audio.items():
        assert v['defaults']==dict(bed=False,steps=False) and v['persisted'] and v['mutedMixStops']
        assert v['stepsOnlyHasNoBedSources'] and not v['hiddenOnNavigation']['sources'] and not v['pageErrors']
        assert v['waitingRoom']['roomAfterClosingExplore']=='silent'
        tabs=read(stage+'-atlas/glint-atlas')['runs']
        assert {t['width'] for t in tabs}=={320,1120} and all(len(t['checked'])==72 and not t['issues'] for t in tabs)
    gates=both('gate')
    assert gates[0]['signs']==gates[1]['signs'] and gates[0]['results']==gates[1]['results']
    gateMasks=sum(len(r['masks']) for r in gates[1]['results'])
    assert gateMasks==720
    sight=read('sight')
    assert sight['samples']==92160 and not any(sight[k] for k in ('screened','exposed','positionChanges','relocatedSamples'))
    assert [sight['priorRevision'],sight['revision']] == [e['revision'] for e in builds.values()]
    fixed=read('static')['sectors']
    lights=read('lighting')['worlds']
    assert len(lights)==len(fixed)==24 and not any(r['differences'] for r in fixed)
    assert all(h['culledPixelDifferences']==h['cachedPixelDifferences']==0 for r in lights for h in r['headings'])
    van=verify_van(root,builds)
    report=dict(releases=builds, files=stages, rooms=rooms, worlds=24, starts=384, cover=150, visits=2368,
                routesSha256=digest(route), visitsSha256=digest(visits), races=race,
                guidedWalks=22, stops=76, guidedFrames=9002, directedPaths=286, pairedFrames=196788,
                storyExits=24, atlasWidths=[320,1120], audio=audio, staticFrames=sum(r['frames'] for r in fixed),
                floorChecks=sum(r['floorSamples'] for r in fixed), stations=check_stations(read,nav),
                bird=prior.clocks(root,read), gateMasks=gateMasks, gateSha256=digest(gates[1]['results']),
                corner=prior.market_lane(read,{e:dict(revision=v['yerevan']['geometryRevision']) for e,v in nav.items()}),
                sight=sight, kiln=prior.verify_kiln(root,read,builds), routes=prior.routes(root,read,builds), van=van, nose=verify_nose(root))
    prior.performance(root,out,read,builds)
    write(out/'regression.json',report)
    print('Verified paired controls and replay.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Please enable assertions')
    if len(argv) == 6 and argv[1] == 'van':
        van(argv[2], Path(argv[3]), argv[4], Path(argv[5]))
    elif len(argv) == 6 and argv[1] == 'edge':
        edge(argv[2], argv[3], Path(argv[4]), Path(argv[5]))
    elif len(argv) == 6 and argv[1] == 'verify':
        verify(*map(Path,argv[2:]))
    else:
        raise SystemExit('Expected van EDITION PACKAGE URL SCRATCH, edge EDITION URL NAV SCRATCH or verify SCRATCH BEFORE AFTER OUTPUT')
