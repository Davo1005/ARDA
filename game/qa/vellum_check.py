"""Inspect the fifth-book barricade from both directions and on twelve contact frames."""
import argparse
import base64
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import write
from icewire_check import PAIR
from lampline_check import GAIT, OPEN, actor, load, query

# Block number on impact, or None when both sight and the pulse get through.
CONTACT = {
    'ab': {201: 19, 202: None, 220: None, 221: 20, 244: 20, 245: None},
    'ba': {280: 19, 281: None, 298: None, 299: 20, 319: 20, 320: None},
}
CLOSE = {
    'case-west': (-2.08, -19.08, 4, -19.0725, 'caseEnds'),
    'case-east': (10.08, -19.08, 4, -19.0725, 'caseEnds'),
    'case-south': (3.57, -23.49, 4, -19.0725, 'caseRail'),
    'case-north': (8.92, -15.27, 4, -19.0725, 'caseEnds'),
    'fifth-west-2x': (.82, -20.982, 6.9, -20.982, 'fifthWest'),
    'fifth-east-2x': (13.04, -20.982, 6.9, -20.982, 'fifthEast'),
    'moth': (3.56, -24.35, 6.9, -20.982, 'fifthWest'),
    'lens': (9.7, -18.07, 6.9, -20.982, 'fifthEast'),
    'index-east': (14.22, -10.5, 10.5, -10.5, 'index'),
    'index-north': (10.5, -5.28, 10.5, -10.5, 'index'),
    'hall': (16.74, -5.86, 8.2, -5.86, 'hall'),
    'walk': (20.53, -7.41, 8.2, -5.86, 'path'),
}
LABELS = ('caseEnds', 'caseRail', 'fifthWest', 'fifthEast', 'index', 'hall', 'path')

# Classify each cue by its face centre, keeping the original moth and lens out of the masks.
REGION = """(id,x,y,z)=>{
  if(id==='vellum-path')return 'path';
  if(z< -20)return x<6.9?'fifthWest':'fifthEast';
  if(z< -17)return z< -19.515?'caseRail':'caseEnds';
  return x>9?'index':'hall';
}"""


def views(page, nav, edition, revision):
    poses, details = {}, {}
    for name, (x, z, tx, tz, cue) in CLOSE.items():
        camera = dict(id='vellum-camera', x=x, y=0, z=z, yaw=math.atan2(tx-x, tz-z),
                      crouching=name.endswith('-2x'), magnify=name.endswith('-2x'))
        poses[name] = dict(camera=camera, actors=[], timeMs=4500)
        details[name] = dict(site=cue)
    source = load(nav / f'{edition}-cinder-contact.json')
    assert source['world'] == 'cinder-library' and source['tickRate'] == 60
    assert source['mapRevision'] == revision
    for race in source['assignments']:
        seq = race['samples']
        if (seq[0]['cyan']['id'], seq[0]['amber']['id']) != ('c6', 'a8'):
            continue
        code = (race['cyanMark']+race['amberMark']).lower()
        frames = seq[:max(CONTACT[code])+1]
        assert all(f['tick'] == i for i, f in enumerate(frames))
        for side, other, ray in [('cyan', 'amber', 'cyanToAmber'), ('amber', 'cyan', 'amberToCyan')]:
            targets = [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(frames)]
            presented = page.evaluate(GAIT, targets)
            for tick, block in CONTACT[code].items():
                frame = frames[tick]
                camera, aim = actor(frame[side]), frame[ray]
                name = f"{code}-{camera['id']}-aim-{tick}"
                poses[name] = query({**camera, 'yaw': aim['aimYaw']}, presented[tick], tick)
                assert aim['pulseReaches'] == aim['torsoSight'] == (block is None)
                hit = [w['index'] for w in (aim['pulseHit'] or {}).get('faces', [])]
                assert hit == ([] if block is None else [block])
                details[name] = dict(tick=tick, assignment=code, seat=camera['id'], pair='c6a8',
                                     pulse=aim['pulseReaches'], sight=aim['torsoSight'], hit=hit)
    assert len(poses) == len(CLOSE) + 2 * sum(map(len, CONTACT.values()))
    return poses, details


def required(name, row):
    if 'site' in row:
        return [row['site']]
    if row['seat'] == 'a8':
        return ['caseEnds', 'fifthEast', 'index', 'hall', 'path']
    # C6 loses the long case's west end before passing it and then
    # looks entirely beyond the rail by the final opening.
    if row['tick'] <= 202:
        return ['fifthWest', 'caseRail', 'caseEnds']
    return ['fifthWest'] + (['caseRail'] if row['tick'] < 319 else [])


# Static artwork can span multiple meshes. A black pass and three binary
# colour channels label up to seven regions with the normal depth test active.
SETUP = """({poses,world,ids,prefix,labels,existing})=>{
  const {canvas,layout,scene}=view, gpu=view.depot, region=/* REGION */;
  canvas.style.cssText='width:1280px;height:720px;display:block';
  const added=scene.meshes.filter(m=>ids.includes(m.id));
  const counts=Object.fromEntries(labels.map(n=>[n,0]));
  const tags=new Map();
  for(const mesh of added){
    if(!mesh.decoration)throw Error('Expected decorative paint on '+mesh.id);
    tags.set(mesh,mesh.faces.map(f=>{
      if(!scene.materials[f.material] ||
         !(f.material.startsWith(prefix)||existing[mesh.id]?.includes(f.material)))
        throw Error('Unexpected paint '+f.material);
      const centre=a=>f.indices.reduce((t,i)=>t+mesh.vertices[i][a],0)/f.indices.length;
      const name=region(mesh.id,centre(0),centre(1),centre(2));
      if(!labels.includes(name))throw Error('Unknown region '+name);
      counts[name]++;
      return labels.indexOf(name)+1;
    }));
  }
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
      labels.forEach((label,k)=>{
        const rgb=[1,2,4].map(n=>tint==='tags'&&((k+1)&n)?'ff':'00').join('');
        materials['cueMask'+(k+1)]={color:'#'+rgb};
      });
      const meshes=scene.meshes.map(m=>!tags.has(m)?m:{...m,faces:m.faces.map((f,i)=>
        ({...f,material:'cueMask'+tags.get(m)[i]}))});
      next={...scene,materials,meshes};
    }
    view.depot=webgl?gpu:null;
    view.scene=next;
    view.software=null;
    view.environmentDetail=1;
    if(webgl){gpu.setScene(next,world);gpu.lastView=null;gpu.stillReady=false;}
  };
  const surfaces=added.flatMap(m=>m.faces);
  return {mesh:added[0]?.id,meshes:added.map(m=>m.id),decoration:added[0]?.decoration,
          materials:[...new Set(surfaces.map(f=>f.material))],faces:surfaces.length,counts,
          blocks:layout.blocks,surfaces:layout.walkSurfaces};
}"""

MEASURE = """({webgl,poses,labels})=>{
  const W=1280,H=720;
  function pixels(q){
    draw(q);
    return view.ctx.getImageData(0,0,W,H).data;
  }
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


def cue_gallery(before, after, nav, output, *, world, release, meshes, prefix, labels, region,
                cameras, requirements, existing=None):
    """Photograph a pair of publications using the same poses and compare painted regions."""
    assert 1 <= len(set(labels)) == len(labels) <= 7
    setup = SETUP.replace('/* REGION */', region)
    output.mkdir(exist_ok=True, parents=True)
    report = dict(issues=[], renders={}, photos=[], method=(
        'Matched 1280 × 720 arena renders at original 60 Hz positions and 20 Hz rival presentation, '
        'without first-person equipment. Shots labelled 2x use the game magnifier. '
        'Black and ID-colour passes identify marked pixels by fixture. Visible, distinct and strong '
        'require a natural RGB channel shift of at least 1, 32 and 72 before downsampling. '
        'Required cues must have at least 128 distinct pixels and 32 strong ones.'))
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        pages = [browser.new_page(viewport=dict(width=1280, height=720)) for _ in range(2)]
        for version, page, url in zip(('before', 'after'), pages, (before, after), strict=True):
            page.goto(url.rstrip('/') + '/health')
            revision = report[version] = page.evaluate(OPEN.replace('gyumri', world))
            poses, details = cameras(page, nav, version, revision)
            assert report.setdefault('poses', poses) == poses
            assert report.setdefault('details', details) == details
            report[version+'Art'] = page.evaluate(setup, dict(
                poses=poses, world=world, ids=meshes, prefix=prefix, labels=labels,
                existing=existing or {}))
        for key in ('blocks', 'surfaces'):
            assert report['beforeArt'][key] == report['afterArt'][key]
        assert not report['beforeArt']['meshes'] and set(report['afterArt']['meshes']) == set(meshes)
        assert all(report['afterArt']['counts'].values())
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
            scores = report['renders'][mode] = new.evaluate(MEASURE, dict(webgl=webgl, poses=poses, labels=labels))
            for key, shot in scores.items():
                shot['required'] = requirements(key, details[key])
                for item in shot['required']:
                    cue = shot['cues'][item]
                    if cue['distinct'] < 128 or cue['strong'] < 32:
                        report['issues'].append(f'{mode} {key} lost {item}')
            print(mode, len(scores), 'views', report['issues'], flush=True)
    write(output / f'{release}.json', report)
    assert len(report['photos']) == 2 * len(poses) and not report['issues'], report['issues']


def check(before, after, nav, output):
    cue_gallery(before, after, nav, output, world='cinder-library', release='vellum',
                meshes=['vellum-cues', 'vellum-path'], prefix='ve', labels=LABELS, region=REGION,
                cameras=views, requirements=required,
                existing={'vellum-path': ['clStone', 'clPlaster', 'clSage']})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Matching native contact records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
