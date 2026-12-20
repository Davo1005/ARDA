"""Rivetline. Paired cabinet, van, and native sight-line photographs at two render resolutions."""
import argparse
import base64
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import write
from lampline_check import GAIT, OPEN, actor, load, query


DIRECT = {
    # Seat, target and expected block. The far ends of 25 and 26 are
    # visible obliquely from the arch openings, not inside the narrow slot.
    'crate-south': (8, -12.99, 8, -10.875, 27),
    'crate-north': (8, -8.01, 8, -10.125, 27),
    'crate-ne': (10.42, -8.42, 8.64, -10.125, 27),
    'crate-se': (10.42, -12.58, 8.64, -10.875, 27),
    'crate-street': (10.75, -17.85, 8, -10.5, 27),
    'crate-approach': (11.18, -2.13, 8, -10.5, 27),
    'transit-north': (-8.99, -10.61, -8.99, -12.4, 23),
    'transit-south': (-8.99, -15.39, -8.99, -13.6, 23),
    'lane-west': (-13.6, -18.6, -9.5, -13, 23),
    'gate-in': (-2.22, -17.77, -2.22, -15.59, 25),
    'gate-out': (-.55, -14.32, -2.1, -14.91, 25),
    'gate-street': (-1.91, -21.43, -3.46, -15.25, 25),
    'lockers-in': (-.27, 14.56, -1.78, 15.535, 26),
    'lockers-out': (-1.88, 18.42, -1.88, 16.215, 26),
    'lockers-wide': (-4, 20.82, -4, 15.875, 26),
    'outer-east': (1.48, 26.05, .2, 27.34, 28),
    'outer-west': (-1.98, 27.75, -.45, 27.75, 28),
    'outer-north': (-.125, 31.51, -.125, 27.75, 28),
    'twin-east': (2.37, -4.22, 1.15, -5.6, 30),
    'twin-west': (-.57, -7.78, .65, -6.4, 30),
    'twin-south': (.9, -9.76, .9, -6, 30),
    'bare-east': (3.38, -27.625, -.375, -27.625, 29)
}


def direct():
    poses, details = {}, {}
    for name, (x, z, tx, tz, index) in DIRECT.items():
        camera = dict(id=name, x=x, z=z, y=0, yaw=math.atan2(tx-x, tz-z), crouching=False)
        poses[name] = dict(camera=camera, actors=[], timeMs=4500)
        details[name] = dict(site=index, target=[tx, tz])
    return poses, details


# Both players observe the exact same native moment. Control frames either
# bracket the transition or revisit an earlier punched sign.
TICKS = {
    'ba-c3a6': {235: 27, 236: 27},
    'ab-c6a1': {548: 27, 549: 27},
    'ba-c6a1': {549: 27},
    'ab-c4a8': {403: 27, 404: 27, 405: 27},
    'ab-c1a1': {365: 27},
    'ab-c6a7': {6: 23, 25: 23, 388: 26, 389: 26, 390: 30},
    'ab-c6a8': {177: 25, 180: 25},
    'ab-c8a8': {8: 28, 44: 30},
    'ab-c1a3': {236: 30},
    'ab-c8a1': {46: 30},
}


def views(page, nav, edition, revision):
    poses, details = direct()
    source = load(nav / f'{edition}-opal-edges.json')
    assert source['mapRevision'] == revision and source['tickRate'] == 60
    for race in source['assignments']:
        frames = race['samples']
        pair = frames[0]['cyan']['id'] + frames[0]['amber']['id']
        marks = (race['cyanMark'] + race['amberMark']).lower()
        name = f'{marks}-{pair}'
        if name not in TICKS:
            continue
        ticks = TICKS[name]
        seq = frames[:max(ticks)+1]
        assert all(f['tick'] == t for t, f in enumerate(seq))
        for side, other, ray in [('cyan', 'amber', 'cyanToAmber'), ('amber', 'cyan', 'amberToCyan')]:
            presented = page.evaluate(GAIT, [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(seq)])
            for tick, site in ticks.items():
                camera, aim = actor(seq[tick][side]), seq[tick][ray]
                key = f"{name}-{camera['id']}-aim-{tick}"
                assert key not in poses
                poses[key] = query({**camera, 'yaw': aim['aimYaw']}, presented[tick], tick)
                hit = aim['pulseHit']
                indices = [face['index'] for face in hit['faces']] if hit else []
                assert (not indices) == aim['pulseReaches'] == aim['torsoSight']
                assert not hit or indices == [site], (key, indices)
                details[key] = dict(tick=tick, assignment=marks, seat=camera['id'], pair=pair, site=site,
                                    pulse=aim['pulseReaches'], sight=aim['torsoSight'], hit=indices,
                                    distance=hit['distance'] if hit else None,
                                    target=[hit[v] for v in 'xyz'] if hit else None)
    assert len(poses) == 62
    return poses, details


INSTALL = """({w,h,gpu,poses})=>{
  const {depot,ctx,scene,canvas,layout}=view;
  const sites=[23,25,26,27,28,30], counts={};
  const trim=scene.meshes.find(m=>m.id==='rivetline-trim');
  if(trim && !trim.decoration)throw Error('Trim must be decorative');
  if(trim?.faces.some(f=>/^trim[1-6]$/.test(f.material)))throw Error('Unrestored mask pass');
  canvas.style.cssText='width:'+w+'px;height:'+h+'px';
  view.depot=gpu?depot:null;
  view.software=null;
  view.smoothSmallScreens=false;
  for(const [key,{camera:c,actors}] of Object.entries(poses))
    if(!actors.length && layout.blocks.some(b=>Math.abs(c.x-b.x)<b.w/2+.45 && Math.abs(c.z-b.z)<b.d/2+.45))
      throw Error('Blocked camera '+key);
  const codes=trim?.faces.map(f=>{
    const index=sites.find(i=>{
      const b=layout.blocks[i];
      return f.indices.every(j=>{
        const [x,y,z]=trim.vertices[j];
        return Math.abs(x-b.x)<=b.w/2+1e-7 && Math.abs(z-b.z)<=b.d/2+1e-7 && y>=0 && y<=b.h;
      });
    });
    if(!index)throw Error('Outside cover '+f.material);
    counts[index]=(counts[index]??0)+1;
    return sites.indexOf(index)+1;
  });
  const sample=scene.viewFaces(poses['crate-south'].camera,1.33,
    {active:false,player:poses['crate-south'].camera,canvas});
  const lights={};
  for(const f of sample)if(f.rivet){
    if(!sites.includes(f.rivet) || !(f.opacity>0 && f.opacity<1))throw Error('Unexpected light');
    lights[f.rivet]=(lights[f.rivet]??0)+1;
  }
  window.pass=tint=>{
    let world=scene;
    if(tint){
      const rgb=i=>[1,2,4].map(k=>tint==='id'&&(k&i)?255:0);
      const materials={...scene.materials};
      for(let i=1;i<=sites.length;i++)
        materials['trim'+i]={color:'#'+rgb(i).map(v=>v?'ff':'00').join('')};
      const faces=trim.faces.map((f,i)=>({...f,material:'trim'+codes[i]}));
      const meshPass=tint==='off'?scene:{...scene,materials,meshes:scene.meshes.map(m=>m===trim?{...m,faces}:m)};
      world={...meshPass,viewFaces(...args){
        const list=scene.viewFaces(...args);
        if(tint==='off')return list.filter(f=>!f.rivet);
        return list.map(f=>f.rivet?{...f,color:rgb(sites.indexOf(f.rivet)+1)}:f);
      }};
    }
    view.scene=world;
    view.software=null;
    if(gpu){depot.setScene(world,'opal-viaduct');depot.stillReady=false;}
  };
  window.draw=key=>{
    const {camera,actors,timeMs}=poses[key];
    depot.lastView=null;
    view.render(camera,actors,camera.yaw,timeMs,false);
    if(canvas.width!==w || canvas.height!==h || (gpu && (depot.gl.getError() || view.software)))
      throw Error('Unstable renderer or game resolution');
  };
  window.sites=sites;
  window.changes={};
  pass();
  return {counts,lights,blocks:layout.blocks,surfaces:layout.walkSurfaces??[]};
}"""


PAIR = """async ({key,title,prior,focus})=>{
  draw(key);
  const img=new Image();
  img.src=prior;
  await img.decode();
  const {canvas}=view,w=canvas.width,h=canvas.height;
  const c=document.createElement('canvas');c.width=w;c.height=h;
  const g=c.getContext('2d',{willReadFrequently:true});
  const rgb=f=>{g.drawImage(f,0,0);return g.getImageData(0,0,w,h).data};
  const before=rgb(img),after=rgb(canvas);
  const index=[],delta=[];
  for(let i=0;i<after.length;i+=4){
    const diff=Math.max(Math.abs(after[i]-before[i]),Math.abs(after[i+1]-before[i+1]),
                        Math.abs(after[i+2]-before[i+2]));
    if(diff){index.push(i>>2);delta.push(diff);}
  }
  changes[key]={index,delta,focus,seen:index.map(i=>[after[4*i],after[4*i+1],after[4*i+2]])};
  function pair(crop){
    const card=document.createElement('canvas');card.width=1282;card.height=400;
    const g=card.getContext('2d');g.fillStyle='#101c23';g.fillRect(0,0,1282,400);
    g.imageSmoothingEnabled=!crop;
    for(const [i,f] of [img,canvas].entries()){
      const x=i*642;
      if(crop){
        const top=Math.min(h*3/4,Math.max(0,Math.round(focus-h/8)));
        g.drawImage(f,3*w/8,top,w/4,h/4,x,40,640,360);
      }else g.drawImage(f,x,40,640,360);
      g.fillStyle=i?'#91ffd6':'#ccdadf';g.font='600 16px system-ui';
      g.fillText(i?'AFTER':'BEFORE',x+16,26);
      g.fillStyle='#f6f9fa';g.fillText(title+(crop?' · 4× crop':''),x+109,26);
    }
    return card.toDataURL('image/jpeg',.95).split(',')[1];
  }
  return {frame:pair(false),crop:focus!==null?pair(true):null};
}"""

# Keep changed pixels only. Black and ID passes classify which particular
# block a visible difference belongs to. No annotations enter these passes.
MEASURE = """details=>{
  const {ctx,canvas}=view,w=canvas.width,h=canvas.height;
  const pixels=k=>{draw(k);return ctx.getImageData(0,0,w,h).data};
  pass('off');
  for(const [k,row] of Object.entries(changes)){
    const p=pixels(k);
    row.light=row.index.map((i,j)=>Math.max(...row.seen[j].map((v,n)=>Math.abs(v-p[4*i+n]))));
    delete row.seen;
  }
  pass('black');
  for(const [k,row] of Object.entries(changes)){
    const p=pixels(k);
    row.base=row.index.map(i=>[p[4*i],p[4*i+1],p[4*i+2]]);
  }
  pass('id');
  const result={};
  for(const [key,{index,delta,base,focus,light}] of Object.entries(changes)){
    const target=details[key].site,p=pixels(key);
    const support=new Uint16Array(w*h),rays=new Uint16Array(w*h);
    const row={changed:index.length,marked:0,visible:0,distinct:0,strong:0,square:0,lit:0,bright:0,lightSquare:0};
    let nearest=Infinity,nearestLight=Infinity;
    for(let i=0;i<index.length;i++){
      const at=index[i],a=4*at;
      const code=(p[a]-base[i][0]>48?1:0)+(p[a+1]-base[i][1]>48?2:0)+(p[a+2]-base[i][2]>48?4:0);
      if(!code)continue;
      row.marked++;
      if(sites[code-1]!==target)continue;
      row.visible++;
      if(light[i])row.lit++;
      const x=at%w,y=Math.floor(at/w);
      if(light[i]>=32){
        row.bright++;
        const side=(x&&y?Math.min(rays[at-1],rays[at-w],rays[at-w-1]):0)+1;
        rays[at]=side;
        row.lightSquare=Math.max(row.lightSquare,side);
        if(details[key].target && focus!==null)
          nearestLight=Math.min(nearestLight,Math.hypot(x+.5-w/2,y+.5-focus));
      }
      if(delta[i]>=72)row.strong++;
      if(delta[i]>=32){
        row.distinct++;
        if(details[key].target && focus!==null)
          nearest=Math.min(nearest,Math.hypot(x+.5-w/2,y+.5-focus));
        const side=(x&&y?Math.min(support[at-1],support[at-w],support[at-w-1]):0)+1;
        support[at]=side;
        row.square=Math.max(row.square,side);
      }
    }
    row.nearest=Number.isFinite(nearest)?Math.round(nearest*100)/100:null;
    row.nearestLight=Number.isFinite(nearestLight)?Math.round(nearestLight*100)/100:null;
    row.quality=row.square>=3?'patch':row.distinct?'thin':row.visible?'trace':'none';
    result[key]=row;
  }
  window.changes={};
  // The next renderer starts from the authored scene, never the last ID pass.
  pass();
  return result;
}"""


def capture(old, new, mode, report, output):
    poses, details = report['poses'], report['details']
    width, height = (1280, 720) if mode == 'WebGL' else (640, 360)
    config = dict(w=width, h=height, gpu=mode == 'WebGL', poses=poses)
    for label, page in [('beforeArt', old), ('afterArt', new)]:
        data = page.evaluate(INSTALL, config)
        assert report.setdefault(label, data) == data
    assert not report['beforeArt']['counts'] and len(report['afterArt']['counts']) == 6
    assert not report['beforeArt']['lights'] and len(report['afterArt']['lights']) == 6
    for field in ('blocks', 'surfaces'):
        assert report['beforeArt'][field] == report['afterArt'][field]
    for key, row in details.items():
        title = f'{mode} · {key.upper().replace("-", " ")}'
        focus = None
        if 'tick' in row:
            title += f" · #{row['site']}" if row['hit'] else ' · clear'
            focus = height/2
            # Preserve the horizontal game camera. Centre just the crop at
            # the native shot contact, which is below the standing eye.
            if row['hit']:
                camera = poses[key]['camera']
                focus += 1.25*height*(camera['y']+1.33-row['target'][1])/row['distance']
        prior = old.evaluate('key=>{draw(key);return view.canvas.toDataURL()}', key)
        pair = new.evaluate(PAIR, dict(prior=prior, key=key, title=title, focus=focus))
        for kind, name in [('frame', 'photos'), ('crop', 'crops')]:
            if pair[kind]:
                file = ('crop-' if kind == 'crop' else '') + mode.lower() + '-' + key + '.jpg'
                (output / file).write_bytes(base64.b64decode(pair[kind]))
                report[name].append(file)
    frames = report['renders'][mode] = new.evaluate(MEASURE, details)
    for key in DIRECT:
        row = frames[key]
        if key in ('bare-east', 'outer-west'):
            assert not row['changed'], row
        elif row['square'] < 3:
            report['issues'].append(f'{mode} {key} trim not clear')
    print(mode, len(frames), 'frames', report['issues'], flush=True)


def check(before, after, nav, output):
    output.mkdir(parents=True, exist_ok=True)
    report = dict(renders={}, photos=[], crops=[], issues=[])
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        old, new = [browser.new_page(viewport=dict(width=1280, height=720)) for _ in range(2)]
        for name, page, url in [('before', old, before), ('after', new, after)]:
            page.goto(url.rstrip('/')+'/health')
            # Keep Chrome on the same canvas backend across the two sessions.
            setup = OPEN.replace('gyumri', 'opal-viaduct').replace(
                'window.view=', "c.getContext('2d',{willReadFrequently:true});window.view=")
            revision = report[name] = page.evaluate(setup)
            poses, details = views(page, nav, name, revision)
            assert report.setdefault('poses', poses) == poses
            assert report.setdefault('details', details) == details
        for mode in ('WebGL', 'Canvas'):
            capture(old, new, mode, report, output)
    report['method'] = (
        'WebGL 1280 × 720 and Canvas 640 × 360 at native output before JPG. '
        'Matched 60 Hz camera positions with 20 Hz rival presentation, 4× crops around the projected first impact. '
        'Changed counts any shift. Marked counts changes touching any trim. Visible, distinct and strong count '
        'target trim shifts of at least 1, 32 and 72 in any RGB channel. Square gives the largest solid square '
        'of distinct pixels. Lit and bright count visible target pixels changed by suppressing only survey '
        'lights at thresholds 1 and 32. LightSquare and nearestLight measure the bright subset. '
        'A patch has at least 3 × 3, thin has distinct pixels, trace only weaker pixels. '
        'Nearest gives distance in screen pixels from the projected contact to a distinct pixel on that block, '
        'when both exist. These are image measurements, independent of server collision and player perception.')
    write(output / 'rivetline.json', report)
    assert len(report['photos']) == 124 and len(report['crops']) == 80
    assert not report['issues'], report['issues']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True)
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
