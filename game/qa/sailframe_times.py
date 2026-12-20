"""Compare renderer submission, animation cadence and Canvas work in a single visible tab."""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/sailframe'
SIZES = {800: 450, 360: 204}
CAMERAS = ('entry', 'door', 'stairs', 'outside')
ORDER = ('before', 'after', 'after', 'before')
COLUMNS = ('submit', 'interval', 'wall', 'wait', 'world', 'transfer', 'readback')

PLAY = """async ({pose,kind,count,warmup,width,height})=>{
  const next=()=>new Promise(requestAnimationFrame);
  const frame={...pose,id:'visitor'}, sw=kind!=='webgl';
  const rows=[];
  view.movement.reset();
  view.environmentDetail=1;
  const paint=i=>view.render(frame,[],pose.yaw+.03*Math.sin(i*.26),16618+i*1000/60,false,[],[],[],null);
  paint(-warmup-1);
  if(Boolean(view.software)!==sw || view.canvas.width!==width || view.canvas.height!==height)
    throw Error('Unexpected viewport or renderer');
  const r=view.software;
  let begin=0,upload=0,drawn=0;
  const observed=['timed','depth','read'].includes(kind);
  // Production playback has no wrappers or forced reads. The diagnostic
  // pass times two existing calls once per frame, outside the hot loops.
  if(observed){
    if(!r.draw || !r.ctx.putImageData)throw Error('Missing software surface');
    r.draw=function(...args){
      begin=performance.now();
      Object.getPrototypeOf(r).draw.apply(r,args);
      drawn=performance.now();
    };
    r.ctx.putImageData=function(...args){
      upload=performance.now();
      Object.getPrototypeOf(this).putImageData.apply(this,args);
    };
    if(kind==='depth'){
      // Retain clipping, scan conversion, the extra aim rays and every
      // texture depth test. Omit lighting, sampling and colour writes.
      r.materialSpan=function(lo,hi,y,z,dz,u,du,v,dv,color,material,base){
        for(let x=lo;x<hi;x++,z+=dz){
          const j=base+x;
          if(z>this.depth[j])this.depth[j]=z;
        }
      };
    }
  }
  const result={rows};
  if(sw){
    result.surface=[r.w,r.h];
    result.normBytes=r.rayScale?.byteLength||0;
  }
  try{
    let stamp=await next(), previous=performance.now();
    for(let i=-warmup;i<count;i++){
      if(document.visibilityState!=='visible')throw Error('Hidden tab');
      const started=performance.now();
      paint(i);
      const submitted=performance.now();
      if(kind==='read')view.ctx.getImageData(width>>1,height>>1,1,1);
      const done=kind==='read'?performance.now():submitted;
      const following=await next(), now=performance.now();
      if(i>=0)rows.push([submitted-started,following-stamp,now-previous,now-done,
        upload-begin,drawn-upload,done-submitted].map(v=>+v.toFixed(3)));
      stamp=following;previous=now;
    }
  }finally{
    if(observed){delete r.draw;delete r.ctx.putImageData;delete r.materialSpan;}
  }
  return result;
}"""


def series(browser, url, tag, engine, widths, poses, repeat):
    from drydock_cost import LOAD, OPEN, WORLD
    page = browser.new_page(viewport=dict(width=800, height=450))
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    try:
        page.goto(url.rstrip('/') + '/health')
        page.evaluate(OPEN)
        revision = page.evaluate(LOAD.replace('view.art.skyline', 'view.art?.skyline'), WORLD)
        if engine != 'webgl':
            page.evaluate('view.depot=null')
        if engine == 'diagnostics':
            modes = ['timed', 'depth'] if not repeat else ['depth', 'timed']
        else:
            modes = [engine]
        count = 36 if engine in ('canvas', 'webgl') else 20
        for width in widths:
            height = SIZES[width]
            page.set_viewport_size(dict(width=width, height=height))
            page.evaluate('([w,h])=>{view.canvas.style.cssText=`width:${w}px;height:${h}px;display:block`}', [width,height])
            for kind in modes:
                for name in (tuple(reversed(CAMERAS)) if repeat else CAMERAS):
                    if engine in ('diagnostics', 'read') and name not in ('entry', 'door'):
                        continue
                    data = page.evaluate(PLAY, dict(pose=poses[name], kind=kind, width=width, height=height,
                                                    count=count, warmup=10))
                    yield dict(edition=tag, repeat=repeat, mode=kind, width=width, pose=name, revision=revision, **data)
        if errors:
            raise RuntimeError(errors)
    finally:
        page.close()


def capture(before, after):
    from playwright.sync_api import sync_playwright
    from drydock_cost import CAMERAS as poses
    runs = []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        for engine in ('canvas', 'webgl', 'diagnostics', 'read'):
            # Alternate the two editions. The second half reverses the
            # viewport and camera order. A forced read has its own page.
            for i, tag in enumerate(ORDER):
                widths = tuple(SIZES) if i < 2 else tuple(reversed(SIZES))
                runs.extend(series(browser, before if tag == 'before' else after, tag,
                                   engine, widths, poses, i // 2))
                print(engine, tag, i, 'complete', flush=True)
        return dict(chrome=browser.version, cameras=poses, columns=COLUMNS, warmup=10, runs=runs)


def stats(rows):
    def stat(values):
        values = sorted(values)
        return dict(median=round(median(values), 3), p95=values[math.ceil(.95 * len(values)) - 1],
                    max=values[-1], over200=sum(v > 200 for v in values))
    return dict(n=len(rows), **{name: stat(values) for name, values in zip(COLUMNS, zip(*rows), strict=True)})


def report(raw):
    results, revisions = {}, {}
    if tuple(raw['columns']) != COLUMNS:
        raise ValueError('Timing schema')
    pending = {(tag, run, width, mode, camera) for tag in set(ORDER) for run in (0, 1)
               for width in SIZES for mode in ('canvas', 'webgl', 'timed', 'depth', 'read')
               for camera in (CAMERAS if mode in ('canvas', 'webgl') else CAMERAS[:2])}
    for part in raw['runs']:
        tag, width, mode, camera = (part[k] for k in ('edition', 'width', 'mode', 'pose'))
        pending.remove((tag, part['repeat'], width, mode, camera))
        if revisions.setdefault(tag, part['revision']) != part['revision']:
            raise ValueError('Unexpected revision')
        if mode != 'webgl':
            w, h = (640,360) if width == 800 else (360,204)
            size = min(w,h) // 4
            expected = 8 * (w*h + 2*size**2) if tag == 'after' else 0
            if part['surface'] != [w,h] or part['normBytes'] != expected:
                raise ValueError('Unexpected surface or cache')
        rows = part['rows']
        if len(rows) != (36 if mode in ('canvas', 'webgl') else 20):
            raise ValueError('Missing samples')
        for row in rows:
            if len(row) != len(COLUMNS) or any(not math.isfinite(x) or x < 0 for x in row):
                raise ValueError('Invalid timing')
            if (mode != 'read' and row[6]) or row[4]+row[5] > row[0]+.01:
                raise ValueError('Invalid timing boundaries')
        for group in ('all', camera):
            results.setdefault(f'{mode}-{width}-{group}', {}).setdefault(tag, []).extend(rows)
    if pending or len(set(revisions.values())) != 2:
        raise ValueError('Incomplete comparison')
    return dict(chrome=raw['chrome'], revisions=revisions,
                measurements={k: {tag: stats(v) for tag, v in group.items()} for k, group in results.items()})


def save(raw, folder):
    summary = report(raw)
    folder.mkdir(parents=True, exist_ok=True)
    data = json.dumps(raw, separators=(',', ':')).encode()
    summary['sha256'] = hashlib.sha256(data).hexdigest()
    (folder/'times.json.gz').write_bytes(gzip.compress(data, mtime=0))
    (folder/'times.json').write_bytes((json.dumps(summary, indent=2)+'\n').encode())


def verify(folder):
    data = gzip.decompress((folder/'times.json.gz').read_bytes())
    target = json.loads((folder/'times.json').read_bytes())
    if dict(report(json.loads(data)), sha256=hashlib.sha256(data).hexdigest()) != target:
        raise ValueError('Archive mismatch')
    print('Verified all camera and phase measurements.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before')
    parser.add_argument('--after')
    parser.add_argument('--folder', type=Path, default=HERE)
    args = parser.parse_args()
    if args.before and args.after:
        save(capture(args.before, args.after), args.folder)
    elif args.before or args.after:
        parser.error('Supply both URLs to capture.')
    verify(args.folder)
