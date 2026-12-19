"""Measure original Slipmark doorway cues directly and at the native C8/A5 encounter."""
import argparse
import base64
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import write
from icewire_check import PAIR
from lampline_check import GAIT, OPEN, actor, load, query

DOORS = dict(entry=-12, inside=0, exit=12)
TICKS = (171, 172, 173, 559)


def views(page, publication, revision):
    poses, details = {}, {}
    # Six metres fits both returns and the transom at an unscoped eye height.
    for door, z in DOORS.items():
        for face, side in (('south', -1), ('north', 1)):
            name = f'{door}-{face}'
            pose = dict(id='door-camera', x=0, y=0, z=z+side*6, yaw=0 if side < 0 else math.pi)
            poses[name] = dict(camera=pose, actors=[], timeMs=4500)
            details[name] = dict(door=door, face=face)
    source = load(publication)
    assert source['world'] == 'kiln-arcade' and source['tickRate'] == 60
    assert source['mapRevision'] == revision
    for race in source['assignments']:
        samples = race['samples']
        if samples[0]['cyan']['id'] != 'c8' or samples[0]['amber']['id'] != 'a5':
            continue
        code = (race['cyanMark'] + race['amberMark']).lower()
        assert code in ('ab', 'ba')
        frames = samples[:max(TICKS)+1]
        assert all(frame['tick'] == t for t, frame in enumerate(frames))
        for side, other, ray in [('cyan', 'amber', 'cyanToAmber'), ('amber', 'cyan', 'amberToCyan')]:
            presented = page.evaluate(GAIT, [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(frames)])
            for tick in TICKS:
                frame = frames[tick]
                camera, aim = actor(frame[side]), frame[ray]
                name = f"{code}-{camera['id']}-aim-{tick}"
                poses[name] = query({**camera, 'yaw': aim['aimYaw']}, presented[tick], tick)
                pulse = aim['pulseReaches']
                assert pulse == (code == 'ab' and tick in (172, 559))
                details[name] = dict(tick=tick, assignment=code, seat=camera['id'], pulse=pulse,
                                     sight=aim['torsoSight'])
    assert len(poses) == 22
    return poses, details


SETUP = """poses=>{
  const {canvas,layout,scene}=view;
  canvas.style.cssText='width:1280px;height:720px;display:block';
  const gpu=view.depot;
  const mesh=scene.meshes.find(m=>m.id==='slipmark-doorways');
  const added=mesh?.faces??[];
  if(mesh && (!mesh.decoration || added.some(f=>!f.material.startsWith('sm')||!scene.materials[f.material])))
    throw Error('Unexpected Slipmark surface');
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
        const z=mesh.vertices[f.indices[0]][2],tag=Math.round(z/12)+1;
        if(tag<0 || tag>2 || Math.abs(z-12*(tag-1))>2)throw Error('Mark outside a door');
        const side=mesh.vertices[f.indices[0]][0]>0?1:0;
        const id=2*tag+side+1,name='doorway'+id;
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
    if(webgl){gpu.setScene(next,'kiln-arcade');gpu.lastView=null;gpu.stillReady=false;}
  };
  return {mesh:mesh?.id,decoration:mesh?.decoration,
          materials:[...new Set(added.map(f=>f.material))],faces:added.length,
          walls:layout.blocks.slice(0,8)};
}"""

# Six mask colours separate each portal and its two opposing emblems. Keep
# normal game depth, clock, camera and rival pose identical to the photographs.
MEASURE = """({webgl,poses})=>{
  const W=1280,H=720;
  function pixels(q){
    draw(q);
    return view.ctx.getImageData(0,0,W,H).data;
  }
  const labels=['entryWest','entryEast','insideWest','insideEast','exitWest','exitEast'];
  const scores={};
  setPass(webgl,'black');
  for(const [name,q] of Object.entries(poses))deltas[name].black=pixels(q);
  setPass(webgl,'tags');
  for(const [name,q] of Object.entries(poses)){
    const light=pixels(q),{black,shift,changed}=deltas[name];
    const cues=labels.map(()=>({marked:0,distinct:0,strong:0,upper:0,lower:0}));
    let distinct=0;
    for(let i=0;i<W*H;i++){
      const j=4*i;
      const code=(light[j]-black[j]>48?1:0)|(light[j+1]-black[j+1]>48?2:0)|(light[j+2]-black[j+2]>48?4:0);
      const cue=cues[code-1];
      if(!cue)continue;
      cue.marked++;
      if(shift[i]<32)continue;
      distinct++;
      cue.distinct++;
      if(shift[i]>=72)cue.strong++;
      if(i<W*H/2)cue.upper++;else cue.lower++;
    }
    scores[name]={changed,distinct,cues:Object.fromEntries(labels.map((k,i)=>[k,cues[i]]))};
  }
  window.deltas={};
  return scores;
}"""


def check(before, after, nav, output):
    output.mkdir(exist_ok=True, parents=True)
    report = dict(issues=[], renders={}, photos=[], method=(
        'Matched 1280 × 720 arena views with no first-person overlay. Photographs scaled only after measurement. '
        'Camera poses and sightlines use native 60 Hz records, and rivals use the 20 Hz presentation filter. '
        'Direct cameras face each opening at six metres from both directions. '
        'Black and colour-tagged passes identify visible paint by doorway and world side. '
        'Distinct and strong pixels must also shift by at least 32 and 72 in a natural RGB channel. '
        'Direct views require both jambs. Race counts are observations, including zero when looking away.'))
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        pages = [browser.new_page(viewport=dict(width=1280, height=720)) for _ in range(2)]
        for version, page, url in zip(('before', 'after'), pages, (before, after), strict=True):
            page.goto(url.rstrip('/') + '/health')
            revision = report[version] = page.evaluate(OPEN.replace('gyumri', 'kiln-arcade'))
            poses, details = views(page, nav / f'{version}-kiln-contact.json', revision)
            assert report.setdefault('poses', poses) == poses
            assert report.setdefault('details', details) == details
            report[version+'Art'] = page.evaluate(SETUP, poses)
        assert report['beforeArt']['walls'] == report['afterArt']['walls']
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
            for key, row in scores.items():
                door = details[key].get('door')
                if not door:
                    continue
                for side in ('West', 'East'):
                    cue = row['cues'][door+side]
                    if cue['distinct'] < 500 or cue['strong'] < 150 or cue['upper'] < 200 or cue['lower'] < 64:
                        report['issues'].append(f'{mode} {key} {side} mark faint or missing')
            print(mode, len(scores), 'views', report['issues'], flush=True)
    write(output / 'slipmark.json', report)
    assert len(report['photos']) == 44 and not report['issues'], report['issues']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Matching before/after native contact records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
