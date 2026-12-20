"""Scallop. Match actual strafe photographs to the Glint seam rays and body/gear probes."""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from prismline_art import FRAME, LOAD, OPAL

ARCHIVE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/glint'
RANGE = [-300, -150, -50, 0, 50, 150, 300]


def anchors(poses):
    ledger = json.loads((ARCHIVE/'native/glint-rays.json').read_bytes())
    groups = {}
    for key, shot in ledger['rows'].items():
        if shot['shot']['pulse']:
            continue
        inside = [sample for sample in shot['webgl']['visible'] if sample[8] is not None]
        if not inside:
            continue
        panel = shot['shot']['stop']['block']
        assert all(sample[8] == panel for sample in inside)
        title = key.replace('-ba/', '-ab/')
        if title != key:
            for step in RANGE:
                assert poses[f'{key}@{step}'] == poses[f'{title}@{step}']
        item = groups.setdefault(title, dict(panel=panel, keys=[], samples=0))
        item['keys'].append(key)
        item['samples'] += len(inside)
    assert len(groups) == 6 and sum(g['samples'] for g in groups.values()) == 22
    for key, panel in [('c6-a7-ab/c6/389',26),('c3-a6-ab/a6/235',27)]:
        assert ledger['rows'][key]['shot']['pulse']
        groups[key] = dict(panel=panel, keys=[key], samples=0)
    return groups


def capture(url, path, folder):
    folder.mkdir(exist_ok=True, parents=True)
    data = json.loads(path.read_bytes())
    assert data['offsetsMm'] == RANGE
    poses = data['poses']
    result = dict(revision=data['revision'], source=hashlib.sha256(path.read_bytes()).hexdigest(),
                  groups=anchors(poses), frames={})
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page = browser.new_page(viewport=dict(width=640, height=360))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        assert page.evaluate(LOAD, OPAL) == data['revision']
        assert page.evaluate('()=>view.depot.gl.getParameter(view.depot.gl.SAMPLES)') == 4
        for i, key in enumerate(result['groups']):
            counts = []
            for step in RANGE:
                uid = f'{key}@{step}'
                assert data['labels'][uid]['basePulse'] == (result['groups'][key]['samples'] == 0)
                q = dict(poses[uid], active=False)
                row = page.evaluate(FRAME, dict(q=q, gpu=True))
                raw = Image.open(io.BytesIO(base64.b64decode(row['pixels']))).convert('RGB')
                filename = f"panel-{result['groups'][key]['panel']}-{i+1}-{step:+d}.webp"
                raw.save(folder/filename, lossless=True, method=3)
                assert raw.tobytes() == Image.open(folder/filename).convert('RGB').tobytes()
                result['frames'][uid] = dict(file=filename, rgbaPixels=len(row['support']),
                                             support=row['support'], strong=len(row['salient']))
                counts.append(len(row['support']))
            print(key, counts, flush=True)
    write(folder/'frames.json', result)

def shadows(url, data):
    # Use Glint's existing in-memory browser probe. Only for the four
    # unexplained +30 cm bottom-edge samples, never for a public frame.
    from glint_visibility import CAPTURE, instrument
    tests = {}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page = instrument(browser, url, data['revision'], 'full', {})
        page.evaluate("""()=>{view.canvas.style.cssText="width:640px;height:360px;display:block";
                         view.smoothSmallScreens=false;view.environmentDetail=1}""")
        for key, q in data['poses'].items():
            if not (key.startswith('south/') and key.endswith('@300')):
                continue
            row = page.evaluate(CAPTURE, dict(q=q, active=False, webgl=True, isolate=True))
            assert row['rgb'] == row['shadow'] and row['bootFaces'] > 0
            tests[key] = [[x, y] for x, y, *_ in row['shadow']]
    assert len(tests) == 4
    return tests

def load(file):
    return json.loads(file.read_bytes())


SCALES = ('webgl-360', 'webgl-640', 'webgl-1280', 'canvas-360', 'canvas-640')


def assemble(nav, probes, work):
    raw, out = work/'raw', work/'sealed'
    out.mkdir(exist_ok=True, parents=True)
    report = load(raw/'frames.json')
    geometry = load(nav/'geometry.json')
    alpha = load(probes/'webgl-640-raw.json')
    shadows = load(work/'shadow.json')
    charts = {}
    for scale in SCALES:
        other = load(probes/(scale+'.json'))
        assert other['posesSha256'] == report['source'] and other['revision'] == report['revision']
        charts[scale] = other['rows']
    report['offsets'] = RANGE
    for key, row in report['frames'].items():
        digest = alpha[key]
        colours = digest['full']['rgb']
        assert row.pop('support') == [y*640+x for x, y, _ in colours], key
        assert row['strong'] == sum(d >= 32 for _, _, d in colours)
        if key in shadows:
            assert shadows[key] == [[x,y] for x,y,d in colours]
        row['marks'] = {part: [[x,y] for x,y,_ in digest[part]['alpha']] for part in ('body','gear')}
        row['marks']['shadow'] = shadows.get(key, [])
        row['scale'] = {}
        for tag, source in charts.items():
            test = source[key]
            row['scale'][tag] = [test[part]['pixels'] for part in ('body', 'gear')]
        base, step = key.split('@')
        for alias in report['groups'][base]['keys']:
            alt = alias+'@'+step
            assert geometry[alt] == geometry[key] and alpha[alt] == digest
            assert all(items[alt] == items[key] for items in charts.values())
        shot = geometry[key]
        row['clear'] = shot['pulse']
        row['box'] = (shot['stop'] or {}).get('block')
        row['mesh'] = shot['mesh'][0] if shot['mesh'] else None
        assert step != '0' or bool(report['groups'][base]['samples']) != row['clear']
        (out/row['file']).write_bytes((raw/row['file']).read_bytes())
    report['method'] = (
        'WebGL 640 × 360, original target animation and camera time. The camera steps perpendicular '
        'to its original heading, then turns to the same torso. Rendered RGB is checked against the '
        'visibility probe. Each overlay shows separate projections of the body with vest and of the '
        'handheld model, including overlapping pixels. Shadow-only pixels are checked by omitting '
        'boot shadow faces. Counts at other resolutions are independent native raster probes. '
        'The original 22 multisample locations include both assignments of each matched pose. '
        'The two clear reference shots are additional controls.')
    write(out/'scallop.json', report)
    (out/'index.html').write_text(HTML.replace('/*DATA*/', json.dumps(report, separators=(',', ':'))),
                                  encoding='utf-8')
    return report

HTML = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>At the edge · Scallop · ARDA</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#123439;background:#f1f0e8;font:16px/1.45 system-ui,sans-serif;font-variant-numeric:tabular-nums}
header,figure{background:#102e35;color:#f9fff9}.wrap{width:min(96%,1280px);margin:auto}
header{padding:14px 0 23px}h1,h2,p,figure{margin:0}h1{letter-spacing:-.035em;font-size:clamp(30px,4vw,48px);line-height:1.12;margin:18px 0 6px}
h2{font-size:17px;margin-bottom:6px}
.row,figcaption,.tabs,nav{display:flex;align-items:center;justify-content:space-between;gap:6px}
nav{border-bottom:1px solid #547379;font-size:14px;padding-bottom:12px}
b{color:#ffcf74}a{color:inherit;text-underline-offset:3px}
header p{max-width:80ch;color:#daece6}
.row{flex-wrap:wrap;margin:14px 0}
button,select{min-height:44px;padding:6px 13px;border:1px solid #adc0b6;border-radius:5px;
 color:inherit;background:#fffef8;font:inherit;font-size:15px;cursor:pointer;min-width:0}
button[aria-pressed=true]{color:white;background:#116354;border-color:#116354}
select{flex:1}button:hover{border-color:#106041}
button:focus-visible,select:focus-visible{outline:3px solid #c76512;outline-offset:2px}
#move{display:flex;gap:4px}#move button{padding:5px 10px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
figure{border-radius:6px;overflow:hidden;min-width:0}
figcaption{padding:9px 12px;font-size:14px}
canvas{width:100%;height:auto;display:block;image-rendering:pixelated}
.desc{padding:10px 12px;background:#193d44;font-size:14px}
.info{margin:18px 0;padding-left:13px;border-left:4px solid #cf7e24}
#legend{margin:8px 0 10px}
small{display:block;color:#435f60;font-size:14px}
table{border-collapse:collapse;width:100%;font-size:14px}
td,th{padding:5px 3px;text-align:right;border-bottom:1px solid #c5c9bf}
td:first-child,th:first-child{text-align:left}
#grid{margin:17px 0}
footer{border-top:1px solid #a2b5af;padding-top:12px;font-size:14px}
@media(max-width:770px){.grid{grid-template-columns:1fr}
 #angle{flex-basis:100%;width:100%}.tabs,#move{width:100%;gap:3px}
 button{flex:1}button,select,#move button{font-size:14px;padding:5px 3px}
 .wrap{width:calc(100% - 22px)}body{font-size:14px}
 small,table,figcaption,.desc{font-size:13px}figcaption,.desc{padding:9px}
}
</style>
<header><div class="wrap"><nav><span><b>ARDA</b> / SCALLOP</span><a href="../README.md">Field notes ↗</a></nav>
<h1>At the edge of cover</h1>
<p>Step sideways while aiming at the same spot on the rival. Compare a sliver of equipment with a visible body and see where the shot still meets cover.</p>
</div></header>
<main class="wrap">
<div class="row"><select id="angle" aria-label="Panel and viewing direction"></select>
<div class="tabs"><button id="wide">Full frame</button><button id="zoom">Detail</button><button id="parts">Body &amp; gear</button></div></div>
<div class="row"><strong>Camera shift · cm</strong><div id="move"></div></div>
<small id="legend"></small>
<div class="grid" aria-live="polite">
<figure><figcaption><b>Before · centre</b><span></span></figcaption><canvas></canvas><div class="desc"></div></figure>
<figure><figcaption><b id="shift">After</b><span></span></figcaption><canvas></canvas><div class="desc"></div></figure>
</div>
<div class="info"><h2 id="summary"></h2><p id="note"></p></div>
<div class="grid" id="grid">
<div>
<h2>Body pixels</h2>
<table><thead><tr><th>Renderer</th><th>Before</th><th>After</th></tr></thead><tbody id="body"></tbody></table>
</div>
<div>
<h2>Equipment pixels</h2>
<table><thead><tr><th>Renderer</th><th>Before</th><th>After</th></tr></thead><tbody id="gear"></tbody></table>
</div></div>
<small>Pictures use WebGL at 640 × 360. Body and equipment are measured separately, so some pixels count in both tables. The shot tests the centre line. Each step keeps the rival’s pose and time fixed.</small>
<footer class="row"><span>Opal Viaduct · Afterrain</span><a href="scallop.json">Measurements</a></footer>
</main>
<script>
const data=/*DATA*/;
const el=id=>document.getElementById(id), select=el('angle'), plates=[...document.querySelectorAll('figure')];
const fmt=n=>(n>0?'+':'')+String(n/10).replace('-','−');
const selected=()=>data.groups[select.value];
let shift=150,lens='parts',ticket=0;
function name(key){
  const g=data.groups[key], [pair,id,stance]=key.split('/');
  const suffix=pair==='south'?id+' side · '+(stance==='CS'?'crouched':'standing'):
    id.toUpperCase()+' · tick '+key.split('/').at(-1);
  return (g.samples?'Panel ':'Control · panel ')+g.panel+' · '+suffix;
}
for(const key of Object.keys(data.groups))select.add(new Option(name(key),key));
for(const n of data.offsets){
  const button=document.createElement('button');
  button.textContent=fmt(n);button.dataset.offset=n;
  button.onclick=()=>{shift=n;draw()};
  el('move').append(button);
}
function crop(frames){
  const hits=frames.flatMap(f=>Object.values(f.marks).flat());
  const xs=hits.map(v=>v[0]),ys=hits.map(v=>v[1]);
  for(const scale of [10,5,2,1]){
    const w=640/scale,h=360/scale;
    const x=Math.round((Math.min(...xs)+Math.max(...xs)-w)/2);
    const y=Math.round((Math.min(...ys)+Math.max(...ys)-h)/2);
    if((scale===1||lens!=='wide')&&Math.max(...xs)-Math.min(...xs)<w-6&&Math.max(...ys)-Math.min(...ys)<h-6)
      return [Math.max(0,Math.min(640-w,x)),Math.max(0,Math.min(360-h,y)),w,h,scale];
  }
}
function render(plate,frame,image,rect){
  const [x,y,w,h]=rect;
  const source=document.createElement('canvas');source.width=640;source.height=360;
  const p=source.getContext('2d');p.drawImage(image,0,0);
  if(lens==='parts'){
    p.fillStyle='#0b22378a';p.fillRect(0,0,640,360);
    const body=new Set(frame.marks.body.map(point=>point.join()));
    for(const type of ['body','gear','shadow'])for(const pos of frame.marks[type]){
      p.fillStyle=type==='body'?'#78ffd4':type==='shadow'?'#eeeaff':body.has(pos.join())?'#ff1485':'#ffbc3c';
      p.fillRect(pos[0],pos[1],1,1);
    }
  }
  const c=plate.querySelector('canvas');c.width=640;c.height=360;
  const ctx=c.getContext('2d');ctx.imageSmoothingEnabled=false;
  ctx.drawImage(source,x,y,w,h,0,0,640,360);
  plate.querySelector('span').textContent=frame.clear?'Shot clear':'Blocked · #'+frame.box;
  const m=frame.marks;
  plate.querySelector('.desc').textContent=m.body.length+' body · '+m.gear.length+' gear · '+frame.rgbaPixels+' px changed';
}
async function draw(){
  const id=++ticket, key=select.value, group=selected();
  const pair=[0,shift].map(step=>data.frames[key+'@'+step]);
  const images=await Promise.all(pair.map(async f=>{
    const img=new Image();img.src=f.file;await img.decode();return img;
  }));
  if(ticket!==id)return;
  const rect=crop(pair);
  for(const b of el('move').children)b.setAttribute('aria-pressed',Number(b.dataset.offset)===shift);
  for(const tab of ['wide','zoom','parts'])el(tab).setAttribute('aria-pressed',tab===lens);
  el('legend').textContent=lens==='parts'?rect[4]+'× · Mint body, gold gear, pink overlap, white boot shadow.':
    rect[4]+'× · Original colours. The detail frame follows the same rectangle in both images.';
  el('shift').textContent='After · '+fmt(shift)+' cm';
  pair.forEach((f,i)=>render(plates[i],f,images[i],rect));
  const [a,b]=pair;
  el('summary').textContent=group.samples?group.samples+' of 22 original samples · panel '+group.panel:'Clear control · '+name(key).split(' · ').slice(-2).join(' · ');
  const explain=b.marks.shadow.length?'Only the boot shadow changes colour after this step.':
    !b.clear&&!b.mesh?'Here the centre ray clears the opaque art but stops at the simplified collision box.':
    !b.clear&&b.marks.body.length?'The centre still hits cover. A visible body edge does not guarantee a clear shot.':
    b.clear?'The shifted line to the torso is clear.':
    b.marks.gear.length?'Only the weapon reaches the visible edge. The torso stays behind cover.':
    'Cover hides the rival at this position.';
  el('note').textContent=explain+(group.keys.length===2?' Both team assignments use identical poses and masks.':'');
  for(const [i,id] of ['body','gear'].entries()){
    el(id).replaceChildren();
    for(const tag of Object.keys(a.scale)){
      const row=el(id).insertRow();
      for(const value of [tag.replace('webgl-','WebGL · ').replace('canvas-','Canvas · '),a.scale[tag][i],b.scale[tag][i]])
        row.insertCell().textContent=value;
    }
  }
  document.body.dataset.ready=[key,shift,lens].join(':');
}
for(const id of ['wide','zoom','parts'])el(id).onclick=()=>{lens=id;draw()};
select.onchange=()=>{shift=selected().panel===29?-150:selected().samples?150:-50;draw()};
draw();
</script></html>"""


def verify(work, report):
    d = work/'sealed'
    errors, results = [], []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for width in (320, 1240):
            page = browser.new_page(viewport=dict(width=width, height=800), offline=True)
            page.on('pageerror', lambda err: errors.append(str(err)))
            page.goto((d/'index.html').resolve().as_uri())
            page.wait_for_function('()=>document.body.dataset.ready')
            result = page.evaluate("""async()=>{
                let states=0;
                for(const key of Object.keys(data.groups)){
                  select.value=key;
                  for(const n of data.offsets)for(const l of ['wide','zoom','parts']){
                    shift=n;lens=l;await draw();
                    const f=data.frames[key+'@'+n],bounds=crop([data.frames[key+'@0'],f]);
                    const [x,y,w,h]=bounds;
                    for(const [u,v] of Object.values(f.marks).flat()){
                      if(u<x || u>=x+w || v<y || v>=y+h)throw Error('Detail clips a marker');
                    }
                    if(document.documentElement.scrollWidth>innerWidth ||
                       document.body.dataset.ready!==[key,n,l].join(':'))throw Error(key);
                    states++;
                  }
                }
                return {width:innerWidth,states};
            }""")
            assert result == dict(width=width, states=len(report['frames'])*3)
            results.append(result)
            page.close()
    assert not errors, errors
    write(d/'gallery.json', dict(offline=True, checks=results, errors=errors))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('nav', type=Path)
    parser.add_argument('probes', type=Path)
    parser.add_argument('work', type=Path)
    args = parser.parse_args()
    ledger = args.nav/'poses.json'
    capture(args.url, ledger, args.work/'raw')
    write(args.work/'shadow.json', shadows(args.url, load(ledger)))
    verify(args.work, assemble(args.nav, args.probes, args.work))
