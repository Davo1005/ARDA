"""Inspect the receiver guard, its native pulse boundary and the actor pixels it covers."""
import argparse
import base64
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from archlight_check import CROP, RIVAL
from frontline_render_check import write
from icewire_check import PAIR
from lampline_check import OPEN
from rebate_check import WORLD, views as rebate_views
from vellum_check import MEASURE, SETUP

# Keep the previous opening test in full. Only the static viewpoints move.
CLOSE = {
    'receiver-west': (8.12, -.5, 11.5, -.5),
    'receiver-east': (15.84, -.5, 11.5, -.5),
    'receiver-south': (11.5, -6.44, 11.5, -.5),
    'receiver-north': (11.5, 3.35, 11.5, -.5),
    'corner': (8.82, -4.92, 10.8, -2.05),
    'edge-west': (8.13, -2.36, 10.8, -2.05),
    'edge-south': (10.43, -5.96, 10.8, -2.05),
    'street': (8.21, 3.74, 10.8, -2.05),
    'dock': (14.48, -9.3, 10.8, -2.05),
    'market': (3.19, 5.44, 10.8, -2.05),
    'sacks': (-4.839, -19.952, -5, -17),
    'carrier': (31, -23, 31+math.sin(2.495), -23+math.cos(2.495)),
}


def views(page, nav, edition, revision):
    paths, sample = rebate_views(page, nav, edition, revision)
    poses, details = {}, {}
    for name, (x, z, tx, tz) in CLOSE.items():
        camera = dict(id='fender-camera', x=x, y=0, z=z, yaw=math.atan2(tx-x, tz-z),
                      crouching=name in ('receiver-north', 'corner', 'edge-west', 'edge-south'))
        poses[name] = dict(camera=camera, actors=[], timeMs=4500)
        details[name] = dict(site=name)
    for key, row in sample.items():
        if 'tick' in row:
            poses[key], details[key] = paths[key], row
    assert len(poses) == len(CLOSE) + 60
    return poses, details


GUARD = """()=> {
    const scene=view.scene, id='spindle-fender';
    const guard=scene.meshes.find(m=>m.id===id);
    const meshes=scene.meshes.filter(m=>m.id!==id);
    const instances=scene.instances.filter(i=>i.mesh!==id);
    const plain={...scene,meshes,instances};
    window.suppress=webgl=>{
        setPass(webgl);
        view.scene=plain;
        view.software=null;
        if(webgl)view.depot.setScene(plain,'cape-town');
    };
    if(!guard)return [];
    const placed=scene.instances.filter(i=>i.mesh===id);
    if(placed.length!==1 || placed[0].position.some(Boolean) || placed[0].rotationY ||
       placed[0].scale.some(v=>v!==1))throw Error('Guard should use world coordinates');
    return guard.faces.map(f=>f.indices.map(i=>guard.vertices[i]));
}"""


def first_hit(camera, faces):
    # Slice the game's convex faces at the level of the aimed pulse. None of
    # these standing shots slopes, and all terminate beyond the receiver.
    height = camera['torsoY']
    assert height == 1.21
    x, z = camera['x'], camera['z']
    dx, dz = math.sin(camera['yaw']), math.cos(camera['yaw'])
    times = []
    for face in faces:
        points = []
        for (a, b, c), (u, v, w) in zip(face, face[1:] + face[:1]):
            if min(b, v) <= height < max(b, v):
                r = (height-b) / (v-b)
                points.append((a+r*(u-a), c+r*(w-c)))
        if not points:
            continue
        (a, c), (u, w) = points
        det = dx*(w-c) - dz*(u-a)
        if abs(det) < 1e-12:
            continue
        t = ((a-x)*(w-c) - (c-z)*(u-a)) / det
        edge = ((a-x)*dz - (c-z)*dx) / det
        if t >= 0 and 0 <= edge <= 1:
            times.append(t)
    if times:
        return [x+dx*min(times), height, z+dz*min(times)]


def check_ray(report, faces):
    for key, row in report['details'].items():
        if 'tick' not in row:
            continue
        hit = first_hit(report['poses'][key]['camera'], faces)
        row['guardHit'] = hit
        assert bool(hit) == (row['pair'] == 'c1a6' and row['hit'] == [84]), key
        if hit:
            x, _, z = hit
            assert 10.8-1e-8 <= x <= 10.882 and -2.05-1e-8 <= z <= -1.968
            assert min(abs(x-10.8), abs(z+2.05)) < 1e-8


def photograph(old, new, mode, poses, report, output):
    webgl = mode == 'WebGL'
    for page in (old, new):
        page.evaluate('gpu=>setPass(gpu)', webgl)
    for key, q in poses.items():
        row = report['details'][key]
        title = f'{mode} · {key.upper().replace("-", " ")}'
        if 'pulse' in row:
            title += ' · clear' if row['pulse'] else ' · blocked'
        prior = old.evaluate("q=>{draw(q);return view.canvas.toDataURL()}", q)
        photo = new.evaluate(PAIR, dict(key=key, prior=prior, q=q, title=title))
        filename = f'{mode.lower()}-{key}.jpg'
        (output / filename).write_bytes(base64.b64decode(photo))
        report['photos'].append(filename)
        if row.get('pair') == 'c1a6':
            data = new.evaluate(CROP, dict(prior=prior, title=title))
            (output / ('crop-' + filename)).write_bytes(base64.b64decode(data))
            report['crops'].append('crop-' + filename)
    return new.evaluate(MEASURE, dict(webgl=webgl, poses=poses, labels=['guard']))


def inspect(old, new, mode, report):
    poses = report['poses']
    rows = report['renders'][mode]
    issues = report['issues']
    for key in ('carrier', 'sacks'):
        if rows[key]['marked']:
            issues.append(f'{mode} {key} unexpectedly includes guard')
    for key in ('receiver-west', 'receiver-south', 'corner', 'edge-west', 'edge-south'):
        if rows[key]['distinct'] < 128 or rows[key]['strong'] < 32:
            issues.append(f'{mode} {key} missing guard')
    timed = {k: q for k, q in poses.items() if q['actors']}
    for page in (old, new):
        page.evaluate('gpu=>setPass(gpu)', mode == 'WebGL')
    before = {key: set(old.evaluate(RIVAL, q)) for key, q in timed.items()}
    after = {key: set(new.evaluate(RIVAL, q)) for key, q in timed.items()}
    new.evaluate('gpu=>suppress(gpu)', mode == 'WebGL')
    for key, q in timed.items():
        row = report['details'][key]
        original, visible = before[key], after[key]
        reference = set(new.evaluate(RIVAL, q))
        shot = rows[key]
        shot.update(before=len(original), after=len(visible), gained=len(visible-original),
                    lost=len(original-visible), withoutFender=len(reference),
                    missing=len(reference-visible), extra=len(visible-reference))
        if original != reference:
            issues.append(f'{mode} {key} changed without guard')
        if row['pair'] != 'c1a6' and original != visible:
            issues.append(f'{mode} {key} changed control')
        if original and row['pulse'] and not visible:
            issues.append(f'{mode} {key} lost sight of rival')
    print(mode, len(rows), 'views', sum(r.get('lost', 0) for r in rows.values()), 'lost', issues, flush=True)


def check(before, after, nav, output):
    output.mkdir(exist_ok=True, parents=True)
    report = dict(issues=[], renders={}, photos=[], crops=[], method=(
        'Matched 1280 × 720 renders from native 60 Hz cameras and a 20 Hz rival. '
        'Clear and blocked refer to the native pulse, with guardHit measured at 1.21 m on the guard faces. '
        'Changed counts RGB shifts of at least 32. Black and identification passes locate the guard. '
        'Visible, distinct and strong require channel shifts of 1, 32 and 72 on marked pixels. '
        'Before and after count natural RGB differences with and without the rival, including gear '
        'and shadow, at 1280 × 720 WebGL and 640 × 360 software. The diagnostic pass removes only '
        'the guard. Each 4× crop enlarges the middle of the corresponding normal pair.'))
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        pages = [browser.new_page(viewport=dict(width=1280, height=720)) for _ in range(2)]
        for edition, page, url in zip(('before', 'after'), pages, (before, after), strict=True):
            page.goto(url.rstrip('/') + '/health')
            revision = report[edition] = page.evaluate(OPEN.replace('gyumri', WORLD))
            poses, details = views(page, nav, edition, revision)
            assert report.setdefault('poses', poses) == poses
            assert report.setdefault('details', details) == details
            art = page.evaluate(SETUP.replace('/* REGION */', "()=>'guard'"), dict(
                poses=poses, world=WORLD, ids=['spindle-fender'], prefix='', labels=['guard'], existing={}))
            report[edition+'Art'] = art
            faces = page.evaluate(GUARD)
            assert len(faces) == art['faces'] and bool(faces) == (edition == 'after')
        for field in ('blocks', 'surfaces'):
            assert report['beforeArt'][field] == report['afterArt'][field]
        check_ray(report, faces)
        for mode in ('WebGL', 'Canvas'):
            report['renders'][mode] = photograph(*pages, mode, poses, report, output)
            inspect(*pages, mode, report)
    write(output / 'fender.json', report)
    assert len(report['photos']) == 144 and len(report['crops']) == 56
    assert not report['issues'], report['issues']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Matching native contact records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
