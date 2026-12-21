"""Slingpost paired checks for the clinic hoist and every playable world."""
from hashlib import sha256
import json
import sys
from unittest.mock import patch

import bowline_checks as base
import filigree_checks as lift
from glasswing_checks import signal
from bowline_checks import tools, view, suite, write, fields, digest, sync_playwright, BOTH
from sealwake_checks import presentation, sensitive_routes, salt_report, interval_controls

BASELINE = suite.ARCHIVE / 'quillmark/checks/regression.json'
WORLD = 'lisbon'
GEOMETRY = base.brineglass_checks.GEOMETRY.replace('harbor', WORLD)

# Test the ordinary player camera and the magnified story framing independently.
CLINIC = """async world=>{
  const {worldScene}=await import('/assets/worlds/lisbon/scene.js');
  const {crewView}=await import('/frontline-tour.js');
  const {SoloCamera}=await import('/solo-camera.js');
  const map=await(await fetch('/api/arena?world='+world)).json();
  await view.setArena(map);
  window.cornerEye=(await import('/movement-stance.js')).eyeHeight;
  const pose=crewView(world,view.scene).alternate;
  const x=pose.x,z=pose.z,yaw=pose.yaw;
  if(pose.name!=='Clinic pulleys'||x!==21.75||z!==-30||yaw!==-.76093||pose.detailHeight!==4.45)
    throw Error('pulleys camera');
  const walker=new SoloCamera(map,pose);
  walker.setKey('KeyW',true);
  for(let i=0;i<14;i++)walker.step(1/60);
  if(Math.abs(Math.hypot(walker.x-x,walker.z-z)-1.4)>1e-6)throw Error('obstructed');
  const observer={x,z,y:0,yaw,id:'observer',modelId:'signal',activeSlot:18,team:'amber',grounded:true};
  const target={id:'target',x:walker.x,z:walker.z,y:walker.y,yaw:1.31,team:'cyan',modelId:'fitter',
              grounded:true,crouching:false,walkAmount:.68,walkPhase:.81,activeSlot:18};
  const configs={};
  const stages={bare:null, low:0, raising:.5, half:1, nearing:1.5, top:2, delivered:2};
  const hash=async bytes=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(
    b=>b.toString(16).padStart(2,'0')).join('');
  const results={}, ctx=view.canvas.getContext('2d');
  view.canvas.style.cssText='width:480px;height:270px;display:block';
  const depot=view.depot;
  for(const [name,level] of Object.entries(stages)){
    const stage={raising:'half',nearing:'top'}[name]??name;
    const extra=level===null?{}:{clinicLoad:{stage,level}};
    const player={...observer,...extra};
    const samples={};
    for (const [label,scene] of [['plain',worldScene],['live',view.scene]]){
      for(const [key,active,count] of [['inspect',false,0],['occupied',false,1],['match',true,1],['empty',true,0]]){
        const camera=key==='inspect'?{...player,y:4.45}:player;
        const faces=scene.viewFaces(camera,cornerEye(camera),{player:camera,players:count?[target]:[],
                                     active,yaw,now:4500,canvas:view.canvas});
        if(faces.some(f=>f.points.some(p=>p.some(n=>!Number.isFinite(n)))))throw Error('geometry');
        samples[label+'-'+key]={faces:faces.length,hash:await hash(new TextEncoder().encode(JSON.stringify(faces)))};
      }
    }
    // Use the same stale story field on both sides of the match boundary.
    const render={};
    for (const mode of ['WebGL','Canvas']){
      try{
        if(mode==='Canvas')view.depot=null;
        const captures={};
        for(const [id,active,peers] of [['match',true,[target]],['empty',true,[]],['inspect',false,[]]]){
          const camera=active?player:{...player,y:pose.detailHeight};
          view.exploreMagnified=!active;
          view.movement.reset();
          depot.lastView=null;
          depot.stillReady=false;
          view.render(camera,peers,yaw,4500,active);
          if(view.canvas.width!==480||view.canvas.height!==270||(!view.depot&&!view.software))
            throw Error('renderer');
          captures[id]=await hash(ctx.getImageData(0,0,480,270).data);
        }
        render[mode]=captures;
      }finally{view.depot=depot}
    }
    if(depot.gl.getError())throw Error('WebGL');
    results[name]={samples,render};
    configs[name]={camera:player,targets:[{x:target.x,z:target.z,crouching:false},
                    {x:target.x,z:target.z,crouching:true}],targetTeam:target.team,model:target.modelId,slot:target.activeSlot};
  }
  const movement=[];
  // Reverse mid-pull and leave reduced-motion stops independent of wall-clock progress.
  for(const scene of [worldScene,view.scene]){
    const read=scene.clinicLoad;
    if(!read)continue;
    if(read(undefined,1350,false)!=null||read({destination:{haul:"packed"}},0,true)!=null)
      throw Error('outside clinic');
    for(const [stage,from,to] of [['half',0,1],['top',1,2],['half',2,1],['low',1,0],['delivered',2,2]]){
      const leg={destination:{haul:stage},started:1000,clinicFrom:from};
      const samples=[];
      for(const ms of [-5,0,80,160,320,480,560,640,710]){
        const v=read(leg,1000+ms,false), t=Math.max(0,Math.min(ms/640,1));
        if(v.stage!==stage || Math.abs(v.level-(from+(to-from)*(3*t*t-2*t*t*t)))>1e-9)
          throw Error('lost interval');
        if(read(leg,1000+ms,true).level!==to)throw Error('reduced motion');
        const turn={destination:{haul:'low'},started:1000+ms,clinicFrom:v.level};
        if(read(turn,1000+ms,false).level!==v.level||read(turn,1640+ms,false).level!==0)
          throw Error('broken reversal');
        samples.push(v.level);
      }
      movement.push({stage,from,to,samples});
    }
  }
  return {revision:map.mapRevision,results,configs,movement};
}"""
DEPTH = view.DEPTH.replace('window.cornerEye(camera),[],view.floorAt.heightAt',
    '''window.cornerEye(camera),view.scene.viewFaces(camera,window.cornerEye(camera),
        {now:4500,yaw:camera.yaw,player:camera,players:[player],active:true,canvas:view.canvas}),view.floorAt.heightAt''')
assert DEPTH != view.DEPTH


def explore(root, package, i):
    with tools.serve(package, root, 7266 + i) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            page = chrome.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(view.OPEN)
            state = page.evaluate(CLINIC, WORLD)
            for name, config in state['configs'].items():
                state['results'][name]['depth'] = page.evaluate(DEPTH, config)['samples']
            write(root / (BOTH[i] + '-clinic.json'), state)


SCRIPTS = {
    'assets/worlds/lisbon/scene.js': '71622a88aece8a96ecac855b41e8bbfe46570cde0af9e815991f7b3dda381451',
    'assets/worlds/lisbon/handline.js': '53d73fd7099913a41f4fd00cc460db4daa2465c86ddf63fa89f5efe4ccc486ee',
    'client.js': 'f574bce4ff92b606a25c4a1b26be1a82cd667bbfbe88a403e9d828edfab19da1',
    'yard.css': 'edbd92aac13c59711c12387628bd482b61a5d1534f6c1c7bbb03bf3f38fc08ba',
}


def client(folders, urls, recorded, prior, revisions):
    old, new = map(tools.manifest, folders)
    assert digest(old) == recorded['client']['sha256'] and old.keys() == new.keys()
    assert {k:new[k] for k in SCRIPTS} == SCRIPTS
    changes = sorted(k for k in old if old[k] != new[k])
    atlas = [k for k in old if k.startswith('assets/sector-atlas/') and k.endswith('.webp')]
    assert len(atlas) == 144 and all(old[k] == new[k] for k in atlas)
    assert changes == sorted(k + ext for k in SCRIPTS for ext in ('', '.br', '.gz'))
    served = list(SCRIPTS) + sorted(k for k in atlas if k.split('/')[-1].startswith('16-'))
    assert len(served) == len(SCRIPTS)+6
    for i, (url, files) in enumerate(zip(urls, (old, new), strict=True)):
        for world, pair in revisions.items():
            payload = json.loads(tools.served(url, 'api/arena?world=' + world))
            assert payload.pop('mapRevision') == pair[i] and payload['world'] == world
            assert digest(payload) == prior['servedLayouts'][world]
        for path in served:
            assert sha256(tools.served(url, path)).hexdigest() == files[path]
        tools.invoke('node', '-e', """
            const read = require('node:fs').readFileSync, z = require('node:zlib')
            for (const file of process.argv.slice(1)) {
                const source = read(file)
                if (!source.equals(z.gunzipSync(read(file + '.gz'))) ||
                    !source.equals(z.brotliDecompressSync(read(file + '.br')))) process.exit(1)
            }
            """, *(folders[i] / 'wwwroot' / path for path in SCRIPTS))
    return dict(files=len(new), before=digest(old), after=digest(new), sha256=digest(new),
                layouts=digest(prior['servedLayouts']), changed={k: [old[k], new[k]] for k in changes},
                served={k: new[k] for k in served},
                atlas=dict(unchanged=len(atlas), updated=[]))


def stations(read, recorded):
    before, after = [read(tag + '-views') for tag in BOTH]
    assert digest(before) == recorded['stations']['afterSha256']
    assert before.keys() == after.keys() and len(before) == 24
    revisions = {}
    for world, a in before.items():
        b = after[world]
        revisions[world] = [a['revision'], b['revision']]
        assert (a['revision'] != b['revision']) == (world == WORLD)
        assert dict(a, revision=None) == dict(b, revision=None)
        for rig, choice in zip(b['rigs'], view.RIVALS, strict=True):
            assert (rig['team'], rig['model'], rig['slot']) == choice
            assert len(rig['samples']) == 6 and all(s['visible'] for s in rig['samples'])
        for name in ('crew', 'cover', 'machine'):
            pose = a[name]
            assert pose['clearance'] > .45 and pose['moved'] >= .75 and len(pose['hashes']) == 2
    return dict(actorMasks=720, clearDepthMasks=720, staticRgba=144, unchangedRgba=144,
                changedStatic=[], colourPerRenderer=48, matchedColour={'WebGL': 48, 'Canvas': 48},
                beforeSha256=digest(before), afterSha256=digest(after), revisions=revisions)


def cerulean(read, revisions, hashes, prior):
    results = lift.cerulean(read, revisions, hashes, prior)
    results['clinic'] = clinic(read,revisions[WORLD])
    results['arrivals'] = paths(read,revisions[WORLD],hashes)
    historical = json.loads((suite.ARCHIVE / 'chalkline/checks/signal.json').read_bytes())
    for i, tag in enumerate(BOTH):
        tape = read(tag + '-signal-frames/playback')
        assert tape['mapRevision'] == revisions[WORLD][i] and tape['faces'] == 310
        assert tape['files'] == historical['hashes'] and tape['source'] == historical['source']
        assert tape['unique'] == historical['unique'] and len(tape['files']) == 22
    results['signal'] = dict(instants=11, matchedFrames=22, unique=tape['unique'],
                             source=tape['source'], framesSha256=digest(tape['files']))
    return results


def walk(root, folders, i):
    tag = BOTH[i]
    out = str(root / tag)
    with tools.serve(folders[i], root, 7257 + i) as url:
        tools.run('station_walk_check', url, '--world', WORLD, '--channel', 'chrome', '--evidence', out + '-walk')
        tools.run('lisbon_wayfinding_check', url, out + '-way', '--channel', 'chrome')
        tools.run('ferry_banks_check', url, out + '-panels', '--world', WORLD)
        if i:
            with tools.serve(folders[0], root, 7272) as old:
                tools.run('cerulean_stairs_check', old, url, root / 'stairs.json')


def light(root, folders, i):
    tag = BOTH[i]
    with tools.serve(folders[i], root, 7288 + i) as url:
        tools.run('wickglass_tour_check', url, root / (tag + '-light'))


def arrivals(root, folders, i):
    tag = BOTH[i]
    tools.invoke(sys.executable, '-B', tools.QA / 'CeruleanArrivals/run.py', tag, folders[i],
                 root / 'arrivals', ('Quillmark', 'Slingpost')[i],
                 '--return-control', root / (tag + '-return.json'))


def local(root, folders, i):
    lift.local(root, folders, i)
    arrivals(root, folders, i)
    walk(root, folders, i)
    light(root, folders, i)
    signal(root, folders[i], i)
    with tools.serve(folders[i], root, 7257 + i) as url:
        tools.run('handline_tour_check', url, root / (BOTH[i] + '-lift'))


def browser(root, folders, i):
    with patch.object(base, 'BASELINE', BASELINE):
        base.browser(root, folders, i)


def clinic(read, revisions):
    before, after = [read(tag + '-clinic') for tag in BOTH]
    assert [before['revision'],after['revision']] == revisions
    assert before['configs'] == after['configs'] and not before.get('movement')
    movement = after['movement']
    assert len(movement) == 10 and movement[:5] == movement[5:]
    old, new = before['results'], after['results']
    assert old.keys() == new.keys() and len(old) == 7
    idle = old['bare']
    assert all(row == idle for row in old.values()) and new['bare'] == idle
    assert len(idle['depth']) == 6 and all(s['visible'] > 0 for s in idle['depth'])
    for renderer, row in idle['render'].items():
        assert row['match'] != row['empty']
        assert len({r['render'][renderer]['inspect'] for r in new.values()}) == len(new)
    inspections = {}
    for key, row in new.items():
        assert row['depth'] == idle['depth']
        for renderer, images in row['render'].items():
            for kind in ('match', 'empty'):
                assert images[kind] == idle['render'][renderer][kind]
        fresh = row['samples']['live-inspect']
        for scene in ('plain','live'):
            for kind in ('match', 'empty'):
                assert row['samples'][scene+'-'+kind] == idle['samples'][scene+'-'+kind]
            assert row['samples'][scene+'-inspect'] == fresh
            assert row['samples'][scene+'-occupied'] == fresh
        inspections[key] = dict(**fresh, **{mode:r['inspect'] for mode,r in row['render'].items()})
    assert not inspections['bare']['faces']
    assert 0 < inspections['delivered']['faces'] < inspections['low']['faces']
    assert len({inspections[k]['faces'] for k in ('low','raising','half','nearing','top')}) == 1
    return dict(inspections=inspections, camera=before['configs']['bare'], depth=idle['depth'],
                match=idle['render'], stages=len(new), matchedMasks=len(new)*len(idle['depth']),
                matchedMatchFrames=len(new)*4, profiles=movement[:5], samplesPerProfile=9)


def paths(read, revisions, hashes):
    record = read('arrivals/sealed/comparison')
    assert len(record['publications']) == 2
    for i, tag in enumerate(BOTH):
        record_i = record['publications'][i]
        assert record_i['mapRevision'] == revisions[i] and record_i['serverSha256'] == hashes[i]
        assert read('arrivals/sealed/' + tag + '-cerulean-returns') == read(tag + '-return')
        assert read('arrivals/sealed/' + tag + '-cerulean')['equalities'] == record['equalities']
    assert record['routeCount'] == 32 and record['samples'] == 27519
    assert record['arrivalFirsts']['races'] == 128
    assert record['parkedAmber3']['interceptTicks'] == [28,36,37,38]
    shots = record['exposure']['roomShots']
    assert sum(r['accepted'] for r in shots.values()) == 7808
    return dict(**fields(record, 'routeCount','samples','arrivalFirsts','patrolLegs','equalities',
                         'parkedAmber3','scope'), roomShots=shots, acceptedShots=7808)


def geometry_report(read, revisions, previous):
    old, new = [read(tag + '-geometry') for tag in BOTH]
    assert old.keys() == new.keys() == revisions.keys()
    unchanged = {}
    for world, pair in revisions.items():
        a, b = old[world], new[world]
        assert [a.pop('revision'), b.pop('revision')] == pair and a == b
        reference = previous['after'] if world == 'gyumri' else previous['unchanged'][world]
        assert dict(a, details=None) == dict(reference, details=None)
        unchanged[world] = dict(a, details=None)
    current = unchanged[WORLD]
    return dict(before=current, after=current, unchanged=unchanged, changedMesh=[],
                totals={k:sum(r[k] for r in new.values()) for k in ('meshes', 'faces', 'instances')})


def verify(root, folders, urls):
    def read(name):
        return json.loads((root / (name + '.json')).read_bytes())

    recorded = json.loads(BASELINE.read_bytes())
    prior = json.loads(tools.REFERENCE.read_bytes())
    hashes = [sha256((path / 'PrismYard.Server.dll').read_bytes()).hexdigest() for path in folders]
    assert hashes[0] == recorded['assemblies']['after']
    poses = stations(read, recorded)
    revisions = poses['revisions']
    result, _ = tools.gameplay(read, root, hashes, revisions, prior)
    for key, value in result.items():
        if key == 'quay':
            assert all(part == recorded[key][k] for k, part in value.items())
        else:
            assert value == recorded[key], key
    result.update(stations=poses, **presentation(root, read, folders, prior))
    progress = read('progress')
    assert digest(progress) == prior['progressSha256'] and progress['total'] == 98
    result.update(client=client(folders, urls, recorded, prior, revisions),
                  assemblies=dict(zip(BOTH, hashes)), cerulean=cerulean(read, revisions, hashes, prior),
                  referenceSha256=sha256(BASELINE.read_bytes()).hexdigest(), walkProgress=progress['total'])
    result['sensitiveRoutes'] = sensitive_routes(read)
    assert result['sensitiveRoutes'] == recorded['sensitiveRoutes']
    result['salt'] = salt_report(root, hashes, revisions, recorded['salt'])
    result['intervals'] = interval_controls(root, hashes, revisions, recorded['intervals'])
    result['geometry'] = geometry_report(read, revisions, recorded['geometry'])
    out = root / 'verified'
    out.mkdir(exist_ok=True)
    write(out / 'regression.json', result)
    print('Passed', result['motion'], result['sight'], result['cerulean']['circuits'])


if __name__ == '__main__':
    with patch.object(view, 'GEOMETRY', GEOMETRY), patch.multiple(
            suite, explore=explore, tideglass=local, verify=verify, browser=browser):
        suite.main()
