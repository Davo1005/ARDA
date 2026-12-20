"""Prove serving, movement, stationary room and renderer parity for Goldspoke."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from sys import argv

from frontline_render_check import write
from moonwake_regression import digest, fields
from imprint_checks import active_rooms
from punchmark_checks import modules
from goldspoke_checks_masks import PAIRS, TICKS
import sunplume_checks as prior


def stations(read,nav,changed):
    a,b=[read(e+'-views') for e in nav]
    assert set(a)==set(b)==set(nav['before'])==set(nav['after']) and len(a)==24
    assert {k for k in a if a[k]['revision']!=b[k]['revision']}==changed
    for world in a:
        for e,t in zip(nav,(a,b)):
            assert t[world]['revision']==nav[e][world]['geometryRevision']
        names=['crew','cover','machine','actor','rigs','color']
        assert fields(a[world],*names)==fields(b[world],*names),world
        row=b[world]
        for k in names[:3]:
            assert row[k]['clearance']>.45 and row[k]['moved']>=.75 and len(row[k]['hashes'])==2
        for rig,rival in zip(row['rigs'],prior.RIVALS,strict=True):
            assert (rig['team'],rig['model'],rig['slot'])==rival
            assert len(rig['samples'])==6 and all(s['visible']>0 for s in rig['samples'])
        assert set(row['color']['frames'])=={'WebGL','Canvas'}
        assert all(len(set(v))==2 for v in row['color']['frames'].values())
    return dict(actorMasks=720,clearDepthMasks=720,staticRgba=144,colourPerRenderer=48,
                beforeSha256=digest(a),afterSha256=digest(b),
                revisions={w:[a[w]['revision'],b[w]['revision']] for w in a})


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
    assert stages['before']['plateManifestSha256']==stages['after']['plateManifestSha256']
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


def frostwheel(root, report):
    def read(name):
        return json.loads((root/(name+'.json')).read_bytes())

    rev=report['stations']['revisions']
    for world,name in [('gyumri','sight'),('montreal','frost-sight')]:
        data=read(name)
        assert [data['priorRevision'],data['revision']]==rev[world]
        assert data['serverSha256']==report['files']['after']['serverSha256'] and data['samples']==92160
        assert not any(data[k] for k in ('screened','exposed','positionChanges','relocatedSamples'))
        report[name]=data
    assert read('pairs')==json.loads(json.dumps(PAIRS))
    previous=None
    for stage,revision in zip(['before','after'],rev['montreal'],strict=True):
        room,masks=[read(stage+'-'+kind) for kind in ('damage','masks')]
        assert room['mapRevision']==masks['revision']==revision
        assert room['serverSha256']==report['files'][stage]['serverSha256']
        assert room['opening']==dict(fitter=55808,signal=55808,wayfinder=55808)
        assert len(room['offsets'])==109 and room['offsets'][8]==0
        assert len(room['local'])==len(PAIRS)*8 and all(len(r)==109 for r in room['local'].values())
        ledger=fields(room,'opening','offsets','local'),fields(masks,'floor','results')
        if previous is not None: assert previous==ledger
        previous=ledger
    outcomes=Counter(''.join(room['local'].values()))
    summary={group:Counter() for group in {key.split('/')[0] for key in PAIRS}}
    for label,values in room['local'].items():
        summary[label.split('/')[0]].update(values)
    assert set(outcomes)==set('*.5678')
    counts=dict(attempts=outcomes.total(), intended=outcomes['*'],missed=outcomes['.'],
                intercepted={'a'+k:outcomes[k] for k in '5678'})
    for key,v in room['local'].items():
        if any(k.isdigit() for k in v):
            assert '/a/' in key and key.startswith('arrows/')
    groups={}
    for key,row in masks['results'].items():
        g=groups.setdefault(key.split('/')[0],Counter())
        assert len(row['webgl'])==6 and len(row['canvas'])==2
        for kind in ('webgl','canvas'):
            for sample in row[kind]:
                g[kind+'Visible' if sample['visible'] else kind+'Blocked']+=1
    assert len(masks['results'])==4*(len(PAIRS)+sum(map(len,TICKS.values())))==472
    cross=read('crossfire')
    assert cross['before']==cross['after']
    catches={k:'a'+s[8] for k,s in room['local'].items() if s[8].isdigit()}
    assert len(catches)==28 and catches=={k:r['recipient'] for k,r in cross['after'].items()}
    lows={}
    for k in ['a1','recipient']:
        pixels=[px for r in cross['after'].values() for samples in r[r[k] if k=='recipient' else k]
                for px in samples]
        assert len(pixels)==168 and min(pixels)>0
        lows[k]=min(pixels)
    edges=read('after-edges')
    assert edges==read('before-edges') and len(edges)==200
    center=Counter()
    totals=Counter()
    openwork={}
    for key,values in room['local'].items():
        place,num,side,stance=key.split('/')
        team='amber' if side=='a' else 'cyan'
        row=masks['results'][f"{place}/{num}/{team}/{stance[0]}"]
        i=int(stance[1]=='C')
        web=row['webgl'][3*i]['visible']
        canvas=row['canvas'][i]['visible']
        assert bool(web)==bool(canvas)
        actual=values[8]
        if actual=='*':
            assert web
            center['direct']+=1
        elif actual=='.': center['missVisible' if web else 'missHidden']+=1
        else: center['intercepted']+=1
        if key in edges:
            line=edges[key]
            assert (line['wall'] is not None)==(actual=='.')
            if actual=='*':
                assert line['mesh'] is None
                totals['reached']+=1
            elif line['mesh'] is None:
                openwork[key]=dict(point=line['wall'],webglPixels=web,canvasSamples=canvas)
                totals['blockedWithoutMesh']+=1
            else:
                totals['blockedWithMesh']+=1
    assert center==dict(direct=524,missVisible=152,missHidden=72,intercepted=28)
    assert totals==dict(reached=128,blockedWithMesh=30,blockedWithoutMesh=42)
    clearance=dict(total=len(edges),**totals,sha256=digest(edges),gaps=openwork)
    return dict(centres=center,workshop=clearance,room=dict(opening=room['opening'],local=counts,resultsByLocation=summary,sha256=digest(ledger[0]),
                          pairs=len(PAIRS),offsets=len(room['offsets'])),
                masks=dict(sites=len(masks['floor']),sha256=digest(ledger[1]),poses=len(masks['results']),groups=groups,
                           ticks={'-'.join(k):v for k,v in TICKS.items()}),
                crossfire=dict(occupiedCentre=len(catches),minPixels=lows,counts=cross['after']))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable Python assertions')
    root,before,after,out=map(Path,argv[1:])
    report=paired(root,before,after,{'montreal'})
    report['frostwheel']=frostwheel(root,report)
    out.mkdir(parents=True,exist_ok=True)
    write(out/'regression.json',report)
    print('Verified all 24 worlds and Frostwheel local controls.')
