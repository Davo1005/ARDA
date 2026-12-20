"""Time a complete Ink Junction print, including the stationary and reduced-motion views."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
from skiff_film import OPEN, LOAD, write
from wellmark_timings import stats

FRAME = """({stage,first,count,still})=>{
  const r=view.depot,gl=r.gl,px=new Uint8Array(4),frames=[];
  const p={id:'runner',x:4.35,y:0,z:12.25,yaw:-Math.PI/2};
  view.exploreMagnified=true;
  view.environmentDetail=1;
  const sync=()=>{gl.finish();gl.readPixels(400,225,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px)};
  sync();
  for(let i=first;i<first+count;i++){
    const elapsed=i*40;
    if(stage!=='bench')p.imprint={stage,elapsed,still};
    r.lastView=null;r.stillReady=false;
    const start=performance.now();
    view.render(p,[],p.yaw,4500+elapsed,false,[],[],[],null);
    const submit=performance.now();
    sync();
    frames.push([+(submit-start).toFixed(3),+(performance.now()-start).toFixed(3)]);
  }
  if(gl.getError()!==gl.NO_ERROR||view.canvas.width!==800||view.canvas.height!==450)
    throw Error('Unexpected WebGL state');
  return frames;
}"""


def measure(browser,url):
    page=browser.new_page()
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    load=LOAD.replace('width:640px;height:360px','width:800px;height:450px')
    rev=page.evaluate(load.replace('view.art.skyline','view.art?.skyline'),'melbourne')
    cases=[('bench',36,False),('choose',36,False),('print',106,False),('print',36,True)]
    data={}
    for round_id in range(4):
        for stage,total,still in cases if round_id%2==0 else reversed(cases):
            key=stage+('-still' if still else '')
            params=dict(stage=stage,still=still)
            page.evaluate(FRAME,dict(**params,first=0,count=6))
            readings=[]
            for first in range(0,total,12):
                readings.extend(page.evaluate(FRAME,dict(**params,first=first,count=min(12,total-first))))
            assert len(readings)==total
            data.setdefault(key,[]).append(readings)
    page.close()
    summary={}
    for key,runs in data.items():
        frames=[f for run in runs for f in run]
        summary[key]=dict(submit=stats(f[0] for f in frames),finish=stats(f[1] for f in frames),
                          over40ms=sum(f[1]>40 for f in frames))
    return dict(revision=rev,browser=browser.version,detail='high',size=[800,450],zoom=2,
                columns=['submitMs','finishWithReadbackMs'],summary=summary,readings=data)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('url')
    cli.add_argument('out',type=Path)
    args=cli.parse_args()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as browser:
        report=measure(browser,args.url)
    write(args.out,report)
    print(report['summary'])
