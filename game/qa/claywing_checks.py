"""Verify both station approaches, north gate, jar yard, active rooms and all-world gameplay."""
from collections import Counter
import json
from pathlib import Path
from sys import argv
from RosevaultArrivals import run as rose

from frontline_render_check import write
from hashlib import sha256
from drawell_regression import package
from detent_checks import RIVALS
from imprint_checks import active_rooms
from moonwake_regression import SUITES
from punchmark_checks import modules
from claywing_checks_local import PAIRS, TICKS
from moonwake_regression import fields, digest
from wheeltrack_checks import manifest, summarise
from rimshift_checks import summarise as pursuit


def world_checks(root, before, after, read):
    """Require matching station poses and actor masks while logging Rosevault background differences."""
    nav={}
    rooms={}
    files={}
    for stage, folder in [('before',before),('after',after)]:
        data=read(stage+'-nav')
        stations=nav[stage]={r['world']:r for r in data['results']}
        assert len(stations)==24 and set(stations)=={r['world'] for r in data['liveRooms']} and not data['errors']
        assert all(r['reachableCover'] and r['stalledRouteReplans'] and r['alternateLaneCells']
                   and r['deckTraces']==4 for r in stations.values())
        assert len(data['pulseGeometry'])==22 and data['pulseGeometry']==read('before-nav')['pulseGeometry']
        rooms[stage]=active_rooms(data)
        stamp={'serverSha256':sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest()}
        files[stage]=dict(**package(folder,stamp),**stamp)
    assert all(files['before'][k]==files['after'][k] for k in ('layoutSha256','mapManifestSha256'))
    assert [fields(r,'world','mode','botCount') for r in rooms['before']]==[
        fields(r,'world','mode','botCount') for r in rooms['after']]
    worlds=nav['before'].keys()
    assert worlds==nav['after'].keys()
    def equal(key):
        a,b=(read(stage+'-'+key) for stage in nav)
        assert a==b,key
        return b
    visits={w:nav['after'][w]['visits'] for w in worlds}
    for w,t in visits.items():
        assert t==nav['before'][w]['visits'] and all(v['arrived'] for v in t)
        assert {v['team'] for v in t}=={'cyan','amber'} and len({(v['team'],v['slot']) for v in t})==16
    assert sum(map(len,visits.values()))==2368
    revisions={w:[stage[w]['geometryRevision'] for stage in nav.values()] for w in worlds}
    assert [w for w,(x,y) in revisions.items() if x!=y]==['yerevan']
    races={}
    for suite in SUITES:
        pair=read('after-'+suite)
        assert pair['baseline']==read('before-'+suite)['baseline']
        for stage,side in zip(nav,['baseline','candidate']):
            assert pair[side]['serverSha256']==files[stage]['serverSha256']
        assert pair['candidateBotGameplay']['navReportSha256']==sha256((root/'after-nav.json').read_bytes()).hexdigest()
        for a,b in zip(pair['baseline']['sectors'],pair['candidate']['sectors'],strict=True):
            assert all(a[k]==b[k] for k in ('name','summary','sides','legs'))
            assert [a['mapRevision'],b['mapRevision']] in revisions.values()
            row=dict(**fields(a['summary'],'races','cyanFirstEntries','amberFirstEntries','tiedEntries'),
                     fingerprint=digest(fields(a,'name','summary','sides','legs')))
            assert races.setdefault(a['name'],row)==row
    assert len(races)==24 and sum(s['races'] for s in races.values())==3072
    paths=read('paths')
    route=equal('routes')
    assert len(route['worlds'])==24 and sum(w['coverCount'] for w in route['worlds'])==150
    assert all([t['spawnSlots'] for t in w['teams']]==[8,8] for w in route['worlds'])
    assert len(read('balance'))==24 and all(r['baseLines']==r['sectorLines'] for r in read('balance'))
    assert len(paths)==286 and sum(p['matchingFrames'] for p in paths)==196788
    for k in ('exit','walks'):
        assert (root/f'before-{k}.txt').read_bytes()==(root/f'after-{k}.txt').read_bytes()
    txt=(root/'after-walks.txt').read_bytes()
    assert '22 walks, 76 stops, 9002 matching camera frames' in txt.decode('utf-16' if txt.startswith(bytes([255,254])) else 'utf-8-sig')
    assert len(equal('direct'))==24
    audio={stage:read(stage+'-audio') for stage in nav}
    for a in audio.values():
        assert a['defaults']==dict(bed=False,steps=False) and a['persisted'] and a['mutedMixStops']
        assert a['stepsOnlyHasNoBedSources'] and not a['hiddenOnNavigation']['sources'] and not a['pageErrors']
        assert a['waitingRoom']['roomAfterClosingExplore']=='silent'
    static=read('static')['sectors']
    lights=read('lighting')['worlds']
    assert len(static)==len(lights)==24 and not any(r['differences'] for r in static)
    assert all(h['culledPixelDifferences']==h['cachedPixelDifferences']==0 for r in lights for h in r['headings'])
    shots=[read(stage+'-views') for stage in nav]
    assert shots[0].keys()==shots[1].keys()==worlds
    for world in worlds:
        a,b=[v[world] for v in shots]
        assert [a['revision'],b['revision']]==revisions[world]
        assert all(a[k]==b[k] for k in ('actor','rigs'))
        for k in ('cover','crew','machine'):
            assert b[k]['clearance']>.45 and b[k]['moved']>=.75 and len(b[k]['hashes'])==2
        for rig,choice in zip(b['rigs'],RIVALS,strict=True):
            assert (rig['team'],rig['model'],rig['slot'])==choice
            assert len(rig['samples'])==6 and all(s['visible']>0 for s in rig['samples'])
        if world!='yerevan':
            assert a==b
        else:
            changed=[]
            for k in ('crew','cover','machine'):
                old,new=a[k],b[k]
                assert fields(old,'clearance','moved','x','z','yaw','name')==fields(new,'clearance','moved','x','z','yaw','name')
                changed.extend([f'{k}/{i}' for i,(x,y) in enumerate(zip(old['hashes'],new['hashes'],strict=True)) if x!=y])
            assert fields(a['color'],'model','slot','targetTeam','crouching')==fields(b['color'],'model','slot','targetTeam','crouching')
        for x in (a,b):
            assert set(x['color']['frames'])=={'WebGL','Canvas'}
            assert all(len(set(v))==2 for v in x['color']['frames'].values())
    station=dict(revisions=revisions,actorMasks=720,reference=720,staticRgba=144,matchedStatic=144-len(changed),changedStatic=changed,
                 viewHashes=[digest(v) for v in shots],rosevault=[fields(v['yerevan'],'crew','cover','machine','color') for v in shots])
    return dict(worlds=24,starts=384,cover=150,visits=2368,races=races,files=files,liveRooms=rooms,
                coverChecks=data['pulseGeometry'],routesSha256=digest(route),visitsSha256=digest(visits),
                guidedWalks=22,stops=76,guidedFrames=9002,directedPaths=286,pairedFrames=196788,
                storyExits=24,stations=station,audio=audio,walkModulesSha256=modules(before,after),
                floorChecks=sum(v['floorSamples'] for v in static),staticFrames=sum(v['frames'] for v in static),
                lightingHeadings=sum(len(r['headings']) for r in lights))


def outcomes(stream):
    counts = Counter(stream)
    return dict(attempts=counts.total(), intended=counts.pop('*',0), missed=counts.pop('.',0),
                otherSeats=counts)


def local(rows,hits):
    assert len(rows)==len(PAIRS)*4+8*len(TICKS)
    stats,controls={},{}
    for key,row in rows.items():
        site,which,team,stance=key.split('/')
        bucket=stats.setdefault(site,Counter())
        assert len(row['webgl'])==6 and len(row['canvas'])==2
        for mode in ('webgl','canvas'):
            bucket[mode]+=len(row[mode])
            bucket[mode+'Visible']+=sum(x['visible']>0 for x in row[mode])
        if site in ('c1-a7','c5-a7'):
            controls[key]=[row['webgl'][0]['visible'],row['canvas'][0]['visible']]
            continue
        for j,low in enumerate('SC'):
            hit=hits[f'wayfinder/{site}/{which}/{team[0]}/{stance}{low}'][8]
            bucket['direct' if hit=='*' else 'blocked']+=1
            if hit=='*':
                assert all(p['visible'] for p in row['webgl'][j*3:j*3+3]) and row['canvas'][j]['visible'],key
    walk={k:[v['webgl'][0]['visible'],v['canvas'][0]['visible']]
             for k,v in rows.items() if k.startswith('walk/') and k.endswith('/S')}
    return dict(groups=stats,standingContact=controls,standingWalk=walk,sha256=digest(rows))



def native(root,stage,label,server,revision):
    folder=root/'native'
    def load(suffix):
        return rose.base.read(folder/'sealed'/f'{stage}-rosevault-{suffix}')
    chart,opening,focus,physical=map(load,('tracks.json.gz','openings.json','contact.json','returns.json'))
    assert chart['release']==label and chart['mapRevision']==opening['mapRevision']==focus['mapRevision']==physical['revision']==revision
    assert chart['serverSha256']==physical['serverSha256']==server
    prior=rose.base.read(rose.base.ARCHIVE/'postbell/rosevault-return.json')
    preserved=('views','contacts','protections','doorReturns','trips')
    assert fields(physical,*preserved)==fields(prior,*preserved)
    # The Postbell reference predates the shared steering changes. Keep goals, then
    # pin every bot pose/tick/error to the independent Goldfold baseline.
    changes=[]
    for old,new in zip(prior['bots'],physical['bots'],strict=True):
        assert old['team']==new['team'] and len(new['turns'])==53
        for i,(a,b) in enumerate(zip(old['turns'],new['turns'],strict=True)):
            assert a['goal']==b['goal']
            if a['ticks']!=b['ticks']:
                changes.append(dict(team=new['team'],turn=i,goal=b['goal'],postbell=a['ticks'],goldfold=b['ticks']))
    assert digest(physical['bots'])=='9734d80748b90cddeac89cd92f3a8d8ca558dcdb8505e818098f479d96b8d8b0'
    signed=next(s for s in rose.base.read(rose.base.ARCHIVE/'broadsheet/races.json')['candidate']['sectors'] if s['name']=='Rosevault')
    assert all(opening['race'][k]==signed[k] for k in ('name','summary','legs','sides'))
    _,poses=rose.shared.measure_walks(chart,rose.base.read(folder/f'{stage}-xyz.json'),signed)
    exposure=rose.sight(opening,focus,poses)
    assert sum(c['accepted'] for c in exposure['roomShots'].values())==1952
    return dict(routeSamples=sum(len(v) for v in poses.values()),signedPhysical=digest(fields(physical,*preserved,'bots')),
                circuits=len(physical['trips']), doors=sum(len(i['doors']) for i in physical['doorReturns']),
                shelters=sum(len(i['shelterReturns']) for i in physical['doorReturns']), patrolLegs=106,
                priorSteeringDifference=changes, tracks=digest(chart['paths']),contacts=digest(opening['contacts']),
                focusHash=digest(fields(focus,'assignments','rosterAtSpawn')),roomShots=exposure['roomShots'],
                firstSight=exposure['medianFirstTick'], focusCases=[fields(c,'pair','cyanMark','first','roomReceivers') for c in exposure['cases']])


def verify(root,before,after):
    def read(name):
        return json.loads((root/(name+'.json')).read_bytes())
    report=world_checks(root,before,after,read)
    assert not report['stations']['changedStatic']
    assert read('before-views')['yerevan']['color']==read('after-views')['yerevan']['color']
    old,new=manifest(before),manifest(after)
    changes=sorted(k for k in old.keys()|new.keys() if old.get(k)!=new.get(k))
    plates={f'assets/sector-atlas/24-{name}-now.webp' for name in ('front','crew','machine')}
    modules={f'assets/worlds/yerevan/{name}.js{suffix}' for suffix in ('','.br','.gz')
             for name in ('bird-relay','fired-wing','karas-yard','north-terrace')}
    assert set(changes)==modules and not plates.intersection(changes),changes
    assert report['files']['before']['plateManifestSha256']==report['files']['after']['plateManifestSha256']
    report['client']=dict(changes=changes,before=digest(old),after=digest(new))
    revisions=report['stations']['revisions']['yerevan']
    assert read('pairs')==json.loads(json.dumps(PAIRS))
    rooms={}
    for side,label,revision in zip(['before','after'],['Goldfold','Claywing'],revisions,strict=True):
        shots,masks,battles,motion,chase=[read(side+'-'+suffix) for suffix in ('damage','local','rooms','motion','chase')]
        assert shots['mapRevision']==masks['revision']==revision
        assert shots['serverSha256']==battles['serverSha256']==motion['assembly']==chase['assembly']==report['files'][side]['serverSha256']
        assert len(battles['observations'])==4
        rooms[side]=[]
        for row in battles['observations']:
            assert row['MapRevision']==revision and row['deviceUsers']==3 and row['botToBotImpacts']>0
            assert row['elapsedSeconds']>=90 and row['snapshots']>0
            rooms[side].append(fields(row,'mode','sample','elapsedSeconds','snapshots','deviceUsers','botToBotImpacts','firstObservedSeconds'))
        case=native(root,side,label,shots['serverSha256'],revision)
        data=(case,fields(shots,'local','spawn','offsets'),fields(masks,'results','floor'),motion['visits'],chase['runs'])
        if side=='before':
            reference=data
        else:
            assert reference[:2]==data[:2] and reference[3:]==data[3:]
            assert reference[2]['floor']==data[2]['floor']
            priorRows=reference[2]['results']
            deltas=read('contact-rows')
            checked={}
            assert priorRows.keys()==masks['results'].keys()
            for key,row in masks['results'].items():
                previous=priorRows[key]
                assert previous['config']==row['config']
                for mode in ('webgl','canvas'):
                    for i,(a,b) in enumerate(zip(previous[mode],row[mode],strict=True)):
                        if a==b: continue
                        assert key.split('/')[0] in ('walk','north','fired','jar')
                        assert bool(a['visible'])==bool(b['visible'])
                        if mode=='webgl':
                            assert all(a[k]==b[k] for k in a if k not in ('visibleHash','visible'))
                        item=f'{key}/{mode}/{i}'
                        change=checked[item]=deltas[item]
                        assert (a['visible'],b['visible'])==(change['before'],change['after'])
                        if change['rowsFromFoot']>3:
                            assert key=='jar/3/cyan/C' and mode=='webgl' and change['different']==1
                            assert a['visible']==b['visible'] and shots['local']['wayfinder/jar/3/c/CC'][8]=='.'
            assert checked==deltas
            case['contactRows']=deltas
            case['maskDelta']={}
            for mode in ('webgl','canvas'):
                group=[r for k,r in deltas.items() if '/'+mode+'/' in k]
                case['maskDelta'][mode]=dict(changes=len(group),maxLoss=max((v['before']-v['after'] for v in group),default=0),
                        maxDifferent=max((v['different'] for v in group),default=0))
            case['priorMasksSha256']=digest(priorRows)
    assert all(r.get('arrived',True) for r in motion['visits']+chase['runs'])
    report['motion']=summarise(motion['visits'])
    report['chase']=pursuit(chase['runs'])
    sight=read('sight')
    assert [sight['priorRevision'],sight['revision']]==revisions and sight['samples']==92160
    assert sight['serverSha256']==shots['serverSha256']
    assert not any(sight[k] for k in ('screened','exposed','positionChanges','relocatedSamples'))
    assert len(shots['offsets'])==109 and shots['offsets'][8]==0
    assert len(shots['local'])==84*8*3 and len(shots['spawn'])==1536
    assert all(len(seq)==109 for group in ('local','spawn') for seq in shots[group].values())
    assert Counter(v[8] for v in shots['spawn'].values())=={'.':1512,'3':24}
    assert all(v[8]=='*' for k,v in shots['local'].items() if '/walk/' in k)
    for k,v in shots['local'].items():
        assert shots['local']['wayfinder/'+k.split('/',1)[1]]==v
    case.update(activeRooms=rooms,movingSight=sight,pairs=PAIRS,floorPoints=len(masks['floor']),floorHash=digest(masks['floor']),
                masks=local(masks['results'],shots['local']))
    case['shots']=dict(sha256=digest(data[1]))
    for group in ('local','spawn'):
        rows=shots[group]
        case['shots'][group]=dict(centre=outcomes(v[8] for v in rows.values()),
            all=outcomes(''.join(rows.values())),
            recipientsByPair=Counter({pair:sum(v.count('*') for k,v in rows.items() if '/'.join(k.split('/')[1:3])==pair)
                       for pair in sorted({'/'.join(k.split('/')[1:3]) for k,v in rows.items() if '*' in v})}))
    edges=[read(stage+'-edges') for stage in ('before','after')]
    assert [e['revision'] for e in edges]==revisions
    samples=edges[0]['rows']
    assert samples==edges[1]['rows'] and len(samples)==120
    angles={}
    for key,row in samples.items():
        name,num,team,stance,idx=key.split('/')
        assert shots['local'][f'wayfinder/{name}/{num}/{team[0]}/{stance}'][int(idx)]=='*'
        assert len(row['webgl'])==3 and len(row['canvas'])==1
        angles[key]=[row['webgl'][0]['visible'],row['canvas'][0]['visible']]
    assert sum(v[0] for v in angles.values())==0 and sum(v[1] for v in angles.values())==1
    blocked={}
    for key in angles:
        site,num,team,stance,idx=key.split('/')
        pose=f'{site}/{num}'
        source,dest=PAIRS[pose][::1 if team=='amber' else -1]
        indices=[i for i,v in enumerate(shots['local'][f'wayfinder/{pose}/{team[0]}/{stance}']) if v=='*']
        block=dict(observer=source,target=dest,accepted=indices)
        assert blocked.setdefault(pose+'/'+team,block)==block
    assert len(blocked)==10
    case['offCentre']=dict(samples=len(samples), angles=angles, sha256=digest(samples),
        offsets=shots['offsets'],blindDirections=blocked,
        webglVisible=sum(bool(v[0]) for v in angles.values()),softwareVisible=sum(bool(v[1]) for v in angles.values()))
    spawnKeys={k for k,v in shots['spawn'].items() if v[8]!='.'}
    assert {k.split('/')[1] for k in spawnKeys}=={'c1','c5'} and all('/a7/' in k for k in spawnKeys)
    assert all(k.startswith('wayfinder/walk/approach/a/') for k,s in shots['local'].items() if k.startswith('wayfinder/') and '7' in s)
    case['shots']['approach']=outcomes(shots['local']['wayfinder/walk/approach/a/SS'])
    report['rosevault']=case
    return report


if __name__=='__main__':
    root,before,after=(Path(s).resolve() for s in argv[1:4])
    report=verify(root,before,after)
    out=root/'verified'
    out.mkdir(exist_ok=True,parents=True)
    write(out/'regression.json',report)
    print(report['rosevault']['masks']['groups'])
