"""Check Detent against Pinion on isolated, published servers."""
from pathlib import Path
from sys import argv
import json
import hashlib
import re
from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from haulback_regression_views import SWEEP
from pinion_regression_lane import MASKS
from pinion_tour import verify as bird
from pinion_regression import market_lane
from moonwake_regression import SUITES, fields, digest
from drawell_regression import package

# The first three reproduce the late equipment arrivals from the Salt replay.
RIVALS = [('amber', 'fitter', 18), ('cyan', 'fitter', 18), ('cyan', 'fitter', 33),
          ('amber', 'signal', 19), ('cyan', 'wayfinder', 19)]
DEPTH = MASKS.replace("modelId:'wayfinder'", "modelId:config.model").replace(
    "activeSlot:19", "activeSlot:config.slot").replace("walkAmount:0,walkPhase:0", "walkAmount:.68,walkPhase:.81")

assert all(term in DEPTH for term in ('modelId:config.model', 'activeSlot:config.slot', 'team:config.targetTeam',
                                     'walkAmount:.68,walkPhase:.81', 'visibleHash', 'fullHash'))

COLOR = """async config=>{
 const {camera,targets,targetTeam,model,slot}=config;
 const {x,z,crouching}=targets[config.low?1:0];
 const rival={id:'target',x,z,y:view.floorAt.heightAt(x,z),yaw:1.31,team:targetTeam,modelId:model,
   grounded:true,crouching,walkAmount:.68,walkPhase:.81,activeSlot:slot};
 const gpu=view.depot,c=view.canvas,style=c.style.cssText;
 const frames={};
 c.style.cssText='width:480px;height:270px;display:block';
 try{
  for(const mode of ['WebGL','Canvas']){
   view.depot=mode==='WebGL'?gpu:null;
   const hashes=[];
   for(const peers of [[],[rival]]){
    view.render(camera,peers,camera.yaw,4500,false);
    if(c.width!==480||c.height!==270||(mode==='WebGL'?view.software:!view.software))
      throw Error('Wrong renderer or size');
    const bytes=view.ctx.getImageData(0,0,c.width,c.height).data;
    const hash=await crypto.subtle.digest('SHA-256',bytes);
    hashes.push(Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,'0')).join(''));
   }
   if(hashes[0]===hashes[1])throw Error('No actor contribution '+mode);
   frames[mode]=hashes;
  }
 }finally{view.depot=gpu;view.software=null;c.style.cssText=style;}
 return {model,slot,targetTeam,crouching,frames};
}"""


def capture(url, dest):
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page = browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
        keys = page.evaluate("async()=>Object.keys((await import('/assets/sector-profiles.js')).approaches)")
        assert len(keys) == 24
        rows = {}
        for index, key in enumerate(keys):
            row = page.evaluate(SWEEP, key)
            p = row['machine']
            probes = dict(camera=dict(id='observer', x=p['x'], y=0, z=p['z'], yaw=p['yaw']),
                          targets=[dict(**row['actor'], crouching=v) for v in (False, True)])
            row['rigs'] = []
            for i, (team, model, slot) in enumerate(RIVALS):
                config = dict(**probes, targetTeam=team, model=model, slot=slot, low=bool((i+index)%2))
                masks = page.evaluate(DEPTH, config)['samples']
                assert len(masks) == 6 and all(s['visible'] > 0 and s['visibleHash'] and s['fullHash'] for s in masks)
                row['rigs'].append(dict(samples=masks, team=team, model=model, slot=slot))
                if i == index % len(RIVALS):
                    row['color'] = page.evaluate(COLOR, config)
            rows[key] = row
            print(key, len(row['rigs']), flush=True)
        write(dest, rows)


WORLD = 'yerevan'
CITY_KEYS = {'cape-town', 'gyumri', 'lisbon', 'marrakesh', 'melbourne', 'montreal',
             'rio-de-janeiro', 'seoul', 'stockholm', 'tokyo', 'yerevan'}


def stations(read, nav):
    a, b = (read(e+'-views') for e in nav)
    assert set(a) == set(b) == set(nav['after']) == set(nav['before']) and len(a) == 24
    assert {k for k in a if a[k]['revision'] != b[k]['revision']} == CITY_KEYS
    for e, views in zip(nav, [a, b]):
        assert all(row['revision'] == nav[e][key]['geometryRevision'] for key, row in views.items())
    hashes = {}
    for world, prior in a.items():
        final = b[world]
        same = fields(final, 'crew', 'cover', 'machine', 'actor', 'rigs', 'color')
        assert fields(prior, *same) == same, world
        for name in ('crew', 'cover', 'machine'):
            stop = final[name]
            assert stop['clearance'] > .45 and stop['moved'] >= .75 and len(stop['hashes']) == 2
        for rig, choice in zip(final['rigs'], RIVALS, strict=True):
            assert (rig['team'], rig['model'], rig['slot']) == choice
            assert len(rig['samples']) == 6
            assert {(s['tier'],s['crouching']) for s in rig['samples']} == {
                (tier,low) for tier in [0,.5,1] for low in [False,True]}
            for s in rig['samples']:
                assert 0 < s['visible'] <= s['silhouette'] and len(s['visibleHash']) == len(s['fullHash']) == 64
        frames = final['color']['frames']
        assert set(frames) == {'WebGL','Canvas'}
        assert all(len(set(v)) == len(v) == 2 for v in frames.values())
        hashes[world] = digest(same)
    return dict(places=len(a)*3, unchangedRgba=len(a)*6, resolution=[800,450],
                maskResolution=[480,270], rigs=RIVALS, actorMasks=len(a)*len(RIVALS)*6,
                referenceMasks=len(a)*len(RIVALS)*6, naturalFramesPerRenderer=len(a)*2,
                naturalWithRivalPerRenderer=len(a), sha256PerWorld=hashes)


def clocks(root, read):
    for edition in ['before', 'after']:
        bird(root/(edition+'-bird'))
    totals = []
    for a,b in zip(read('before-bird/tour'),read('after-bird/tour'),strict=True):
        assert fields(a, 'mode', 'width', 'motion') == fields(b, 'mode', 'width', 'motion')
        for earlier, later in zip(a['visits'], b['visits'], strict=True):
            assert earlier['tag'] == later['tag']
            assert all(abs(earlier['camera'][k]-v) < 1e-10 for k,v in later['camera'].items())
        for x, y in zip(a['cards'], b['cards'], strict=True):
            assert fields(x,'world','caption','frame','pose','exactFrame') == fields(y,'world','caption','frame','pose','exactFrame')
        cards = [item['sha256'] for item in b['cards']]
        assert [item['sha256'] for item in a['cards']] == cards
        totals.append(dict(postcardHashes=cards, **fields(b, 'mode', 'width', 'motion'), visits=len(b['visits']), cards=len(b['cards'])))
    return totals


def main(root, before, after, output):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    sight = read('sight')
    info = {}
    for edition, folder in [('before',before), ('after',after)]:
        revisions = {r['world']:r['geometryRevision'] for r in read(edition+'-nav')['results']}
        info[edition] = dict(revision=revisions[WORLD], mapRevisionsSha256=digest(revisions),
                             rendererSha256=hashlib.sha256((folder/'wwwroot/world-renderer.js').read_bytes()).hexdigest(),
                             serverSha256=hashlib.sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest())
    assert info['before']['rendererSha256'] != info['after']['rendererSha256']
    packages = package(before, info['before'])
    assert packages == package(after, info['after'])
    assert not any(sight[k] for k in ('screened', 'exposed', 'positionChanges', 'relocatedSamples'))
    assert [info[e]['revision'] for e in info] == [sight['priorRevision'], sight['revision']]
    assert sight['samples'] == 92160 and sight['serverSha256'] == info['after']['serverSha256']
    route = read('after-routes')
    assert packages['layoutSha256'] == route['layoutSha256']
    assert read('before-routes') == route and len(route['worlds']) == 24
    assert all([t['spawnSlots'] for t in w['teams']] == [8, 8] for w in route['worlds'])
    assert len(read('balance')) == 24 and all(r['baseLines'] == r['sectorLines'] for r in read('balance'))
    audio, nav, walks = {}, {}, {}
    for e, pub in info.items():
        bots = read(e+'-nav')
        assert not bots['errors'] and bots['worldCount'] == len(bots['results']) == 24
        nav[e] = {r['world']: r for r in bots['results']}
        assert set(nav[e]) == {r['world'] for r in bots['liveRooms']}
        assert sorted(r['botCount'] for r in bots['liveRooms']) == [1]*3 + [3]*27 + [15]
        assert all(r['snapshots'] for r in bots['liveRooms'])
        assert nav[e][WORLD]['geometryRevision'] == pub['revision']
        for r in nav[e].values():
            assert r['reachableCover'] and r['deckTraces'] and all(v['arrived'] for v in r['visits'])
        audio[e] = read(e+'-audio')
        assert audio[e]['defaults'] == dict(bed=False, steps=False)
        assert audio[e]['persisted'] and audio[e]['mutedMixStops'] and not audio[e]['pageErrors']
        assert audio[e]['stepsOnlyHasNoBedSources'] and not audio[e]['hiddenOnNavigation']['sources']
        assert audio[e]['waitingRoom']['roomAfterClosingExplore'] == 'silent'
        walks[e] = []
        for path in ('walk', 'portrait/walk'):
            walk = read(e+'-walk/'+path)
            assert not walk['browserErrors'] and walk['resumedFromFirstStop']
            assert walk['replayed'] and walk['reloadedCompleted'] and walk['hiddenAndReopened']
            walks[e].append(fields(walk, 'input', 'stops', 'finishClue'))
            assert walk['scenicDetours'] and all(v['turnedOnReturn'] for v in walk['scenicDetours'])
    assert walks['before'] == walks['after'] and all(len(x['stops']) == 3 for x in walks['after'])
    direct = read('after-direct')
    assert direct == read('before-direct')
    assert len(direct) == 24 and {v['key'] for v in direct} == set(nav['after'])
    assert all(r['restored']['world'] == r['key'] and r['clue'] for r in direct)
    pulse = read('before-nav')['pulseGeometry']
    assert pulse == read('after-nav')['pulseGeometry']
    visits = {}
    for w, a in sorted(nav['before'].items()):
        b = nav['after'][w]
        assert a['visits'] == b['visits']
        visits[w] = len(a['visits'])
    sectors = {}
    for suite in SUITES:
        report = read('after-'+suite)
        assert read('before-'+suite)['baseline'] == report['baseline']
        for e, source in zip(('before', 'after'), ('baseline', 'candidate')):
            assert report[source]['serverSha256'] == info[e]['serverSha256']
        for x, y in zip(report['baseline']['sectors'], report['candidate']['sectors'], strict=True):
            assert all(x[k] == y[k] for k in ('name', 'summary', 'sides', 'legs'))
            assert x['summary']['races'] == 128
            if x['name'] in sectors:
                assert sectors[x['name']] == x['summary']
            sectors[x['name']] = x['summary']
    assert len(sectors) == 24 and sum(visits.values()) == 2368
    for e, side in (('before','baseline'), ('after','candidate')):
        revisions = {row['mapRevision'] for suite in SUITES for row in read('after-'+suite)[side]['sectors']}
        assert revisions == {r['geometryRevision'] for r in nav[e].values()}
    paths, static, lights = read('paths'), read('static')['sectors'], read('lighting')['worlds']
    assert len(static) == len(lights) == 24
    assert {r['revision'] for r in static} == {w['geometryRevision'] for w in nav['after'].values()}
    assert all(r['differences'] == 0 for r in static)
    assert all(h['culledPixelDifferences'] == h['cachedPixelDifferences'] == 0 for r in lights for h in r['headings'])
    atlas = {}
    for e in info:
        rows = read(e+'-atlas/glint-atlas')['runs']
        assert {r['width'] for r in rows} == {320,1120} and len(rows) == 2
        assert all(not r['issues'] and len(r['checked']) == 72 for r in rows)
        atlas[e] = {r['width']: len(r['checked']) for r in rows}
    def transcript(check):
        raw = (root / ('after-'+check+'.txt')).read_bytes()
        assert raw == (root / ('before-'+check+'.txt')).read_bytes()
        return raw.decode('utf-16' if raw.startswith(b'\xff\xfe') else 'utf-8-sig')
    guides = re.search(r'(\d+) walks, (\d+) stops, (\d+) matching camera frames', transcript('walks'))
    exits = re.findall(r'Passed (\d+) checkpoint', transcript('exit'))
    assert guides and exits and len(paths) == 286
    assert tuple(map(int, guides.groups())) == (22, 76, 9002) and sum(map(int, exits)) == 9780
    corners = market_lane(read, info)
    stops = stations(read, nav)
    tour = clocks(root, read)
    overview = dict(
        releases=info, changedMapRevisions=sorted(CITY_KEYS),
        access=dict(worlds=len(route['worlds']), coverPositions=sum(w['coverCount'] for w in route['worlds']),
                    teams=2, seatsEach=8, rosevault=next(
            r for r in route['worlds'] if r['world'] == WORLD), identicalRoutesSha256=digest(route),
            unchangedSpawnSight=len(read('balance'))),
        bots=dict(identicalVisits=sum(visits.values()), visitsPerWorld=visits,
                  visitsSha256=digest({k: v['visits'] for k, v in nav['after'].items()}),
                  pulseGeometryChecks=len(pulse), roomCountsByBotsPerEdition={1:3, 3:27, 15:1},
                  liveRooms={e: len(read(e+'-nav')['liveRooms']) for e in info}),
        openings=dict(suites=SUITES, uniqueWorlds=len(sectors), racesInMatchingSummaries=sum(s['races'] for s in sectors.values()),
                      summariesSha256=digest(sectors)),
        files=packages, stations=stops,
        rosevault=dict(sight=sight, market=corners),
        retained=dict(storyReturns=len(direct), storySha256=digest(direct), directedPaths=len(paths), identicalCameraFrames=sum(p['matchingFrames'] for p in paths),
                      pathsSha256=digest(paths), walks=int(guides[1]), stops=int(guides[2]),
                      identicalGuideFrames=int(guides[3]), checkpointHeadingPairs=sum(map(int, exits)),
                      bird=tour, footpaths=walks['after'], atlas=atlas),
        staticRendererComparison=dict(frames=sum(r['frames'] for r in static),
            differences=sum(r['differences'] for r in static), floorChecks=sum(r['floorSamples'] for r in static),
            cullingAndCacheHeadings=sum(len(r['headings']) for r in lights)),
        audio=audio)
    output.mkdir(parents=True, exist_ok=True)
    write(output/'regression.json', overview)
    print('Verified 24 worlds, 22 guided walks, all actor frames, Clockwork bird and audio settings.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Please enable assertions')
    if len(argv) == 4 and argv[1] == 'capture':
        capture(argv[2], Path(argv[3]))
    elif len(argv) == 6 and argv[1] == 'verify':
        main(*map(Path, argv[2:]))
    else:
        raise SystemExit('Expected capture URL FILE or verify SCRATCH BEFORE AFTER OUTPUT')
