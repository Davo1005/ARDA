"""Photograph Gullwing, isolate the recessed fittings and check their finite torso rays."""
import argparse
import base64
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

from archlight_check import CROP, RIVAL
from bellflower_art_check import INSTALL
from fender_check import views as receiver_views
from frontline_render_check import write
from icewire_check import PAIR
from lampline_check import GAIT, OPEN, actor, load, query
from rebate_check import WORLD, views as door_views
from vellum_check import MEASURE, SETUP

TIMES = {
    'c5a5': (100, 101, 102, 103, 104, 105, 370, 371, 397, 398),
    'c8a7': (344, 345, 346, 347, 348),
    'c7a8': (217, 218, 230, 243, 244),
}
CROPS = {96, 97, 98, 101, 104, 105, 218, 345}
RECEIVER = ['receiver-north', 'receiver-south', 'receiver-west', 'receiver-east', 'corner',
            'edge-west', 'edge-south', 'dock', 'carrier', 'sacks']
# Camera, target, inspection height above the normal eye.
SITES = {
    'hall-wide': (14.05, 3, 7.25, 3, 1.20),
    'eye-2x': (10.34, -.03, 7.25, -.03, 1.215),
    'jug-2x': (10.34, 6.03, 7.25, 6.03, 1.215),
    'crest-2x': (13.17, 3, 7.25, 3, 2.64),
    'pipe': (14.05, 3, 7.25, 7.4, .62),
    'pipe-2x': (10.34, 6.03, 7.25, 7.4, .83),
    'pour': (19.75, -4.75, 7.25, -4.15, 0),
    'pour-near': (14.04, -4.15, 7.25, -4.15, 0),
    'pour-shoulder': (14.7, -8.55, 7.25, -4.15, 0),
    'pour-north': (24.4, 1.82, 7.25, -4.15, 0),
    'pour-far': (33.25, -4.15, 7.25, -4.15, 0),
    'water-crew-2x': (14.03, -4.15, 7.25, -4.15, .42),
    'bowl-2x': (11.75, -3.356, 7.25, -3.356, .28),
    'open-water-2x': (-21.96, 6, -23, 6, .15),
}
MESHES = ['spindle-tidemark', 'spindle-gullwing']
LABELS = ['pour', 'other', 'eye', 'jug', 'crest']
REGION = """(id,x,y,z)=>id==='spindle-tidemark'?(x<8?'pour':'other'):z<1?'eye':z>5?'jug':'crest'"""


def views(page, nav, edition, revision):
    poses, details = door_views(page, nav, edition, revision)
    equipment, notes = receiver_views(page, nav, edition, revision)
    for key in RECEIVER:
        poses[key], details[key] = equipment[key], notes[key]
    for key, (x, z, tx, tz, height) in SITES.items():
        y = page.evaluate('([x,z])=>view.floorAt.heightAt.supportAt(x,z)??0', [x, z])
        camera = dict(id=key, x=x, y=y, z=z, yaw=math.atan2(tx-x, tz-z), magnify=key.endswith('-2x'))
        poses[key] = dict(camera=camera, actors=[], timeMs=4500, height=y+height)
        details[key] = dict(site=key, zoom=2 if camera['magnify'] else 1)
    source = load(nav / f'{edition}-spindle-doors.json')
    assert source['world'] == WORLD and source['tickRate'] == 60 and source['mapRevision'] == revision
    for race in source['assignments']:
        seq = race['samples']
        pair = seq[0]['cyan']['id'] + seq[0]['amber']['id']
        mark = (race['cyanMark'] + race['amberMark']).lower()
        times = TIMES[pair]
        frames = seq[:max(times)+1]
        assert all(f['tick'] == i for i, f in enumerate(frames))
        for side, other, ray in [('cyan', 'amber', 'cyanToAmber'), ('amber', 'cyan', 'amberToCyan')]:
            targets = [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(frames)]
            presented = page.evaluate(GAIT, targets)
            for tick in times:
                camera, aim = actor(frames[tick][side]), frames[tick][ray]
                key = f"{mark}-{pair}-{camera['id']}-aim-{tick}"
                assert key not in poses
                poses[key] = query({**camera, 'yaw': aim['aimYaw']}, presented[tick], tick)
                hit = [f['index'] for f in (aim['pulseHit'] or {}).get('faces', [])]
                assert aim['pulseReaches'] == aim['torsoSight'] == (not hit)
                details[key] = dict(tick=tick, assignment=mark, seat=camera['id'], pair=pair,
                                    held=False, pulse=aim['pulseReaches'], sight=aim['torsoSight'], hit=hit)
            for tick, frame in enumerate(frames):
                camera, aim = actor(frame[side]), frame[ray]
                key = f"{mark}-{pair}-{camera['id']}-aim-{tick}"
                if key in details:
                    details[key].update(rangeM=aim['cylinderEntryM'], slope=aim['slope'])
    assert len(poses) == 176
    return poses, details


# Strip only the two shutters, drain assembly, water mural and additional
# enamels for a control pass. Verify that the original faces have not moved
# in the index array, including their materials and retained vertex positions.
MASK = """async ()=>{
  const scene=view.scene;
  const meshes=[], groups={}, retained={}, fixes={};
  for(const m of scene.meshes){
    if(!['cape-buildings','cape-auction-hall-fittings','spindle-tidemark','spindle-gullwing'].includes(m.id)){
      meshes.push(m);continue;
    }
    const used=new Set(),keep=[];
    m.faces.forEach((f,i)=>{
      const points=f.indices.map(j=>m.vertices[j]);
      let name;
      if(m.id==='cape-buildings'&&i>=934&&i<=963)name='pipe';
      if(m.id==='spindle-tidemark'&&i<m.groups.pour)name='mural';
      if(m.id==='spindle-gullwing')name='emblems';
      if(m.id==='cape-auction-hall-fittings'&&['capeArt-cedar','capeArt-oak'].includes(f.material)
         &&points.every(([x,y,z])=>x>7.25&&x<7.4&&z>-1.03&&z<7.1))name=points[0][2]<3?'south':'north';
      if(!name){keep.push(f);return;}
      f.indices.forEach(j=>used.add(j));
      (groups[name]??=[]).push(points);
    });
    if(keep.some(f=>f.indices.some(i=>used.has(i))))throw Error('Shared fitting vertex '+m.id);
    if(m.id==='spindle-gullwing')continue;
    const rest=m.vertices.map((v,i)=>used.has(i)?null:v);
    const data=new TextEncoder().encode(JSON.stringify([m.faces,rest]));
    const digest=await crypto.subtle.digest('SHA-256',data);
    retained[m.id]=Array.from(new Uint8Array(digest),x=>x.toString(16).padStart(2,'0')).join('');
    meshes.push({...m,faces:keep});
  }
  for(const [name,polys] of Object.entries(groups)){
    const pts=polys.flat(),xs=pts.map(p=>p[0]);
    fixes[name]={faces:polys.length,x:[Math.min(...xs),Math.max(...xs)]};
  }
  const plain={...scene,meshes,instances:scene.instances.filter(i=>i.mesh!=='spindle-gullwing')};
  window.suppress=gpu=>{
    setPass(gpu);view.scene=plain;view.software=null;
    if(gpu)view.depot.setScene(plain,'cape-town');
  };
  return {groups,retained,fixes};
}"""


def trace(camera, row, polygons):
    # Cut each convex face at aim height, then intersect its segment with
    # the finite ray ending at the near side of the intended target.
    x, y, z = camera['x'], camera['torsoY'], camera['z']
    dx, dz = math.sin(camera['yaw']), math.cos(camera['yaw'])
    gaps, hits = [], []
    assert not row['slope'] and abs(y-1.21) < 1e-8
    for name, faces in polygons.items():
        for face in faces:
            cut = []
            for (a, b, c), (s, t, u) in zip(face, face[1:]+face[:1]):
                if min(b, t) <= y < max(b, t):
                    w = (y-b)/(t-b)
                    cut.append((a+w*(s-a), c+w*(u-c)))
            if not cut:
                continue
            (a, c), (s, u) = cut
            if abs(dz) > 1e-8:
                for px, pz in cut:
                    dist = (pz-z)/dz
                    if 0 <= dist <= row['rangeM']:
                        gaps.append((1000*(x+dist*dx-px), name))
            det = dx*(u-c)-dz*(s-a)
            if abs(det) < 1e-12:
                continue
            distance = ((a-x)*(u-c)-(c-z)*(s-a))/det
            edge = ((a-x)*dz-(c-z)*dx)/det
            if 0 <= distance <= row['rangeM'] and 0 <= edge <= 1:
                hits.append((distance, name))
    return dict(first=min(hits)[1] if hits else None, hits=sorted(set(name for _, name in hits)),
                gapMm=round(min(gaps)[0], 6) if gaps else None)


# A sub-millimetre nudge is sensitive to broad, nearly coincident paint
# layers without moving the visitor far enough to change their viewpoint.
NUDGE = """({poses,gpu})=>{
  setPass(gpu);
  const stats={};
  function snap(q){
    draw(q);
    return gpu?view.ctx.getImageData(0,0,1280,720).data:view.software.image.data.slice();
  }
  for(const [key,q] of Object.entries(poses)){
    const still=snap(q);
    let shift=0;
    for(const dx of [-.0004,.0004]){
      const next=snap({...q,camera:{...q.camera,x:q.camera.x+dx}});
      let n=0;
      for(let j=0;j<next.length;j+=4){
        if(Math.abs(next[j]-still[j])>=32 || Math.abs(next[j+1]-still[j+1])>=32 ||
            Math.abs(next[j+2]-still[j+2])>=32)n++;
      }
      shift=Math.max(shift,n);
    }
    stats[key]=shift;
  }
  return stats;
}"""


def photograph(old, new, mode, report, output):
    webgl = mode == 'WebGL'
    for page in (old, new):
        page.evaluate('gpu=>setPass(gpu)', webgl)
    focus = {}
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
        if not q['actors']:
            focus[key] = q
    shots = new.evaluate("""()=>Object.fromEntries(Object.entries(deltas).map(([k,v])=>[k,{changed:v.changed}]))""")
    shots.update(new.evaluate(MEASURE, dict(webgl=webgl, poses=focus, labels=LABELS)))
    for key in ('eye-2x', 'jug-2x', 'crest-2x'):
        if shots[key]['cues'][key.split('-')[0]]['distinct'] < 5000:
            report['issues'].append(f'{mode} missing enamel at {key}')
    points = {k: q for k, q in focus.items() if k.startswith('pour') or k in ('eye-2x', 'jug-2x')}
    for page, field in ((old, 'shiftBefore'), (new, 'shiftAfter')):
        stats = page.evaluate(NUDGE, dict(poses=points, gpu=webgl))
        for key, value in stats.items():
            shots[key][field] = value
    # Measure the real colour buffer before any browser interpolation.
    # Flag broad flicker over one percent of the view and twice the old change.
    full_frame = 1280*720 if webgl else 640*360
    for key in points:
        if shots[key]['shiftAfter'] > max(full_frame*.01, shots[key]['shiftBefore']*2):
            report['issues'].append(f'{mode} unstable paint at {key}')
    return shots


def visibility(old, new, mode, report):
    shots, issues = report['renders'][mode], report['issues']
    timed = {k: q for k, q in report['poses'].items() if q['actors']}
    webgl = mode == 'WebGL'
    for page in (old, new):
        page.evaluate('gpu=>suppress(gpu)', webgl)
    reference = {}
    for key, q in timed.items():
        first = old.evaluate(RIVAL, q)
        assert first == new.evaluate(RIVAL, q), (mode, key)
        reference[key] = set(first)
    for page in (old, new):
        page.evaluate('gpu=>setPass(gpu)', webgl)
    for key, q in timed.items():
        before, after = set(old.evaluate(RIVAL, q)), set(new.evaluate(RIVAL, q))
        base = reference[key]
        shots[key].update(before=len(before), after=len(after), gained=len(after-before),
                          lost=len(before-after), withoutFittings=len(base),
                          missing=len(base-after), extra=len(after-base))
        if report['details'][key]['pulse'] and before and not after:
            issues.append(f'{mode} {key} lost visible opponent')
    print(mode, len(shots), 'views', issues, flush=True)


def capture(mode, before, after, nav, output):
    report = dict(issues=[], renders={}, photos=[], crops=[])
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        pages = [browser.new_page(viewport=dict(width=1280, height=720)) for _ in range(2)]
        old, new = pages
        for edition, page, url in zip(('before', 'after'), pages, (before, after), strict=True):
            page.goto(url.rstrip('/')+'/health')
            report[edition] = page.evaluate(OPEN.replace('gyumri', WORLD))
            poses, details = views(page, nav, edition, report[edition])
            assert report.setdefault('poses', poses) == poses
            assert report.setdefault('details', details) == details
            config = dict(poses=poses, world=WORLD, ids=MESHES, prefix='', labels=LABELS, existing={})
            art = page.evaluate(SETUP.replace('/* REGION */', REGION), config)
            page.evaluate(INSTALL.replace('yerevan', WORLD), MESHES)
            parts = page.evaluate(MASK)
            assert report.setdefault('retained', parts['retained']) == parts['retained']
            assert [parts['fixes'][group]['faces'] for group in ('south', 'north', 'pipe', 'mural')] == [42, 42, 30, 124]
            art['fixes'] = parts['fixes']
            report[edition+'Art'] = art
            if edition == 'before':
                previous = parts['groups']
            else:
                assert 'emblems' in parts['groups'] and 'emblems' not in previous
                for key, row in report['details'].items():
                    if 'rangeM' not in row:
                        continue
                    eye = poses[key]['camera']
                    row['original'] = trace(eye, row, previous)
                    row['revised'] = trace(eye, row, parts['groups'])
                    if row['pulse']:
                        assert not row['revised']['hits'], (key, row)
        for key in ('blocks', 'surfaces'):
            assert report['beforeArt'][key] == report['afterArt'][key]
        report['renders'][mode] = photograph(old, new, mode, report, output)
        visibility(old, new, mode, report)
    return report


def check(before, after, nav, output):
    output.mkdir(exist_ok=True, parents=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = [pool.submit(capture, mode, before, after, nav, output) for mode in ('WebGL', 'Canvas')]
        a, b = [result.result() for result in results]
    for key in ('poses', 'details', 'before', 'after', 'beforeArt', 'afterArt', 'retained'):
        assert a[key] == b[key]
    for key in ('photos', 'crops', 'issues'):
        a[key].extend(b[key])
    a['renders'].update(b['renders'])
    a['method'] = (
        'Matched views at 60 Hz native positions with 20 Hz rival presentation. Clear and blocked describe '
        'the native pulse. Finite rays end at the rival cylinder. The gap is the signed X margin at the '
        'endpoints of the wall fittings cut at shot height within the ray Z range. Diagnostic frames omit '
        'the two shutters, pipe, water mural and new emblems. A 0.4 mm nudge checks the largest count of '
        'pixels changing by 32 RGB levels on either side. Body support includes equipment and shadow. '
        'WebGL 1280 × 720, Canvas 640 × 360.')
    write(output / 'gullwing.json', a)
    assert len(a['photos']) == 352 and len(a['crops']) == 64
    assert not a['issues'], a['issues']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Matching native contact records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
