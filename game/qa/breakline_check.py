"""Inspect the Spindle receiver's shoulders, former fender contacts and rescue emblems."""
import argparse
import base64
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

from archlight_check import CROP, RIVAL
from bellflower_art_check import INSTALL
from fender_check import views as fender_views
from frontline_render_check import write
from icewire_check import PAIR
from lampline_check import GAIT, OPEN, actor, load, query
from rebate_check import WORLD
from vellum_check import MEASURE, SETUP

MESHES = ['spindle-breakline']
LABELS = ['rim', 'buoy', 'coil']
REGION = """(id,x,y,z)=>y>=1.206-1e-8?'rim':z<0?'buoy':'coil'"""
STOPS = {
    'buoy-2x': (11.5, -4.09, 0, -.446),
    'coil-2x': (11.5, 3.09, math.pi, -.446),
    'buoy-tight-2x': (11.5, -3.66, 0, -.446),
    'coil-tight-2x': (11.5, 2.66, math.pi, -.446),
    'open-water-2x': (-21.96, 6, -math.pi/2, .15),
}
TIMES = {
    'c2a8': (398, 399, 423, 448, 449, 540, 541),
    'c1a7': (619, 626, 627, 629, 630),
    'c2a7': (630, 641, 649, 650, 652),
    'c5a7': (630, 638, 639, 641, 642),
}
CROPS = {399, 423, 448, 563, 627, 629, 639, 641}


def views(page, nav, edition, revision):
    poses, details = fender_views(page, nav, edition, revision)
    for key, (x, z, yaw, height) in STOPS.items():
        camera = dict(id=key, x=x, y=0, z=z, yaw=yaw, magnify=True)
        poses[key] = dict(camera=camera, actors=[], timeMs=4500, height=height)
        details[key] = dict(site=key, zoom=2)
    for group in ('contact', 'shoulder'):
        source = load(nav / f'{edition}-spindle-{group}.json')
        assert source['world'] == WORLD and source['tickRate'] == 60 and source['mapRevision'] == revision
        for race in source['assignments']:
            frames = race['samples']
            pair = frames[0]['cyan']['id'] + frames[0]['amber']['id']
            mark = (race['cyanMark'] + race['amberMark']).lower()
            if group == 'shoulder':
                ticks = TIMES[pair]
            else:
                ticks = sorted({v['tick'] for v in details.values() if v.get('pair') == pair})
            if not ticks:
                continue
            assert all(f['tick'] == i for i, f in enumerate(frames))
            for side, other, ray in [('cyan', 'amber', 'cyanToAmber'), ('amber', 'cyan', 'amberToCyan')]:
                if group == 'shoulder':
                    targets = [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(frames[:max(ticks)+1])]
                    presented = page.evaluate(GAIT, targets)
                for tick in ticks:
                    camera, aim = actor(frames[tick][side]), frames[tick][ray]
                    key = f"{mark}-{pair}-{camera['id']}-aim-{tick}"
                    hit = [f['index'] for f in (aim['pulseHit'] or {}).get('faces', [])]
                    # A descending pulse reaches the roof without a side
                    # face. Identify that block by its plane and footprint.
                    roof = bool(aim['pulseHit'] and not hit)
                    if roof:
                        at = aim['pulseHit']
                        assert abs(at['y']-1.3) < 1e-8 and 10.8 <= at['x'] <= 12.2 and -2.05 <= at['z'] <= 1.05
                        hit = [84]
                    assert aim['pulseReaches'] == aim['torsoSight'] == (not hit)
                    if group == 'shoulder':
                        assert key not in poses
                        poses[key] = query({**camera, 'yaw': aim['aimYaw']}, presented[tick], tick)
                        details[key] = dict(tick=tick, assignment=mark, seat=camera['id'], pair=pair,
                                            held=False, pulse=aim['pulseReaches'], sight=aim['torsoSight'], hit=hit)
                    details[key].update(roof=roof, slope=aim['slope'], rangeM=aim['cylinderEntryM'],
                                        target=[aim['pulseHit'][k] for k in 'xyz'] if hit else None)
    assert len(poses) == 165
    return poses, details


# Intersect the actual face triangles, including the two sloping faces and flat
# roof cap. The ray ends at the near side of the actor's cylinder.
CONTACTS = """({details, poses})=>{
  const {scene}=view;
  const subtract=(a,b)=>a.map((x,i)=>x-b[i]);
  const cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x];
  const dot=(a,b)=>a.reduce((sum,x,i)=>sum+x*b[i],0);
  const cast=id=>{
    const shape=scene.meshes.find(m=>m.id===id);
    const places=scene.instances.filter(i=>i.mesh===id);
    if(!shape||places.length!==1)throw Error('Missing receiver mesh '+id);
    const {position,rotationY,scale}=places[0];
    const c=Math.cos(rotationY),s=Math.sin(rotationY);
    const vertices=shape.vertices.map(p=>{
      const [x,y,z]=p.map((a,i)=>a*scale[i]);
      return [x*c+z*s,y,z*c-x*s].map((q,i)=>q+position[i]);
    });
    const triangles=[];
    for(const {indices} of shape.faces){
      const a=vertices[indices[0]];
      for(let i=2;i<indices.length;i++)
        triangles.push([a,subtract(vertices[indices[i-1]],a),subtract(vertices[indices[i]],a)]);
    }
    return (start,step,range)=>{
      let nearest=Infinity;
      for(const [a,b,c] of triangles){
        const d=cross(step,c),det=dot(b,d);
        if(Math.abs(det)<1e-12)continue;
        const offset=subtract(start,a),u=dot(offset,d)/det;
        if(u< -1e-8 || u>1+1e-8)continue;
        const e=cross(offset,b),v=dot(step,e)/det;
        if(v< -1e-8 || u+v>1+1e-8)continue;
        const t=dot(c,e)/det;
        if(t>0 && t<=range)nearest=Math.min(nearest,t);
      }
      return nearest===Infinity?null:start.map((x,i)=>x+step[i]*nearest);
    };
  };
  const rim=cast('spindle-breakline'),fender=cast('spindle-fender'),body=cast('frontline-foundry');
  const contacts={};
  for(const [key,row] of Object.entries(details)){
    if(row.tick==null)continue;
    const {x,z,torsoY,yaw}=poses[key].camera;
    const ray=[[x,torsoY,z],[Math.sin(yaw),row.slope,Math.cos(yaw)],row.rangeM];
    contacts[key]={guardHit:rim(...ray),fenderHit:fender(...ray),caseHit:body(...ray)};
  }
  return contacts;
}"""


def check_contacts(page, report):
    rows = page.evaluate(CONTACTS, dict(poses=report['poses'], details=report['details']))
    assert len(rows) == 148
    for key, contacts in rows.items():
        row = report['details'][key]
        row.update(contacts)
        if row['pulse']:
            assert not any(contacts.values()), key
        if row['hit'] == [84]:
            gap = min(math.dist(point, row['target']) for point in contacts.values() if point)
            row['entryGapM'] = gap
            # The preceding frame still lands on the old inset rubber trim.
            if row['tick'] == 398 and row['seat'] == 'c2':
                assert row['fenderHit'] and gap < .010, key
            else:
                assert gap < 1e-6, (key, row)
        if row['pair'] == 'c1a6' and row['hit'] == [84]:
            assert math.dist(row['fenderHit'], row['target']) < 1e-6, key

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
        data = new.evaluate(PAIR, dict(key=key, prior=prior, q=q, title=title))
        filename = mode.lower() + '-' + key + '.jpg'
        (output / filename).write_bytes(base64.b64decode(data))
        report['photos'].append(filename)
        if row.get('tick') in CROPS:
            crop = new.evaluate(CROP, dict(prior=prior, title=title))
            (output / ('crop-' + filename)).write_bytes(base64.b64decode(crop))
            report['crops'].append('crop-' + filename)
    return new.evaluate(MEASURE, dict(webgl=webgl, poses=report['poses'], labels=LABELS))


def inspect(old, new, mode, report):
    shots, issues = report['renders'][mode], report['issues']
    for label in ('buoy', 'coil'):
        for key in (label+'-2x', label+'-tight-2x'):
            ink = shots[key]['cues'][label]
            if ink['distinct'] < 5000 or ink['strong'] < 1000:
                issues.append(f'{mode} {key} lost relief')
    if shots['open-water-2x']['changed']:
        issues.append(f'{mode} activity leaked into quiet harbour')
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
            issues.append(f'{mode} {key} changed without shell')
        if original and report['details'][key]['pulse'] and not visible:
            issues.append(f'{mode} {key} lost sight of rival')
    print(mode, len(shots), 'views', issues, flush=True)


def capture(mode, before, after, nav, output):
    report = dict(issues=[], renders={}, photos=[], crops=[])
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        pages = [browser.new_page(viewport=dict(width=1280, height=720)) for _ in range(2)]
        old, new = pages
        for edition, page, url in zip(('before', 'after'), pages, (before, after), strict=True):
            page.goto(url.rstrip('/')+'/health')
            report[edition] = page.evaluate(OPEN.replace('gyumri', WORLD))
        for edition, page in zip(('before', 'after'), pages, strict=True):
            poses, details = views(page, nav, edition, report[edition])
            assert report.setdefault('poses', poses) == poses
            assert report.setdefault('details', details) == details
            config = dict(poses=poses, world=WORLD, ids=MESHES, prefix='', labels=LABELS, existing={})
            report[edition+'Art'] = page.evaluate(SETUP.replace('/* REGION */', REGION), config)
            faces = page.evaluate(INSTALL.replace('yerevan', WORLD), MESHES)
            assert bool(faces) == (edition == 'after')
        for key in ('blocks', 'surfaces'):
            assert report['beforeArt'][key] == report['afterArt'][key]
        check_contacts(new, report)
        report['renders'][mode] = photograph(old, new, mode, report, output)
        inspect(old, new, mode, report)
    return report


def check(before, after, nav, output):
    output.mkdir(exist_ok=True, parents=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = [pool.submit(capture, mode, before, after, nav, output) for mode in ('WebGL', 'Canvas')]
        a, b = [result.result() for result in results]
    for key in ('poses', 'details', 'before', 'after', 'beforeArt', 'afterArt'):
        assert a[key] == b[key]
    for key in ('photos', 'crops', 'issues'):
        a[key].extend(b[key])
    a['renders'].update(b['renders'])
    a['method'] = (
        'Matched 1280 × 720 frames, Fender 1× and Breakline 2× cameras. Timed views use native 60 Hz positions, '
        '20 Hz rival presentation and normal level camera yaw. Clear and blocked describe the native pulse, '
        'including its slope from the ramp. Black and ID passes identify fixture pixels. Visible, distinct '
        'and strong require RGB shifts of 1, 32 and 72. Body support includes equipment and shadow. '
        'A control pass removes only the Breakline mesh. WebGL 1280 × 720, Canvas 640 × 360.')
    write(output / 'breakline.json', a)
    # Tick 641 is shared by the C2/A7 and C5/A7 approaches.
    assert len(a['photos']) == 330 and len(a['crops']) == 72
    assert not a['issues'], a['issues']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Matching native contact records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
