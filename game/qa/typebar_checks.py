"""Check Typebar against Drydock, including the Amber slot 4 turn and independent Ink controls."""
from collections import Counter
from itertools import zip_longest
from hashlib import sha256
from math import dist, remainder, tau, degrees
from base64 import b64decode
from struct import iter_unpack
import json
from pathlib import Path
from sys import argv
from urllib.request import urlopen

from drawell_regression import package
from frontline_render_check import write
from imprint_checks import active_rooms, ink_checks
from moonwake_regression import digest, fields, SUITES
from rimshift_checks import collect, summarise as pursuit
from sailcloth_checks import BOTH, circuits, encounters
from keelturn_checks import sight
from goldspoke_checks import stations
from station_walk_check import WALKS
from punchmark_checks import modules
from wheeltrack_checks import manifest, summarise


WORLD = 'melbourne'


def stress(folder,package):
    import icebound_smoke
    import breakwater_smoke
    for suffix,func in (('icebound',icebound_smoke.check),('breakwater',breakwater_smoke.replay)):
        scratch=Path(str(folder)+'-'+suffix)
        scratch.mkdir(exist_ok=True,parents=True)
        func(package.resolve(),scratch)


def prior_turns(read,hashes,revision,prior):
    controls = {}
    for area,name,count,key in [('montreal','icebound/rates',4736,'rates'),
                                ('cape-town','breakwater/stress',2048,'irregular')]:
        a,b = [read(s+'-'+name) for s in BOTH]
        assert [r.pop('server') for r in (a,b)]==hashes
        assert a==b and a['mapRevision']==revision[area]
        data=a['trials']
        assert len(data)==count and all(r['arrived'] and len(r['plans'])==1 and not r['contacts'] for r in data)
        controls[key] = dict(world=area,visits=count,sha256=digest(data),
            steps=sum(r['tick']+1 for r in data),contacts=0)
        if area=='montreal':
            assert all(not r['footing'] and not any(r['counts'][c] for c in
                        ('wallX','wallZ','floorX','floorZ')) for r in data)
    a,b = [read(s+'-edge') for s in BOTH]
    assert [r['assembly'] for r in (a,b)]==hashes
    assert a['revision']==b['revision']==revision['cape-town']
    assert a['runs']==b['runs'] and len(a['runs'])==160
    assert digest(a['runs'])==prior['fixedRateLofts']['sha256']
    controls['fixedRateLofts']=prior['fixedRateLofts']
    return controls


def windows(row,bit):
    transitions = []
    active=False
    for i,mask in enumerate(row+[0]):
        if bool(mask & (1<<bit))!=active:
            active=not active
            transitions.append(i)
    return [(start,end-1) for start,end in zip(transitions[::2],transitions[1::2],strict=True)]


def deck_turn(read,hashes,revision,change):
    result={}
    tapes=[]
    for stage,sha in zip(BOTH,hashes,strict=True):
        track, = read(stage+'-directions')['turns']
        sight=read(stage+'-observers')
        assert sight['assembly']==sha and sight['revision']==revision
        r, = sight['observations']
        visit=change[stage]
        assert track['Key']==visit['world']==WORLD
        assert fields(track,'team','slot','target')==fields(r,'team','slot','target')==fields(
            visit,'team','slot','target')==dict(team='amber',slot=4,target='frontline-deck')
        assert len(track['events'])==visit['contacts']
        assert len(r['hits'])==len(track['frames'])==visit['ticks']+1 and r['hits']==r['rays']
        clock=sorted(set(range(0,len(r['hits']),6))|{visit['ticks']})
        assert track['exposed']==[((r['hits'][k]>>4)&1)|((r['hits'][k]>>11)&2) for k in clock]
        result[stage]=dict(traceSha256=digest(track),frames=len(r['hits']),events=track['events'],
            probeCount=16*len(r['hits']),clear=sum(v.bit_count() for v in r['hits']),
            windowsByDirection=[windows(r['hits'],bit) for bit in range(16)],
            maskSha256=digest(r['hits']))
        tapes.append((track,r['hits']))
    (a,x),(b,y)=tapes
    assert a['cells']==b['cells']
    result['matchedPlanSha256']=digest(a['cells'])
    result['arrivalTickDelta']=len(y)-len(x)
    result['firstFrameDelta']=next((i for i,(u,v) in enumerate(zip(a['frames'],b['frames'])) if u!=v),None)
    result['maxEqualClockMetres']=max(dist(u[:3],v[:3]) for u,v in zip(a['frames'],b['frames']))
    assert len(a['events'])==1 and a['events'][0]['tick']==65 and a['events'][0]['blocks']==[51]
    assert not b['events'] and len(x)==len(y)==366 and x==y
    result['equalClockGains']=sum((v & ~u).bit_count() for u,v in zip(x,y))
    result['equalClockLosses']=sum((u & ~v).bit_count() for u,v in zip(x,y))
    result['differentSamples']=[[t,u,v] for t,(u,v) in enumerate(zip_longest(x,y)) if u!=v]
    return result


def chase_view(read,changes):
    change, = changes
    records=[read(stage+'-observers')['pursuit'] for stage in BOTH]
    for s,trial in zip(BOTH,records,strict=True):
        entry=change[s]
        assert (entry['world'],entry['team'],entry['slot'])==(WORLD,'cyan',4)
        assert entry['arrived'] and entry['contacts']==trial['hunterContacts']==0
        assert entry['acquired']==trial['rays'].index(True)==215
        assert entry['tick']==trial['tick']==len(trial['rays'])-1==623
        assert entry['miss']==trial['gap'] and entry['emptyPlans']==0
        assert entry['calls']==sum(v['hunter'] for v in trial['plans'])==13
        turn, = read(s+'-directions')['turns']
        assert trial['plans'][0]['cells']==turn['cells']
        for tick,frame in enumerate(turn['frames']):
            assert trial['runnerFrames'][tick][:4]==frame[:4]
            assert trial['runnerCursors'][tick]==frame[4]
    a,b=records
    assert a['runnerContacts']==1 and b['runnerContacts']==0
    assert all(a[k]==b[k] for k in a if k not in ('runnerFrames','runnerContacts','gap'))
    assert abs(a['gap']-b['gap'])<1e-8
    assert all(change['before'][k]==change['after'][k] for k in change['before'] if k not in ('sha256','miss'))
    pairs=list(zip(a['runnerFrames'],b['runnerFrames'],strict=True))
    assert max(abs(x[1]-y[1]) for x,y in pairs)<1e-8
    return dict(samples=len(pairs), hunterFramesSha256=digest(a['hunterFrames']),
                runnerCursorSha256=digest(a['runnerCursors']), plansSha256=digest(a['plans']),
                sightsSha256=digest(a['rays']), clear=sum(a['rays']), acquired=215, arrival=623,
                firstClearWindows=windows(a['rays'],0),
                runnerHashes=[digest(t['runnerFrames']) for t in records],
                positionDeltas=sum(x[:3]!=y[:3] for x,y in pairs),
                maxRunnerGapM=max(dist(x[:3],y[:3]) for x,y in pairs),
                maxHeightDeltaM=max(abs(x[1]-y[1]) for x,y in pairs),
                maxYawDeltaDeg=max(degrees(abs(remainder(x[3]-y[3],tau))) for x,y in pairs),
                yawDeltas=sum(x[3]!=y[3] for x,y in pairs),
                contactCounterDeltas=sum(x[4]!=y[4] for x,y in pairs))


def moving_sight(read,hashes,revision,prior):
    logs = [read(s+'-directions') for s in BOTH]
    assert [r['assembly'] for r in logs]==hashes
    # Compare each release to itself to rederive its lane hashes. Compare
    # all positions and raw direction bytes between the releases below.
    reference,actual=[sight(lambda _:log,[h,h],revision) for log,h in zip(logs,hashes,strict=True)]
    assert reference==prior['movingSight']
    rows=[]
    for a,b in zip(*(r['recordings'] for r in logs),strict=True):
        assert fields(a,'Key','cyanAtA','MapRevision')==fields(b,'Key','cyanAtA','MapRevision')
        assert a['rays']==b['rays']
        if a['xyz']==b['xyz']:
            continue
        assert a['Key']==WORLD
        left,right=(iter_unpack('<ddd',b64decode(k['xyz'])) for k in (a,b))
        changed=[]
        for i,(x,y) in enumerate(zip(left,right,strict=True)):
            if x==y:
                continue
            assert i%16==12 and 0<dist(x,y)<.01
            changed.append((i//16,dist(x,y)))
        assert [t for t,d in changed]==list(range(1,360))
        tick,peak=max(changed,key=lambda record:record[1])
        rows.append(dict(world=WORLD,cyanAtA=a['cyanAtA'],team='amber',slot=4,positions=len(changed),
                         first=changed[0][0],last=changed[-1][0],peakTick=tick,peakMetres=peak,
                         beforeSha256=digest(a['xyz']),afterSha256=digest(b['xyz']),sightSha256=digest(a['rays'])))
    assert len(rows)==2 and {row['cyanAtA'] for row in rows}=={True,False}
    return actual,rows


def local_tours(read,revision):
    walks={}
    for mode,path in [('keyboard','/walk'),('touch','/portrait/walk')]:
        pair=walks[mode]={s:read(s+'-walk'+path) for s in BOTH}
        stops=WALKS[WORLD]['stops']
        for w in pair.values():
            assert w['world']==WORLD and w['input']==mode and not w['browserErrors']
            assert w['stops']==[title for title,p in stops]
            assert all(w[k] for k in ('hiddenAndReopened','resumedFromFirstStop','reloadedCompleted',
                                      'replayed','restoredLegacyYerevanCheckpoint'))
            assert max(dist((x,z),pos) for (x,y,z),(_,pos) in zip(w['feet'],stops,strict=True))<1.7
        assert pair['before']['finishClue']==pair['after']['finishClue']
    register=[read(s+'-register/register') for s in BOTH]
    assert register[0]==register[1] and {v['width'] for v in register[0]}=={320,1120}
    assert all(len(r['visits'])==33 and not r['errors'] for r in register[0])
    reports=[read(s+'-imprint/tour') for s in BOTH]
    assert len(reports[0])==len(reports[1])==6
    editions=[]
    for a,b in zip(*reports,strict=True):
        stable=('mode','width','motion','visits','errors','revision','walk')
        assert fields(a,*stable)==fields(b,*stable)
        assert a['revision']==revision and not a['errors'] and a['visits'][-1]['stage']=='restored'
        assert len(a['cards'])==len(b['cards'])
        assert all(card['exactFrame'] and card['world']==WORLD for row in (a,b) for card in row['cards'])
        editions.append(dict(mode=a['mode'],width=a['width'],motion=a['motion'],
            visits=len(a['visits']),cards=len(a['cards']),transcriptSha256=digest(a['visits'])))
    return dict(bookWalk=walks,registerSha256=digest(register[0]),registerVisits=66,editions=editions)


def ink_regression(root,read,info):
    """Keep the original Lampline checks except the two A5 approach distances."""
    from InkArrivals import run as arrivals
    from copy import deepcopy
    from math import atan2
    base=arrivals.base
    before=read('ink/sealed/before-ink')
    signed=read('after-signal')
    movements={}
    paths=[]
    common=[]
    for s,release,side in [('before','Drydock','baseline'),('after','Typebar','candidate')]:
        prefix='ink/sealed/'+s+'-ink-'
        chart=base.read(root/(prefix+'tracks.json.gz'))
        opening,focus,doors=(read(prefix+k) for k in ('openings','contact','returns'))
        assert chart['release']==opening['release']==focus['release']==release
        assert chart['mapRevision']==opening['mapRevision']==focus['mapRevision']==doors['revision']==info[s]['revision']
        assert chart['serverSha256']==opening['serverSha256']==doors['serverSha256']==info[s]['serverSha256']
        race=opening['race']
        assert race==next(r for r in signed[side]['sectors'] if r['name']=='Ink Junction')
        paths.append(chart['paths'])
        # The old recorder stores grid cell distance. Typebar steers 10 mm to
        # its east for exactly the first straight run. Check both distances
        # and verify the actual input heading before applying the speed rule.
        inputs=deepcopy(chart)
        for track in inputs['paths']:
            if s!='after' or track['name'] not in ('a5-A','a5-B'):
                continue
            ix={k:i for i,k in enumerate(chart['fields'])}
            changed=[]
            for prev,row in zip(track['samples'],track['samples'][1:]):
                if row[ix['cursor']]!=22:
                    continue
                x,z=prev[1],prev[3]
                tx,tz=row[ix['targetX']],row[ix['targetZ']]
                cell=dist((x,z),(tx,tz))
                assert abs(cell-row[ix['targetDistanceM']])<1e-12
                assert tx==6 and abs(tz-13.2)<1e-12
                assert abs(atan2(tx+.01-x,tz-z)-row[ix['yawRad']])<1e-12
                row[ix['targetDistanceM']]=dist((x,z),(tx+.01,tz))
                changed.append(row[0])
            assert changed==list(range(1,107))
        walks,poses=arrivals.shared.measure_walks(inputs,read('ink/'+s+'-xyz'),race)
        contacts=arrivals.certify_sight(opening,focus,poses)
        split=arrivals.shared.compare_marks(walks,opening['contacts'])
        assert split['winnersByControl']['native']==before['split']['winnersByControl']['native']
        assert contacts==before['exposure']
        actual=dict(pairings=base.digest(opening['contacts']), focusedEyesAndShots=base.digest(focus['assignments']),
                    signedReturns=base.digest(doors['trips']), patrols=base.digest(opening['patrols']))
        assert all(before['equalities'][k]==v for k,v in actual.items())
        common.append(actual)
        rows=[]
        for name in ('a5-A','a5-B'):
            v=walks[name]
            assert (v['firstRampTick'],v['arrivalTick'],v['total']['wallTicks'])==(304,331,int(s=='before'))
            rows.append(dict(name=name, metres=v['metresToDeck'], ramp=v['firstRampTick'], deck=v['arrivalTick'],
                             wall=v['total']['wallTicks'],arrivalBudget=v['total']['budget']))
        movements[s]=dict(release=release,serverSha256=info[s]['serverSha256'],mapRevision=info[s]['revision'],
                          posesSha256=base.digest(chart['paths']), samples=sum(map(len,poses.values())), routes=rows)
        assert movements[s]['samples']==17468
    assert movements['before']['posesSha256']==before['equalities']['nativePosesInputsAndBudgets']
    changed=[a['name'] for a,b in zip(*paths,strict=True) if a!=b]
    assert changed==['a5-A','a5-B'] and common[0]==common[1]
    # The shared room probe compares equality keys. Pass only the four
    # verified common sections. Report raw track hashes separately.
    paired=dict(publications=list(movements.values()),equalities=common[0],
                **fields(before,'routeCount','samples','exposure','patrols','signedPhysical'))
    def room_input(key):
        if key=='ink/sealed/comparison':
            return paired
        for i,s in enumerate(BOTH):
            if key=='ink/sealed/'+s+'-ink':
                return dict(equalities=common[i])
        return read(key)
    result=ink_checks(room_input,info)
    result['changedApproaches']=changed
    return result


def compare(root, before, after, urls):

    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    files = manifest(before)
    assert files == manifest(after)
    rooms, motion, data, builds, audio = {}, {}, {}, {}, {}
    for tag, folder in [('before', before), ('after', after)]:
        nav, traces = read(tag+'-nav'), read(tag+'-motion')
        builds[tag] = dict(serverSha256=traces['assembly'])
        assert sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest() == traces['assembly']
        assert nav['errors'] == [] and len(nav['pulseGeometry']) == 22
        rooms[tag] = active_rooms(nav)
        sectors = data[tag] = {r['world']:r for r in nav['results']}
        assert len(sectors) == 24 and set(sectors) == {r['world'] for r in rooms[tag]}
        motion[tag] = traces['visits']
        assert len(motion[tag]) == 2368
        for world, row in sectors.items():
            del row['meshBuildMs']
            assert row['reachableCover'] and row['deckTraces'] == 4
            assert row['alternateLaneCells'] and row['stalledRouteReplans']
            sampled = [v for v in motion[tag] if v['world'] == world]
            assert {(v['team'],v['slot']) for v in sampled} == {
                (team,seat) for team in ['cyan','amber'] for seat in range(8)}
            for v, n in zip(sampled, row['visits'], strict=True):
                assert n['arrived'] and v['plans'] == 1 and v['sight'] > 0 and len(v['sha256']) == 64
                assert all(v[key] == n[key] for key in ['team','slot','target','ticks','missMetres','plans'])
        s = audio[tag] = read(tag+'-audio')
        assert s['defaults'] == dict(bed=False,steps=False) and s['persisted'] and s['mutedMixStops']
        assert s['stepsOnlyHasNoBedSources'] and not s['hiddenOnNavigation']['sources'] and not s['pageErrors']
        assert s['turnWithoutFootsteps'] and s['waitingRoom']['roomAfterClosingExplore']=='silent'

    assert builds['before'] != builds['after']
    assets = package(before,builds['before'])
    assert assets == package(after,builds['after'])
    history = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/drydock/checks/regression.json'
    prior = json.loads(history.read_bytes())
    hashes = [builds[s]['serverSha256'] for s in BOTH]
    assert hashes[0] == prior['files']['after']['serverSha256']
    assert hashes[0].startswith('c8159a61') and hashes[1].startswith('1ee78278ad56')
    assert digest(files) == prior['client']['after']
    assert read('before-nav')['pulseGeometry'] == read('after-nav')['pulseGeometry']
    assert [fields(r,'world','mode','botCount') for r in rooms['before']] == [
        fields(r,'world','mode','botCount') for r in rooms['after']]

    revision = {}
    for key, original in data['before'].items():
        latest = data['after'][key]
        assert {k:v for k,v in original.items() if k!='visits'} == {
            k:v for k,v in latest.items() if k!='visits'}
        assert digest(original['visits']) == prior['visitHashByWorld'][key]
        rev = revision[key] = original['geometryRevision']
        assert prior['stations']['revisions'][key][1] == rev
        for url in urls:
            with urlopen(url.rstrip('/') + '/api/arena?world=' + key, timeout=30) as res:
                arena=json.load(res)
                assert arena.pop('mapRevision')==rev and digest(arena)==prior['servedLayouts'][key]

    changed = []
    for a,b in zip(motion['before'],motion['after'],strict=True):
        if a == b:
            continue
        assert fields(a,'world','team','slot','target') == fields(b,'world','team','slot','target')
        changed.append(dict(before=a, after=b))
    assert len(changed)==1, [(x['before']['world'],x['before']['target']) for x in changed]
    turn = deck_turn(read,hashes,revision[WORLD],changed[0])
    by_world = {key: {s: summarise([v for v in motion[s] if v['world']==key]) for s in BOTH}
                for key in sorted(revision)}
    summaries = {s:summarise(motion[s]) for s in BOTH}
    assert summaries['before'] == prior['motion']
    chases = [collect(root,s,dict(publications=builds, perWorld=by_world)) for s in BOTH]
    assert pursuit(chases[0]) == prior['chase']
    chase_changes = [dict(before=a, after=b) for a,b in zip(*chases,strict=True) if a!=b]
    pursuit_view = chase_view(read,chase_changes)
    pursuits = dict(detail=pursuit_view, before=pursuit(chases[0]), after=pursuit(chases[1]), changed=chase_changes,
                    retainedTouches=[r for r in chases[1] if r['contacts']])
    directed,position_changes = moving_sight(read,hashes,revision,prior)
    stress_runs=prior_turns(read,hashes,revision,prior)
    quay=dict(native=circuits(read,[revision['cape-town']]*2,hashes),
              rooms=encounters(read,[revision['cape-town']]*2,hashes))
    assert quay['native']==prior['spindle']['native']
    info={s:dict(revision=revision[WORLD],serverSha256=builds[s]['serverSha256']) for s in BOTH}
    ink=ink_regression(root,read,info)
    ink.update(local_tours(read,revision[WORLD]))
    progress = read('progress')
    assert progress['total'] == 98 and len(progress['checkpoints']) == 22
    assert digest(progress) == prior['walkProgress']['sha256']

    race = {}
    revisions = {r['geometryRevision'] for r in data['after'].values()}
    assert len(revisions) == 24
    for suite in SUITES:
        pair = read('after-'+suite)
        assert pair['baseline'] == read('before-'+suite)['baseline']
        for tag, side in [('before','baseline'), ('after','candidate')]:
            assert pair[side]['serverSha256'] == builds[tag]['serverSha256']
        assert pair['candidateBotGameplay']['navReportSha256'] == sha256((root/'after-nav.json').read_bytes()).hexdigest()
        for k in pair['baseline']:
            if k not in ('serverSha256','sectors'):
                assert pair['baseline'][k] == pair['candidate'][k], (suite,k)
        for a,b in zip(pair['baseline']['sectors'],pair['candidate']['sectors'],strict=True):
            keys = ('name','summary','sides','legs','mapRevision')
            assert a['mapRevision'] in revisions and a['summary']['races']==128
            assert digest(fields(a,*keys[:-1]))==prior['races'][a['name']]['outcomeSha256']
            if a['name']=='Ink Junction':
                from copy import deepcopy
                a=deepcopy(a)
                assert a['sides'][1]['team']=='amber'
                seat=a['sides'][1]['seats'][4]
                for label in ('markADeckMetres','markBDeckMetres'):
                    assert seat[label]==19.492
                    seat[label]=19.500
            assert a==b
            h=digest(fields(b,*keys[:-1]))
            assert race.setdefault(b['name'],h)==h
    assert len(race)==24
    routes = read('after-routes')
    assert routes == read('before-routes') and len(routes['worlds']) == 24
    assert all([t['spawnSlots'] for t in w['teams']] == [8,8] for w in routes['worlds'])
    assert sum(w['coverCount'] for w in routes['worlds']) == 150
    assert len(read('balance')) == 24 and all(r['baseLines'] == r['sectorLines'] for r in read('balance'))
    paths = read('paths')
    assert len(paths) == 286 and sum(p['matchingFrames'] for p in paths) == 196788
    for key in ('exit','walks'):
        assert (root/f'before-{key}.txt').read_bytes() == (root/f'after-{key}.txt').read_bytes()
    walks = (root/'after-walks.txt').read_bytes()
    assert '22 walks, 76 stops, 9002 matching camera frames' in walks.decode(
        'utf-16' if walks.startswith(b'\xff\xfe') else 'utf-8-sig')

    assert digest(routes) == prior['routesSha256']
    masks = stations(read,data,set())
    assert masks['beforeSha256'] == masks['afterSha256'] == prior['stations']['afterSha256']
    walk_modules = modules(before,after)
    assert walk_modules == prior['walkModulesSha256']
    assert read('before-direct') == read('after-direct') and len(read('before-direct'))==24
    static, lights = read('static')['sectors'], read('lighting')['worlds']
    assert len(static)==len(lights)==24 and all(not r['differences'] for r in static)
    assert all(h['culledPixelDifferences']==h['cachedPixelDifferences']==0
               for r in lights for h in r['headings'])
    return dict(files=builds, client=dict(**assets, files=len(files), sha256=digest(files)),
                drydockReportSha256=sha256(history.read_bytes()).hexdigest(),
                staticFrames=sum(r['frames'] for r in static), floorChecks=sum(r['floorSamples'] for r in static),
                lightingHeadings=sum(len(r['headings']) for r in lights), stations=masks, storyExits=24,
                worlds=24, starts=384, cover=150, routesSha256=digest(routes),
                deckRays=96, pulseGeometry=22, openingRaces=3072, raceHashByWorld=race,
                directedPaths=286, pairedFrames=196788, guidedWalks=22, stops=76, guidedFrames=9002,
                walkModulesSha256=walk_modules, walkProgress=progress['total'], progressSha256=digest(progress),
                activeRooms=rooms, audio=audio, movingSight=directed, positionChanges=position_changes,
                visits=summaries, changedVisits=changed, deckTurn=turn, perWorld=by_world, pursuits=pursuits,
                legacy=stress_runs, ink=ink, spindle=quay)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable Python assertions.')
    if argv[1]=='--stress':
        stress(Path(argv[2]),Path(argv[3]))
        raise SystemExit
    root, before, after = map(Path, argv[1:4])
    assert len(argv) == 6
    result = compare(root, before, after, argv[4:])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out/'regression.json', result)
    print(result['visits'], result['pursuits']['after'])
