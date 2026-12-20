"""Compare the two software passes and a second baseline in one foreground page."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from statistics import median
from urllib.request import urlopen

from sailframe_times import HERE, SIZES, CAMERAS

MEASURE = """async ({cameras, widths, orders})=>{
  const {SoftwareWorld:Current}=await import('/world-renderer.js');
  const {SoftwareWorld:Previous}=await import('/sailframe-baseline.js');
  const {SoftwareWorld:Control}=await import('/sailframe-control.js');
  const {worldTriangles}=await import('/depot-renderer.js');
  const {eyeHeight}=await import('/movement-stance.js');
  const geo=worldTriangles(view.scene,view.world);
  const players=[new Previous(geo),new Current(geo),new Control(geo)];
  const samples=[];
  const next=()=>new Promise(requestAnimationFrame);
  for(const [width,height] of widths){
    const focal=Math.min(width*.77,height*1.25);
    view.canvas.width=width;view.canvas.height=height;
    for(const [pose,camera] of Object.entries(cameras)){
      let index=0;
      for(let pass=-2;pass<6;pass++){
        for(const tuple of orders){
          const yaw=camera.yaw+.03*Math.sin(index*.26);
          const args=[view.ctx,camera,[],yaw,16618+index*1000/60,focal,eyeHeight(camera),[],view.floorAt.heightAt];
          await next();
          if(document.visibilityState!=='visible')throw Error('Hidden during pass');
          const elapsed=[];
          for(const slot of tuple){
            const start=performance.now();
            players[slot].draw(...args);
            elapsed[slot]=+(performance.now()-start).toFixed(3);
          }
          index++;
          if(pass>=0)samples.push([width,pose,tuple,elapsed]);
        }
      }
      for(const plane of ['pixels','depth']){
        const ref=players[0][plane];
        if(players.slice(1).some(p=>!p[plane].every((v,i)=>ref[i]===v)))throw Error('Different '+plane);
      }
    }
  }
  return samples;
}"""


def measure(before, after):
    from drydock_cost import CAMERAS as poses, OPEN, LOAD, WORLD, sync_playwright
    data = [urlopen(url.rstrip('/')+'/world-renderer.js', timeout=10).read() for url in (before, after)]
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page = browser.new_page(viewport=dict(width=800, height=450))
        page.goto(after.rstrip('/')+'/health')
        for name in ('baseline', 'control'):
            page.route('**/sailframe-'+name+'.js',
                       lambda route: route.fulfill(body=data[0], content_type='text/javascript'))
        page.evaluate(OPEN)
        revision = page.evaluate(LOAD.replace('view.art.skyline', 'view.art?.skyline'), WORLD)
        rows = page.evaluate(MEASURE, dict(cameras=poses, widths=list(SIZES.items()),
                                         orders=list(itertools.permutations(range(3)))))
        return dict(chrome=browser.version, revision=revision,
                    scripts=[hashlib.sha256(buf).hexdigest() for buf in data], samples=rows)


def analyse(result):
    rows = result['samples']
    if len(rows) != len(SIZES)*len(CAMERAS)*36:
        raise ValueError('Missing samples')
    summary = {}
    for width in SIZES:
        for name in (*CAMERAS, 'all'):
            batch = [(order, values) for w, pose, order, values in rows
                     if w == width and (name == 'all' or pose == name)]
            repeats = 6 if name != 'all' else 24
            if sorted(order for order, _ in batch) != sorted([list(p) for p in itertools.permutations(range(3))]*repeats):
                raise ValueError('Uneven order')
            samples = [values for _, values in batch]
            a,b,c = (round(median(values), 3) for values in zip(*samples, strict=True))
            summary[f'{width}-{name}'] = dict(before=a, after=b, control=c,
                pairedMs=round(median(y-(x+z)/2 for x,y,z in samples), 3),
                lowerThanBoth=sum(y < min(x,z) for x,y,z in samples))
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before')
    parser.add_argument('--after')
    parser.add_argument('--file', type=Path, default=HERE/'control.json')
    args = parser.parse_args()
    if args.before and args.after:
        report = measure(args.before, args.after)
        report['summary'] = analyse(report)
        args.file.write_bytes((json.dumps(report, separators=(',', ':'))+'\n').encode())
    elif args.before or args.after:
        parser.error('Supply both publications.')
    result = json.loads(args.file.read_bytes())
    if result['summary'] != analyse(result):
        raise ValueError('Paired summary differs')
    print(result['summary'])
