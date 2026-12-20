"""Verify all worlds and compare Ink Junction to both historical mask fingerprints."""
from hashlib import sha256
import json
from pathlib import Path
from sys import argv
import re

from frontline_render_check import write
from moonwake_regression import digest, fields
import sunplume_checks as prior
from imprint_checks import active_rooms, ink_checks


def modules(before,after):
    def pair(name):
        return [(f/'wwwroot'/name).read_text('utf-8') for f in (before,after)]
    a,b=pair('city-walk-guide.js')
    assert a==b
    names=re.findall(r'from "\./([^"]+)"',a)
    assert len(set(names))==22 and 'melbourne-book-walk.js' in names
    for f in names:
        x,y=pair(f)
        assert x==y,f
    return digest({n:pair(n)[0] for n in names})


def compare_masks(read,ink):
    path=Path(__file__).resolve().parents[1]/'verification/arda-worlds/quillbend/checks/regression.json'
    history=json.loads(path.read_bytes())['masks']
    def load(key):
        a,b=[read(e+'-'+key) for e in ink]
        assert [a['revision'],b['revision']]==[x['revision'] for x in ink.values()]
        return a,b
    old,new=load('masks')
    assert old['floor']==new['floor'] and old['rails']==new['rails']==[156]
    a,b=old['results'],new['results']
    assert len(a)==596 and a.keys()==b.keys()
    assert digest(a)==history['after'] and digest(b)==history['before']
    groups={}
    for k in a:
        g=groups.setdefault(k.split('/')[0],dict(samples=0,changed=0,visible=0))
        assert a[k]['config']==b[k]['config']
        for x,y in zip(a[k]['samples'],b[k]['samples'],strict=True):
            assert x['fullHash']==y['fullHash'] and bool(x['visible'])==bool(y['visible'])
            g['samples']+=1
            g['visible']+=int(y['visible']>0)
            g['changed']+=int(x['visibleHash']!=y['visibleHash'])
    assert groups==history['groups']
    assert sum(g['samples'] for g in groups.values())==3576
    assert sum(g['changed'] for g in groups.values())==621
    first,last=load('fare')
    assert first['floor']==last['floor'] and first['results']==last['results']
    assert first['tram']<last['tram'] and len(first['results'])==112
    n=sum(bool(x['visible']) for v in first['results'].values() for x in v['samples'])
    assert 0<n<672
    fare=dict(samples=672,visible=n,faces=[first['tram'],last['tram']],sha256=digest(first['results']))
    plain,paint=load('canvas')
    reference=lambda r:digest({k:[x['reference'] for x in row] for k,row in r['rows'].items()})
    assert reference(plain)==reference(paint)
    assert plain['stats']['count']==paint['stats']['count']==336
    assert paint['faces']==dict(total=156,upper=72,decals=84)
    assert plain['stats']['lost'] and paint['stats']['appearance']
    assert not any(paint['stats'][k] for k in ('ground','lost','gained','changed'))
    canvas=dict(plainDepthMaskSha256=reference(plain),before=plain['stats'],after=paint['stats'])
    return dict(groups=groups,floorSites=len(new['floor']),quillbend=digest(a),punchmark=digest(b),
                imprint=history['before'],restored=621,fare=fare,canvas=canvas)


def stations(read,nav):
    a,b=[read(e+'-views') for e in nav]
    assert set(a)==set(b)==set(nav['before'])==set(nav['after']) and len(a)==24
    for world in a:
        assert a[world]['revision']!=b[world]['revision']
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


def verify(root, before, after, out):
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
        builds[edition]=dict(revision=rows["melbourne"]['geometryRevision'],
            serverSha256=sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest(),
            rendererSha256=sha256((folder/'wwwroot/world-renderer.js').read_bytes()).hexdigest())
        stages[edition]=prior.package(folder, builds[edition])
        for name in ('depot-renderer','world-renderer'):
            stages[edition][name]=sha256((folder/'wwwroot'/(name+'.js')).read_bytes()).hexdigest()
    assert stages['before']['layoutSha256']==stages['after']['layoutSha256']
    assert stages['before']['mapManifestSha256']==stages['after']['mapManifestSha256']
    assert all(stages['before'][key]!=stages['after'][key] for key in ('world-renderer','depot-renderer'))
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
    ink={e:dict(revision=items['melbourne']['geometryRevision'],serverSha256=builds[e]['serverSha256'])
         for e,items in nav.items()}
    coal=read('sight')
    assert [coal['priorRevision'],coal['revision']]==[v['gyumri']['geometryRevision'] for v in nav.values()]
    assert coal['serverSha256']==builds['after']['serverSha256'] and coal['samples']==92160
    assert not any(coal[k] for k in ('screened','exposed','positionChanges','relocatedSamples'))
    report=dict(coalclaySight=coal,worlds=24, starts=384, routesSha256=digest(route), cover=150, visits=2368,
                visitHashByWorld={k:digest(v) for k,v in visits.items()}, races=race,
                maximumOffsetM=max(v['missMetres'] for rows in visits.values() for v in rows),
                liveRooms=rooms, files=stages, audio=audio, staticFrames=sum(r['frames'] for r in fixed),
                floorChecks=sum(r['floorSamples'] for r in fixed), lightingHeadings=sum(len(r['headings']) for r in lights),
                guidedWalks=22, stops=76, guidedFrames=9002, directedPaths=286, pairedFrames=196788,
                storyExits=24, stations=stations(read,nav),
                deckRays=sum(v['deckTraces'] for v in nav['after'].values()),
                coverChecks=read('after-nav')['pulseGeometry'],
                walkModulesSha256=modules(before,after), masks=compare_masks(read,ink),
                ink=ink_checks(read,ink))
    out.mkdir(parents=True, exist_ok=True)
    write(out/'regression.json',report)
    print('Verified 24 worlds and the two native controls.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled')
    if len(argv)!=5:
        raise SystemExit('Expected SCRATCH BEFORE AFTER OUTPUT')
    verify(*map(Path,argv[1:]))
