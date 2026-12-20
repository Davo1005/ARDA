"""Afterrain. Replay signed Rain Gardens poses and isolate render-only occlusion."""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from prismline_art import LOAD, MODES
from rainfold_visibility import character

WORLD = 'rain-gardens'
SIZES = (800, 360)
POSITIONS = (-550, -220, 0, 220, 550)
# One threshold shot and one limiting angle for each attacker.
CASES = (
    ('a6>c4', 'SS', 35, 16, True),
    ('a6>c4', 'CC', 107, 16, False),
    ('a7>c6', 'SC', 101, 17, True),
    ('a7>c6', 'CC', 104, 17, False),
    ('c4>a6', 'SS', 16, 16, False)
)
NORMAL = 'Full room'
REMOVE = 'No A3'
DUEL = 'Duel'
RACK = 'No rack'
BOTH = 'Neither'
SETTINGS = (NORMAL, REMOVE, RACK, BOTH, DUEL)


def views(trace):
    for pair, stance, angle, rack, moving in CASES:
        name = f"{pair}/{stance}/wayfinder/{angle}"
        keys = [name+'/'+str(offset) for offset in (POSITIONS if moving else (0,))]
        for key in keys:
            sample = trace['rows'][key]
            camera, target = sample['source'], sample['target']
            assert camera['id']+'>'+target['id'] == pair
            crew = {player: dict(character(player), **record)
                    for player, record in trace['seats'].items()}
            assert sample['victim'] == sample['duelVictim'] == sample['noA3Victim']
            assert sample['block'] == rack
            assert len(crew) == 16 and camera['activeSlot'] == target['activeSlot'] == 19
            for actor in (camera, target):
                crew[actor['id']].update(actor)
            q = dict(camera=crew.pop(camera['id']), actors=list(crew.values()), target=target['id'], timeMs=4500)
            controls = SETTINGS if rack == 16 else (NORMAL, RACK, DUEL)
            delta = int(key.split('/')[-1])
            for state in ((NORMAL,) if delta else controls):
                yield key, dict(case=name, delta=delta, pair=pair, stance=stance, aim=angle, rack=rack,
                                victim=sample['victim'], gapMm=sample['gapMm'], offsetMm=sample['offsetMm'], shot=q), state
PREPARE="""()=>{
  window.rootScene=view.scene;
  window.selectMesh=id=>{
    let scene=rootScene;
    if(id!==null){
      const mesh='frontline-screen-'+(id-14);
      const instances=scene.instances.filter(i=>i.mesh!==mesh);
      if(instances.length!==scene.instances.length-1)throw Error('Expected rack '+mesh);
      scene={...scene,instances};
    }
    view.scene=scene;
    view.depot.setScene(scene,view.world);
    view.software=null;
  };
  return view.scene.instances.filter(i=>i.mesh.startsWith('frontline-screen')).map(i=>[i.mesh,i.position]);
}"""

RENDER="""({q,mode,width,state})=>{
  const h=width===800?450:204,{canvas,depot}=view;
  const gpu=mode==='WebGL';
  canvas.style.cssText='width:'+width+'px;height:'+h+'px;display:block';
  view.depot=gpu?depot:null;
  const copy=document.createElement("canvas"); copy.width=width; copy.height=h;
  const reader=copy.getContext('2d',{willReadFrequently:true});reader.globalCompositeOperation="copy";
  const actors=q.actors.filter(a=>state==='Duel'?a.id===q.target:state==='No A3'||state==='Neither'?a.id!=='a3':true);
  function frame(show){
    view.movement.reset();depot.lastView=null;
    view.render(q.camera,show?actors:actors.filter(a=>a.id!==q.target),q.camera.yaw,q.timeMs,false,[],[],[],null);
    if(canvas.width!==width||canvas.height!==h||depot.gl.getError())throw Error('Bad viewport');
    reader.drawImage(canvas,0,0);
    return reader.getImageData(0,0,width,h).data;
  }
  try{
    let base,blank,full;
    for(let t=0;t<4;t++){
      base=frame(false);
      full=frame(true);
      const repeat=frame(false);
      if(base.every((v,i)=>v===repeat[i])){
        blank=copy.toDataURL().split(',')[1];
        if(frame(true).every((v,i)=>v===full[i]))break;
      }
      if(t===3)throw Error("Unstable pair "+mode+" "+width);
    }
    const hits=[];
    for(let j=0;j<full.length;j+=4){
      const d=Math.max(Math.abs(full[j]-base[j]),Math.abs(full[j+1]-base[j+1]),Math.abs(full[j+2]-base[j+2]));
      if(full[j+3]!==255 || base[j+3]!==255)throw Error('Unexpected alpha');
      if(d)hits.push([(j/4)%width,Math.floor(j/(4*width)),d,full[j],full[j+1],full[j+2]]);
    }
    if(hits.length>1500)throw Error('Unstable draw '+mode+' '+width);
    return {pixels:hits.length,strong:hits.filter(h=>h[2]>=32).length,
      hits,empty:blank,photo:copy.toDataURL().split(',')[1]};
  }finally{view.depot=depot}
}"""

def rgb(data):
    return Image.open(io.BytesIO(base64.b64decode(data))).convert('RGB')


def store_pair(folder, row, files):
    # Losslessly store the reference once. Only the signed target's changed
    # RGB samples are needed to reconstruct the full second frame.
    empty, occupied = [rgb(row.pop(k)) for k in ('empty', 'photo')]
    raw = empty.tobytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest not in files:
        path = folder/f'frame-{len(files)+1:03}.webp'
        empty.save(path, lossless=True, method=2)
        assert Image.open(path).convert('RGB').tobytes() == raw, path
        files[digest] = path.name
    row['frame'] = files[digest]
    row['emptySha256'] = digest
    for x, y, delta, *colour in row['hits']:
        assert max(abs(a-b) for a, b in zip(empty.getpixel((x, y)), colour, strict=True)) == delta
        empty.putpixel((x, y), tuple(colour))
    assert empty.tobytes() == occupied.tobytes()
    row['rgbSha256'] = hashlib.sha256(occupied.tobytes()).hexdigest()


def capture(url, ledger, output):
    output.mkdir(exist_ok=True, parents=True)
    trace = json.loads(ledger.read_bytes())
    report = dict(rows={}, ledger=hashlib.sha256(ledger.read_bytes()).hexdigest(), files={})
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page = browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        report['revision'] = page.evaluate(LOAD, WORLD)
        assert report['revision'] == trace['mapRevision']
        report['screens'] = page.evaluate(PREPARE)
        for missing in (None, 16, 17):
            page.evaluate('id=>selectMesh(id)', missing)
            for key, info, state in views(trace):
                if (info['rack'] if state in (RACK, BOTH) else None) != missing:
                    continue
                row = report['rows'].setdefault(key, dict(info, states={}))
                results = row['states'][state] = {}
                for mode in MODES:
                    for width in SIZES:
                        result = page.evaluate(RENDER, dict(q=info['shot'], mode=mode, width=width, state=state))
                        store_pair(output, result, report['files'])
                        results[f'{mode}-{width}'] = result
                print(key, state, [r['pixels'] for r in results.values()], flush=True)
    report['method'] = (
        'Two clean renders differ only by the target. SHA-256 values cover full raw RGB. '
        'Each hit stores x, y, largest channel shift and the final RGB at that pixel. '
        'Lossless WebP references and these samples reproduce every occupied frame exactly. '
        'At 4500 ms the player camera uses the native heading and static posture with no held '
        'viewer gear. Bystanders face their spawn headings. Diagnostic rack controls remove '
        'only the named screen instance from local drawing. Native hit results describe the '
        'ordinary occupied room, never a change to the collision model.')
    write(output/'afterrain.json', report)
    return report

HTML = """<!doctype html>
<html lang="en">
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Afterrain · A shot through the nursery</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f3ea;color:#143634;font:16px/1.45 system-ui,sans-serif;font-variant-numeric:tabular-nums}
header,figure{background:#102d32;color:#f7f8ef}header{padding:16px 0 22px}
.wrap{width:min(95%,1280px);margin:auto}nav,.row,figcaption,.bar,.tabs{display:flex;justify-content:space-between;align-items:center;gap:7px}
nav{border-bottom:1px solid #557775;padding-bottom:12px;font-size:14px}
header b,figure b{color:#ffd18b}h1,h2,p,figure{margin:0}h1{margin:18px 0 7px;font-size:clamp(27px,3.8vw,45px);line-height:1.1;letter-spacing:-.025em}
header p{max-width:85ch;color:#ddede5}h2{font-size:19px;line-height:1.2}a{color:inherit;text-underline-offset:3px}
button,select{min-width:0;color:inherit;font:inherit;font-size:15px;border-radius:5px;min-height:42px;padding:6px 12px;border:1px solid #a0b8b0;background:#fffef9;cursor:pointer}
button[aria-pressed=true]{color:white;background:#126651;border-color:#126651}
button:focus-visible,select:focus-visible{outline:3px solid #c84d0c;outline-offset:2px}
button:hover,select:hover{border-color:currentColor}
.bar{flex-wrap:wrap;margin:14px 0}
#aim{flex:1}#movement{display:flex;gap:4px;align-items:center;flex-wrap:wrap;margin-bottom:12px}
#movement span{font-size:14px;color:#48615a;margin-right:6px}
#verdict{padding:10px 12px;background:#d6ebdf;margin-bottom:12px;border-left:4px solid #20755a}
#verdict.blocked{background:#fae2bb;border-color:#bd6608}
#read{margin-bottom:10px}
#plates{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
figure{border-radius:6px;overflow:hidden}
figcaption{padding:10px;font-size:14px}
canvas{display:block;width:100%;height:auto;image-rendering:pixelated}
.grid{display:grid;grid-template-columns:1.2fr 1fr;gap:22px;padding:18px 0}
#note{line-height:1.5}
#note p{margin:8px 0;color:#355553}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{border-bottom:1px solid #b8cbc4;padding:5px 4px;text-align:right}
td:first-child,th:first-child{text-align:left}td button{width:100%;text-align:left}
#state{flex:1}
small{font-size:13px;color:#48615a;display:block;margin-top:8px}
footer{border-top:1px solid #a0b8b0;padding:15px 0;margin-top:18px;font-size:14px}
[hidden]{display:none!important}
@media(max-width:790px){
  #plates,.grid{grid-template-columns:1fr}
  #aim,#state{flex:0 0 100%;width:100%}
  .tabs{flex:1;gap:3px}
  button,select{font-size:14px;padding:6px;min-height:44px}
  button{flex:1}
  #movement span{flex:0 0 100%}
  #movement button{padding:5px;font-size:13px}
  .row{flex-wrap:wrap}
  body{font-size:14px}
  table{font-size:13px}
  #lenses{gap:4px} #lenses button{font-size:13px}
  figcaption{font-size:13px}
}
</style>
<header><div class="wrap">
<nav><span><b>ARDA</b> / AFTERRAIN</span><a href="../README.md">Field notes ↗</a></nav>
<h1>A shot through the nursery</h1>
<p>A6 can hit C4 while a teammate and the corner of the irrigation rack hide C4. Compare the same frame with and without the target, then remove each obstruction. All changes below are local to this viewer.</p>
</div></header>
<main class="wrap">
<div class="bar">
<select id="aim" aria-label="Shooter, target and stance"></select>
<div class="tabs"><button id="webgl">WebGL</button><button id="software">Canvas</button></div>
<div class="tabs"><button id="large">800 px</button><button id="small">360 px</button></div>
</div>
<div id="movement"><span>Step sideways (cm)</span></div>
<div id="verdict" aria-live="polite"></div>
<div class="bar">
<select id="state" aria-label="Visual isolation"></select>
<div class="tabs" id="lenses"><button id="full">Full frame</button><button id="detail">Detail</button><button id="highlight">Highlight</button></div>
</div>
<p id="read" aria-live="polite"></p>
<div id="plates">
<figure><figcaption><b id="without">Without target</b><span id="size"></span></figcaption><canvas id="empty"></canvas></figure>
<figure><figcaption><b id="with">With target</b><span id="count"></span></figcaption><canvas id="rival"></canvas></figure>
</div>
<small id="legend"></small>
<div class="grid">
<div><h2>Changed pixels</h2>
<table><thead><tr><th rowspan="2">Scene</th><th colspan="2">WebGL</th><th colspan="2">Canvas</th></tr>
<tr><th>800</th><th>360</th><th>800</th><th>360</th></tr></thead><tbody id="rows"></tbody></table>
<small>Each count measures the full frame with and without the target. It includes visible equipment. A single changed pixel can be too faint to recognise.</small></div>
<div id="note">
<h2 id="why"></h2><p id="reading"></p><p id="setup"></p><small id="position"></small>
</div></div>
<footer class="row"><span>Rain Gardens · Rainfold</span><a href="afterrain.json">Signed views and samples</a></footer>
</main>
<script>
const data=/*DATA*/;
const el=id=>document.getElementById(id),rows=Object.values(data.rows);
const byCase=new Map(rows.filter(r=>r.delta===0).map(r=>[r.case,r]));
const options=['Full room','No A3','No rack','Neither','Duel'];
const both=['WebGL-800','WebGL-360','Canvas-800','Canvas-360'];
const subject=el('aim'),choice=el('state');
let width=800,mode='WebGL',shift=0,state='Full room',lens='detail',ticket=0;
const format=n=>n>0?'+'+n:String(n).replace('-','−');
const seats=p=>p.toUpperCase().replace('>',' → ');
const span=s=>s==='S'?'standing':'crouched';
function label(r){return seats(r.pair)+' · '+r.stance+' · aim '+r.aim}
function title(option,r){
  return {'Full room':'Full room','No A3':'Without A3','No rack':'Without #'+r.rack,
    'Neither':'No A3 or #'+r.rack,'Duel':'Only the pair'}[option];
}
for(const [name,row] of byCase)subject.add(new Option(label(row),name));
function selectMovement(n){shift=n;state='Full room';draw()}
for(const n of [-550,-220,0,220,550]){
  const b=document.createElement('button');
  b.textContent=format(n/10);b.dataset.step=n;b.onclick=()=>selectMovement(n);
  el('movement').append(b);
}
function paint(canvas,source,r,show){
  const ctx=canvas.getContext('2d'), w=source.width, h=source.height;
  const stage=document.createElement('canvas');stage.width=w;stage.height=h;
  const p=stage.getContext('2d');p.drawImage(source,0,0);
  if(show)for(const [x,y,d,a,b,c] of r.hits){
    p.fillStyle=lens==='highlight'?'#ff318a':'rgb('+[a,b,c].join(',')+')';
    p.fillRect(x,y,1,1);
  }
  const scale=lens==='full'?1:w===800?10:5;
  const cw=w/scale,ch=scale===5?40:h/scale;
  canvas.width=w;canvas.height=ch*scale;
  ctx.imageSmoothingEnabled=false;
  ctx.drawImage(stage,Math.floor((w-cw)/2),Math.floor((h-ch)/2)+(scale===10?6:0),cw,ch,0,0,w,ch*scale);
  return scale;
}
async function draw(){
  const id=++ticket, r=data.rows[subject.value+'/'+shift], base=byCase.get(subject.value);
  const view=r.states[state][mode+'-'+width], clear=!!r.victim;
  el('movement').hidden=!data.rows[subject.value+'/220'];
  for(const button of el('movement').querySelectorAll('button'))button.setAttribute('aria-pressed',shift===Number(button.dataset.step));
  const entries=options.filter(k=>base.states[k]);
  if(shift)entries.push('Step');
  choice.replaceChildren(...entries.map(k=>new Option(k==='Step'?'Full room · '+format(shift/10)+' cm':title(k,r),k)));
  choice.value=shift?'Step':state;
  el('verdict').classList.toggle('blocked',!clear);
  el('verdict').textContent='Recorded shot · '+(clear?'Hit '+r.victim.toUpperCase():'Blocked')+'   /   Rack #'+r.rack+'   /   '+format(Number(r.gapMm.toFixed(2)))+' mm at corner';
  el('read').textContent=(state==='Full room'?'Original room':'Visual test only · '+title(state,r))+ ' · '+span(r.stance[0])+' shooter, '+span(r.stance[1])+' target';
  for(const key of ['webgl','software','large','small','full','detail','highlight']){
    el(key).setAttribute('aria-pressed',[mode==='WebGL'?'webgl':'software',width===800?'large':'small',lens].includes(key));
  }
  const victim=r.pair.split('>')[1].toUpperCase();
  el('without').textContent='Without '+victim;
  el('with').textContent='With '+victim;
  el('count').textContent=view.pixels+' px changed';
  el('rows').replaceChildren();
  for(const name of entries){
    const tr=el('rows').insertRow(),button=document.createElement('button');
    button.textContent=name==='Step'?'Step '+format(shift/10):title(name,r);
    button.setAttribute('aria-pressed',shift?name==='Step':state===name);
    button.onclick=()=>{if(name!=='Step'){state=name;shift=0;draw()}};
    tr.insertCell().append(button);
    for(const tag of both)tr.insertCell().textContent=(name==='Step'?r.states['Full room']:base.states[name])[tag].pixels;
  }
  const reverse=r.pair==='c4>a6', west=r.rack===17;
  el('why').textContent=west?'A thin edge at the south post':reverse?'The reverse shot is blocked':'Two overlapping obstructions';
  el('reading').textContent=west?
    'The same shot can leave a few WebGL pixels at 800 and none at 360. Check Canvas separately. Removing the post model reveals C6.':
    reverse?'Looking back toward A6, the irrigation rack stops this shot. A visible edge of the rival does not guarantee a hit.':
    'A3 stands about 13 metres ahead of A6. The irrigation rack covers the opposite edge of C4. Remove either one to see a sliver, or remove both to see the outline.';
  el('setup').textContent='Test rows start at the original spot. The duel keeps just the two players. All rack removals affect the rendered view only. A positive gap means the shot passed the measured corner in Z.';
  el('position').textContent='Aim '+r.aim+' · '+format(Number(r.offsetMm.toFixed(3)))+' mm signed offset · camera x '+r.shot.camera.x.toFixed(3)+', z '+r.shot.camera.z.toFixed(3)+' m';
  const source=new Image();source.src=view.frame;
  await source.decode();
  if(id!==ticket)return;
  paint(el('empty'),source,view,false);
  const scale=paint(el('rival'),source,view,true);
  el('size').textContent=mode+' · '+width+' × '+source.height;
  el('legend').textContent=(scale===1?'Full capture':scale+'× nearest-neighbour enlargement at aim')+
    (lens==='highlight'?' · Pink marks changed image pixels.':' · Unmarked colours.');
  document.body.dataset.ready=[r.case,shift,state,mode,width,lens].join('|');
}
subject.onchange=()=>selectMovement(0);
choice.onchange=()=>{if(choice.value!=='Step'){state=choice.value;shift=0;draw()}};
for(const [id,m] of [['webgl','WebGL'],['software','Canvas']])el(id).onclick=()=>{mode=m;draw()};
for(const [id,n] of [['large',800],['small',360]])el(id).onclick=()=>{width=n;draw()};
for(const id of ['full','detail','highlight'])el(id).onclick=()=>{lens=id;draw()};
draw();
</script>
</html>"""

def verify(folder, report):
    # Validate all 116 actor overlays against the exact signed RGB samples.
    shots = [row for case in report['rows'].values() for variant in case['states'].values()
             for row in variant.values()]
    assert len(shots) == 116
    for row in shots:
        with Image.open(folder/row['frame']) as image:
            image = image.convert('RGB')
        assert hashlib.sha256(image.tobytes()).hexdigest() == row['emptySha256']
        w, h = image.size
        left, top, dw, dh = (360, 208, 80, 45) if w == 800 else (144, 82, 72, 40)
        for x, y, delta, *value in row['hits']:
            assert left <= x < left+dw and top <= y < top+dh, (x, y, w, h)
            assert max(abs(old-new) for old, new in zip(image.getpixel((x,y)), value, strict=True)) == delta
            image.putpixel((x, y), tuple(value))
        assert hashlib.sha256(image.tobytes()).hexdigest() == row['rgbSha256']
    for case in report['rows'].values():
        if case['pair'] != 'a6>c4' or case['delta']:
            continue
        states = case['states']
        for mode in states[NORMAL]:
            assert not states[NORMAL][mode]['pixels']
            assert states[REMOVE][mode]['pixels'] == states[DUEL][mode]['pixels'] > 0
            assert states[BOTH][mode]['pixels'] > states[RACK][mode]['pixels'] > 0
    results, errors = [], []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for size in (320, 1280):
            page = browser.new_page(viewport=dict(width=size, height=800), offline=True)
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.goto((folder/'index.html').resolve().as_uri())
            page.wait_for_function('()=>document.body.dataset.ready')
            result = page.evaluate("""async ()=>{
              const seen=new Set();let n=0;
              for(const r of rows)for(const [test,settings] of Object.entries(r.states)){
                subject.value=r.case;state=test;shift=r.delta;
                for(const [key,frame] of Object.entries(settings)){
                  [mode,width]=key.split('-');width=Number(width);
                  for(const tag of ['full','detail','highlight']){
                    lens=tag;await draw();
                    if(document.documentElement.scrollWidth>innerWidth ||
                       !el('count').textContent.startsWith(frame.pixels+' px') ||
                       el('rival').width!==width || el('empty').width!==width)
                      throw Error('Bad plate '+r.case+' '+key+' '+tag);
                    n++;seen.add(frame.frame);
                  }
                }
              }
              return {width:innerWidth,states:n,files:seen.size};
            }""")
            assert result == dict(width=size, states=348, files=len(report['files']))
            results.append(result)
            page.close()
    assert not errors, errors
    write(folder/'gallery.json', dict(offline=True, results=results, issues=errors))


def album(output):
    report = json.loads((output/'afterrain.json').read_bytes())
    (output/'index.html').write_text(HTML.replace('/*DATA*/', json.dumps(report, separators=(',', ':'))),
                                     encoding='utf-8')
    verify(output, report)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('ledger', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    capture(args.url, args.ledger, args.output)
    album(args.output)
