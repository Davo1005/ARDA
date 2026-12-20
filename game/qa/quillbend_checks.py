"""Check Imprint against Quillbend and isolate all changed silhouettes."""
from hashlib import sha256
import json
from pathlib import Path
from sys import argv
import re
from shutil import copyfile

from frontline_render_check import write
from moonwake_regression import digest, fields
import sunplume_checks as prior
from imprint_checks import active_rooms, stations, ink_checks


def support(before,after):
    def pair(name):
        return [(f/'wwwroot'/name).read_text('utf-8') for f in (before,after)]
    a,b=pair('city-walk-guide.js')
    assert a==b
    names=re.findall(r'from "\./([^"]+)"',a)
    book='melbourne-book-walk.js'
    assert len(set(names))==22 and book in names
    for f in names:
        x,y=pair(f)
        if f!=book:assert x==y,f
    x,y=pair(book)
    old='x: -13.55, z: 20.2'
    assert x.count(old)==1 and x.replace(old,'x: -13.40, z: 20.2')==y
    return dict(module=book,field='bookWalk.stops[1].via[1].x',z=20.2,before=-13.55,after=-13.40,
                moduleHashes=[sha256(f.encode()).hexdigest() for f in (x,y)])


def compare_masks(read,ink):
    old,new=[read(e+'-masks') for e in ink]
    assert old['floor']==new['floor'] and old['rails']==[] and new['rails']==[156]
    assert [old['revision'],new['revision']]==[x['revision'] for x in ink.values()]
    a,b=old['results'],new['results']
    assert len(a)==596 and a.keys()==b.keys()
    groups={}
    for k in a:
        g=groups.setdefault(k.split('/')[0],dict(samples=0,changed=0,visible=0))
        assert a[k]['config']==b[k]['config']
        for x,y in zip(a[k]['samples'],b[k]['samples'],strict=True):
            assert x['fullHash']==y['fullHash'] and bool(x['visible'])==bool(y['visible'])
            g['samples']+=1
            g['visible']+=int(y['visible']>0)
            g['changed']+=int(x['visibleHash']!=y['visibleHash'])
    delta=read('delta')
    assert delta['fasciaOnlyRestored']==delta['changes']==sum(g['changed'] for g in groups.values())
    assert all(n in ('turn','step') or not g['changed'] for n,g in groups.items())
    assert sum(g['samples'] for g in groups.values())==3576
    assert sum(g['visible'] for g in groups.values())==3192
    limits=delta['maxima']
    assert limits['rows']['rows']<=5 and limits['count']['count']<=44 and limits['gone']['gone']<=26
    assert limits['fraction']['gone']/limits['fraction']['before']<.0075 and limits['gain']['gain']==0
    return dict(groups=groups, floorSites=len(new['floor']), before=digest(a), after=digest(b), **delta)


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
    assert stages['before']['layoutSha256']==stages['after']['layoutSha256']
    assert stages['before']['mapManifestSha256']==stages['after']['mapManifestSha256']
    assert builds['before']['rendererSha256']==builds['after']['rendererSha256']
    assert stages['before']['plateManifestSha256']==stages['after']['plateManifestSha256']
    assert [fields(r,'world','mode','botCount') for r in rooms['before']]==[
        fields(r,'world','mode','botCount') for r in rooms['after']]
    race={}
    for suite in prior.SUITES:
        paired = read('after-'+suite)
        assert paired['baseline']==read('before-'+suite)['baseline']
        for stage, side in zip(nav,['baseline','candidate']):
            assert paired[side]['serverSha256'] == builds[stage]['serverSha256']
        assert paired['candidateBotGameplay']['navReportSha256']==sha256((root/'after-nav.json').read_bytes()).hexdigest()
        for a,b in zip(paired['baseline']['sectors'],paired['candidate']['sectors'],strict=True):
            assert all(a[k]==b[k] for k in ('name','summary','sides','legs'))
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
    report=dict(worlds=24, starts=384, routesSha256=digest(route), cover=150, visits=2368,
                visitHashByWorld={k:digest(v) for k,v in visits.items()}, races=race,
                maximumOffsetM=max(v['missMetres'] for rows in visits.values() for v in rows),
                liveRooms=rooms, files=stages, audio=audio, staticFrames=sum(r['frames'] for r in fixed),
                floorChecks=sum(r['floorSamples'] for r in fixed), lightingHeadings=sum(len(r['headings']) for r in lights),
                guidedWalks=22, stops=76, guidedFrames=9002, directedPaths=286, pairedFrames=196788,
                storyExits=24, stations=stations(read,nav),
                deckRays=sum(v['deckTraces'] for v in nav['after'].values()),
                coverChecks=read('after-nav')['pulseGeometry'],
                walkChange=support(before,after), masks=compare_masks(read,ink),
                ink=ink_checks(read,ink))
    out.mkdir(parents=True, exist_ok=True)
    copyfile(root/'soles.png',out/'soles.png')
    write(out/'regression.json',report)
    print('Verified 24 worlds and the two native controls.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled')
    if len(argv)!=5:
        raise SystemExit('Expected SCRATCH BEFORE AFTER OUTPUT')
    verify(*map(Path,argv[1:]))
