"""Compare Freewheel to Typebar with independent published binaries and every historical turn."""
from hashlib import sha256
import json
from math import dist
from pathlib import Path
from sys import argv
from urllib.request import urlopen

from fanlight_checks import paired
from frontline_render_check import write
from icebound_checks import encounters
from keelturn_checks import sight
from moonwake_regression import digest, fields, SUITES
from rimshift_checks import collect, summarise as pursuit
from sailcloth_checks import BOTH
from station_walk_check import WALKS
from typebar_checks import windows
from wheeltrack_checks import manifest, summarise

WORLD = 'montreal'
ARCHIVE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds'


def stress(folder, package):
    import typebar_smoke
    import breakwater_smoke
    for suffix, run in (('typebar', typebar_smoke.check), ('breakwater', breakwater_smoke.replay)):
        work = Path(str(folder)+'-'+suffix).resolve()
        work.mkdir(exist_ok=True, parents=True)
        run(package.resolve(strict=True), work)


def prior_controls(read, hashes, revisions, prior):
    rows = {}
    for key, area, count, label in [
            ('typebar/rates','melbourne',1184,'rates'),
            ('typebar/offsets','melbourne',444,'offsets'),
            ('breakwater/stress','cape-town',2048,'bursts')]:
        a,b = [read(s+'-'+key) for s in BOTH]
        assert [r.pop('server') for r in (a,b)]==hashes
        assert a==b and a['mapRevision']==revisions[area]
        trials=a['trials']
        assert len(trials)==count and all(r['arrived'] and len(r['plans'])==1 and not r['contacts'] for r in trials)
        steps=sum(r['tick']+1 for r in trials)
        if label=='offsets':
            assert {v['offsetMm'] for v in trials}=={-50,-25,-10,10,25,50}
            assert {v['name'] for v in trials}=={'a5/frontline-deck'}
        if area=='melbourne':
            assert all(not r['footing'] and r['counts']['steps']==r['tick']+1 and
                       not any(r['counts'][c] for c in ('wallX','wallZ','floorX','floorZ')) for r in trials)
        else:
            assert digest(trials)==prior['legacy']['irregular']['sha256']
        rows[label]=dict(world=area,visits=count,steps=steps,sha256=digest(trials),contacts=0)
    a,b=[read(s+'-edge') for s in BOTH]
    assert [r['assembly'] for r in (a,b)]==hashes
    assert a['revision']==b['revision']==revisions['cape-town'] and a['runs']==b['runs']
    assert digest(a['runs'])==prior['legacy']['fixedRateLofts']['sha256']
    assert len(a['runs'])==160 and all(r['plans']==1 and not r['contacts'] and r['miss']<=.8 for r in a['runs'])
    rows['fixedRateLofts']=prior['legacy']['fixedRateLofts']
    return rows


def old_turns(read, hashes, revisions, historical, prior):
    turns = [read(s+'-directions')['turns'] for s in BOTH]
    assert turns[0]==turns[1] and len(turns[0])==27
    assert not any(r['events'] for r in turns[0])
    result = {}
    for label, world, count in [('icebound',WORLD,26),('typebar','melbourne',1)]:
        a,b=[read(s+'-'+label+'-obs') for s in BOTH]
        assert [r.pop('assembly') for r in (a,b)]==hashes
        assert a==b and a['revision']==revisions[world]
        traces=[v for v in turns[0] if v['Key']==world]
        logged=a['observations']
        assert len(logged)==len(traces)==count
        clear=frames=0
        for row,t in zip(logged,traces,strict=True):
            keys=('team','slot','target')
            assert fields(row,*keys)==fields(t,*keys)
            assert row['rays']==row['hits'] and len(row['hits'])==len(t['frames'])
            n,slot=len(t['frames']),t['slot']
            time=sorted(set(range(0,n,6))|{n-1})
            assert t['exposed']==[((row['hits'][k]>>slot)&1)|((row['hits'][k]>>(slot+7))&2) for k in time]
            frames+=n
            clear+=sum(x.bit_count() for x in row['hits'])
        result[world]=dict(visits=count,contacts=0,frames=frames,shots=frames*16,clear=clear,
                           observationsSha256=digest(logged),movementSha256=digest(traces))
        if world==WORLD:
            assert digest(logged)==historical['observers']['after']['sha256']
            c2=result[world]['cyan2']={}
            for r in logged:
                if (r['team'],r['slot'])==('cyan',1):
                    hits=r['hits']
                    c2[r['target']]=dict(tick=len(hits)-1,clear=sum(m.bit_count() for m in hits),
                        windows=[windows(hits,bit) for bit in range(16)],maskSha256=digest(hits))
            assert set(c2)=={'transom-studio','opposing-spawn'}
        else:
            assert digest(traces[0])==prior['deckTurn']['after']['traceSha256']
            p=a['pursuit']
            d=prior['pursuits']['detail']
            assert p['tick']==623 and p['rays'].index(True)==215
            assert not p['runnerContacts'] and not p['hunterContacts']
            assert digest(p['hunterFrames'])==d['hunterFramesSha256']
            assert digest(p['runnerFrames'])==d['runnerHashes'][1]
            assert digest(p['rays'])==d['sightsSha256'] and digest(p['plans'])==d['plansSha256']
            result[world].update(chaseSha256=digest(p),firstContactTick=215,arrivalTick=623)
    return result


def frostwheel(read, hashes, revision, historical):
    trips = [read(s+'-frostwheel') for s in BOTH]
    assert [v.pop('serverSha256') for v in trips]==hashes and trips[0]==trips[1]
    trip=trips[0]
    patrols=trip.pop('bots')
    assert digest(patrols)==historical['frostwheel']['patrolSha256']['after']
    assert trip['world']==WORLD and trip['revision']==revision and trip['tickRate']==60
    assert len(patrols)==2 and all(len(p['turns'])==11 for p in patrols)
    assert {(s['team'],s['crouch']) for s in trip['trips']}=={(a,c) for a in ['amber','cyan'] for c in [False,True]}
    assert len(trip['trips'])==4
    for row in trip['trips']:
        assert len(row['routes'])==28 and len(row['sight'])==2 and len(row['rooms'])==5 and not row['replans']
        assert len(row['crossings'])==len(row['views'])==4 and all(len(x['trace'])==7 for x in row['crossings'])
    trail=read('trail')
    assert trail['before']==trail['after']==revision and len(trail['trials'])==24
    assert sum(t['matchingFrames'] for t in trail['trials'])==trail['matchingFrames']==12212
    tours=[read(s+'-medics/spokeline') for s in BOTH]
    assert tours[0]==tours[1]
    medics=historical['frostwheel']['medics']
    assert [digest(t) for t in tours[0]]==[t['sha256'] for t in medics]
    walks={}
    stops=WALKS[WORLD]['stops']
    for device,key in [('keyboard','walk'),('touch','portrait/walk')]:
        points=walks[device]={s:read(s+'-walk/'+key) for s in BOTH}
        for w in points.values():
            assert not w['browserErrors'] and w['world']==WORLD and w['input']==device
            assert w['stops']==[name for name,pos in stops]
            assert all(w[k] for k in ('hiddenAndReopened','resumedFromFirstStop','reloadedCompleted',
                                       'replayed','resumedFromJournal','restoredLegacyYerevanCheckpoint'))
            assert max(dist((x,z),pos) for (x,y,z),(_,pos) in zip(w['feet'],stops,strict=True))<1.7
        assert points['before']['finishClue']==points['after']['finishClue']
    return dict(revision=revision,playerControlsSha256=digest(trip),routes=112,sightLines=8,
                patrolSha256=digest(patrols),roomEntries=20,deckCrossings=16,botLegs=22,
                trail=trail,walks=walks,medics=medics,activeRooms=encounters(read,[revision]*2,hashes))


def compare(root, before, after, urls):
    def read(name):
        return json.loads((root/(name+'.json')).read_bytes())

    def archive(release):
        return (ARCHIVE/release/'checks/regression.json').read_bytes()

    prior=json.loads(archive('typebar'))
    historical=json.loads(archive('icebound'))
    result=paired(root,before,after,set())
    hashes=[result['files'][s]['serverSha256'] for s in BOTH]
    assert hashes[0]==prior['files']['after']['serverSha256'] and hashes[0]!=hashes[1]
    result['typebarReportSha256']=sha256(archive('typebar')).hexdigest()
    files=manifest(before)
    assert files==manifest(after) and digest(files)==prior['client']['sha256']
    result['client']=dict(files=len(files),sha256=digest(files),plates=144)
    assert result['stations']==prior['stations']
    assert result['walkModulesSha256']==prior['walkModulesSha256'] and result['routesSha256']==prior['routesSha256']
    assert all(t['turnWithoutFootsteps'] for t in result['audio'].values())
    progress=read('progress')
    assert progress['total']==98 and len(progress['checkpoints'])==22 and digest(progress)==prior['progressSha256']
    result.update(walkProgress=98,progressSha256=digest(progress))
    assert prior['raceHashByWorld']=={k:v['outcomeSha256'] for k,v in result['races'].items()}
    for suite in SUITES:
        race=read('after-'+suite)
        assert all(v==race['candidate'][k] for k,v in race['baseline'].items() if k!='serverSha256')

    revisions={k:v[0] for k,v in result['stations']['revisions'].items()}
    layouts=result['servedLayouts']={}
    for key,rev in revisions.items():
        for url in urls:
            with urlopen(url.rstrip('/')+'/api/arena?world='+key,timeout=30) as response:
                data=json.load(response)
                assert data.pop('mapRevision')==rev and data['world']==key
                assert layouts.setdefault(key,digest(data))==digest(data)
    assert layouts==json.loads(archive('drydock'))['servedLayouts']
    trajectories=[read(s+'-motion') for s in BOTH]
    assert [t['assembly'] for t in trajectories]==hashes
    visits=trajectories[0]['visits']
    assert visits==trajectories[1]['visits'] and len(visits)==2368
    for s in BOTH:
        for sector in read(s+'-nav')['results']:
            current=[v for v in visits if v['world']==sector['world']]
            for v,r in zip(current,sector['visits'],strict=True):
                keys=('team','slot','target','ticks','missMetres','plans')
                assert fields(v,*keys)==fields(r,*keys) and v['plans']==1 and not v['contacts'] and v['sight']>0
    result['motion']=summarise(visits)
    assert result['motion']==prior['visits']['after']
    runs=[collect(root,s,dict(publications=result['files'],perWorld=revisions)) for s in BOTH]
    assert runs[0]==runs[1]
    result['chase']=pursuit(runs[0])
    assert result['chase']==prior['pursuits']['after']
    result['existingPursuitContacts']=[r for r in runs[0] if r['contacts']]
    result['movingSight']=sight(read,hashes,revisions)
    assert result['movingSight']==prior['movingSight']
    result['schedules']=prior_controls(read,hashes,revisions,prior)
    result['exposures']=old_turns(read,hashes,revisions,historical,prior)
    result['frostwheel']=frostwheel(read,hashes,revisions[WORLD],historical)
    result['frostwheel']['cyan2']=[v for v in visits if (v['world'],v['team'],v['slot'])==(WORLD,'cyan',1)]
    assert len(result['frostwheel']['cyan2'])==7
    for v in result['frostwheel']['cyan2']:
        entry=result['exposures'][WORLD]['cyan2'].get(v['target'])
        if entry:
            assert entry['tick']==v['ticks']
    return result


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable Python assertions.')
    if argv[1]=='--stress':
        stress(Path(argv[2]),Path(argv[3]))
    else:
        assert len(argv)==6
        root,before,after=map(Path,argv[1:4])
        result=compare(root,before,after,argv[4:])
        target=root/'verified'
        target.mkdir(exist_ok=True)
        write(target/'regression.json',result)
        print(result['motion'],result['chase'])
