"""Kitewire. Native samples, paired frames and nearest-neighbour crops of the five stamps."""
import argparse
import base64
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import write
from lampline_check import OPEN
from waypost_check import views

# Use output pixels. The software renderer caps its internal surface at 640,
# and smoothing is only meaningful for WebGL at phone resolution.
MODES = {
    'webgl-1280': [1280, 720, True, False],
    'webgl-640': [640, 360, True, False],
    'canvas-640': [640, 360, False, False],
    'webgl-360': [360, 204, True, False],
    'webgl-360-smooth': [360, 204, True, True],
    'canvas-360': [360, 204, False, False],
}
POSTS = {'post-north': 30, 'post-south': 30, 'post-exit': 28, 'post-inside': 28,
         'post-west': 29, 'post-bare': 29}


def cameras(page, nav, edition, revision):
    positions, details = views(page, nav, edition, revision)
    for name, (x, z, yaw) in {'post-inside': (-.125, 23.99, 0), 'post-bare': (3.38, -27.625, -math.pi/2)}.items():
        positions[name] = dict(camera=dict(id=name, x=x, y=0, z=z, yaw=yaw, crouching=True),
                               actors=[], timeMs=4500)
        details[name] = dict(site='outerPosts')
    result = {}
    for name, pose in positions.items():
        row = details[name]
        if name in POSTS:
            posts = [POSTS[name]]
        elif row.get('pair') == 'c8a8':
            posts = [30, 28] if row['seat'] == 'a8' else [30]
        else:
            continue
        result[name] = dict(pose, posts=posts, detail=row)
    assert len(result) == 18
    return result


# Hole IDs come from actual rendered faces rather than reprojected circles.
# A second pass swaps black for red/green, preserving occlusion, depth and
# any averaging by the game's phone path. All colour scores use the real pass.
INSTALL = """poses=>{
  const {scene,depot,layout,canvas,ctx}=view;
  const m=scene.meshes.find(m=>m.id==='waypost-cues');
  const stamps=[], holes={};
  for(const [i,f] of m.faces.entries()){
    const verts=f.indices.map(i=>m.vertices[i]);
    const centre=j=>verts.reduce((s,p)=>s+p[j],0)/verts.length;
    const x=centre(0),y=centre(1),z=centre(2);
    if(y<1.25 || y>1.64)continue;
    const n=Math.abs(x-.9)<.25 && Math.abs(z+6)<.401?30:
       Math.abs(x+.375)<.415 && Math.abs(z+27.625)<.21?29:
       Math.abs(x+.125)<.21 && Math.abs(z-27.75)<.415?28:0;
    if(!n)continue;
    const b=layout.blocks[n];
    const axis=n===29?0:2,across=2-axis;
    const base=axis?b.z:b.x, offset=axis?b.x:b.z;
    const side=Math.sign(verts[0][axis]-base);
    const depth=.4925*Math.max(b.w,b.d);
    const label=n+'-'+(side>0?'plus':'minus');
    if(n===29 && side>0)throw Error('Return post printed on bare face');
    for(const v of verts){
      const d=side*(v[axis]-base)-depth;
      if(d<.0014-1e-7 || d>.0042+1e-7 || Math.abs(v[across]-offset)>.20601 ||
        Math.abs(v[1]-1.447)>.19251)throw Error('Stamp crossed its original envelope '+label);
    }
    stamps.push(i);
    if(f.material==='wpInk' && verts.length>4 && Math.abs(y-1.447)<.001)
      holes[i]={label,code:n===30 && x>.9?1:0};
  }
  for(const [k,q] of Object.entries(poses)){
    const c=q.camera;
    if(!q.actors.length && layout.blocks.some(b=>Math.abs(c.x-b.x)<b.w*.5+.45 && Math.abs(c.z-b.z)<b.d*.5+.45))
      throw Error('Obstructed close-up '+k);
  }
  function proof(tint){
    const materials={...scene.materials,probe0:{color:tint?'#ff0000':'#000000'},
      probe1:{color:tint?'#00ff00':'#000000'}};
    const faces=m.faces.map((f,i)=>holes[i]?{...f,material:'probe'+holes[i].code}:f);
    return {...scene,materials,meshes:scene.meshes.map(k=>k===m?{...k,faces}:k)};
  }
  const passes=[scene,proof(false),proof(true)];
  const draw=q=>{
    const c=q.camera;
    depot.lastView=null;
    view.render(c,q.actors,c.yaw,q.timeMs,false);
    if(view.depot && depot.gl.getError())throw Error('WebGL error');
    return ctx.getImageData(0,0,canvas.width,canvas.height).data;
  };
  window.measure=([w,h,gpu,smooth])=>{
    const shots={},base={},black={};
    window.framesForProof={};
    canvas.style.cssText='width:'+w+'px;height:'+h+'px';
    view.depot=gpu?depot:null;
    view.smoothSmallScreens=smooth;
    for(const [index,next] of passes.entries()){
      view.scene=next;
      view.software=null;
      if(gpu){depot.setScene(next,'opal-viaduct');depot.stillReady=false;}
      for(const [key,q] of Object.entries(poses)){
        const pixels=draw(q);
        if(canvas.width!==w || canvas.height!==h || (gpu && view.software))
          throw Error('Unexpected renderer or frame size');
        if(index===0){
          const copy=document.createElement('canvas');
          copy.width=w;copy.height=h;copy.getContext('2d').drawImage(canvas,0,0);
          framesForProof[key]=copy;base[key]=pixels;continue;
        }
        if(index===1){black[key]=pixels;continue}
        const c=q.camera,co=Math.cos(c.yaw),si=Math.sin(c.yaw);
        const raw=base[key],off=black[key],eye=boardingEyeHeight(c);
        const rows=shots[key]={};
        for(const post of q.posts){
          const b=layout.blocks[post],ax=post===29;
          const end=.4925*Math.max(b.w,b.d)+.0042;
          const dx=b.x-c.x+(ax?Math.sign(c.x-b.x)*end:0);
          const dz=b.z-c.z+(ax?0:Math.sign(c.z-b.z)*end);
          const distance=dx*si+dz*co,scale=Math.min(w*.77,h*1.25)/distance;
          const cx=w*.5+scale*(dx*co-dz*si),cy=h*.5-scale*(1.447-eye);
          const width=.412*scale;
          const at=(x,y)=>4*(Math.floor(x)+w*Math.floor(y));
          const luma=i=>(54*raw[i]+183*raw[i+1]+19*raw[i+2])/256;
          const support=[0,0],red=[],blue=[];
          let split=0,lines=0,best=-255;
          for(let y=Math.floor(cy-.193*scale);y<cy+.193*scale;y++){
            // Use the same sample columns on both builds. Ignore rows through
            // either hole, so the holes themselves cannot imitate the divider.
            const v=Math.abs((y+.5-cy)/scale);
            if(post===30 && v>.065 && v<.172){
              const left=luma(at(cx-.117*scale,y)),right=luma(at(cx+.117*scale,y));
              const depth=Math.min(left,right)-luma(at(cx,y));
              lines++;
              if(depth>=32)split++;
              best=Math.max(best,depth);
            }
            for(let x=Math.floor(cx-width*.5);x<cx+width*.5;x++){
              if(x<0||y<0||x>=w||y>=h)throw Error('Crop escaped '+key);
              const i=at(x,y);
              for(const k of [0,1])if(pixels[i+k]-off[i+k]>=64)support[k]++;
              if(Math.abs(x+.5-cx)<=width*.44 && v<.173){
                red.push(raw[i]);blue.push(raw[i+2]);
              }
            }
          }
          const sum=a=>a.reduce((s,v)=>s+v,0);
          const chroma=(sum(red)-sum(blue))/(sum(red)+sum(blue)||1);
          const round=n=>Math.round(n*10000)/10000;
          rows[post]={cx:round(cx),cy:round(cy),width:round(width),range:round(Math.hypot(dx,dz)),
             punchPixels:support,chroma:round(chroma),lines,split,best:lines?round(best):null};
        }
        delete base[key];delete black[key];
      }
    }
    return shots;
  };
  const counts={};
  for(const {label} of Object.values(holes))counts[label]=(counts[label]??0)+1;
  return {stampFaces:stamps.length,counts};
}"""


COMPARE = """async ({prior,key,title,windows})=>{
  const before=new Image();before.src=prior;await before.decode();
  const after=framesForProof[key];
  function pair(box,tag){
    const c=document.createElement('canvas');c.width=1282;c.height=400;
    const ctx=c.getContext('2d');
    ctx.fillStyle='#101c23';ctx.fillRect(0,0,1282,400);
    ctx.imageSmoothingEnabled=!box;
    for(const [i,image] of [before,after].entries()){
      const x=i*642;
      if(box){
        const {cx,cy,width}=box;
        const scale=Math.max(1,Math.floor(360/Math.max(10,width*1.35)));
        const w=Math.floor(640/scale),h=Math.floor(360/scale);
        const left=Math.max(0,Math.min(Math.round(cx-.5*w),image.width-w));
        const top=Math.max(0,Math.min(Math.round(cy-.5*h),image.height-h));
        const dx=x+Math.floor((640-scale*w)/2),dy=40+Math.floor((360-scale*h)/2);
        ctx.drawImage(image,left,top,w,h,dx,dy,w*scale,h*scale);
      }else ctx.drawImage(image,x,40,640,360);
      ctx.fillStyle=i?'#91ffd6':'#ccdadf';ctx.font='600 16px system-ui';
      ctx.fillText(i?'AFTER':'BEFORE',x+16,26);
      ctx.fillStyle='#f6f9fa';ctx.fillText(title+tag,x+100,26);
    }
    return c.toDataURL('image/jpeg',.96).split(',')[1];
  }
  const photos={'':pair(null,'')};
  for(const [post,row] of Object.entries(windows))
    photos['crop-'+post+'-']=pair(row,' · POST '+post+' · '+row.width.toFixed(1)+' PX');
  return photos;
}"""


def summary(rows):
    out = {}
    for seat in ('a8', 'c8'):
        subset = [r for k, r in rows.items() if f'-{seat}-aim-' in k]
        signs = [r['30'] for r in subset]
        stats = dict(shots=len(signs), split=sum(s['split'] > 0 for s in signs),
                     both=sum(min(s['punchPixels']) > 0 for s in signs),
                     minPixels=min(min(s['punchPixels']) for s in signs),
                     minWidth=min(s['width'] for s in signs),
                     minRange=min(s['range'] for s in signs), maxRange=max(s['range'] for s in signs))
        if seat == 'a8':
            stats['opposite'] = sum(r['30']['chroma'] > .1 and r['28']['chroma'] < -.1 for r in subset)
        out[seat] = stats
    return out


def check(before, after, nav, output):
    output.mkdir(exist_ok=True, parents=True)
    report = dict(modes=MODES, renders={}, summary={}, photos=[], crops=[])
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        old, new = [browser.new_page(viewport=dict(width=1280, height=720)) for _ in range(2)]
        for name, page, url in [('before', old, before), ('after', new, after)]:
            page.goto(url.rstrip('/')+'/health')
            revision = page.evaluate(OPEN.replace('gyumri', 'opal-viaduct'))
            report[name] = revision
            poses = cameras(page, nav, name, revision)
            assert report.setdefault('poses', poses) == poses
            art = report[name+'Art'] = page.evaluate(INSTALL, poses)
            assert art['counts'] == {'28-minus': 1, '28-plus': 1, '29-minus': 1, '30-minus': 2, '30-plus': 2}
        for label, mode in MODES.items():
            rows = report['renders'][label] = {}
            for name, page in [('before', old), ('after', new)]:
                rows[name] = page.evaluate('settings=>measure(settings)', mode)
            stats = report['summary'][label] = {side: summary(values) for side, values in rows.items()}
            for key, value in rows['after'].items():
                prior = old.evaluate('name=>framesForProof[name].toDataURL()', key)
                title = label.upper()+' · '+key.upper().replace('-', ' ')
                files = new.evaluate(COMPARE, dict(prior=prior, key=key, title=title, windows=value))
                for prefix, pixels in files.items():
                    filename = f'{prefix}{label}-{key}.jpg'
                    (output / filename).write_bytes(base64.b64decode(pixels))
                    report['crops' if prefix else 'photos'].append(filename)
                if key in POSTS:
                    near = value[str(POSTS[key])]
                    ids = near['punchPixels']
                    expected = 0 if key == 'post-bare' else (2 if POSTS[key] == 30 else 1)
                    assert sum(n > 20 for n in ids) == expected, (key, label, near)
            assert stats['after']['a8']['opposite'] == 6, stats
            assert stats['after']['c8']['split'] == 6, stats
            if mode[0] >= 640:
                assert stats['after']['a8']['both'] == 6
            if mode[0] == 1280:
                assert stats['after']['a8']['split'] == 6
            print(label, 'A8 and C8 split views before/after',
                  [(s['a8']['split'], s['c8']['split']) for s in stats.values()], flush=True)
    report['method'] = (
        'Native output samples before JPG. 60 Hz poses, 20 Hz rival presentation. '
        'Each post crop repeats native pixels at integer zoom. Widths are projected metres times focal/depth. '
        'Punch support counts pixels with delta >=64 in the matching channel between black and red/green '
        'ID passes applied only to the holes. Support alone does not prove independent recognition. '
        'Split requires one sampled row outside both holes (0.065 to 0.172 m from centre) with both '
        'columns at ±0.117 m at least 32 luma steps brighter than the centre. Lines counts sampled rows. '
        'Chroma is sum(R-B)/sum(R+B) inside the print. Opposite requires +0.10 on 30 and -0.10 on 28. '
        'Count both assignments. At 360 pixels the 37 m sign is too small for reliable hole counting.')
    write(output / 'marks.json', report)
    assert len(report['photos']) == 108 and len(report['crops']) == 144


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True)
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
