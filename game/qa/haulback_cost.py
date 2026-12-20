"""Measure the lookout frame through synchronized WebGL readback, excluding WebP encoding."""
import argparse
from pathlib import Path
from statistics import median
from playwright.sync_api import sync_playwright

from haulback_film import boot
from frontline_render_check import write


SAMPLE = """camera=>{
  const gl=view.depot.gl, pixel=new Uint8Array(4);
  const output={};
  for(const kind of ['before','travel','travel','before']){
    drawStation({camera,renderer:'webgl',zoom:2,stage:kind,elapsed:0});
    const times=output[kind]??=[];
    for(let i=-6;i<61;i++){
      const elapsed=Math.max(0,i*100);
      const p={id:'field-camera',...camera};
      if(kind==='travel')p.haulback={stage:'travel',elapsed,still:false,code:'sls'};
      view.depot.lastView=null;
      view.depot.stillReady=false;
      const t=performance.now();
      view.render(p,[],p.yaw,4500+elapsed,false);
      gl.finish();
      gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
      if(i>=0)times.push(+(performance.now()-t).toFixed(3));
      if(gl.getError() || view.canvas.width!==960||view.canvas.height!==540)throw Error('Frame error');
    }
  }
  return output;
}"""


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('url')
    cli.add_argument('output', type=Path)
    args = cli.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        page, source = boot(browser, args.url, True)
        times = page.evaluate(SAMPLE, source['camera'])
        summary = {name: dict(count=len(t), median=median(t), p95=sorted(t)[115]) for name,t in times.items()}
        print(summary)
        write(args.output, dict(browser=browser.version, revision=source['revision'], camera=source['camera'],
                                pixels=[960,540], zoom=2, statsMs=summary, samplesMs=times))
