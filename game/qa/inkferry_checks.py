"""Pair the all-world checks, two-sided ferry routes, native damage and actor masks."""
from collections import Counter
import json
from pathlib import Path
from sys import argv

from frontline_render_check import write
from hashlib import sha256
from drawell_regression import package
from detent_checks import RIVALS
from imprint_checks import active_rooms
from moonwake_regression import SUITES
from punchmark_checks import modules
from inkferry_checks_local import PAIRS, TICKS
from moonwake_regression import fields, digest
from wheeltrack_checks import manifest, summarise
from rimshift_checks import summarise as pursuit


def world_checks(root, before, after, read):
    """Keep Goldspoke's checks while allowing only the far Rime sign in the distant station view."""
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
    assert [w for w,(x,y) in revisions.items() if x!=y]==['stockholm']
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
        assert all(a[k]==b[k] for k in ('actor','rigs','cover','crew'))
        for k in ('cover','crew','machine'):
            assert b[k]['clearance']>.45 and b[k]['moved']>=.75 and len(b[k]['hashes'])==2
        for rig,choice in zip(b['rigs'],RIVALS,strict=True):
            assert (rig['team'],rig['model'],rig['slot'])==choice
            assert len(rig['samples'])==6 and all(s['visible']>0 for s in rig['samples'])
        if world!='stockholm':
            assert a==b
        else:
            old,new=a['machine'],b['machine']
            assert fields(old,'clearance','moved','x','z','yaw','name')==fields(new,'clearance','moved','x','z','yaw','name')
            assert old['hashes'][1]==new['hashes'][1] and old['hashes'][0]!=new['hashes'][0]
            assert fields(a['color'],'model','slot','targetTeam','crouching')==fields(b['color'],'model','slot','targetTeam','crouching')
        for x in (a,b):
            assert set(x['color']['frames'])=={'WebGL','Canvas'}
            assert all(len(set(v))==2 for v in x['color']['frames'].values())
    station=dict(revisions=revisions,actorMasks=720,reference=720,staticRgba=144,matchedStatic=143,
                 viewHashes=[digest(v) for v in shots],sluice=[fields(v['stockholm'],'machine','color') for v in shots])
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


def compare_masks(local, rows):
    groups, channels = {}, {}
    assert len(rows)==len(PAIRS)*4+len(TICKS)*8
    for key,row in rows.items():
        zone,seat,side,pose=key.split('/')
        group=groups.setdefault(zone,Counter())
        assert len(row['webgl'])==6 and len(row['canvas'])==2
        for kind in ('webgl','canvas'):
            masks=row[kind]
            group[kind]+=len(masks)
            group[kind+'Visible']+=sum(s['visible']>0 for s in masks)
        if zone in ('contact','parked'):
            if 319 <= int(pose) <= 324:
                channels[key]=[row['webgl'][0]['visible'],row['canvas'][0]['visible']]
                assert min(channels[key])>0
            continue
        for i,crouched in enumerate('SC'):
            shot=local[f'{zone}/{seat}/{side[0]}/{pose}{crouched}'][8]
            group[{'*':'direct','.':'miss'}.get(shot,'intercepted')]+=1
            if shot=='*':
                assert all(s['visible'] for s in row['webgl'][3*i:3*i+3])
                assert row['canvas'][i]['visible']
    assert len(channels)==48
    return dict(groups=groups, pairedMasksSha256=digest(rows), channelStanding=channels)


def verify(root,before,after):
    def read(stem):
        return json.loads((root/(stem+'.json')).read_bytes())

    report=world_checks(root,before,after,read)
    old,new=manifest(before),manifest(after)
    changes=sorted(k for k in old.keys() | new.keys() if old.get(k)!=new.get(k))
    allowed={f'assets/worlds/stockholm/{k}.js{suffix}' for k in ('scene','island-turn','printer')
             for suffix in ('','.gz','.br')}
    plates={'assets/sector-atlas/22-'+key+'-now.webp' for key in ('front','machine')}
    assert set(changes)==allowed|plates,changes
    report['atlas']={k:[old[k],new[k]] for k in sorted(plates)}
    contribution=report['stations']['isolatedSluice']=read('sluice')
    assert set(contribution)=={'Canvas','WebGL'}
    for entry in contribution.values():
        assert entry['lost']==entry['gained']==entry['overlap']==0
        assert entry['emptyEdits']==entry['occupiedEdits']>0 and entry['before']==entry['after']>0
    report['client']=dict(changed=changes,before=digest(old),after=digest(new))
    for stem,records,fn in [('motion','visits',summarise),('chase','runs',pursuit)]:
        earlier,later=[read(e+'-'+stem) for e in ('before','after')]
        assert earlier[records]==later[records]
        assert all(r.get('arrived',True) for r in later[records])
        report[stem]=fn(later[records])
    ferry=read('native/sealed/comparison')
    assert ferry['paths']==32 and ferry['arrivalFirsts']['races']==128
    revisions=report['stations']['revisions']['stockholm']
    sight=read('sight')
    assert [sight['priorRevision'],sight['revision']]==revisions and sight['samples']==92160
    assert sight['serverSha256']==report['files']['after']['serverSha256']
    assert not any(sight[k] for k in ('screened','exposed','positionChanges','relocatedSamples'))
    ferry['movingSight']=sight
    rooms=ferry['encounters']={}
    fixtures=read('pairs')
    assert fixtures==json.loads(json.dumps(PAIRS)) and len(fixtures)==53
    for stage,rev,stamp in zip(('before','after'),revisions,ferry['publications'],strict=True):
        server=report['files'][stage]['serverSha256']
        assert stamp['serverSha256']==server and stamp['mapRevision']==rev
        assert read(stage+'-motion')['assembly']==read(stage+'-chase')['assembly']==server
        rivals=read(stage+'-local')
        shots=read(stage+'-damage')
        observations=read(stage+'-encounters')
        assert rivals['revision']==shots['mapRevision']==rev
        assert observations['serverSha256']==shots['serverSha256']==server
        samples=observations['observations']
        assert len(samples)==4 and {(s['mode'],s['sample']) for s in samples}=={
            (mode,i) for mode in ('classic','gun-game') for i in (1,2)}
        assert all(s['MapRevision']==rev and s['snapshots'] and s['deviceUsers'] and s['botToBotImpacts']
                   for s in samples)
        rooms[stage]=[fields(s,'mode','sample','snapshots','deviceUsers','botToBotImpacts')
                      for s in samples]
        world=fields(rivals,'results','floor')
        hits=fields(shots,'offsets','local','spawn')
        if stage=='before':
            original=world,hits
        else:
            assert original==(world,hits)
    assert len(hits['offsets'])==109 and hits['offsets'][8]==0
    assert len(hits['local'])==len(PAIRS)*8 and len(hits['spawn'])==3*2*8*8*4
    assert all(v=='.'*109 for v in hits['spawn'].values())
    assert all(len(v)==109 for v in hits['local'].values())
    ferry['shots']=dict(spawn=outcomes(''.join(hits['spawn'].values())),
                        fixture=outcomes(''.join(hits['local'].values())),
                        centre=outcomes(v[8] for v in hits['local'].values()),sha256=digest(hits))
    ferry['rigs']=compare_masks(hits['local'],world['results'])
    ferry['positions']=dict(pairs=fixtures,floorSha256=digest(world['floor']),points=len(world['floor']))
    report['ferry']=ferry
    return report


if __name__=='__main__':
    root,before,after=map(Path,argv[1:])
    result=verify(root,before,after)
    out=root/'verified'
    out.mkdir(exist_ok=True,parents=True)
    write(out/'regression.json',result)
    print(result['ferry']['shots'])
    print(result['ferry']['rigs']['groups'])
