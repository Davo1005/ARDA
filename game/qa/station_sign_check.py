"""Compare the two Rosevault station nameboards from fixed, walkable player poses."""
import argparse
import base64
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, PAIR, write


VIEWS = [
    dict(name='departure-board', x=.0125, z=6.2, yaw=.14888994760949725),
    dict(name='straight', x=-.5, z=2.2, yaw=0),
    dict(name='reverse', x=-.5, z=21.25, yaw=3.141592653589793),
    dict(name='reverse-matched', x=-.5, z=23.8, yaw=3.141592653589793),
    dict(name='diagonal', x=3.75, z=5.5, yaw=-.515549),
    dict(name='away-control', x=-.5, z=2.2, yaw=3.141592653589793),
]

CAPTURE = """async ({poses,canvasMode}) => {
  const key='yerevan', id='yerevan-enamel-sign';
  const layout=await(await fetch('/api/arena?world='+key)).json();
  await view.setArena(layout);
  if(canvasMode===!!view.depot)throw Error('Unexpected renderer');
  const scene=view.scene, board=scene.meshes.find(m=>m.id===id);
  const sign=scene.instances.filter(i=>i.mesh===id);
  if(sign.length!==1 || sign[0].position.some(x=>x!==0) || sign[0].rotationY!==0 ||
     sign[0].scale.some(x=>x!==1))throw Error('Moved nameboard instance');
  const {worldTriangles}=await import('/depot-renderer.js');
  const {SoftwareWorld}=await import('/world-renderer.js');
  const {SoloCamera}=await import('/solo-camera.js');
  const {materialWindowScene}=await import('/assets/worlds/yerevan/art.js');
  async function hash(value){
    const bytes=new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(value))));
    return Array.from(bytes,b=>b.toString(16).padStart(2,'0')).join('');
  }
  const city=await hash(materialWindowScene.meshes.filter(m=>m.id!==id));
  const physical=await hash([layout.halfSize,layout.blocks,layout.walkSurfaces,layout.rooms]);
  const extent=[0,1,2].map(i=>[Math.min(...board.vertices.map(v=>v[i])),Math.max(...board.vertices.map(v=>v[i]))]);
  const getSide=f=>board.vertices[f.indices[0]][2]<13?'front':'back';
  const bySide={front:[],back:[]};
  for(const f of board.faces)if(f.material==='ivory')bySide[getSide(f)].push(f);
  const glyphGeometry={};
  for(const [side,faces] of Object.entries(bySide)){
    const pts=faces.flatMap(f=>f.indices.map(i=>board.vertices[i]));
    glyphGeometry[side]={faces:faces.length,minZ:pts.length?Math.min(...pts.map(v=>v[2])):null,
        maxZ:pts.length?Math.max(...pts.map(v=>v[2])):null};
  }
  for(const p of poses){
    if((view.floorAt.heightAt.supportAt?.(p.x,p.z)??0)!==0 || layout.blocks.some(b=>
      Math.abs(p.x-b.x)<b.w/2+.45 && Math.abs(p.z-b.z)<b.d/2+.45))throw Error('Occupied pose '+p.name);
    const walk=new SoloCamera(layout,p);walk.setKey('KeyW',true);
    const next=walk.step(1/60);
    if(Math.hypot(next.x-p.x,next.z-p.z)<.099 || Math.abs(next.y)>.001)throw Error('Blocked step '+p.name);
  }
  function apply(which){
    const altered=typeof which==='object'?which:which==='whole'?scene:{...scene,meshes:scene.meshes.map(m=>m!==board?m:{
      ...m,faces:m.faces.filter(f=>f.material!=='ivory'||getSide(f)!==which)})};
    if(canvasMode)view.software=new SoftwareWorld(worldTriangles(altered,key));
    else view.depot.setScene(altered,key);
  }
  function capture(p,tier){
    view.environmentDetail=tier;
    if(view.depot)view.depot.lastView=null;
    view.render({...p,id:'sign-viewer',y:0},[],p.yaw,4500,false);
    return view.ctx.getImageData(0,0,800,450).data;
  }
  const tiers=[1,.5,0], full=[], photos={}, result=[];
  apply('whole');
  // Give the native sky, station atlas and open-carriage textures time to decode.
  await Promise.all(Array.from(document.images,i=>i.decode().catch(()=>{})));
  await new Promise(r=>setTimeout(r,220));
  for(const p of poses){
    const record={};for(const tier of tiers){
      record[tier]=capture(p,tier);
      if(tier===1)photos[p.name]=view.canvas.toDataURL('image/jpeg',.94);
    }
    full.push(record);
  }
  const control={};
  for(const tier of tiers){
    const frame=full[poses.findIndex(p=>p.name==='away-control')][tier];
    const digest=new Uint8Array(await crypto.subtle.digest('SHA-256',frame));
    control[tier]=Array.from(digest,v=>v.toString(16).padStart(2,'0')).join('');
  }
  for(const side of ['front','back']){
    apply(side);
    for(const [j,p] of poses.entries())for(const tier of tiers){
      const native=full[j][tier],cut=capture(p,tier);
      let wholeDelta=0;
      for(let k=0;k<native.length;k+=4)
        if(Math.max(Math.abs(native[k]-cut[k]),Math.abs(native[k+1]-cut[k+1]),Math.abs(native[k+2]-cut[k+2]))>24)wholeDelta++;
      const readable=p.name!=='away-control' && ((p.z<13)===(side==='front'));
      const letters=[];
      if(readable){
        const near=side==='front',plane=near?12.846:13.154,sin=Math.sin(p.yaw),cos=Math.cos(p.yaw);
        for(let i=0;i<9;i++){
          const center=near?-3.14+i*.66:2.14-i*.66;
          let mask='',bright=[],seen=0;
          for(let row=0;row<35;row++)for(let col=0;col<27;col++){
            const x=center+(near?1:-1)*(col/26-.5)*.64,y=3.04+(1-row/34)*.82;
            const dx=x-p.x,dz=plane-p.z,depth=dx*sin+dz*cos;
            const u=Math.floor(400+562.5*(dx*cos-dz*sin)/depth),v=Math.floor(225-562.5*(y-1.33)/depth);
            if(u<0||u>=800||v<0||v>=450||depth<=0){mask+='0';continue;}
            seen++;
            const k=4*(v*800+u);
            const lum=a=>.2126*a[k]+.7152*a[k+1]+.0722*a[k+2],contrast=lum(native)-lum(cut);
            mask+=contrast>32?'1':'0';if(contrast>32)bright.push(contrast);
          }
          bright.sort((a,b)=>a-b);
          letters.push({mask,ink:bright.length,sampled:seen,contrast:Math.round(bright[bright.length>>1]??0)});
        }
      }
      result.push({pose:p.name,tier,side,readable,wholeDelta,letters});
    }
  }
  // Use the same camera-facing witness on both sides of the enamel surface.
  // Moving it 1 cm behind the skin must hide it. A front copy verifies winding,
  // visibility and the depth control independently of back-face culling.
  const depthWitness=[];
  if(bySide.back.length)for(const [side,poseName] of [[-1,'straight'],[1,'reverse-matched']]){
    const j=poses.findIndex(p=>p.name===poseName),p=poses[j];
    for(const front of [false,true]){
      const z=13+side*(front ? .175 : .125),x=-.5,y=3.46;
      const verts=[[x-.3,y-.13,z],[x+.3,y-.13,z],[x+.3,y+.13,z],[x-.3,y+.13,z]];
      const face={indices:(side>0?[0,1,2,3]:[3,2,1,0]).map(i=>board.vertices.length+i),material:'depthWitness'};
      const testBoard={...board,vertices:[...board.vertices,...verts],faces:[...board.faces,face]};
      apply({...scene,materials:{...scene.materials,depthWitness:{color:'#ff00ff'}},
             meshes:scene.meshes.map(m=>m===board?testBoard:m)});
      for(const tier of tiers){
        const a=full[j][tier],b=capture(p,tier);let magenta=0;
        for(let k=0;k<a.length;k+=4){
          if(b[k]-b[k+1]>45 && b[k+2]-b[k+1]>45 && Math.abs(a[k+1]-b[k+1])>25)magenta++;
        }
        depthWitness.push({side,tier,position:front?'forward':'behind',pixels:magenta});
      }
    }
  }
  if(view.depot?.gl.getError())throw Error('WebGL error');
  return {photos,result,control,depthWitness,physical,city,revision:layout.mapRevision,extent,glyphGeometry};
}"""


def overlap(first, second):
    common = sum(a == b == '1' for a, b in zip(first, second, strict=True))
    either = sum(a == '1' or b == '1' for a, b in zip(first, second, strict=True))
    return common / either if either else 0


# Distinctive strokes and open spaces, in units of the visible type body.
# These probes are independent of the meshes and distinguish the nine letters.
LANDMARKS = {
    'R': ([(.13,.23),(.56,.93),(.83,.71),(.83,.12)], [(.48,.72),(.36,.24)]),
    'O': ([(.49,.94),(.12,.52),(.87,.52),(.49,.07)], [(.51,.50)]),
    'S': ([(.51,.94),(.13,.70),(.55,.48),(.86,.26),(.48,.07)], [(.79,.69),(.20,.29)]),
    'E': ([(.13,.52),(.75,.94),(.66,.52),(.76,.07)], [(.7,.72),(.7,.28)]),
    'V': ([(.13,.87),(.87,.87),(.50,.08)], [(.50,.72),(.17,.20)]),
    'A': ([(.50,.93),(.14,.10),(.86,.10),(.51,.27)], [(.50,.10),(.18,.76)]),
    'U': ([(.12,.82),(.87,.82),(.12,.33),(.50,.06)], [(.50,.86),(.50,.48)]),
    'L': ([(.17,.86),(.17,.40),(.77,.06)], [(.75,.84),(.70,.43)]),
    'T': ([(.15,.94),(.84,.94),(.50,.64),(.50,.16)], [(.18,.36),(.82,.57)]),
}


def letter_landmarks(letter, mask):
    def contains(point, radius):
        u, v = point
        x = round((.5 + (u-.5)*.54/.64)*26)
        y = round((1-(.045+v*.73)/.82)*34)
        return any(mask[b*27+a] == '1' for a in range(x-radius,x+radius+1)
                   for b in range(y-radius,y+radius+1) if 0 <= a < 27 and 0 <= b < 35)
    ink, clear = LANDMARKS[letter]
    return (sum(contains(pt, 2) for pt in ink), len(ink),
            sum(not contains(pt, 0) for pt in clear), len(clear))


def check(before_url, after_url, output):
    output.mkdir(parents=True, exist_ok=True)
    reports, issues = [], []
    with sync_playwright() as pw:
        for mode in ('WebGL', 'Canvas'):
            canvas = mode == 'Canvas'
            with pw.chromium.launch(channel='chrome', args=['--disable-webgl'] if canvas else []) as browser:
                pages = [browser.new_page() for _ in range(2)]
                runs = []
                for page, url in zip(pages, (before_url, after_url)):
                    page.goto(url.rstrip('/') + '/health')
                    page.evaluate(OPEN)
                    runs.append(page.evaluate(CAPTURE, dict(poses=VIEWS, canvasMode=canvas)))
                old, new = runs
                for key in ('city', 'physical', 'control'):
                    assert old[key] == new[key], f'{mode} changed {key}'
                for limits, original in zip(new['extent'][:2], old['extent'][:2], strict=True):
                    assert all(abs(a-b)<.001 for a,b in zip(limits, original)), 'Changed board/support envelope'
                prior_depth = max(abs(z-13) for z in old['extent'][2])
                assert max(abs(z-13) for z in new['extent'][2]) <= prior_depth+.001
                assert old['glyphGeometry']['back']['faces'] == 0, 'Unexpected lettering on the original rear'
                assert new['glyphGeometry']['front']['maxZ'] < 13 < new['glyphGeometry']['back']['minZ']
                photos = []
                for pose in VIEWS:
                    name = pose['name']
                    prior, current = [run['photos'][name] for run in runs]
                    data = pages[1].evaluate(PAIR, [prior,current,'Rosevault ' + name])
                    file = mode.lower() + '-' + name + '.jpg'
                    (output / file).write_bytes(base64.b64decode(data))
                    photos.append(dict(image=file, pose=pose, unchanged=prior==current))
                if not photos[-1]['unchanged']:
                    issues.append(f'{mode}: away-facing photo changed')
                rows, masks = [], {}
                for a, b in zip(old['result'], new['result'], strict=True):
                    name, tier, side = b['pose'], b['tier'], b['side']
                    if not b['readable'] and b['wholeDelta']:
                        issues.append(f'{mode} {name} {tier}: hidden {side} glyph pass changed {b["wholeDelta"]} pixels')
                    glyphs = []
                    if b['readable']:
                        masks[name,tier] = [g['mask'] for g in b['letters']]
                        for letter, g in zip('ROSEVAULT',b['letters'],strict=True):
                            glyphs.append(dict(letter=letter, ink=g['ink'], sampled=g['sampled'], contrast=g['contrast']))
                            if name in ('straight','reverse','reverse-matched'):
                                hits, ink_expected, gaps, gaps_expected = letter_landmarks(letter, g['mask'])
                                glyphs[-1]['landmarks'] = [hits, ink_expected, gaps, gaps_expected]
                                if hits != ink_expected or gaps != gaps_expected:
                                    issues.append(f'{mode} {name} {tier}: unexpected {letter} shape {hits}/{ink_expected} strokes, {gaps}/{gaps_expected} spaces')
                            if g['ink']<60 or g['contrast']<44:
                                issues.append(f'{mode} {name} {tier}: weak {letter}')
                    rows.append(dict(pose=name,tier=tier,removed=side,previousPixelDelta=a['wholeDelta'],
                                     newPixelDelta=b['wholeDelta'], glyphs=glyphs))
                for depth in new['depthWitness']:
                    if ((depth['position']=='behind' and depth['pixels']) or
                            (depth['position']=='forward' and depth['pixels']<60)):
                        issues.append(f'{mode} {depth}: enamel depth witness')
                orientation=[]
                for tier in (1,.5,0):
                    straight,reverse=masks['straight',tier],masks['reverse-matched',tier]
                    scores=[round(overlap(a,b),3) for a,b in zip(straight,reverse,strict=True)]
                    orientation.append(dict(tier=tier,equalDistanceM=10.8,letterIoU=scores))
                    if min(scores)<.60:
                        issues.append(f'{mode} {tier}: front/reverse stroke correspondence {scores}')
                reports.append(dict(renderer=mode, browser=browser.version, before=old['revision'],after=new['revision'],
                                    unchangedCityMeshes=new['city'],unchangedLayout=new['physical'],awayControlSHA256=new['control'],
                                    oldExtent=old['extent'],extent=new['extent'],oldGlyphGeometry=old['glyphGeometry'],glyphGeometry=new['glyphGeometry'],photos=photos,
                                    masks=rows,orientation=orientation,depthWitness=new['depthWitness']))
                print(mode,'finished',flush=True)
    write(output/'sign.json',dict(reports=reports,issues=issues,
        method='At fixed walkable player poses, remove the near and far ivory strokes separately. Compare full native frames with each removal. Sample each glyph on a 27 by 35 lettering-plane grid; a positive luminance difference above 32 units is ink. Compare front and reverse ordered masks per glyph.'))
    if issues:
        raise SystemExit('; '.join(issues))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    check(args.before_url,args.after_url,args.output)
