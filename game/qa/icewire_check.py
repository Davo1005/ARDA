"""Inspect Icewire at the water's edge and on native C7/A8 cutoff frames."""
import argparse
import base64
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import write
from lampline_check import load
from seedwake_visibility import OPEN, race_cases

NATIVE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/seedwake'


def views(page, nav, prefix, revision):
    poses, details = {}, {}
    for side, s in [('west', -1), ('east', 1)]:
        # View both directions along each bank and sight the corners from
        # the street and from the apron. All positions stand on the ground.
        for name, x, z, tx, tz in [
            ('upstream', 6.25, -17.6, 4.5, -8),
            ('downstream', 6.35, -11.9, 4.5, -20),
            ('across', 9.95, -13.7, -4.5, -13.7),
            ('corner', 9.65, -20.22, 4.5, -20),
            ('apron', .75, -23, 4.5, -20),
        ]:
            key = f'{side}-{name}'
            pose = dict(id='canal-camera', x=s*x, y=0, z=z, yaw=math.atan2(s*(tx-x), tz-z))
            poses[key] = dict(camera=pose, actors=[], timeMs=4500)
            details[key] = dict(bank=side, view=name)
    # The stopped control remains blocked one tick longer than the runner.
    for group in ['contact', 'parked']:
        parked = group == 'parked'
        source = load(nav / f'{prefix}-rime-{group}.json')
        assert source['mapRevision'] == revision
        assert source['tickRate'] == 60 and source['world'] == 'stockholm'
        races = {(a['cyanMark']+a['amberMark']).lower(): a['samples'] for a in source['assignments']}
        inputs, labels = race_cases(page, source, parked)
        for assignment in ['ab', 'ba']:
            for seat in ['c7', 'a8']:
                for tick in range(320, 323 if parked else 322):
                    view = 'parked' if parked else 'aim'
                    ref = f'{assignment}/{seat}/{view}/{tick}'
                    key = ref.replace('/', '-')
                    poses[key] = inputs[ref]
                    frame = races[assignment][tick]
                    ray = frame['cyanToAmber' if seat == 'c7' else 'amberToCyan']
                    hit = ray['pulseHit']
                    if hit:
                        assert [face['index'] for face in hit['faces']] == [19]
                    details[key] = dict(**labels[ref], hit=[hit['x'], hit['z']] if hit else None)
                    assert labels[ref]['pulse'] == (hit is None) == (tick >= (322 if parked else 321))
                    assert labels[ref]['sight'] == labels[ref]['pulse']
    return poses, details


SETUP = """poses=>{
  const {canvas,layout,scene}=view;
  canvas.style.cssText='width:1280px;height:720px;display:block';
  const gpu=view.depot;
  const fixtures=scene.meshes.find(m=>m.id==='icewire-channel');
  const added=fixtures?.faces??[];
  if(fixtures && !fixtures.decoration)throw Error('Channel paint must stay off the walking surface');
  if(added.some(f=>!f.material.startsWith('iw')||!scene.materials[f.material]))
    throw Error('Unexpected Icewire surface');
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
      const colors={iwSeal:'#ff0000',iwCore:'#00ff00',iwIce:'#0000ff'};
      for(const {material:m} of added){
        const color=tint==='tags'?(colors[m]??'#ffffff'):'#000000';
        materials[m]={...materials[m],color};
      }
      next={...scene,materials};
    }
    view.depot=webgl?gpu:null;
    view.scene=next;
    view.software=null;
    view.environmentDetail=1;
    if(webgl){gpu.setScene(next,'stockholm');gpu.lastView=null;gpu.stillReady=false;}
  };
  return {mesh:fixtures?.id,decoration:fixtures?.decoration,
          materials:[...new Set(added.map(f=>f.material))],faces:added.length,
          block:layout.blocks[19],cameras:Object.keys(poses).length};
}"""

# Compare uncompressed photographs at native resolution. Render the same
# camera twice more with dark and tagged cue paint, retaining normal occlusion.
PAIR = """async ({key,q,prior,title})=>{
  const img=new Image();img.src=prior;await img.decode();
  const c=document.createElement('canvas');c.width=1280;c.height=720;
  const ctx=c.getContext('2d',{willReadFrequently:true});
  const rgb=image=>{ctx.drawImage(image,0,0);return ctx.getImageData(0,0,1280,720).data;};
  draw(q);
  const old=rgb(img),now=rgb(view.canvas),shift=new Uint8Array(1280*720);
  let changed=0;
  for(let j=0,i=0;j<old.length;j+=4,i++){
    const d=Math.max(Math.abs(old[j]-now[j]),Math.abs(old[j+1]-now[j+1]),Math.abs(old[j+2]-now[j+2]));
    if(d>=32)changed++;
    shift[i]=d;
  }
  window.deltas??={};
  deltas[key]={changed,shift};
  if(!title)return;
  const gallery=document.createElement('canvas');gallery.width=1282;gallery.height=400;
  const pen=gallery.getContext('2d');
  pen.imageSmoothingQuality='high';
  pen.fillStyle='#101c23';pen.fillRect(0,0,1282,400);
  for(const [i,image] of [img,view.canvas].entries()){
    const x=i*642;
    pen.drawImage(image,x,40,640,360);
    pen.font='600 17px system-ui';pen.fillStyle=i?'#91ffd6':'#ccdadf';
    pen.fillText(i?'AFTER':'BEFORE',x+16,27);
    pen.fillStyle='#f6f9fa';pen.fillText(title,x+111,27);
  }
  return gallery.toDataURL('image/jpeg',.81).split(',')[1];
}"""

MEASURE = """({webgl,poses})=>{
  const W=1280,H=720;
  const pixels=q=>{draw(q);return view.ctx.getImageData(0,0,W,H).data};
  const scores={};
  setPass(webgl,'black');
  for(const [key,q] of Object.entries(poses)){
    deltas[key].dark=pixels(q);
  }
  setPass(webgl,'tags');
  for(const [key,q] of Object.entries(poses)){
    const light=pixels(q),{dark,shift,changed}=deltas[key];
    let marked=0,distinct=0,strong=0,x0=W,x1=-1,y0=H,y1=-1,nearAim=0;
    const columns=new Uint8Array(W),rows=new Uint8Array(H);
    let orange=0,gold=0,shackle=0;
    for(let i=0;i<W*H;i++){
      const j=i*4;
      const code=(light[j]-dark[j]>48?1:0)|(light[j+1]-dark[j+1]>48?2:0)|(light[j+2]-dark[j+2]>48?4:0);
      if(!code)continue;
      marked++;
      if(shift[i]<32)continue;
      distinct++;
      if(code===1)orange++;
      if(code===2)gold++;
      if(code===4)shackle++;
      if(shift[i]>=72)strong++;
      const x=i%W,y=Math.floor(i/W);
      if(Math.abs(x-W/2)<160)nearAim++;
      x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y);
      columns[x]=1;rows[y]=1;
    }
    const count=xs=>xs.reduce((a,b)=>a+b,0);
    scores[key]={changed,marked,distinct,strong,orange,gold,shackle,nearAim,
                 columns:count(columns),rows:count(rows),box:distinct?[x0,y0,x1+1,y1+1]:null};
  }
  window.deltas={};
  return scores;
}"""


def validate(key, hit):
    # Require a visible run of both paints in addition to the dark backing.
    # Score the long axis because A8 sees the paired rail paint nearly
    # vertically along the ramp. Other views also reveal a lock.
    return (hit['distinct'] >= 1800 and hit['strong'] >= 1500 and max(hit['columns'], hit['rows']) >= 64
            and hit['orange'] >= 512 and hit['gold'] >= 64 and hit['nearAim'] >= 1024
            and ('-a8-' in key or hit['shackle'] >= 12))


def check(before, after, output, nav, prefix):
    output.mkdir(exist_ok=True, parents=True)
    report = dict(issues=[], renders={}, photos=[], method=(
        '1280 × 720 unscoped arena frames without the local equipment overlay, '
        'paired at identical clocks and camera poses. '
        'Rivals use the published interpolation and 20 Hz observations of 60 Hz native positions. '
        'Only pixels responding to black and colour-coded Icewire paint count as marked. '
        'Distinct and strong require a natural before/after RGB channel shift of at least 32 and 72. '
        'Near aim counts distinct pixels within 160 horizontal pixels of the sightline. '
        'A8 faces the rail edge-on and sees paired paint instead of a full padlock. '
        'Gallery images are scaled after measurement.'))
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        pages = [browser.new_page(viewport=dict(width=1280, height=720)) for _ in range(2)]
        for version, page, url in zip(('before', 'after'), pages, (before, after), strict=True):
            page.goto(url.rstrip('/') + '/health')
            report[version] = page.evaluate(OPEN.replace('gyumri', 'stockholm'))
            source = version if prefix == 'both' else prefix
            revision = report[version] if prefix == 'both' else report['before']
            poses, details = views(page, nav, source, revision)
            assert report.setdefault('poses', poses) == poses
            assert report.setdefault('details', details) == details
            report[version+'Art'] = page.evaluate(SETUP, poses)
        assert report['beforeArt']['block'] == report['afterArt']['block']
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
                if photo:
                    filename = f'{mode.lower()}-{key}.jpg'
                    (output/filename).write_bytes(base64.b64decode(photo))
                    report['photos'].append(filename)
            scores = report['renders'][mode] = new.evaluate(MEASURE, dict(webgl=webgl, poses=poses))
            for key, hit in scores.items():
                if not validate(key, hit):
                    report['issues'].append(f'{mode} {key} faint or missing')
            print(mode, len(scores), 'views', report['issues'], flush=True)
    write(output/'icewire.json', report)
    assert not report['issues'], report['issues']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, default=NATIVE)
    parser.add_argument('--prefix', choices=('before', 'after', 'both'), default='after',
                        help='Replay a frozen Seedwake baseline or supply matching before/after native ledgers with both.')
    args = parser.parse_args()
    check(args.before, args.after, args.output, args.nav, args.prefix)
