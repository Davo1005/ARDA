"""Compare Tideprint at the drip trap, the locker and both approaches to the ramp."""
import argparse
import base64
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import write
from icewire_check import PAIR
from lampline_check import GAIT, OPEN, actor, load, query

TICKS = dict(ba=(82, 83, 111, 112, 119, 120, 142, 143, 447, 448), ab=(444, 445))


def views(page, nav, edition, revision):
    poses, details = {}, {}
    for name, x, z, tx, tz in [
        ('south', 6, -20.62, 6, -16.5),
        ('north', 6, -12.45, 6, -16.5),
        ('southwest', 4.34, -19.51, 7.541, -17.0075),
        ('southeast', 10.06, -18.94, 7.541, -17.0075),
        ('low', 10.03, -17.32, 7.541, -17.0075),
        # Sight the side of each wedge. The walking surface hides the
        # vertical paint from a player approaching exactly on the axis.
        ('ramp-south', 20.2, -21.85, 18.125, -18.2),
        ('ramp-north', 21.20, -8.45, 18.125, -11.1),
        ('deck', 20.5, -14.8, 16.625, -14.75),
        ('deck-west', 12.15, -13.09, 15.125, -14.75),
        ('trap-2x', 7.541, -19.5, 7.541, -17.0075),
        ('deck-2x', 23.35, -14.75, 16.625, -14.75),
    ]:
        pose = dict(id='tide-camera', x=x, y=0, z=z, yaw=math.atan2(tx-x, tz-z), crouching=name in ('low', 'trap-2x', 'deck-2x'),
                    magnify=name.endswith('-2x'))
        poses[name] = dict(camera=pose, actors=[], timeMs=4500)
        details[name] = dict(site='locker' if tx < 10 else 'ramp')
    source = load(nav / f'{edition}-saffron-contact.json')
    assert source['world'] == 'saffron-tideworks' and source['tickRate'] == 60
    assert source['mapRevision'] == revision
    for race in source['assignments']:
        seq = race['samples']
        if seq[0]['cyan']['id'] != 'c2' or seq[0]['amber']['id'] != 'a4':
            continue
        code = (race['cyanMark']+race['amberMark']).lower()
        frames = seq[:max(TICKS[code])+1]
        assert all(f['tick'] == i for i, f in enumerate(frames))
        for side, other, ray in [('cyan', 'amber', 'cyanToAmber'), ('amber', 'cyan', 'amberToCyan')]:
            targets = [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(frames)]
            presented = page.evaluate(GAIT, targets)
            for tick in TICKS[code]:
                frame = frames[tick]
                camera, aim = actor(frame[side]), frame[ray]
                name = f"{code}-{camera['id']}-aim-{tick}"
                poses[name] = query({**camera, 'yaw': aim['aimYaw']}, presented[tick], tick)
                assert aim['pulseReaches'] == aim['torsoSight'] == (tick in (83, 111, 120, 142, 445, 448))
                hit = aim['pulseHit']
                details[name] = dict(tick=tick, assignment=code, seat=camera['id'],
                                     pulse=aim['pulseReaches'], sight=aim['torsoSight'],
                                     hit=[w['index'] for w in hit['faces']] if hit else [])
    assert len(poses) == 35
    return poses, details


SETUP = """poses=>{
  const {canvas,layout,scene}=view;
  canvas.style.cssText='width:1280px;height:720px;display:block';
  const gpu=view.depot;
  const mesh=scene.meshes.find(m=>m.id==='tideprint-cues');
  const added=mesh?.faces??[];
  if(mesh && (!mesh.decoration || added.some(f=>!f.material.startsWith('tp')||!scene.materials[f.material])))
    throw Error('Unexpected Tideprint surface');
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
        const id=x>12 ? (z< -16.5?6:z> -13?7:5) :
          z>=-16.875 ? 4 : z< -17.13 ? 1 : x<7.541 ? 2 : 3;
        const name='tideprintMask'+id;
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
    if(webgl){gpu.setScene(next,'saffron-tideworks');gpu.lastView=null;gpu.stillReady=false;}
  };
  return {mesh:mesh?.id,decoration:mesh?.decoration,
          materials:[...new Set(added.map(f=>f.material))],faces:added.length,
          locker:layout.blocks[19],trap:layout.blocks[16],surfaces:layout.walkSurfaces};
}"""

# The trap, locker, deck and ramps checked against the natural before and after photographs.
MEASURE = """({webgl,poses})=>{
  const W=1280,H=720;
  function pixels(q){
    draw(q);
    return view.ctx.getImageData(0,0,W,H).data;
  }
  const labels=['trapSouth','trapWest','trapEast','locker','deck','rampSouth','rampNorth'];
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
        # A4 sees the far side of the locker at a grazing angle. C2 faces
        # the marks on the nearer side and sees the full drip gauge.
        if row['tick'] <= 143:
            if row['seat'] == 'c2':
                return ('trapSouth', 'trapWest', 'locker', 'deck', 'rampSouth')
            return ('deck', 'rampNorth')
        if row['assignment'] == 'ab' and row['seat'] == 'a4':
            # The near incline completely occludes the flat deck. The
            # twin strokes between the tread diamonds must remain visible.
            return ('rampNorth',)
        return ('deck',)
    return {
        'south': ('trapSouth', 'locker'), 'north': ('locker',),
        'southwest': ('trapWest',), 'southeast': ('trapEast',),
        'low': ('trapEast',), 'trap-2x': ('trapSouth',),
        'ramp-south': ('rampSouth',), 'ramp-north': ('rampNorth',),
        'deck': ('deck',), 'deck-west': ('deck',), 'deck-2x': ('deck',)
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
        'The reverse A4 view must see the marks on the north incline below the deck.'))
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        pages = [browser.new_page(viewport=dict(width=1280, height=720)) for _ in range(2)]
        for version, page, url in zip(('before', 'after'), pages, (before, after), strict=True):
            page.goto(url.rstrip('/') + '/health')
            revision = report[version] = page.evaluate(OPEN.replace('gyumri', 'saffron-tideworks'))
            poses, details = views(page, nav, version, revision)
            assert report.setdefault('poses', poses) == poses
            assert report.setdefault('details', details) == details
            report[version+'Art'] = page.evaluate(SETUP, poses)
        for key in ('locker', 'trap', 'surfaces'):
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
    write(output / 'tideprint.json', report)
    assert len(report['photos']) == 70 and not report['issues'], report['issues']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Matching native contact records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
