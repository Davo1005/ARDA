"""Bellflower: inspect the pulse-height rims, clockwork, response and preserved sightlines."""
import argparse
import base64
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from archlight_check import CROP, RIVAL
from fender_check import first_hit
from frontline_render_check import write
from icewire_check import PAIR
from lampline_check import GAIT, OPEN, actor, load, query
from vellum_check import MEASURE, SETUP

ROUTE = """async ()=>{
  const {crewView,coverView,machineLog,platformViews,fieldStory,returnCrossing,districtView}=await import('/frontline-tour.js');
  const w='yerevan',s=view.scene, methods=[crewView(w,s),coverView(w,s),machineLog(w,s)];
  const panels=[false,true].map(r=>platformViews(w,s,returnCrossing(w,s),r).slice(1));
  const story=fieldStory(w,...methods,panels[0]);
  return {saved:[methods[0],methods[0].alternate,methods[1],methods[2],methods[2].alternate,...panels.flat()],stops:story?.views??[]};
}"""

STORY = 'hour hands flower radio captive teeth ticket list socket cut reverse beat sent wait home'.split()
PREVIOUS = ['crew', 'crew-radio', 'relay', 'machine', 'machine-pause'] + [
    f'{side}-{panel}' for side in ('front', 'back')
    for panel in ('sign', 'board', 'points', 'luggage', 'platform', 'ticket', 'gate')]
CLOSE = {
    'north-end': (-2.8, 6.64, -2.8, 4.3),
    'relay-nw': (-4.09, 6.26, -3.125, 4.12),
    'relay-ne': (-1.46, 6.26, -2.475, 4.12),
    'punch-sw': (-2.99, -5.77, -1.45, -4.025),
    'punch-west': (-3.16, -3.76, -1.45, -3.76),
    'dial-west': (-6.68, 2.55, -2.8, 2.6),
}
CONTACT = {
    'c3-a1': {44: 90, 45: 90, 46: None, 53: None, 54: 89, 55: 89, 96: 89, 97: None,
              102: None, 103: 90, 104: 90, 105: 90, 106: 90},
    'c5-a3': {147: (93, 90), 148: 90, 149: None},
    'c1-a3': {113: 90, 114: (93, 90)},
}
MESHES = ['rosevault-bellflower', 'rosevault-calls']
LABELS = ['punch', 'relay', 'calls']
REGION = """(id,x,y,z)=>id==='rosevault-calls'?'calls':z<0?'punch':'relay'"""

# The new rim and call box are at the world origin. Remove only these two
# decorative meshes in the diagnostic pass, leaving all clock artwork intact.
INSTALL = """ids=>{
    const {scene}=view;
    const plain={...scene,meshes:scene.meshes.filter(m=>!ids.includes(m.id)),
        instances:scene.instances.filter(i=>!ids.includes(i.mesh))};
    window.suppress=gpu=>{
        setPass(gpu);
        view.scene=plain;
        view.software=null;
        if(gpu)view.depot.setScene(plain,'yerevan');
    };
    const drawFrame=draw;
    window.draw=q=>drawFrame({...q,camera:{...q.camera,y:q.height??q.camera.y}});
    const rim=scene.meshes.find(m=>m.id===ids[0]);
    return rim?.faces.map(f=>f.indices.map(i=>rim.vertices[i]))??[];
}"""


def views(page, nav, edition, revision, route):
    poses, details = {}, {}
    for labels, stops, zoom in ((PREVIOUS, route['saved'], False), (STORY, route['stops'], True)):
        for name, stop in zip(labels, stops, strict=True):
            key = name + ('-2x' if zoom else '')
            camera = dict(id='bell-camera', x=stop['x'], y=0, z=stop['z'], yaw=stop['yaw'],
                          crouching=zoom and bool(stop.get('lowPanel')), magnify=zoom)
            stage = stop.get('bellflower')
            if stage:
                camera['bellflower'] = dict(stage=stage, elapsed=1800, still=False)
            poses[key] = dict(camera=camera, actors=[], timeMs=4500,
                              height=stop.get('detailHeight', 0) if zoom else 0)
            details[key] = dict(site=stop['name'], stage=stage, zoom=2 if zoom else 1)
    for name, (x, z, tx, tz) in CLOSE.items():
        camera = dict(id='bell-camera', x=x, z=z, y=0, yaw=math.atan2(tx-x, tz-z), crouching=False)
        poses[name] = dict(camera=camera, actors=[], timeMs=4500)
        details[name] = dict(site=name, zoom=1)
    source = load(nav / f'{edition}-rosevault-relay.json')
    assert source['world'] == 'yerevan' and source['tickRate'] == 60 and source['mapRevision'] == revision
    for race in source['assignments']:
        ticks = CONTACT[race['pair']]
        pair = race['pair'].replace('-', '')
        frames = race['samples'][:max(ticks)+1]
        assignment = (race['cyanMark'] + race['amberMark']).lower()
        assert assignment in ('ab', 'ba') and all(f['tick'] == i for i, f in enumerate(frames))
        for side, other, ray in [('cyan', 'amber', 'cyanToAmber'), ('amber', 'cyan', 'amberToCyan')]:
            targets = [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(frames)]
            presented = page.evaluate(GAIT, targets)
            for tick, expected in ticks.items():
                camera, aim = actor(frames[tick][side]), frames[tick][ray]
                key = f"{assignment}-{pair}-{camera['id']}-aim-{tick}"
                assert key not in poses
                poses[key] = query({**camera, 'yaw': aim['aimYaw']}, presented[tick], tick)
                hit = [f['index'] for f in (aim['pulseHit'] or {}).get('faces', [])]
                if isinstance(expected, tuple):
                    expected = expected[side == 'amber']
                assert hit == ([] if expected is None else [expected])
                assert aim['pulseReaches'] == aim['torsoSight'] == (not hit)
                details[key] = dict(tick=tick, assignment=assignment, seat=camera['id'], pair=pair,
                                    held=False, pulse=aim['pulseReaches'], sight=aim['torsoSight'], hit=hit)
    assert len(poses) == 112
    return poses, details


def photograph(old, new, mode, report, output):
    webgl = mode == 'WebGL'
    for page in (old, new):
        page.evaluate('gpu=>setPass(gpu)', webgl)
    for key, q in report['poses'].items():
        row = report['details'][key]
        title = f'{mode} · {key.upper().replace("-", " ")}'
        if 'pulse' in row:
            title += ' · clear' if row['pulse'] else ' · blocked'
        prior = old.evaluate("q=>{draw(q);return view.canvas.toDataURL()}", q)
        pair = new.evaluate(PAIR, dict(key=key, prior=prior, q=q, title=title))
        name = mode.lower() + '-' + key + '.jpg'
        (output / name).write_bytes(base64.b64decode(pair))
        report['photos'].append(name)
        if row.get('tick') in (45, 46, 54, 148, 149):
            data = new.evaluate(CROP, dict(prior=prior, title=title))
            (output / ('crop-' + name)).write_bytes(base64.b64decode(data))
            report['crops'].append('crop-' + name)
    return new.evaluate(MEASURE, dict(webgl=webgl, poses=report['poses'], labels=LABELS))


def inspect(old, new, mode, report):
    shots, issues = report['renders'][mode], report['issues']
    for key in ('north-end', 'relay-nw', 'relay-ne', 'punch-sw', 'punch-west', 'ticket-2x', 'socket-2x'):
        if shots[key]['distinct'] < 128 or shots[key]['strong'] < 32:
            issues.append(f'{mode} {key} lost metalwork')
    timed = {k: q for k, q in report['poses'].items() if q['actors']}
    for page in (old, new):
        page.evaluate('gpu=>setPass(gpu)', mode == 'WebGL')
    before = {key: set(old.evaluate(RIVAL, q)) for key, q in timed.items()}
    after = {key: set(new.evaluate(RIVAL, q)) for key, q in timed.items()}
    new.evaluate('gpu=>suppress(gpu)', mode == 'WebGL')
    for key, q in timed.items():
        original, visible = before[key], after[key]
        reference = set(new.evaluate(RIVAL, q))
        shots[key].update(before=len(original), after=len(visible), gained=len(visible-original),
                          lost=len(original-visible), withoutGuard=len(reference),
                          missing=len(reference-visible), extra=len(visible-reference))
        if reference != original:
            issues.append(f'{mode} {key} changed without plates')
        if original and not visible:
            issues.append(f'{mode} {key} lost sight of rival')
    print(mode, len(shots), 'views', issues, flush=True)


def check(before, after, nav, output):
    output.mkdir(exist_ok=True, parents=True)
    report = dict(issues=[], renders={}, photos=[], crops=[], method=(
        'Matched 1280 × 720 frames. Original views are 1×. Story shots use 2× and the game inspection '
        'camera. 60 Hz native positions and 20 Hz rival presentation. Clear/blocked refers to the '
        'native pulse. Black and ID colour passes isolate the new fixtures. Visible, distinct, strong '
        'require channel shifts of 1, 32, 72. Before and after count RGB changes with and without '
        'the peer including gear and shadow in WebGL 1280 × 720 and software 640 × 360. '
        'The diagnostic pass removes only the two new meshes.'))
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        pages = [browser.new_page(viewport=dict(width=1280,height=720)) for _ in range(2)]
        old, new = pages
        for edition, page, url in zip(('before', 'after'), pages, (before, after), strict=True):
            page.goto(url.rstrip('/')+'/health')
            report[edition] = page.evaluate(OPEN.replace('gyumri', 'yerevan'))
        route = new.evaluate(ROUTE)
        assert old.evaluate(ROUTE)['saved'] == route['saved']
        for edition, page in zip(('before', 'after'), pages, strict=True):
            poses, details = views(page, nav, edition, report[edition], route)
            assert report.setdefault('poses', poses) == poses
            assert report.setdefault('details', details) == details
            config = dict(poses=poses, world='yerevan', ids=MESHES, prefix='', labels=LABELS, existing={})
            art = page.evaluate(SETUP.replace('/* REGION */', REGION), config)
            report[edition+'Art'] = art
            faces = page.evaluate(INSTALL, MESHES)
            assert bool(faces) == (edition == 'after')
        for key in ('blocks', 'surfaces'):
            assert report['beforeArt'][key] == report['afterArt'][key]
        for key, row in report['details'].items():
            if 'tick' not in row:
                continue
            row['guardHit'] = first_hit(poses[key]['camera'], faces)
            if row['pulse']:
                assert not row['guardHit'], key
            if row['tick'] in (45, 54, 148):
                assert row['guardHit'], key
        for mode in ('WebGL', 'Canvas'):
            report['renders'][mode] = photograph(*pages, mode, report, output)
            inspect(*pages, mode, report)
    write(output / 'bellflower.json', report)
    assert len(report['photos']) == 224 and len(report['crops']) == 40
    assert not report['issues'], report['issues']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Matching native contact records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
