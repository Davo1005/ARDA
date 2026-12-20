"""Rainfold. Compare both renderers on the atlas, both sides of the ninth tray and the pump."""
import argparse
import base64
import hashlib
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from equipment_comparison import CAPTURE
from glint_capture import VIEWS
from rain_tray_check import DRIPLINE_SELECT
from prismline_art import LOAD, MODES

WORLD = 'rain-gardens'
ATLAS = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/glint/atlas.json'
STOPS = ('front', 'crew', 'machine')
PREPARE = LOAD.replace('width:640px;height:360px', 'width:960px;height:540px')
EXTRA = {
    'hidden': dict(name='Hidden tray', x=-1.32, y=0, z=8.86, yaw=-1.17, lowPanel=True),
    'reverse': dict(name='Ninth tray from the north', x=-5.5, y=0, z=13.95, yaw=math.pi, lowPanel=True),
    'stitch': dict(name='Canvas stitching', x=-5.5, y=0, z=15.2, yaw=math.pi, lowPanel=True),
    'wheel': dict(name='Handwheel', x=-15.55, y=0, z=7.2, yaw=math.atan2(3.55, 3.404)),
    'outlet': dict(name='Locked outlet', x=-12, y=0, z=14.7, yaw=math.pi, lowPanel=True),
    'gauge': dict(name='Rain gauge', x=-7.8, y=0, z=-34, yaw=.29, detailHeight=5.85)
}

SHOT = """async ({pose,zoom,gpu})=>{
  const {canvas,depot}=view;
  if(view.layout.blocks.some(b=>Math.abs(pose.x-b.x)<b.w/2+.45 &&
    Math.abs(pose.z-b.z)<b.d/2+.45 && b.h>pose.y))throw Error('Blocked camera '+pose.name);
  const camera={id:'field-camera',x:pose.x,y:zoom===2&&pose.detailHeight?pose.detailHeight:0,
    z:pose.z,yaw:pose.yaw,crouching:zoom===2 && !!pose.lowPanel};
  view.exploreMagnified=zoom===2;
  view.depot=gpu?depot:null;
  try{
    for(let i=0;i<2;i++){
      view.movement.reset();depot.lastView=null;
      view.render(camera,[],camera.yaw,4500,false,[],[],[],null);
      await new Promise(requestAnimationFrame);
    }
    if(canvas.width!==960||canvas.height!==540||depot.gl.getError()||
      (!gpu && !view.software))throw Error('Raster unavailable');
    const pixels=view.ctx.getImageData(0,0,960,540);
    const hash=await crypto.subtle.digest('SHA-256',pixels.data);
    const encode=type=>canvas.toDataURL('image/'+type,.91).split(',')[1];
    return {rgba:Array.from(new Uint8Array(hash),i=>i.toString(16).padStart(2,'0')).join(''),
      photo:encode('webp'),raw:encode('png')};
  }finally{view.depot=depot}
}"""


def capture(url, folder):
    folder.mkdir(exist_ok=True, parents=True)
    atlas = json.loads(ATLAS.read_bytes())['sectors'][WORLD]
    report = dict(poses={}, renders={}, atlas={})
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page = browser.new_page(viewport=dict(width=960, height=540))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        report['revision'] = page.evaluate(PREPARE, WORLD)
        poses = page.evaluate(VIEWS, WORLD)
        for tag, pose, old in zip(STOPS, poses, atlas['poses'], strict=True):
            assert all(pose[k] == old[k] for k in ('name', 'x', 'y', 'z', 'yaw')), tag
            report['poses'][tag] = pose
        report['poses'].update(EXTRA)
        for mode in MODES:
            shots = report['renders'][mode] = {}
            for tag, pose in report['poses'].items():
                for zoom in {'reverse': (1,), 'stitch': (2,)}.get(tag, (1, 2)):
                    key = f'{tag}-{zoom}x'
                    name = f'{mode.lower()}-{key}'
                    frame = page.evaluate(SHOT, dict(pose=pose, gpu=mode=='WebGL', zoom=zoom))
                    raw = base64.b64decode(frame['raw'])
                    photo = base64.b64decode(frame['photo'])
                    (folder/(name+'.png')).write_bytes(raw)
                    (folder/(name+'.webp')).write_bytes(photo)
                    shots[key] = dict(rgba=frame['rgba'], webp=hashlib.sha256(photo).hexdigest())
                    if zoom == 1 and tag in STOPS and mode == 'WebGL':
                        report['atlas'][tag] = shots[key]['webp'] == atlas['poses'][STOPS.index(tag)]['photos']['now']['sha256']
            print(folder, mode, len(shots), report['atlas'], flush=True)
        if page.evaluate("()=>!!view.scene.hiddenTrayScene"):
            lifted(page, folder, report)
    write(folder/'frames.json', report)

CHANGE = """position=>{
  window.cycle??=view.scene.hiddenTrayScene;
  window.normal??=view.scene;
  const scene=cycle(position);
  if((position===1)!==(scene===normal))throw Error('Unexpected cloth state');
  view.depot.setScene(scene,view.world);
  view.scene=scene;
  view.software=null;
}"""


def lifted(page, folder, report):
    captures = report['lifted'] = {}
    page.evaluate(CHANGE, 2)
    try:
        for mode in MODES:
            captures[mode] = {}
            for key, row in report['renders'][mode].items():
                tag, zoom = key.split('-')
                if tag not in ('hidden', 'reverse', 'stitch'):
                    continue
                pose = report['poses'][tag]
                assert page.evaluate('p=>view.scene.facingTray(p)', pose)
                frame = page.evaluate(SHOT, dict(pose=pose, gpu=mode=='WebGL', zoom=int(zoom[0])))
                assert row['rgba'] != frame['rgba'], (mode, key)
                name = f'{mode.lower()}-{key}-lifted'
                for field, ext in [('photo', 'webp'), ('raw', 'png')]:
                    (folder/f'{name}.{ext}').write_bytes(base64.b64decode(frame[field]))
                captures[mode][key] = frame['rgba']
    finally:
        page.evaluate(CHANGE, 1)
    for mode, keys in captures.items():
        for key in keys:
            tag, zoom = key.split('-')
            frame = page.evaluate(SHOT, dict(pose=report['poses'][tag], gpu=mode=='WebGL', zoom=int(zoom[0])))
            assert frame['rgba'] == report['renders'][mode][key]['rgba'], ('restored', mode, key)

def controls(url, folder):
    # Reuse the original Dripline exposure tests for the unchanged intake
    # and reader at three detail levels. No tints are used for the gallery.
    probes = {
        'wheel': ['needle', 'wheel', 'tap'],
        'outlet': ['lens', 'top', 'middle', 'bottom', 'lock'],
    }
    report = {}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        for mode in MODES:
            page = browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            page.evaluate(LOAD.replace('width:640px;height:360px','width:800px;height:450px'), WORLD)
            report[mode] = []
            for name, tags in probes.items():
                capture_tags = 'const tags=' + json.dumps(tags) + ';'
                probe = CAPTURE.replace('/* TAGS */', capture_tags).replace('/* SELECT */', DRIPLINE_SELECT)
                result = page.evaluate(probe, dict(world=WORLD, poses={name: EXTRA[name]},
                                                   canvas=mode=='Canvas', updated=True))
                rows = result['features']
                assert len(rows) == 6
                for row in rows:
                    assert min(row[tag] for tag in tags) >= 4, row
                    if name == 'outlet':
                        assert [row['groups'][k] for k in ('top', 'middle', 'bottom')] == [3, 3, 2], row
                report[mode].extend(rows)
            page.close()
    write(folder/'controls.json', report)


def difference(first, second):
    with Image.open(first) as a, Image.open(second) as b:
        assert a.size == b.size == (960, 540)
        r, g, blue = ImageChops.difference(a.convert('RGB'), b.convert('RGB')).split()
        delta = ImageChops.lighter(ImageChops.lighter(r, g), blue)
        histogram = delta.histogram()
        return dict(changed=sum(histogram[1:]), strong=sum(histogram[32:]), bounds=delta.getbbox())


def compare(work):
    out = work/'sealed'
    out.mkdir(exist_ok=True, parents=True)
    editions = ('before', 'after')
    a, b = [json.loads((work/edition/'frames.json').read_bytes()) for edition in editions]
    assert a['revision'] != b['revision']
    assert a['poses'] == b['poses'] and all(a['atlas'].values())
    readings = [json.loads((work/edition/'controls.json').read_bytes()) for edition in editions]
    assert readings[0] == readings[1], 'Intake or regulator exposure changed'
    report = dict(before=a['revision'], after=b['revision'], poses=a['poses'], renders={},
                  photos=[], controlReadings=readings[0], glintAtlasMatch=a['atlas'])
    sources = {}
    for mode in MODES:
        shots = report['renders'][mode] = {}
        for key, old in a['renders'][mode].items():
            new = b['renders'][mode][key]
            name = mode.lower()+'-'+key
            shot = shots[key] = difference(*(work/side/(name+'.png') for side in editions))
            shot['pose'] = key.rsplit('-', 1)[0]
            shot['rgba'] = [old['rgba'], new['rgba']]
            if shot['pose'] in ('wheel', 'outlet'):
                assert shot['changed'] == 0, key
            if key in b['lifted'][mode]:
                base = work/'after'
                delta = difference(base/(name+'.png'), base/(name+'-lifted.png'))
                filename = name+'-lifted.webp'
                (out/filename).write_bytes((base/filename).read_bytes())
                report['photos'].append(filename)
                shot['lifted'] = dict(file=filename, rgba=b['lifted'][mode][key], **delta)
                assert delta['strong'] > 25, key
            assert (shot['changed'] == 0) == (old['rgba'] == new['rgba']), key
            for side, frame in zip(editions, (old, new), strict=True):
                data = (work/side/(name+'.webp')).read_bytes()
                digest = hashlib.sha256(data).hexdigest()
                assert digest == frame['webp']
                if digest not in sources:
                    filename = name+'-'+side+'.webp'
                    (out/filename).write_bytes(data)
                    sources[digest] = filename
                    report['photos'].append(filename)
                shot[side] = sources[digest]
        print(mode, {key: row['strong'] for key, row in shots.items()})
        assert len(shots) == 16
        for tag in ('front', 'crew', 'machine', 'hidden', 'reverse', 'stitch'):
            assert all(v['strong'] > 0 for v in shots.values() if v['pose'] == tag), tag
    report['method'] = (
        'Compare Glint and Rainfold at 960 × 540 and 4500 ms using the game renderers. '
        'The three normal WebGL atlas views match the Glint WebP hashes before editing. '
        'Changed counts any RGB difference at the raw frame. Strong counts a difference '
        'of at least 32 levels in one channel. Matching WebPs share one file. '
        'Lifted compares the Rainfold cloth states. Lowering must restore every original raw pixel. '
        'For the north face use z 13.95 at 1× and the original stitching inspection at '
        'z 15.2 at 2×. Low panels use a crouched camera at 2×. The pump and regulator '
        'colour tests use the original 800 × 450 Dripline settings, separate from the photos.')
    write(out/'rainfold.json', report)
    (out/'index.html').write_text(GALLERY.replace('/*DATA*/', json.dumps(report, separators=(',', ':'))),
                                  encoding='utf-8')
    return report


GALLERY = """<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Rainfold · Rain Gardens · ARDA</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#f2f1e7;color:#103635;font:16px/1.45 system-ui,sans-serif;--deep:#0c3535;--sun:#ffcf7c}
main,nav,header section{width:min(95%,1360px);margin:auto}
header{color:#f6f4e7;background:var(--deep)}
nav,.bar,.group,figcaption{display:flex;align-items:center;justify-content:space-between;gap:8px}
nav{padding:12px 0;color:#a9eddb;font-size:14px;border-bottom:1px solid #3a605b}
b{color:var(--sun)}
header section{padding:22px 0}
h1,h2,p{margin:0}
h1{letter-spacing:-.04em;line-height:1.15;font-size:clamp(28px,4vw,46px)}
h2{font-size:20px;letter-spacing:-.02em}
header p{margin-top:9px;max-width:74ch;color:#d5ebe2}
a{color:inherit;text-underline-offset:4px}
.bar{margin:18px 0;flex-wrap:wrap}
.group{min-width:0;gap:4px}
button,select{font:inherit;color:var(--deep);cursor:pointer;min-height:44px;border-radius:5px;
 border:1px solid #99aba2;background:#fffdf3;padding:7px 13px;min-width:0}
button[aria-pressed=true]{background:#125951;color:#fff;border-color:#125951}
button:focus-visible,select:focus-visible{outline:3px solid #dd722a;outline-offset:2px}
select{flex:1}
#pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}
figure{margin:0;background:var(--deep);color:#f8f7ef;border-radius:6px;overflow:hidden}
figcaption{padding:9px 12px;font-size:14px}
img{display:block;width:100%;height:auto}
#note{color:#395856;font-size:15px}
aside{padding:18px 0;border-top:1px solid #b9c8ba;font-size:15px}
[hidden]{display:none!important}
@media(max-width:800px){
 #pair{grid-template-columns:1fr}
 .group{flex:1} .group:first-child{flex:0 0 100%}.group:first-child button{flex:none;width:44px}
 button{flex:1}button,select{font-size:14px;padding:5px 8px}
 .bar{gap:7px;margin:12px 0} header section{padding:14px 0}header p{font-size:14px}
}
</style></head>
<body>
<header><nav><span><b>ARDA</b> / Rainfold</span><a href="../README.md">Field notes ↗</a></nav>
<section><h1>The hidden ninth tray</h1>
<p>The scanner counts eight green cells. Look beneath the centre drawer, then follow the droplet back to the growers’ chest.</p></section></header>
<main>
<div class="bar">
<div class="group"><button id="prev" aria-label="Previous angle">←</button>
<select id="angle" aria-label="Camera"></select><button id="next" aria-label="Next angle">→</button></div>
<div class="group" role="group" aria-label="Renderer"><button id="WebGL">WebGL</button><button id="Canvas">Canvas</button></div>
<div class="group" role="group" aria-label="Lens"><button id="wide">1×</button><button id="close">2×</button></div>
</div>
<div class="bar" id="tray"><button id="lift">Lift cloth</button><span id="hint">Inspect the ninth tray</span></div>
<div id="pair">
<figure><figcaption><b id="left">Before · Glint</b><a id="a">Open image ↗</a></figcaption><img id="old" width="960" height="540"></figure>
<figure><figcaption><b id="right">After · Rainfold</b><a id="b">Open image ↗</a></figcaption><img id="new" width="960" height="540"></figure>
</div>
<div class="bar" aria-live="polite"><h2 id="caption"></h2><p id="note"></p></div>
<aside>
<p id="reading"></p>
<p>Each pair uses the same camera and clock. Counts compare the uncompressed 960 × 540 images. <a href="rainfold.json">Measurements</a></p></aside>
</main>
<script>
const data=/*DATA*/;
const el=id=>document.getElementById(id), angles=['hidden','reverse','crew','machine','front','wheel','outlet','gauge'];
let mode='WebGL',zoom=2,openTray=false;
const name=tag=>data.poses[tag].name;
for(const tag of angles)el('angle').add(new Option(name(tag),tag));
function draw(){
  const tag=el('angle').value, stop=tag==='reverse'&&zoom===2?'stitch':tag;
  const row=data.renders[mode][stop+'-'+zoom+'x'];
  if(!row.lifted)openTray=false;
  el('tray').hidden=!row.lifted;
  el('lift').textContent=openTray?'Lower cloth':'Lift cloth';
  el('hint').textContent=openTray?'Look for a pink cosmos.':'Inspect the ninth tray.';
  el('left').textContent=openTray?'Cloth down':'Before · Glint';
  el('right').textContent=openTray?'Cloth lifted':'After · Rainfold';
  el('old').src=el('a').href=openTray?row.after:row.before;
  el('new').src=el('b').href=openTray?row.lifted.file:row.after;
  el('old').alt=el('left').textContent+' · '+name(stop);
  el('new').alt=el('right').textContent+' · '+name(stop);
  const diff=openTray?row.lifted:row;
  el('caption').textContent=name(stop)+' · '+mode+' · '+zoom+'×';
  el('note').textContent=diff.changed.toLocaleString('en-US')+' changed pixels · '+diff.strong.toLocaleString('en-US')+' by 32 levels or more';
  const control=['wheel','outlet'].includes(tag);
  el('reading').textContent=control?'The pump wheel, eight indicator lights and sealed outlet pass the same visibility tests at all three detail levels.':
    tag==='reverse'?'At 2× the camera steps back from the rack to keep the full water seal in view.':
    tag==='hidden'?'At 2× the camera crouches to inspect the lower tray.':'';
  for(const id of ['WebGL','Canvas','wide','close'])el(id).setAttribute('aria-pressed',id===mode||id===(zoom===1?'wide':'close'));
}
function route(){
  const tag=location.hash.slice(1);
  el('angle').value=angles.includes(tag)?tag:'hidden';
  draw();
}
el('angle').onchange=()=>{location.hash=el('angle').value};
for(const [id,n] of [['prev',-1],['next',1]])el(id).onclick=()=>{
  location.hash=angles[(el('angle').selectedIndex+n+angles.length)%angles.length];
};
for(const id of ['WebGL','Canvas'])el(id).onclick=()=>{mode=id;draw()};
el('lift').onclick=()=>{openTray=!openTray;draw()};
el('wide').onclick=()=>{zoom=1;draw()};
el('close').onclick=()=>{zoom=2;draw()};
addEventListener('hashchange',route);route();
</script></body></html>"""


def verify(folder, report):
    results, issues = [], []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for width in (320, 1240):
            page = browser.new_page(viewport=dict(width=width, height=800), offline=True)
            page.on('pageerror', lambda error: issues.append(str(error)))
            page.goto((folder/'index.html').resolve().as_uri())
            results.append(page.evaluate("""async expected=>{
              const shots=new Set(),images=['old','new'].map(el);
              async function ready(){
                await Promise.all(images.map(img=>img.decode()));
                if(document.documentElement.scrollWidth>innerWidth || images.some(img=>img.width<250))
                  throw Error('Photo layout');
              }
              await ready();
              let pairs=0;
              for(let i=0;i<8;i++){
                for(const m of ['WebGL','Canvas'])for(const [z,button] of [[1,'wide'],[2,'close']]){
                  el(m).click();el(button).click();await ready();
                  const tag=angles[i]==='reverse'&&z===2?'stitch':angles[i];
                  const pair=expected[m][tag+'-'+z+'x'];
                  for(const [img,name] of [[images[0],pair.before],[images[1],pair.after]]){
                    if(!img.src.endsWith('/'+name)||img.naturalWidth!==960||img.naturalHeight!==540)
                      throw Error('Wrong plate '+name);
                    shots.add(name);
                  }
                  pairs++;
                  if(pair.lifted){
                    el('lift').click();await ready();
                    if(!images[1].src.endsWith('/'+pair.lifted.file)||!images[0].src.endsWith('/'+pair.after))
                      throw Error('Lifted cloth mismatch');
                    shots.add(pair.lifted.file);pairs++;
                    el('lift').click();await ready();
                  }
                }
                const moved=new Promise(resolve=>addEventListener('hashchange',resolve,{once:true}));
                el('next').click();
                await moved;await ready();
              }
              return {width:innerWidth,pairs,files:shots.size,wrap:el('angle').value==='hidden'};
            }""", report['renders']))
            page.close()
            assert results[-1] == dict(width=width, pairs=40, files=len(report['photos']), wrap=True)
    assert not issues, issues
    write(folder/'gallery.json', dict(offline=True, results=results, issues=issues))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('work', type=Path)
    args = parser.parse_args()
    for edition, url in [('before', args.before), ('after', args.after)]:
        capture(url, args.work/edition)
        controls(url, args.work/edition)
    verify(args.work/'sealed', compare(args.work))
