"""Sunshower. Record signed A7→C6 movement crops and pair native hits with body coverage."""
import argparse
import base64
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from frontline_render_check import OPEN, write
from prismline_art import LOAD

TRACKS = [f'{model}/{stance}/{movement}' for movement in ('both', 'solo')
          for stance in ('SC', 'CC', 'SS', 'CS') for model in ('fitter', 'wayfinder')]
MODES = ('webgl-800', 'webgl-360', 'canvas-800', 'canvas-360')

# Copy the centre of each unmarked, fully equipped frame to a lossless strip.
# Compare with the same scene omitting C6 alone to bound the photographed area.
STRIP = """({poses,gpu,w,context})=>{
  const h=w===800?450:204, cw=w===800?80:40, ch=w===800?48:24;
  const {canvas,depot}=view;
  const strip=document.createElement('canvas');strip.width=poses.length*cw;strip.height=ch;
  const sheet=strip.getContext('2d');
  const tmp=document.createElement('canvas');tmp.width=w;tmp.height=h;
  const reader=tmp.getContext('2d',{willReadFrequently:true});
  const x0=(w-cw)/2,y0=(h-ch)/2;
  canvas.style.cssText='width:'+w+'px;height:'+h+'px;display:block';
  view.software=null;
  view.depot=gpu?depot:null;
  function render(q,visible){
    view.movement.reset();depot.lastView=null;
    const actors=visible?q.actors:q.actors.filter(p=>p.id!==q.target);
    view.render(q.camera,actors,q.camera.yaw,q.timeMs,false,[],[],[],null);
    if(canvas.width!==w || canvas.height!==h || depot.gl.getError() ||
       (gpu?view.software:!view.software))throw Error('Unexpected renderer or viewport');
    reader.drawImage(canvas,0,0);
    return reader.getImageData(0,0,w,h).data;
  }
  const counts=[],dots=[];
  let wide=null;
  try{
    render(poses[0],true);
    for(const [t,q] of poses.entries()){
      const a=render(q,false),b=render(q,true);
      const changes=[];
      for(let i=0;i<a.length;i+=4){
        if(a[i]===b[i]&&a[i+1]===b[i+1]&&a[i+2]===b[i+2])continue;
        const x=i/4%w,y=Math.floor(i/4/w);
        if(x<x0||x>=x0+cw||y<y0||y>=y0+ch)throw Error('Outside crop '+[x,y,t]);
        changes.push((y-y0)*cw+x-x0);
      }
      counts.push(changes.length);dots.push(changes);
      sheet.drawImage(tmp,x0,y0,cw,ch,t*cw,0,cw,ch);
      if(context&&t===11)wide=tmp.toDataURL('image/webp',.83).split(',')[1];
    }
    return {counts,dots,cw,ch,wide,png:strip.toDataURL().split(',')[1]};
  }finally{view.depot=depot}
}"""


def capture(url, source, out):
    out.mkdir(parents=True, exist_ok=True)
    trace = json.loads(source.read_bytes())
    result = dict(revision=trace['revision'], sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                  aim=101, tracks={})
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page = browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        assert page.evaluate(LOAD, 'rain-gardens') == trace['revision']
        assert page.evaluate('()=>view.depot.gl.getParameter(view.depot.gl.SAMPLES)') == 4
        for mode in MODES:
            gpu, width = mode.split('-')
            for name in TRACKS:
                keys = [f'{name}/101/{t}' for t in range(23)]
                poses = [trace['poses'][k] for k in keys]
                labels = [trace['labels'][k] for k in keys]
                assert all(q['camera']['id']=='a7' and q['target']=='c6' and len(q['actors'])==15 for q in poses)
                assert all(row['offsetMm']==50*(i-11) and row['pulse']==(row['victim']=='c6')
                           for i,row in enumerate(labels))
                track = result['tracks'].setdefault(name, dict(hit=[int(row['pulse']) for row in labels],
                                                             gap=[row['gapMm'] for row in labels], modes={}))
                frame = page.evaluate(STRIP, dict(poses=poses, gpu=gpu=='webgl', w=int(width),
                                                  context=mode=='webgl-800'))
                filename = name.replace('/', '-')
                frame['file'] = f'{filename}-{mode}.png'
                (out/frame['file']).write_bytes(base64.b64decode(frame.pop('png')))
                if wide := frame.pop('wide'):
                    track['wide'] = filename+'.webp'
                    (out/track['wide']).write_bytes(base64.b64decode(wide))
                track['modes'][mode] = frame
            print(mode, 'complete', flush=True)
    write(out.parent/'capture.json',result)


def join(out, qa):
    from PIL import Image
    result = json.loads((out.parent/'capture.json').read_bytes())
    digests = {}
    summary = {}
    for mode in MODES:
        src = qa/(mode+'.json')
        probe = json.loads(src.read_bytes())
        assert probe['revision'] == result['revision']
        colours = json.loads((qa/('colour-'+mode+'.json')).read_bytes())
        assert colours['revision']==result['revision'] and len(colours['rows'])==40
        for key, (_, _, pixels) in colours['rows'].items():
            route, aim, tick = key.rsplit('/',2)
            assert aim=='101' and pixels==result['tracks'][route]['modes'][mode]['counts'][int(tick)]
        digests[mode] = hashlib.sha256(src.read_bytes()).hexdigest()
        for name,track in result['tracks'].items():
            f = track['modes'][mode]
            f['body'], f['equipped'] = [list(a) for a in zip(*[probe['rows'][f'{name}/101/{t}'] for t in range(23)])]
            assert all(len(dots)==n and all(0<=k<f['cw']*f['ch'] for k in dots) for dots,n in zip(f['dots'],f['counts'],strict=True))
            f['firstBody'] = next(i for i,n in enumerate(f['body']) if n)
            track['firstHit'] = track['hit'].index(1)
            assert track['hit']==[0]*11+[1]*12
            latency = f['firstBody']-track['firstHit']
            summary[latency] = summary.get(latency,0)+1
            # Lossless transcode the full strip. Keep the original PNG outside the album.
            srcfile = out.parent / f['file']
            if (out/f['file']).exists():
                (out/f['file']).replace(srcfile)
            srcpixels = Image.open(srcfile).convert('RGB')
            assert srcpixels.size == (23*f['cw'], f['ch'])
            f['file'] = srcfile.stem+'.webp'
            srcpixels.save(out/f['file'], lossless=True, method=3)
            assert srcpixels.tobytes()==Image.open(out/f['file']).convert('RGB').tobytes()
    assert sum(summary.values())==64
    result.update(coverageSha256=digests, checkedColourFrames=160, bodyDelayTicks=summary)
    print('First body relative to first hit', summary)
    (out/'sunshower.json').write_text(json.dumps(result,separators=(',',':'))+'\n',encoding='utf-8')
    return result


HTML = """<!doctype html><html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sunshower · First contact in Rain Gardens</title>
<style>
*{box-sizing:border-box}
:root{color-scheme:dark;--ink:#eef6f1;--dim:#b5c9c7;--line:#365453;--mint:#88ead5;--gold:#ffcd84}
body{margin:0;background:#0b191c;color:var(--ink);font:16px/1.5 system-ui,sans-serif}
main{width:min(1080px,94%);margin:18px auto 32px}header,.layout,.pair,.filters,.row{display:grid;gap:14px}
header{grid-template-columns:1fr 38%;align-items:center;margin:22px 0}
img{width:100%;display:block}figure,p,h1,h2{margin:0}
p,figcaption{color:var(--dim);max-width:72ch}
h1{font-size:clamp(27px,3.2vw,42px);line-height:1.08;letter-spacing:-.03em;margin:7px 0 12px}
.eyebrow{color:var(--mint);font-size:.79rem;letter-spacing:.11em;font-weight:700;text-transform:uppercase}
figure{position:relative}#wide{border:1px solid var(--line);border-radius:9px}
figcaption{font-size:.8rem;padding-top:4px}a{color:var(--mint)}
.filters{grid-template-columns:1fr 1.3fr 1.35fr;margin-bottom:16px}
label{display:grid;min-width:0;gap:.32em;color:var(--dim);font-size:.89rem;font-weight:600}
button,select{border:1px solid #55716d;background:#193032;border-radius:7px;color:var(--ink);font:inherit;font-weight:600;padding:9px 12px;cursor:pointer;min-height:44px}
button:hover,select:hover{background:#2d4b4b}select{width:100%}button:disabled{opacity:.5;cursor:default}
:focus-visible{outline:3px solid var(--gold);outline-offset:3px}
section,article{background:#122629;border:1px solid var(--line);border-radius:12px;padding:16px}
#readout,.nums{display:flex;align-items:baseline;flex-wrap:wrap;justify-content:space-between;gap:4px 8px;font-variant-numeric:tabular-nums}
.row{grid-template-columns:auto minmax(0,1fr) auto;align-items:center;margin:10px 0}
.legend{display:flex;align-items:center;flex-wrap:wrap;margin-top:7px;cursor:pointer}.legend input{width:19px;accent-color:var(--gold)}.on{color:#fdf669}input{accent-color:var(--gold);width:100%;margin:0;height:40px}
#shot{color:var(--gold)}.quick{display:flex;gap:7px;flex-wrap:wrap}.quick button{font-size:.86rem;flex-grow:1}
.layout,.pair{grid-template-columns:repeat(2,minmax(0,1fr))}.layout{margin:14px 0}
h2{font-size:1.48rem;letter-spacing:-.02em}
canvas{display:block;image-rendering:pixelated;width:100%;border-radius:5px}
.main{margin:12px 0 8px}.nums{font-size:.91rem;color:var(--dim)}strong,.first{color:var(--mint)}
.pair{border-top:1px solid var(--line);padding-top:12px;margin-top:14px;gap:10px}
.pair span{font-size:.8rem}summary{cursor:pointer;padding:10px 0;font-weight:bold}
details p,footer{margin:10px 0}footer{font-size:.88rem;color:var(--dim)}#notice{color:var(--gold)}
@media (max-width:700px){header,.filters,.layout{grid-template-columns:minmax(0,1fr)}header{gap:10px}.filters{gap:7px}
section,article{padding:11px}.row{gap:8px}.row button{padding:8px}#wide{max-height:180px;object-fit:contain}
.quick button{padding:6px 8px}.nums{font-size:.85rem}}
</style></head><body><main>
<header>
<div><div class="eyebrow">Sunshower · Rain Gardens · A7 → C6</div>
<h1>When does the runner appear?</h1>
<p>At the corner of tray 17 the first shot reaches C6 at step 11.
When both players move, Wayfinder shows at that step.
Fitter appears one step later when standing and two steps later when crouched.</p></div>
<figure><img id="wide" alt="A7 looking along the nursery cabinets past the right edge of the last tray">
<figcaption>Full view at origin · Fitter room · WebGL 800 × 450</figcaption></figure>
</header>
<div class="filters">
<label>Movement<select id="movement"><option value="both">Both moving</option><option value="solo">Only A7 moving</option></select></label>
<label>Stance · A7 → C6<select id="stance"><option value="SC">Standing → crouched</option><option value="SS">Standing → standing</option>
<option value="CS">Crouched → standing</option><option value="CC">Crouched → crouched</option></select></label>
<label>Renderer and display<select id="mode"><option value="webgl-800">WebGL · 800 × 450</option><option value="webgl-360">WebGL · 360 × 204</option>
<option value="canvas-800">Canvas · 800 × 450</option><option value="canvas-360">Canvas · 360 × 204</option></select></label>
</div>
<section aria-label="Movement controls">
<div id="readout" aria-live="polite"><b id="position"></b><b id="shot"></b></div>
<div class="row"><button id="prev" aria-label="Previous step">−1</button>
<input id="tick" type="range" min="0" max="22" value="11" aria-label="Movement step">
<button id="next" aria-label="Next step">+1</button></div>
<div class="quick"><button id="hit">First hit</button><button id="fitter">Fitter appears</button><button id="wayfinder">Wayfinder appears</button></div>
<label class="legend"><input type="checkbox" id="dots">Highlight pixels changed by C6 and gear</label></section>
<p id="notice" role="alert"></p>
<div class="layout" id="cards"></div>
<p id="method"></p>
<details><summary>How to read the frames</summary>
<p>At step 11, A7 is at (−1, 24) and C6 at (−29, 6) in world X, Z. A7 moves right, toward decreasing X and increasing Z.
C6 moves parallel or stays at the start. Each step adds 50 mm at 60 Hz. This is one signed aim sample, 101, from the nursery corner test. Each room uses the same outfit for all 16 players.</p>
<p>First hit comes from the game server. First body means at least one covered pixel with C6’s carried item removed from the measurement.
“Equipped” includes the item. The two counts can overlap. Shadows do not contribute to either count.
“Colour” counts output pixels that changed between a normal frame and the same frame without C6. Optional yellow marks locate these changes, including gear and shadows. A visible sample can be too faint to recognise.</p>
<p>The photographs show the normal equipped scene by default. The viewpoint omits A7’s held item and the HUD. The large frame shows the selected step, and the small pair always brackets the first body pixel for that outfit. These are exact centre crops enlarged without smoothing. The overview is compressed for context.</p>
<p>Movement uses native positions with sampled walking animation. Network delay and input timing in a live match may change what a player sees. The comparison applies to this route and angle.</p>
</details>
<footer><a href="../README.md">Field notes</a> · <a href="sunshower.json">Measurements</a></footer>
</main><script>
const result=/*DATA*/, el=id=>document.getElementById(id), names=['fitter','wayfinder'];
const cards=names.map(name=>{
  const panel=document.createElement('article');
  const title=name==='fitter'?'Fitter':'Wayfinder';
  panel.innerHTML='<div class="nums"><h2>'+title+'</h2><b class="first"></b></div><canvas class="main" role="img"></canvas><div class="nums numbers"></div><div class="pair">'+
    ['Before body','First body'].map(s=>'<figure><canvas role="img"></canvas><figcaption>'+s+'<br><span></span></figcaption></figure>').join('')+'</div>';
  el('cards').append(panel);return {panel,name,title};
});
let serial=0;
const signed=n=>(n>0?'+':'')+n;
async function refresh(step){
 const id=++serial;
 el('tick').value=step;
 const t=Number(el('tick').value),mode=el('mode').value, route='/'+el('stance').value+'/'+el('movement').value;
 const settings=cards.map(c=>result.tracks[c.name+route]), ref=settings[0];
 el('dots').parentElement.classList.toggle('on',el('dots').checked);
 el('position').textContent='Step '+t+' / 22 · '+signed((t-11)*50)+' mm';
 el('tick').setAttribute('aria-valuetext',el('position').textContent);
 el('shot').textContent=ref.hit[t]?(t===ref.firstHit?'First hit on C6':'C6 hit'):'Blocked';
 el('prev').disabled=!t;el('next').disabled=t===22;
 el('hit').onclick=()=>refresh(ref.firstHit);
 if(el('wide').getAttribute('src')!==ref.wide)el('wide').src=ref.wide;
 el('method').textContent=(mode==='canvas-800'?'Canvas counts use a 640 × 360 depth buffer. Colour counts use the displayed frame.':
   mode.startsWith('webgl')?'WebGL counts each pixel with at least one of four samples covered.':'Canvas measures coverage at the display resolution.')+
   ' Step 11 is the spawn position. A7 moves right from −550 to +550 mm.';
 await Promise.all(cards.map(async({name,panel,title},i)=>{
    const f=settings[i].modes[mode], first=f.firstBody;
    el(name).onclick=()=>refresh(first);
    if(!cards[i].image||cards[i].image.getAttribute('src')!==f.file){
      const img=new Image();img.src=f.file;cards[i].image=img;
    }
    const img=cards[i].image;
    await img.decode();
    if(id!==serial)return;
    if(img.naturalWidth!==23*f.cw||img.naturalHeight!==f.ch)throw Error('Incorrect strip dimensions');
    const delta=first-ref.firstHit;
    panel.querySelector('.first').textContent=delta===0?'At first hit':Math.abs(delta)+' step'+(Math.abs(delta)>1?'s':'')+(delta<0?' before hit':' after hit');
    panel.querySelector('.numbers').innerHTML=['Body <strong>'+f.body[t]+'</strong>','Equipped '+f.equipped[t],'Colour '+f.counts[t]].map(x=>'<span>'+x+' px</span>').join('');
    panel.querySelectorAll('canvas').forEach((canvas,n)=>{
       const at=[t,first-1,first][n];
       canvas.width=f.cw;canvas.height=f.ch;
       canvas.getContext('2d').drawImage(img,at*f.cw,0,f.cw,f.ch,0,0,f.cw,f.ch);
       if(el('dots').checked){
         const pen=canvas.getContext('2d');pen.fillStyle='#fdf669';
         for(const point of f.dots[at])pen.fillRect(point%f.cw,Math.floor(point/f.cw),1,1);
       }
       const label='Step '+at+' · '+f.body[at]+' body px';
       canvas.setAttribute('aria-label',title+' at '+label+', '+(ref.hit[at]?'hit':'blocked'));
       if(n)canvas.parentElement.querySelector('span').textContent=label;
    });
 }));
 if(id===serial)document.body.dataset.ready=mode+route+'/'+t;
}
for(const key of ['stance','movement','mode','tick','dots'])el(key).oninput=()=>refresh(el('tick').value);
el('prev').onclick=()=>refresh(+el('tick').value-1);el('next').onclick=()=>refresh(+el('tick').value+1);
window.onunhandledrejection=()=>el('notice').textContent='Image unavailable. Open this album alongside its WebP files.';
refresh(11);
</script></body></html>"""


TEST = """async()=>{
  const check=(ok,note)=>{if(!ok)throw Error(note)};
  let states=0;
  for(const mode of el('mode').options)
  for(const stance of el('stance').options)
  for(const movement of el('movement').options){
    for(const v of [mode,stance,movement])v.selected=true;
    const route='/'+stance.value+'/'+movement.value;
    const tracks=names.map(name=>result.tracks[name+route]);
    const frames=tracks.map(track=>track.modes[mode.value]);
    for(const step of new Set([0,10,11,22,...frames.flatMap(f=>[f.firstBody-1,f.firstBody])])){
      el('dots').checked=(step%2===1);
      await refresh(step);
      await el('wide').decode();
      check(document.body.dataset.ready===mode.value+route+'/'+step,'Wrong step');
      check(document.documentElement.scrollWidth<=innerWidth,'Horizontal overflow');
      check(el('prev').disabled===(step===0)&&el('next').disabled===(step===22),'Ends');
      check(!el('notice').textContent,'Image error');
      cards.forEach(({panel,image},i)=>{
        const f=frames[i];
        check(image.getAttribute('src')===f.file,'Wrong image');
        panel.querySelectorAll('canvas').forEach((c,n)=>{
          const at=[step,f.firstBody-1,f.firstBody][n];
          check(c.getAttribute('aria-label').includes('Step '+at+' · '+f.body[at]+' body px'),'Wrong step label');
          check(c.width===f.cw&&c.height===f.ch&&c.offsetWidth>0,'Bad dimensions');
          check(f.dots[at].length===f.counts[at],'Incorrect highlight count');
        });
      });
      states++;
    }
  }
  return states;
}"""


def gallery(out, report):
    from io import BytesIO
    from PIL import Image
    page_file = out/'index.html'
    page_file.write_text(HTML.replace('/*DATA*/',json.dumps(report,separators=(',',':'))), encoding='utf-8')
    checks = dict(photos=23*len(TRACKS)*len(MODES), viewports={})
    errors = []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for width, height in ((1240,960), (320,568)):
            page = browser.new_page(viewport=dict(width=width,height=height),offline=True)
            page.on('pageerror', lambda exc: errors.append(str(exc)))
            page.goto(page_file.resolve().as_uri())
            page.wait_for_function('()=>document.body.dataset.ready==="webgl-800/SC/both/11"')
            page.screenshot(path=str(out.parent/f'preview-{width}.png'), full_page=True)
            page.locator('#dots').check()
            page.wait_for_function("()=>el('dots').parentElement.classList.contains('on')")
            # A file URL permits drawing local photographs but disallows pixel
            # reads from that canvas. Check the actual composited output instead.
            for i in range(2):
                screenshot = page.locator('.main').nth(i).screenshot()
                pixels = Image.open(BytesIO(screenshot)).convert('RGB')
                palette = {c for _, c in pixels.getcolors(pixels.width*pixels.height)}
                assert ((253,246,105) in palette) == (i==1), 'Expected only Wayfinder to show here'
            page.locator('#dots').uncheck()
            for selector, value in [('prev',10),('next',11),('fitter',13),('wayfinder',11),('hit',11)]:
                page.locator('#'+selector).click()
                page.wait_for_function("s=>document.body.dataset.ready==='webgl-800/SC/both/'+s",arg=value)
            page.locator('#tick').press('ArrowRight')
            page.wait_for_function("()=>document.body.dataset.ready==='webgl-800/SC/both/12'")
            page.locator('summary').click()
            checks['viewports'][f'{width}x{height}'] = page.evaluate(TEST)
            page.close()
    assert not errors, errors
    checks.update(errors=errors,offline=True)
    print(checks)
    write(out/'gallery.json',checks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('poses',type=Path)
    parser.add_argument('coverage',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--reuse',action='store_true',help='Rebuild from strips in the same scratch directory')
    args = parser.parse_args()
    out = args.output/'sealed'
    if not args.reuse:
        capture(args.url,args.poses,out)
    report = join(out,args.coverage)
    assert hashlib.sha256(args.poses.read_bytes()).hexdigest()==report['sha256']
    gallery(out,report)


if __name__=='__main__':
    main()
