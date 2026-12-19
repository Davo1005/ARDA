"""Compare the north market shutter at the first C5/A5 opening in Spindle."""
import argparse
import base64
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from archlight_check import CROP, RIVAL
from frontline_render_check import write
from icewire_check import PAIR
from lampline_check import GAIT, OPEN, actor, load, query
from tidemark_check import CONTACT as QUAY
from vellum_check import SETUP

WORLD = 'cape-town'
CONTACT = {**QUAY, 'c5a5': {95: 5, 96: 5, 97: None, 98: None, 99: None}}

# Eye and target X/Z in metres. Keep the south market entry for comparison.
CLOSE = {
    'street': (14.28, 3, 7, 3),
    'hall': (.56, 3, 7, 3),
    'north-post': (10.33, 6.03, 7.25, 6.03),
    'south-post': (10.33, -.03, 7.25, -.03),
    'return-north': (3.71, 5.03, 7.25, 5.03),
    'return-south': (3.71, .97, 7.25, .97),
    'street-north': (8.76, 10.56, 7.25, 5.03),
    'street-south': (8.76, -4.95, 7.25, .97),
    'lane-north': (7.74, 12.66, 7.25, 5.03),
    'lane-south': (7.74, -10.28, 7.25, .97),
    'quay': (0, -15.12, 0, -8),
    'quay-hall': (0, -1.31, 0, -8),
}


def views(page, nav, edition, revision):
    poses, details = {}, {}
    for name, (x, z, tx, tz) in CLOSE.items():
        camera = dict(id='rebate-camera', x=x, y=0, z=z, yaw=math.atan2(tx-x, tz-z), crouching=False)
        poses[name] = dict(camera=camera, actors=[], timeMs=4500)
        details[name] = dict(site=name)
    source = load(nav / f'{edition}-spindle-contact.json')
    assert source['world'] == WORLD and source['tickRate'] == 60 and source['mapRevision'] == revision
    for race in source['assignments']:
        seq = race['samples']
        pair = seq[0]['cyan']['id'] + seq[0]['amber']['id']
        assignment = (race['cyanMark'] + race['amberMark']).lower()
        selected = CONTACT.get(pair)
        if not selected:
            continue
        frames = seq[:max(selected)+1]
        assert all(f['tick'] == i for i, f in enumerate(frames))
        for side, other, ray in [('cyan', 'amber', 'cyanToAmber'), ('amber', 'cyan', 'amberToCyan')]:
            targets = [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(frames)]
            presented = page.evaluate(GAIT, targets)
            for tick, expected in sorted(selected.items()):
                camera, aim = actor(frames[tick][side]), frames[tick][ray]
                key = f"{assignment}-{pair}-{camera['id']}-aim-{tick}"
                assert key not in poses
                poses[key] = query({**camera, 'yaw': aim['aimYaw']}, presented[tick], tick)
                hit = [f['index'] for f in (aim['pulseHit'] or {}).get('faces', [])]
                assert hit == ([] if expected is None else [expected])
                assert aim['pulseReaches'] == aim['torsoSight'] == (not hit)
                details[key] = dict(tick=tick, assignment=assignment, seat=camera['id'],
                                    pair=pair, held=False, pulse=aim['pulseReaches'],
                                    sight=aim['torsoSight'], hit=hit)
    assert len(poses) == len(CLOSE) + 4 * sum(map(len, CONTACT.values()))
    return poses, details


SHUTTER = """async ()=> {
    const scene=view.scene, hall=scene.meshes.find(m=>m.id==='cape-auction-hall-fittings');
    const isLeaf=f=>['capeArt-cedar','capeArt-oak'].includes(f.material) &&
        f.indices.every(i=>{
            const [x,y,z]=hall.vertices[i];
            return x>7.25 && x<7.4 && z>5 && z<7.1;
        });
    const leaf=hall.faces.filter(isLeaf);
    const indices=new Set(leaf.flatMap(f=>f.indices));
    const faces=hall.faces.filter(f=>!isLeaf(f));
    if(faces.some(f=>f.indices.some(i=>indices.has(i))))throw Error('Shared shutter vertex');
    const plain={...scene,meshes:scene.meshes.map(m=>m===hall?{...m,faces}:m)};
    window.suppress=webgl=>{
        setPass(webgl);
        view.scene=plain;
        view.software=null;
        if(webgl)view.depot.setScene(plain,'cape-town');
    };
    const rest=hall.vertices.map((v,i)=>indices.has(i)?null:v);
    const bytes=new TextEncoder().encode(JSON.stringify([hall.faces,rest]));
    const hash=await crypto.subtle.digest('SHA-256',bytes);
    return {removed:leaf.length,points:[...indices].map(i=>hall.vertices[i]),
            retained:Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,'0')).join('')};
}"""


def prepare(page, poses):
    setup = page.evaluate(SETUP.replace('/* REGION */', '()=>null'), dict(
        poses=poses, world=WORLD, ids=[], prefix='', labels=[], existing={}))
    return page.evaluate(SHUTTER), setup['blocks'], setup['surfaces']


def aim_clearance(poses, details, points):
    # A positive bound on all vertices clears the entire projected shutter.
    # A negative one alone does not prove that a ray at torso height is blocked.
    margins = {}
    for key, row in details.items():
        if row.get('pair') != 'c5a5' or not row['pulse']:
            continue
        eye = poses[key]['camera']
        dx_dz = math.tan(eye['yaw'])
        margins[key] = round(1000 * min(
            eye['x'] + (z-eye['z']) * dx_dz - x for x, _, z in points), 6)
    assert len(margins) == 12
    return margins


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
        if row.get('pair') == 'c5a5':
            data = new.evaluate(CROP, dict(prior=prior, title=title))
            (output / ('crop-' + filename)).write_bytes(base64.b64decode(data))
            report['crops'].append('crop-' + filename)
    return new.evaluate("""()=>{
        const results=Object.fromEntries(Object.entries(deltas).map(([key,{changed}])=>[key,{changed}]));
        window.deltas={};
        return results;
    }""")


def reference_masks(old, new, mode, report):
    # Use identical fresh renderers for the counterfactual pass, before
    # either publication has drawn a frame or cached an occupied view.
    for page in (old, new):
        page.evaluate('gpu=>suppress(gpu)', mode == 'WebGL')
    references = {}
    for key, row in report['details'].items():
        if row.get('pair') == 'c5a5':
            q = report['poses'][key]
            first = old.evaluate(RIVAL, q)
            assert first == new.evaluate(RIVAL, q), (mode, key)
            references[key] = set(first)
    return references


def compare(old, new, mode, report, references):
    shots = report['renders'][mode]
    issues = report['issues']
    for key in ('quay', 'quay-hall', 'hall', 'south-post', 'return-south', 'return-north'):
        if shots[key]['changed']:
            issues.append(f'{mode} {key} changed')
    for key in ('street', 'north-post', 'street-north', 'street-south', 'lane-north', 'lane-south'):
        if shots[key]['changed'] < 64:
            issues.append(f'{mode} {key} missing shutter relief')
    for key, q in report['poses'].items():
        if not q['actors']:
            continue
        before = set(old.evaluate(RIVAL, q))
        after = set(new.evaluate(RIVAL, q))
        shot = shots[key]
        shot.update(before=len(before), after=len(after),
                    gained=len(after - before), lost=len(before - after))
        if before - after:
            issues.append(f'{mode} {key} lost rival pixels')
        if key not in references:
            if before != after:
                issues.append(f'{mode} {key} changed control')
            continue
        reference = references[key]
        shot.update(withoutShutter=len(reference), missing=len(reference - after), extra=len(after - reference))


def check_opening(report, mode):
    for key, shot in report['renders'][mode].items():
        row = report['details'][key]
        if row.get('pair') != 'c5a5':
            continue
        if shot['missing'] or shot['extra'] or shot['after'] != shot['withoutShutter']:
            report['issues'].append(f'{mode} {key} differs from shutter-free reference')
        if row['pulse'] and not shot['after']:
            report['issues'].append(f'{mode} {key} invisible at open pulse')
        if row['seat'] == 'a5' and row['tick'] == 97:
            if shot['before'] or not shot['gained']:
                report['issues'].append(f'{mode} {key} failed to restore first sight')


def check(before, after, nav, output):
    output.mkdir(exist_ok=True, parents=True)
    report = dict(issues=[], renders={}, photos=[], crops=[], method=(
        'Matched 1280 × 720 views at 60 Hz, with the rival presented at 20 Hz. '
        'Changed counts pixels with a channel difference of at least 32 in the full frame. '
        'Before and after count natural RGB differences with and without the peer in the same scene, '
        'including visible equipment and shadow. WebGL is 1280 × 720. Canvas uses its 640 × 360 '
        'software buffer before enlargement. Clear and blocked describe the native pulse. '
        'The 4× crops show the centre of the full comparisons. Only diagnostic renders suppress '
        'the 42 faces of the north wooden shutter, preserving its wall and the south leaf.'))
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        pages = [browser.new_page(viewport=dict(width=1280, height=720)) for _ in range(2)]
        for version, page, url in zip(('before', 'after'), pages, (before, after), strict=True):
            page.goto(url.rstrip('/') + '/health')
            revision = report[version] = page.evaluate(OPEN.replace('gyumri', WORLD))
            poses, details = views(page, nav, version, revision)
            assert report.setdefault('poses', poses) == poses
            assert report.setdefault('details', details) == details
            art, blocks, surfaces = prepare(page, poses)
            points = art.pop('points')
            assert art['removed'] == 42 and len(points) == 56
            if version == 'before':
                original = points
            else:
                for (x, y, z), (u, v, w) in zip(original, points, strict=True):
                    assert abs(7.25 + (x-7.25)*.40 - u) < 1e-9 and (y, z) == (v, w)
            assert report.setdefault('layout', dict(blocks=blocks, surfaces=surfaces)) == dict(
                blocks=blocks, surfaces=surfaces)
            assert report.setdefault('retained', art['retained']) == art['retained']
            xs = [p[0] for p in points]
            art['minAimGapMm'] = aim_clearance(poses, details, points)
            report[version+'Art'] = dict(**art, vertices=len(xs), minX=min(xs), maxX=max(xs))
        assert min(report['afterArt']['minAimGapMm'].values()) > 0
        for mode in ('WebGL', 'Canvas'):
            references = reference_masks(*pages, mode, report)
            report['renders'][mode] = photograph(*pages, mode, poses, report, output)
            compare(*pages, mode, report, references)
            check_opening(report, mode)
            print(mode, len(poses), 'views', report['issues'], flush=True)
    write(output / 'rebate.json', report)
    assert len(report['photos']) == 2 * len(poses) and len(report['crops']) == 40
    assert not report['issues'], report['issues']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Matching native contact records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
