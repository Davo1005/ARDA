"""Sailframe. Matched Spindle Quay pictures and rain/actor isolation for both renderers."""
import argparse
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from urllib.request import urlopen

from PIL import Image
from playwright.sync_api import sync_playwright
from drydock_cost import CAMERAS
from drydock_rain import (EAST, OPEN, LOAD, SCRIPT, SIZES, VERIFY, WORLD, ROOT, poses,
                          people_in_front, player)

WORK = Path('.local-check/sailframe-views')
OUT = ROOT / 'sailframe/views'
STAGES = ('before', 'after')
ENGINES = ('canvas', 'webgl')


def views():
    cases = {p['key']: p for p in poses() + people_in_front()}
    shots = {label: dict(cases[key], key=label) for label, key in (
        ('entry', 'a2-rail'), ('return', 'c4-rail'),
        ('amber', 'bridge/c1/0'), ('cyan', 'bridge/a1/0'))}
    for label in ('door', 'stairs', 'outside'):
        eye = CAMERAS[label]
        cam = player('c1', [eye[k] for k in ('x', 'y', 'z', 'yaw')])
        shots[label] = dict(key=label, camera=cam, timeMs=16618, reduced=False)
    shots['door']['door'] = EAST
    return shots


def digest(data):
    return sha256(data).hexdigest()


def save(path, data):
    path.write_bytes((json.dumps(data, indent=2, ensure_ascii=False) + '\n').encode())


def capture(stage, url):
    folder = WORK / stage
    folder.mkdir(exist_ok=True, parents=True)
    shots = views()
    # Save the ordinary game render. The original harness independently replays
    # the same clock without rain, then without the actor, to isolate each mask.
    script = SCRIPT.read_text('utf8').replace('records.push(row);', '''
      row.image=canvas.toDataURL().split(',')[1];
      if(actor){
        row.actor.mask=await digest(actor);
        row.background=await digest(base);
      }
      records.push(row);''')
    errors = []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        p = browser.new_page(viewport=dict(width=800, height=450), reduced_motion='no-preference')
        p.on('pageerror', lambda e: errors.append(str(e)))
        p.goto(url.rstrip('/') + '/health')
        p.evaluate(OPEN)
        rev = p.evaluate(LOAD.replace('view.art.skyline', 'view.art?.skyline'), WORLD)
        assert p.evaluate('view.scene.atmosphere.weather') == 'rain'
        result = dict(chrome=browser.version, mapRevision=rev, scripts={}, shots=shots, rows={})
        for name in ('arena.js', 'world-renderer.js', 'depot-renderer.js'):
            with urlopen(url.rstrip('/') + '/' + name, timeout=10) as stream:
                result['scripts'][name] = digest(stream.read())
        feet = [[s['camera'][k] for k in ('x','y','z')] for s in shots.values()]
        check = p.evaluate(VERIFY.replace('Math.abs(x-b.x)', 'b.h>y&&Math.abs(x-b.x)'), feet)
        assert all(check), [key for key, ok in zip(shots, check) if not ok]
        for w, h in SIZES:
            for engine in ENGINES:
                batch = p.evaluate(script, dict(width=w, height=h, software=engine=='canvas',
                                                batch=list(shots.values())))
                for rec in batch:
                    tag = f"{engine}-{w}-{rec.pop('key')}"
                    image = Image.open(BytesIO(b64decode(rec.pop('image')))).convert('RGBA')
                    assert image.size == (w, h) and digest(image.tobytes()) == rec['wet']
                    image.save(folder / (tag + '.webp'), lossless=True, method=1)
                    result['rows'][tag] = rec
                    print(tag, rec['rain']['pixels'], rec.get('actor', {}).get('strong'), flush=True)
        assert not errors, errors
        save(folder / 'run.json', result)


# Walk the camera through each invalidation on one live SoftwareWorld object.
# Buffer reads are deliberate here, so these samples never enter frame timings.
MOTION = """async ({shots, stairs}) => {
  const {crouchHeld} = await import('/movement-stance.js');
  const hash = async a => Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', a)),
    v => v.toString(16).padStart(2, '0')).join('');
  const records = {};
  view.depot = null;
  let first;
  async function render(name, shot, width=800, zoom=1) {
    const height = width === 800 ? 450 : 204;
    const {canvas,ctx} = view;
    canvas.style.width = width+'px';
    canvas.style.height = height+'px';
    view.exploreMagnified = zoom===2;
    const cam = shot.camera;
    view.render(cam,shot.actor?[shot.actor]:[],cam.yaw,shot.timeMs,!!shot.active,[],[],[],null);
    const sw = view.software;
    first ??= sw;
    if(!sw || sw!==first || width!==canvas.width || height!==canvas.height)
      throw Error('Replaced renderer or wrong output size at '+name);
    const layers = [sw.pixels, sw.depth, sw.staticPixels, sw.staticDepth];
    const count = sw.w*sw.h + 2*sw.focus.width**2;
    if(layers.some(a=>a.length!==count || a.BYTES_PER_ELEMENT!==4))
      throw Error('Unexpected packed buffer layout at '+name);
    const [rgba,pixels,depth,staticPixels,staticDepth] = await Promise.all(
      [ctx.getImageData(0,0,width,height).data, ...layers].map(hash));
    records[name] = {size:[width,height],surface:[sw.w,sw.h],count,
      x:sw.x,z:sw.z,yaw:cam.yaw,eye:sw.eye,focal:sw.f,timeMs:shot.timeMs,
      rgba,pixels,depth,staticPixels,staticDepth};
  }
  for(const scene of ['entry','door']){
    const pose = shots[scene], key = scene+'-';
    for(const width of [800,360]){
      for(let i=0;i<8;i++){
        const camera = {...pose.camera,yaw:pose.camera.yaw+.03*Math.sin(i*.26)};
        await render(key+'yaw-'+width+'-'+i,{...pose,camera,timeMs:pose.timeMs+i*1000/60},width);
      }
    }
    await render(key+'normal',pose);
    await render(key+'zoom',pose,800,2);
    await render(key+'unzoom',pose);
    await render(key+'small',pose,360);
    await render(key+'large',pose);
    const held = scene==='entry' ? [] : ['ControlLeft'];
    const camera = {...pose.camera,crouching:crouchHeld(new Set(held))};
    await render(key+'stance',{...pose,camera});
    await render(key+'restore',pose);
  }
  await render('empty',{...shots.entry,actor:null});
  await render('occupied',shots.entry);
  await render('empty-again',{...shots.entry,actor:null});
  view.movement.reset();
  for(const q of stairs) await render(q.key,q);
  return records;
}"""


def motion(stage, url):
    folder = WORK / stage
    stills = json.loads((folder/'run.json').read_bytes())
    stairs = [s for s in poses() if s['key'].startswith('stairs/a2/in/')]
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        assert browser.version == stills['chrome']
        p = browser.new_page(viewport=dict(width=800, height=450), reduced_motion='no-preference')
        p.goto(url.rstrip('/') + '/health')
        p.evaluate(OPEN)
        assert p.evaluate(LOAD.replace('view.art.skyline', 'view.art?.skyline'), WORLD) == stills['mapRevision']
        for name, expected in stills['scripts'].items():
            with urlopen(url.rstrip('/') + '/' + name, timeout=10) as stream:
                assert digest(stream.read()) == expected
        records = p.evaluate(MOTION, dict(shots=views(), stairs=stairs))
    save(folder/'motion.json', records)
    validate_motion(records, stills['rows'])


def validate_motion(records, stills):
    assert len(records) == 67
    for key in ('entry-', 'door-'):
        for width in (800, 360):
            sweep = [records[f'{key}yaw-{width}-{i}'] for i in range(8)]
            assert len({r['staticDepth'] for r in sweep}) == len({r['yaw'] for r in sweep}) == 8
            assert sweep[0]['rgba'] == stills[f'canvas-{width}-{key[:-1]}']['wet']
        a = records[key+'normal']
        assert all(a == records[key+k] for k in ('unzoom','large','restore'))
        assert a['focal']*2 == records[key+'zoom']['focal']
        assert a['depth'] != records[key+'zoom']['depth']
        assert records[key+'small'] == records[key+'yaw-360-0']
        assert abs(abs(a['eye']-records[key+'stance']['eye'])-.38) < .00001
        assert a['staticDepth'] != records[key+'stance']['staticDepth']
    assert records['empty'] == records['empty-again']
    assert records['occupied'] == records['entry-normal']
    for key in ('depth', 'pixels'):
        assert records['empty'][key] != records['occupied'][key]
    for key in ('staticDepth', 'staticPixels'):
        assert records['empty'][key] == records['occupied'][key]
    climb = [records[f'stairs/a2/in/{i}'] for i in range(333,351)]
    assert climb[-1]['eye'] - climb[0]['eye'] > 2.4
    print(len(records), 'motion captures, eye height', climb[0]['eye'], climb[-1]['eye'])


def validate(report, images):
    assert report['shots'] == views()
    editions = report['editions']
    left, right = (editions[s] for s in STAGES)
    source = json.loads((ROOT/'freewheel/release.json').read_bytes())
    assert left['mapRevision'] == source['worlds'][WORLD]
    assert left['mapRevision'] != right['mapRevision']
    assert left['scripts']['arena.js'] == right['scripts']['arena.js']
    assert left['chrome'] == right['chrome']
    assert left['scripts']['world-renderer.js'] != right['scripts']['world-renderer.js'], 'Old renderer served twice'
    assert left['scripts']['depot-renderer.js'] == right['scripts']['depot-renderer.js']
    expected = {}
    for w, h in SIZES:
        for engine in ENGINES:
            for key in report['shots']:
                tag = f'{engine}-{w}-{key}'
                name = tag + '.webp'
                pair = report['rows'][tag]
                a, b = (pair[s] for s in STAGES)
                assert a == b, (tag, [k for k in a if a[k] != b[k]])
                assert a['file'] == name
                raw = images[name]
                assert digest(raw) == a['sha256']
                pic = Image.open(BytesIO(raw)).convert('RGBA')
                assert pic.size == (w,h) and digest(pic.tobytes()) == a['wet']
                assert a['sheltered'] == (key not in ('entry', 'outside'))
                rain = a['rain']
                assert rain['centre'] == 0
                assert (a['dry'] == a['wet']) == (rain['pixels'] == 0)
                if key in ('entry', 'return', 'stairs'):
                    assert not rain['pixels']
                elif key == 'outside':
                    assert rain['pixels'] > report['rows'][f'{engine}-{w}-door']['before']['rain']['pixels']
                else:
                    assert rain['pixels'] == rain['through'] > 0
                if 'actor' in report['shots'][key]:
                    assert a['actor']['strong'] > 1000 and len(a['actor']['mask']) == 64
                    assert a['background'] != a['dry']
                expected[name] = a['wet']
    assert len(expected) == len(set(expected.values())) == len(report['rows'])
    assert expected.keys() == images.keys()
    print(len(expected), 'identical pairs,', sum(map(len, images.values())), 'stored bytes')


def compare():
    report = dict(shots=views(), editions={}, rows={})
    images = {}
    for stage in STAGES:
        folder = WORK/stage
        run = json.loads((folder/'run.json').read_bytes())
        assert run.pop('shots') == report['shots']
        for tag, rec in run.pop('rows').items():
            name = tag + '.webp'
            raw = (folder/name).read_bytes()
            assert raw == images.setdefault(name, raw), f'Different captures at {tag}'
            report['rows'].setdefault(tag, {})[stage] = dict(rec, file=name, sha256=digest(raw))
        report['editions'][stage] = run
    validate(report, images)
    recordings = {s:json.loads((WORK/s/'motion.json').read_bytes()) for s in STAGES}
    for k, frame in recordings['before'].items():
        after = recordings['after'][k]
        assert frame == after, (k, [f for f in frame if frame[f] != after[f]])
    assert recordings['before'].keys() == recordings['after'].keys()
    motion_report = dict(frames=recordings['before'], sha256={s:sequence(rows) for s,rows in recordings.items()})
    validate_motion(motion_report['frames'], {k:r['before'] for k,r in report['rows'].items()})
    OUT.mkdir(parents=True, exist_ok=True)
    for name, raw in images.items():
        (OUT/name).write_bytes(raw)
    save(OUT/'comparison.json', report)
    save(OUT/'motion.json', motion_report)


def sequence(records):
    return digest(json.dumps(records, separators=(',', ':')).encode('utf8'))


def verify():
    report = json.loads((OUT/'comparison.json').read_bytes())
    validate(report, {p.name:p.read_bytes() for p in OUT.glob('*.webp')})
    replay = json.loads((OUT/'motion.json').read_bytes())
    assert replay['sha256'] == {s:sequence(replay['frames']) for s in STAGES}
    validate_motion(replay['frames'], {k:r['before'] for k,r in report['rows'].items()})


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with Python assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=(*STAGES, 'compare', 'verify'))
    parser.add_argument('--url')
    parser.add_argument('--motion-only', action='store_true')
    args = parser.parse_args()
    if args.stage == 'compare':
        compare()
    elif args.stage == 'verify':
        verify()
    else:
        port = 5081 if args.stage == 'before' else 7240
        url = args.url or f'http://127.0.0.1:{port}'
        if not args.motion_only:
            capture(args.stage, url)
        motion(args.stage, url)
