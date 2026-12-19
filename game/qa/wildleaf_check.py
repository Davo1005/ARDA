"""Compare Wildleaf at the gallery corner, herbarium, and native approaches."""
import argparse
import base64
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import write
from icewire_check import PAIR
from lampline_check import GAIT, OPEN, actor, load, query

TICKS = {
    ('c8', 'ab'): (155, 156, 157, 158, 159, 160, 499, 500),
    ('c8', 'ba'): (441, 442),
    ('c7', 'ab'): (347, 348, 349),
    ('c7', 'ba'): (347, 348, 349),
}
CLEAR = {156, 157, 158, 159, 348, 442, 500}
CLOSE = [
    ('pipe-west', -17.48, 14.72, -9.925, 15.3065),
    ('pipe-north', -9.05, 23.21, -9.925, 15.3065),
    ('pipe-2x', -12.58, 14.71, -9.925, 15.3065),
    ('gallery-north', -6.52, 24.14, -6.5, 15.2),
    ('gallery-west', -15.31, 8.09, -10.2, 8.0),
    ('herbarium-west', -35.84, 11.17, -31.9, 11.68),
    ('herbarium-north', -29.9, 16.0, -29.77, 13),
    ('herbarium-south', -27.85, -1.32, -27.85, 5.3),
    ('herbarium-corner', -33.99, 14.88, -31.89, 13),
    ('pipe-east', -8.23, 15.83, -9.925, 15.3065),
    ('herbarium-2x', -36.65, 11.69, -31.9, 11.67),
    ('gallery-corner', -17.19, 10.94, -10.2, 10.61),
]


def views(page, nav, edition, revision):
    poses, details = {}, {}
    for name, x, z, tx, tz in CLOSE:
        pose = dict(id='wildleaf-camera', x=x, y=0, z=z, yaw=math.atan2(tx-x, tz-z),
                    crouching=False, magnify=name.endswith('-2x'))
        poses[name] = dict(camera=pose, actors=[], timeMs=4500)
        details[name] = dict(site=name.split('-')[0])
    source = load(nav / f'{edition}-reedline-contact.json')
    assert source['world'] == 'reedline-conservatory' and source['tickRate'] == 60
    assert source['mapRevision'] == revision
    for race in source['assignments']:
        seq = race['samples']
        cyan, amber = seq[0]['cyan']['id'], seq[0]['amber']['id']
        code = (race['cyanMark']+race['amberMark']).lower()
        ticks = TICKS.get((cyan, code))
        if not ticks or amber != 'a6':
            continue
        frames = seq[:max(ticks)+1]
        assert all(f['tick'] == i for i, f in enumerate(frames))
        for side, other, ray in [('cyan', 'amber', 'cyanToAmber'), ('amber', 'cyan', 'amberToCyan')]:
            targets = [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(frames)]
            presented = page.evaluate(GAIT, targets)
            for tick in ticks:
                frame = frames[tick]
                camera, aim = actor(frame[side]), frame[ray]
                name = f"{code}-{camera['id']}-aim-{tick}"
                poses[name] = query({**camera, 'yaw': aim['aimYaw']}, presented[tick], tick)
                assert aim['pulseReaches'] == aim['torsoSight'] == (tick in CLEAR)
                hit = aim['pulseHit']
                details[name] = dict(tick=tick, assignment=code, seat=camera['id'], pair=cyan+amber,
                                     pulse=aim['pulseReaches'], sight=aim['torsoSight'],
                                     hit=[w['index'] for w in hit['faces']] if hit else [])
    assert len(poses) == len(CLOSE) + 2 * sum(map(len, TICKS.values()))
    return poses, details


SETUP = """poses=>{
  const {canvas,layout,scene}=view;
  canvas.style.cssText='width:1280px;height:720px;display:block';
  const gpu=view.depot;
  const mesh=scene.meshes.find(m=>m.id==='wildleaf-cues');
  const added=mesh?.faces??[];
  if(mesh && (!mesh.decoration || added.some(f=>!f.material.startsWith('wl')||!scene.materials[f.material])))
    throw Error('Unexpected Wildleaf surface');
  for(const [name,{camera:p,actors}] of Object.entries(poses)){
    if(actors.length)continue;
    if(Math.abs(view.floorAt.heightAt.supportAt(p.x,p.z)-p.y)>.001 ||
       layout.blocks.some(b=>Math.abs(p.x-b.x)<.45+b.w/2&&Math.abs(p.z-b.z)<.45+b.d/2))
      throw Error('Occupied position '+name);
  }
  window.draw=({camera,actors,timeMs})=>{
    if(view.depot)gpu.lastView=null;
    view.exploreMagnified=!!camera.magnify;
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
        const mid=axis=>vertices.reduce((a,p)=>a+p[axis],0)/vertices.length;
        const x=mid(0),z=mid(2);
        const id=x< -20 ? (z<6 ? 5 : x< -31.89 ? 4 : 6) :
          x< -10.1 ? 3 : x> -9.8 ? 2 : 1;
        const name='wildleafMask'+id;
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
    if(webgl){gpu.setScene(next,'reedline-conservatory');gpu.lastView=null;gpu.stillReady=false;}
  };
  return {mesh:mesh?.id,decoration:mesh?.decoration,
          materials:[...new Set(added.map(f=>f.material))],faces:added.length,
          cap:layout.blocks[29],gallery:layout.blocks.slice(3,5),
          herbarium:layout.blocks.slice(15,22),cover:layout.blocks.slice(30),surfaces:layout.walkSurfaces};
}"""

# Compare the six painted surfaces with the natural before and after photographs.
MEASURE = """({webgl,poses})=>{
  const W=1280,H=720;
  function pixels(q){
    draw(q);
    return view.ctx.getImageData(0,0,W,H).data;
  }
  const labels=['pipe','galleryNorth','galleryWest','herbariumWest','herbariumSouth','herbariumNorth'];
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


def expected(name, row):
    if 'tick' in row:
        if row['seat'] == 'a6':
            # The kiosk masks the foot of the pipe from this direction.
            return ('galleryNorth', 'pipe')
        if row['seat'] == 'c7':
            return ('galleryWest', 'pipe')
        if row['tick'] <= 160:
            return ('herbariumSouth', 'pipe')
        # At the last corner C8 is within a metre of the west facade.
        return ('herbariumWest',)
    if name.startswith('pipe'):
        return ('pipe',)
    return {
        'gallery-north': ('galleryNorth',), 'gallery-west': ('galleryWest',),
        'gallery-corner': ('galleryWest',),
        'herbarium-west': ('herbariumWest',), 'herbarium-2x': ('herbariumWest',),
        'herbarium-north': ('herbariumNorth',), 'herbarium-south': ('herbariumSouth',),
        'herbarium-corner': ('herbariumWest', 'herbariumNorth')
    }[name]


def validate(mode, name, row, shot, issues):
    shot['required'] = expected(name, row)
    for item in shot['required']:
        cue = shot['cues'][item]
        if cue['distinct'] < 128 or cue['strong'] < 32:
            issues.append(f'{mode} {name} lost {item}')


def check(before, after, nav, output):
    output.mkdir(exist_ok=True, parents=True)
    report = dict(issues=[], renders={}, photos=[], method=(
        'Matched 1280 × 720 arena renders at original 60 Hz positions and 20 Hz rival presentation, '
        'without first-person equipment. The two 2x inspection shots use the game magnifier. '
        'Black and ID-colour passes identify marked pixels by fixture. Visible, distinct and strong '
        'require a natural RGB channel shift of at least 1, 32 and 72 before downsampling. '
        'Required cues must have at least 128 distinct pixels and 32 strong ones. '
        'C7 has the same three approach poses in both native assignments.'))
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        pages = [browser.new_page(viewport=dict(width=1280, height=720)) for _ in range(2)]
        for version, page, url in zip(('before', 'after'), pages, (before, after), strict=True):
            page.goto(url.rstrip('/') + '/health')
            revision = report[version] = page.evaluate(OPEN.replace('gyumri', 'reedline-conservatory'))
            poses, details = views(page, nav, version, revision)
            assert report.setdefault('poses', poses) == poses
            assert report.setdefault('details', details) == details
            report[version+'Art'] = page.evaluate(SETUP, poses)
        for key in ('cap', 'gallery', 'herbarium', 'cover', 'surfaces'):
            assert report['beforeArt'][key] == report['afterArt'][key]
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
    write(output / 'wildleaf.json', report)
    assert len(report['photos']) == 2 * len(poses) and not report['issues'], report['issues']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Matching native contact records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
