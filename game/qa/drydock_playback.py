"""Time one visible Spindle Quay tab at a time, without diagnostic pixel reads."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright
from drydock_cost import CAMERAS, LOAD, OPEN, WORLD, write
from wellmark_timings import stats

PLAY = """async ({camera, software})=>{
  const next=()=>new Promise(requestAnimationFrame);
  const frame={...camera,id:"visitor"};
  const out=[];
  view.movement.reset();
  view.environmentDetail=1;
  let stamp=await next();
  for(let i=-6;i<30;i++){
    if(document.visibilityState!=="visible")throw Error("Hidden during sample");
    const yaw=camera.yaw+.03*Math.sin(i*.26);
    const start=performance.now();
    view.render(frame,[],yaw,16618+i*1000/60,false,[],[],[],null);
    const submit=performance.now()-start;
    const following=await next();
    if(i>=0)out.push([+submit.toFixed(3),+(following-stamp).toFixed(3)]);
    stamp=following;
  }
  if(Boolean(view.software)!==software || view.canvas.width!==800 || view.canvas.height!==450)
    throw Error("Wrong mode or viewport");
  return out;
}"""


def capture(browser, url, software):
    page = browser.new_page(viewport=dict(width=800, height=450))
    try:
        page.goto(url.rstrip('/') + '/health')
        page.evaluate(OPEN)
        load = LOAD.replace('view.art.skyline', 'view.art?.skyline').replace(
            '640px;height:360px', '800px;height:450px')
        revision = page.evaluate(load, WORLD)
        if software:
            page.evaluate('view.depot=null')
        rows = {name: page.evaluate(PLAY, dict(camera=cam, software=software))
                for name, cam in CAMERAS.items()}
        frames = [f for series in rows.values() for f in series]
        return dict(revision=revision, submit=stats(f[0] for f in frames),
                    interval=stats(f[1] for f in frames), poses=rows)
    finally:
        page.close()


def measure(args):
    out = dict(size=[800,450], framesPerCamera=30, warmup=6, cameras=CAMERAS)
    with sync_playwright() as pw:
        for engine in ('webgl', 'canvas'):
            with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
                out['chrome'] = browser.version
                samples = out[engine] = {}
                for tag in ('before', 'after'):
                    series = samples[tag] = capture(browser, getattr(args, tag), engine == 'canvas')
                    print(engine, tag, series['submit'], series['interval'], flush=True)
                assert samples['before']['revision'] != samples['after']['revision']
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    options = parser.parse_args()
    write(options.output, measure(options))
