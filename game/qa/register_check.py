"""Measure the registration marks on screen 55 from the press lane and along the native C1/A6 race."""
import argparse
import base64
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import write
from icewire_check import PAIR
from lampline_check import GAIT, OPEN, actor, load, query


def views(page, nav, edition, revision):
    poses, details = {}, {}
    for name, x, z, tx, tz in [
        ('north', -.25, 16.25, -.25, 12.25),
        ('south', -.25, 8.25, -.25, 12.25),
        ('end', 3.80, 12.25, .95, 12.25),
        ('northeast', 1.89, 14.63, .26, 12.25),
        ('southeast', 2.35, 9.90, .26, 12.25),
        ('low', 3.27, 12.48, .95, 12.25),
    ]:
        pose = dict(id='register-camera', x=x, y=0, z=z, yaw=math.atan2(tx-x, tz-z), crouching=name == 'low')
        poses[name] = dict(camera=pose, actors=[], timeMs=4500)
        details[name] = dict(site='screen')
    for run in ('contact', 'parked'):
        source = load(nav / f'{edition}-ink-{run}.json')
        assert source['world'] == 'melbourne' and source['tickRate'] == 60
        assert source['mapRevision'] == revision
        for race in source['assignments']:
            seq = race['samples']
            if seq[0]['cyan']['id'] != 'c1' or seq[0]['amber']['id'] != 'a6':
                continue
            code = (race['cyanMark'] + race['amberMark']).lower()
            held = run == 'parked'
            first = 410 if code == 'ab' else 409
            last = 412 if held or code == 'ab' else 413
            reopened = 454 if held else (453 if code == 'ab' else 451)
            assert race['cyanWindows'] == race['amberWindows'] == [[first, last], [reopened, len(seq)-1]]
            ticks = [reopened-1, reopened]
            if held:
                # AB and BA have already been measured through tick 412.
                # Only BA changes its outcome at 413 when C1 stops.
                if code == 'ba':
                    ticks.insert(0, 413)
            else:
                ticks = [*range(409, 414), *ticks]
            frames = seq[:reopened+1]
            assert all(frame['tick'] == i for i, frame in enumerate(frames))
            if held:
                for frame in frames[413:]:
                    assert all(frame['cyan'][k] == frames[412]['cyan'][k] for k in ('x', 'y', 'z', 'yaw'))
                    frame['cyan']['isMoving'] = False
            for side, other, ray in [('cyan', 'amber', 'cyanToAmber'), ('amber', 'cyan', 'amberToCyan')]:
                targets = [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(frames)]
                presented = page.evaluate(GAIT, targets)
                for tick in ticks:
                    frame = frames[tick]
                    camera, aim = actor(frame[side]), frame[ray]
                    name = f"{code}-{camera['id']}-{'held' if held else 'aim'}-{tick}"
                    poses[name] = query({**camera, 'yaw': aim['aimYaw']}, presented[tick], tick)
                    assert aim['pulseReaches'] == (first <= tick <= last or tick >= reopened)
                    hit = aim['pulseHit']
                    details[name] = dict(tick=tick, assignment=code, seat=camera['id'], held=held,
                                         pulse=aim['pulseReaches'], sight=aim['torsoSight'],
                                         hit=[w['index'] for w in hit['faces']] if hit else [])
    assert len(poses) == 44
    return poses, details


SETUP = """poses=>{
  const {canvas,layout,scene}=view;
  canvas.style.cssText='width:1280px;height:720px;display:block';
  const gpu=view.depot;
  const mesh=scene.meshes.find(m=>m.id==='register-screen');
  const added=mesh?.faces??[];
  if(mesh && (!mesh.decoration || added.some(f=>!f.material.startsWith('rg')||!scene.materials[f.material])))
    throw Error('Unexpected Register surface');
  for(const [name,{camera:p,actors}] of Object.entries(poses)){
    if(actors.length)continue;
    if(Math.abs(view.floorAt.heightAt.supportAt(p.x,p.z)-p.y)>.001 ||
       layout.blocks.some(b=>Math.abs(p.x-b.x)<.45+b.w/2&&Math.abs(p.z-b.z)<.45+b.d/2))
      throw Error('Occupied position '+name);
  }
  window.draw=({camera,actors,timeMs})=>{
    if(view.depot)gpu.lastView=null;
    view.render(camera,actors,camera.yaw,timeMs,false);
    if(canvas.width!==1280 || canvas.height!==720 || (view.depot && gpu.gl.getError()))
      throw Error('Unexpected game viewport or WebGL error');
  };
  window.setPass=(webgl,tint)=>{
    let next=scene;
    if(tint){
      const materials={...scene.materials};
      const faces=added.map(f=>{
        const vertices=f.indices.map(i=>mesh.vertices[i]);
        const bounds=i=>[Math.min(...vertices.map(p=>p[i])),Math.max(...vertices.map(p=>p[i]))];
        const [l,r]=bounds(0),[b,t]=bounds(1),[z0,z1]=bounds(2);
        if(l< -1.451||r>.951||b<0||t>1.851||z0<11.874||z1>12.626)
          throw Error('Mark leaves the cabinet');
        // Separate the circular registration targets from the adjacent
        // colour bars and captions. Classify the narrow return first.
        const end=r-l<1e-6 && z1-z0>1e-6;
        const eye=l>-.25,x=eye ? .273 : -.773;
        const target=l>=x-.115 && r<=x+.115 && b>=.596 && t<=.826;
        const id=end?(b>1?1:2):b>1.62?3:target?(eye?4:5):(eye?6:7);
        const name='registerMask'+id;
        const rgb=[1,2,4].map(n=>tint==='tags'&&(id&n)?'ff':'00').join('');
        materials[name]={color:'#'+rgb};
        return {...f,material:name};
      });
      next={...scene,materials,meshes:scene.meshes.map(m=>m===mesh?{...mesh,faces}:m)};
    }
    view.depot=webgl?gpu:null;
    view.scene=next;
    view.software=null;
    view.environmentDetail=1;
    if(webgl){gpu.setScene(next,'melbourne');gpu.lastView=null;gpu.stillReady=false;}
  };
  return {mesh:mesh?.id,decoration:mesh?.decoration,
          materials:[...new Set(added.map(f=>f.material))],faces:added.length,
          screen:layout.blocks[55]};
}"""

# Seven tagged surfaces checked against the natural before and after photographs.
MEASURE = """({webgl,poses})=>{
  const W=1280,H=720;
  function pixels(q){
    draw(q);
    return view.ctx.getImageData(0,0,W,H).data;
  }
  const labels=['end','chevrons','stripe','eyeMark','birdMark','eye','bird'];
  const scores={};
  setPass(webgl,'black');
  for(const [name,q] of Object.entries(poses))deltas[name].black=pixels(q);
  setPass(webgl,'tags');
  for(const [name,q] of Object.entries(poses)){
    const light=pixels(q),{black,shift,changed}=deltas[name];
    const cues=labels.map(()=>({marked:0,visible:0,distinct:0,strong:0}));
    for(let i=0;i<W*H;i++){
      const j=4*i;
      const code=(light[j]-black[j]>48?1:0)|(light[j+1]-black[j+1]>48?2:0)|(light[j+2]-black[j+2]>48?4:0);
      const cue=cues[code-1];
      if(!cue)continue;
      cue.marked++;
      if(shift[i]>0)cue.visible++;
      if(shift[i]>=32)cue.distinct++;
      if(shift[i]>=72)cue.strong++;
    }
    const total={};
    for(const k of Object.keys(cues[0]))total[k]=cues.reduce((n,c)=>n+c[k],0);
    scores[name]={changed,...total,cues:Object.fromEntries(labels.map((k,i)=>[k,cues[i]]))};
  }
  window.deltas={};
  return scores;
}"""


def validate(mode, name, row, shot, issues):
    if 'tick' in row:
        # The corner hides the end plate from A6, and the far poster can
        # leave the frame on return. The nearer target and wrap still show.
        required = ['eye', 'eyeMark', 'stripe']
        if row['seat'] == 'c1':
            required.extend(['bird', 'birdMark', 'end', 'chevrons'])
    elif name in ('end', 'low'):
        required = ['end', 'chevrons']
    else:
        required = ['eye', 'bird', 'eyeMark', 'birdMark', 'stripe']
        if name in ('northeast', 'southeast'):
            required.extend(['end', 'chevrons'])
    for item in required:
        cue = shot['cues'][item]
        minimum = 32 if 'tick' in row else 256
        if cue['distinct'] < minimum or cue['strong'] < minimum//4:
            issues.append(f'{mode} {name} lost {item}')


def check(before, after, nav, output):
    output.mkdir(exist_ok=True, parents=True)
    report = dict(issues=[], renders={}, photos=[], method=(
        'Native 60 Hz cameras and 20 Hz rival presentation at 1280 × 720 with no first-person overlay. '
        'All views measured before downsampling photographs. Black and ID-colour passes count marked screen pixels. '
        'Visible, distinct and strong require a natural before/after RGB shift of at least 1, 32 or 72 in one channel. '
        'The east return includes the surround of its registration mark. '
        'A6 faces the long side and may lose the far bird poster on approach.'))
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        pages = [browser.new_page(viewport=dict(width=1280, height=720)) for _ in range(2)]
        for version, page, url in zip(('before', 'after'), pages, (before, after), strict=True):
            page.goto(url.rstrip('/') + '/health')
            revision = report[version] = page.evaluate(OPEN.replace('gyumri', 'melbourne'))
            poses, details = views(page, nav, version, revision)
            assert report.setdefault('poses', poses) == poses
            assert report.setdefault('details', details) == details
            report[version+'Art'] = page.evaluate(SETUP, poses)
        assert report['beforeArt']['screen'] == report['afterArt']['screen']
        assert report['beforeArt']['faces'] == 0 and report['afterArt']['faces'] > 0
        old, new = pages
        for mode in ('WebGL', 'Canvas'):
            webgl = mode == 'WebGL'
            for page in pages:
                page.evaluate('webgl=>setPass(webgl)', webgl)
            for key, q in poses.items():
                prior = old.evaluate("q=>{draw(q);return view.canvas.toDataURL('image/png');}", q)
                state = details[key].get('pulse')
                label = '' if state is None else (' · clear' if state else ' · blocked')
                title = f'{mode} · {key.upper().replace("-", " ")}{label}'
                photo = new.evaluate(PAIR, dict(key=key, prior=prior, q=q, title=title))
                filename = f'{mode.lower()}-{key}.jpg'
                (output / filename).write_bytes(base64.b64decode(photo))
                report['photos'].append(filename)
            scores = report['renders'][mode] = new.evaluate(MEASURE, dict(webgl=webgl, poses=poses))
            for key, shot in scores.items():
                validate(mode, key, details[key], shot, report['issues'])
            print(mode, len(scores), 'views', report['issues'], flush=True)
    write(output / 'register.json', report)
    assert len(report['photos']) == 88 and not report['issues'], report['issues']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Matching native contact and parked records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
