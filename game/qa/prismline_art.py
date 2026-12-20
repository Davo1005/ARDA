"""Prismline. Paired native actor views of the crossing on every map and the narrow Opal shot."""
import argparse
import base64
import gzip
import json
import math
from pathlib import Path
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write

ARCHIVE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/rivetline'
OPAL = 'opal-viaduct'
# The two C6/A7 assignments are identical here. Verify equality before
# using the same output file for both. Use the previous release's captured
# 60 Hz cameras and the actual presented rivals rather than placing boxes.
CONTROL = [('c6-a7-ab', 6), ('c6-a8-ab', 177), ('c3-a6-ba', 236),
           ('c8-a8-ab', 8), ('c1-a3-ab', 236), ('c3-a6-ab', 235)]
MODES = ('WebGL', 'Canvas')


def feeds():
    sectors = json.loads((ARCHIVE / 'crossings.json').read_bytes())['sectors']
    assert len(sectors) == len({s['key'] for s in sectors}) == 24
    edges = json.loads(gzip.decompress((ARCHIVE / 'motion/edge-poses.json.gz').read_bytes()))
    return sectors, edges


def opal(edges, report):
    extras = [('c6-a7-ab', tick) for tick in (388, 389, 390)]
    for group, tick in extras + CONTROL:
        cyan, amber, marks = group.split('-')
        focus = tick in (388, 389, 390)
        for seat in (cyan, amber):
            path = f'{group}/{seat}/{tick}'
            q, row = edges['poses'][path], edges['labels'][path]
            if focus:
                reverse = path.replace('-ab/', '-ba/')
                assert q == edges['poses'][reverse]
                assert row['pulse'] == edges['labels'][reverse]['pulse'] == (tick == 389)
            for active in ((False, True) if focus else (True,)):
                key = f'{marks}-{cyan}{amber}-{seat}-aim-{tick}' + ('-held' if active else '')
                report['poses'][key] = dict(q, active=active)
                report['details'][key] = dict(row, world=OPAL, focus=focus, active=active)
                if focus:
                    report['aliases']['ba-'+key[3:]] = key


def crossings(page, sector, template, report):
    world = sector['key']
    endpoints = [sector['stops'][1], sector['returnApproach']['stop']]
    players = []
    for source, pos in zip(template, endpoints, strict=True):
        x, z = pos['x'], pos['z']
        y = page.evaluate("""([x,z])=>{
          if(view.layout.blocks.some(b=>Math.abs(x-b.x)<b.w/2+.45 && Math.abs(z-b.z)<b.d/2+.45))
            throw Error('Crossing position blocked '+view.world);
          return view.floorAt.heightAt.supportAt(x,z)??0;
        }""", [x, z])
        players.append(dict(source, x=x, y=y, z=z, torsoY=y+1.21, yaw=pos['yaw'], isMoving=False,
                            walkPhase=0, walkAmount=0, crouching=False))
    for i, direction in enumerate(('out', 'back')):
        key = f'sweep-{world}-{direction}'
        camera, other = players[i], players[1-i]
        yaw = math.atan2(other['x']-camera['x'], other['z']-camera['z'])
        assert abs(math.cos(yaw-camera['yaw'])-1) < .0001
        report['poses'][key] = dict(camera=camera, actors=[other], target=other['id'], active=True, timeMs=4500)
        report['details'][key] = dict(world=world, name=sector['name'], direction=direction,
                                      active=True, seat=camera['id'], focus=False)


LOAD = """async world=>{
  const arena=await (await fetch('/api/arena?world='+world)).json();
  if(arena.world!==world) throw Error('Wrong layout '+world);
  await view.setArena(arena);
  if(!view.depot?.gl || !view.scene)throw Error('Missing scene '+world);
  // The scene can start drawing procedural fallback tiles before the
  // material atlas has decoded. Compare the same fully loaded finishes.
  const urls=new Set([view.scene.surfaceAtlas?.url,
    ...Object.values(view.scene.materials).map(m=>m.surface?.tileUrl)].filter(Boolean));
  await Promise.all([...urls].map(async url=>{
    const img=new Image();img.src=url;await img.decode();
  }));
  if(urls.size)await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
  if(world==='depot'){
    for(let i=0;!view.depot.atlas && i<100;i++)await new Promise(r=>setTimeout(r,15));
    if(!view.depot.atlas)throw Error('Missing depot atlas');
  }
  if(view.art.skyline || view.scene.skylineUrl){
    for(let i=0;!view.skyline && i<100;i++)await new Promise(r=>setTimeout(r,15));
    if(!view.skyline)throw Error('Skyline unavailable '+world);
  }
  view.canvas.style.cssText='width:640px;height:360px;display:block';
  view.smoothSmallScreens=false;
  view.environmentDetail=1;
  return arena.mapRevision;
}"""


FRAME = """({q,gpu})=>{
  const {canvas,depot}=view,w=640,h=360;
  const copy=document.createElement('canvas');copy.width=w;copy.height=h;
  const reader=copy.getContext('2d',{willReadFrequently:true});reader.globalCompositeOperation='copy';
  const frame=actors=>{
    view.movement.reset();depot.lastView=null;
    view.render(q.camera,actors,q.camera.yaw,q.timeMs,q.active,[],[],[],null);
    if(canvas.width!==w || canvas.height!==h || depot.gl.getError() ||
       (gpu ? view.software : !view.software))throw Error('Unexpected renderer or viewport');
    reader.drawImage(canvas,0,0);
    return reader.getImageData(0,0,w,h).data;
  };
  // Empty reference and the occupied scene use the same instant. The final
  // photograph is the regular game output, with no tinting or face edits.
  view.software=null;
  view.depot=gpu?depot:null;
  try{
    frame([]);
    const base=frame([]),image=frame(q.actors);
    const support=[],salient=[];
    for(let i=0;i<image.length;i+=4){
      const v=Math.max(Math.abs(image[i]-base[i]),Math.abs(image[i+1]-base[i+1]),Math.abs(image[i+2]-base[i+2]));
      if(v)support.push(i/4);
      if(v>=32)salient.push(i/4);
    }
    return {pixels:canvas.toDataURL('image/png').split(',')[1],support,salient};
  }finally{view.depot=depot;}
}"""


def capture(url, output):
    output.mkdir(exist_ok=True, parents=True)
    sectors, edges = feeds()
    report = dict(poses={}, details={}, aliases={}, revisions={}, masks={mode: {} for mode in MODES})
    opal(edges, report)
    template = [edges['poses'][f'c6-a7-ab/{s}/389']['camera'] for s in ('c6', 'a7')]
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page = browser.new_page(viewport=dict(width=640, height=360))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        for sector in sorted(sectors, key=lambda s: s['key'] != OPAL):
            world = sector['key']
            report['revisions'][world] = page.evaluate(LOAD, world)
            crossings(page, sector, template, report)
            for mode in MODES:
                for key, info in report['details'].items():
                    if info['world'] != world:
                        continue
                    data = page.evaluate(FRAME, dict(q=report['poses'][key], gpu=mode == 'WebGL'))
                    (output / f'{mode.lower()}-{key}.png').write_bytes(base64.b64decode(data.pop('pixels')))
                    report['masks'][mode][key] = data
            print(world, report['revisions'][world][:12], flush=True)
    assert len(report['poses']) == 72 and len(report['aliases']) == 12
    (output / 'raw.json.gz').write_bytes(gzip.compress(json.dumps(report).encode(), mtime=0))


# Read identical PNG pixels for image metrics and scale only the photographic
# crops. No overlay, colour substitution, post-processing or HUD changes.
BOARD = """async ({left,right,title,detail,scale,reference})=>{
  const load=async url=>{const img=new Image();img.src=url;await img.decode();return img};
  const [a,b]=await Promise.all([load(left),load(right)]);
  const c=document.createElement('canvas');c.width=1282;c.height=400;
  const g=c.getContext('2d',{willReadFrequently:true});g.imageSmoothingEnabled=false;
  g.fillStyle='#101c23';g.fillRect(0,0,c.width,c.height);
  const w=2*Math.floor(320/scale),h=2*Math.floor(180/scale);
  for(const [i,image] of [a,b].entries()){
    if(image.width!==640||image.height!==360)throw Error('Unexpected native frame');
    const x=642*i;
    g.fillStyle=i?'#91ffd6':'#ccdadf';g.font='600 16px system-ui';
    g.fillText((reference?['GPU BEFORE','CANVAS AFTER']:['BEFORE','AFTER'])[i],x+14,26);
    g.fillStyle='#f6f9fa';g.fillText(title+(scale===1?'':' · '+scale+'×'),x+(reference?148:102),26);
    g.drawImage(image,320-w/2,180-h/2,w,h,x+320-scale*w/2,220-scale*h/2,scale*w,scale*h);
  }
  const rgb=x=>g.getImageData(x,40,640,360).data;
  const first=rgb(0),second=rgb(642);
  let changed=0,distinct=0,outside=0;
  for(let j=0;j<first.length;j+=4){
    const shift=Math.max(Math.abs(first[j]-second[j]),Math.abs(first[j+1]-second[j+1]),
                         Math.abs(first[j+2]-second[j+2]));
    if(shift){
      changed++;
      const x=(j/4)%640,y=Math.floor(j/2560);
      if(x<275 || x>=365 || y<135 || y>=225)outside++;
    }
    if(shift>=32)distinct++;
  }
  const result={changed,distinct,outside,photo:c.toDataURL('image/jpeg',.97).split(',')[1]};
  if(detail)result.equal=!!window.last && first.every((v,i)=>v===window.last.a[i]&&second[i]===window.last.b[i]);
  if(scale>1)window.last={a:first,b:second};
  return result;
}"""


def thumbnail(page, left, right, output, filename, title, scale=1, reference=False, reuse=None):
    def png(path):
        return 'data:image/png;base64,' + base64.b64encode(path.read_bytes()).decode()
    data = page.evaluate(BOARD, dict(left=png(left), right=png(right), title=title, scale=scale,
                                     reference=reference, detail=bool(reuse)))
    jpeg = base64.b64decode(data.pop('photo'))
    if reuse and data.get('equal'):
        return reuse, data
    (output / filename).write_bytes(jpeg)
    return filename, data


def counts(a, b, ref):
    old, new, gpu = (set(v['support']) for v in (a, b, ref))
    return dict(before=len(old), after=len(new), beforeStrong=len(a['salient']), afterStrong=len(b['salient']),
                lost=len(old-new), gained=len(new-old), gpu=len(gpu),
                gpuOverlapBefore=len(old & gpu), gpuOverlapAfter=len(new & gpu))


def compare(before, after, output, urls):
    output.mkdir(exist_ok=True, parents=True)
    a, b = [json.loads(gzip.decompress((folder/'raw.json.gz').read_bytes())) for folder in (before, after)]
    report = dict(photos=[], crops=[], references={}, renders={}, before=a['revisions'][OPAL],
                  after=b['revisions'][OPAL], issues=[])
    for field in ('poses', 'details', 'aliases'):
        assert a[field] == b[field], field
        report[field] = a[field]
    assert len(a['revisions']) == len(b['revisions']) == 24
    report['beforeRevisions'], report['afterRevisions'] = a['revisions'], b['revisions']
    # A map can reference the common software renderer. Check each complete
    # layout independently of the revision hash contributed by those imports.
    for world in a['revisions']:
        layouts = []
        for url, capture_data in zip(urls, (a, b), strict=True):
            with urlopen(url.rstrip('/')+'/api/arena?world='+world, timeout=10) as response:
                layout = json.load(response)
            assert layout.pop('mapRevision') == capture_data['revisions'][world]
            layouts.append(layout)
        assert layouts[0] == layouts[1], world
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page = browser.new_page()
        for mode in MODES:
            shots = report['renders'][mode] = {}
            for key, label in report['details'].items():
                name = f'{mode.lower()}-{key}'
                old, new = before/(name+'.png'), after/(name+'.png')
                title = f'{mode} · ' + key.upper().replace('-', ' ')
                row = counts(a['masks'][mode][key], b['masks'][mode][key], a['masks']['WebGL'][key])
                filename, image = thumbnail(page, old, new, output, name+'.jpg', title)
                shots[key] = dict(row, photo=filename, **image)
                report['photos'].append(filename)
                if mode == 'WebGL' and (image['changed'] or row['lost'] or row['gained']):
                    report['issues'].append(f'Unexpected GPU change at {key}')
                if image['outside']:
                    report['issues'].append(f'{mode} changed beyond focus at {key}')
                if 'direction' in label and min(row['before'], row['after']) == 0:
                    report['issues'].append(f'Missing actor on {mode} {key}')
                if 'tick' not in label:
                    continue
                held = label['active'] and label['focus']
                original = key.removesuffix('-held')
                crop, _ = thumbnail(page, old, new, output, 'crop-'+name+'.jpg',
                                    title.removesuffix(' HELD') if label['focus'] else title, scale=4,
                                    reuse=shots[original]['crop'] if held else None)
                shots[key]['crop'] = crop
                if crop not in report['crops']:
                    report['crops'].append(crop)
        for key, label in report['details'].items():
            if not label['focus']:
                continue
            gpu = before/f'webgl-{key}.png'
            sw = after/f'canvas-{key}.png'
            original = key.removesuffix('-held')
            filename, _ = thumbnail(page, gpu, sw, output, f'gpu-{key}.jpg',
                                    original.upper().replace('-', ' '), scale=12, reference=True,
                                    reuse=report['references'].get(original))
            report['references'][key] = filename
            row = report['renders']['Canvas'][key]
            if label['tick'] == 389 and (not row['after'] or not row['gpuOverlapAfter']):
                report['issues'].append(f'No restored actor at {key}')
    report['method'] = (
        'Normal game frames at 640 × 360. Identical AB and BA Opal poses verified before reusing images. '
        'The 24 crossings pair standing rivals at opposite saved approaches in both directions. '
        'Held indicates an active viewer with equipment. Actor support counts RGB changes versus the '
        'same scene without the rival, including any visible equipment and shadow. Strong requires at least '
        '32 levels in one channel. Outside counts shifts beyond the central 90 × 90 pixels. '
        'GPU overlap counts matching occupied samples on the original WebGL frame. '
        '4× and 12× crops use integer nearest-neighbour scaling and reuse identical pairs. '
        'The 12× comparison is original WebGL versus updated Canvas.')
    write(output / 'prismline.json', report)
    support = json.dumps(dict(before=a['masks'], after=b['masks']), separators=(',', ':')).encode()
    (output / 'support.json.gz').write_bytes(gzip.compress(support, mtime=0))
    assert len(report['photos']) == 144 and len(report['references']) == 12
    assert not report['issues'], report['issues']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('work', type=Path)
    args = parser.parse_args()
    capture(args.before, args.work/'before')
    capture(args.after, args.work/'after')
    compare(args.work/'before', args.work/'after', args.work/'sealed', (args.before, args.after))
