"""Time the optional small-screen resolve and the clinic voyage on an isolated desktop renderer."""
import argparse
import math
from pathlib import Path
from statistics import median

from playwright.sync_api import sync_playwright
from coalclay_motion_check import OPEN, load, write
from skiff_readability import static_cases

PROFILE = """({poses,enabled,voyage})=>{
  const screen=document.createElement('canvas');
  screen.width=360;screen.height=204;
  const ctx=screen.getContext('2d',{willReadFrequently:true});
  const renderer=view.depot,gl=renderer.gl;
  renderer.environmentDetail=1;
  renderer.smoothSmallScreens=!voyage&&enabled;
  const rows=[];
  // Read these settings after a warmup so allocating a larger surface stays out of the sample.
  for(let i=-5;i<poses.length;i++){
    const {actors,camera,timeMs}=poses[Math.max(i,0)];
    const player=voyage&&!enabled?{...camera,skiff:undefined}:camera;
    renderer.lastView=null;renderer.stillReady=false;
    ctx.clearRect(0,0,360,204);
    const start=performance.now();
    const eye=boardingEyeHeight(player);
    const faces=view.scene.viewFaces?.(player,eye,{now:timeMs,player,players:actors,active:!voyage,
                                                   canvas:screen,yaw:player.yaw}) ?? [];
    if(voyage&&enabled&&faces.length<600)throw Error('Missing voyage model');
    if(!renderer.draw(ctx,player,actors,player.yaw,timeMs,voyage?510:255,eye,faces,
                      view.floorAt.heightAt))throw Error('Render failed');
    const submitted=performance.now();
    gl.finish();
    ctx.getImageData(180,102,1,1);
    const done=performance.now();
    if(gl.getError()||renderer.surface.width!==360||
        renderer.surface.height!==(renderer.smoothSmallScreens?408:204))throw Error('Bad framebuffer');
    if(i>=0)rows.push([submitted-start,done-start]);
  }
  return rows;
}"""


def summary(values):
    xs = sorted(values)
    return dict(n=len(xs), median=round(median(xs),3), p95=round(xs[math.ceil(.95*len(xs))-1],3))


def run(page, poses, voyage):
    tracks = []
    for i in range(4):
        pair = {}
        for enabled in ([False,True] if i%2==0 else [True,False]):
            pair['on' if enabled else 'off'] = page.evaluate(
                PROFILE,dict(poses=poses,enabled=enabled,voyage=voyage))
        tracks.append(pair)
    totals = {k:dict(submit=summary(x[0] for r in tracks for x in r[k]),
                     finish=summary(x[1] for r in tracks for x in r[k])) for k in ('off','on')}
    totals['paired'] = summary(median(p['on'][j][1] for p in tracks)-median(p['off'][j][1] for p in tracks)
                               for j in range(len(poses)))
    print(totals,flush=True)
    return dict(stats=totals,tracks=tracks)


def check(url, ledger):
    recording = load(ledger)
    report = dict(method=(
        'Desktop Chrome, High, 360x204 output, alternate order for four passes. '
        'Five draws warm the renderer before each pass. Rows are CPU submit and synchronous finish '
        'with a one-pixel readback in ms. Include world drawing only. For A7 use the recorded poses '
        'with small-screen smoothing off and on. Library uses the stationary A7 control with a small yaw sweep. '
        'The voyage compares the same apron camera with and without the Explore model at 2x and native resolution. '
        'Neither device performance nor full game FPS is measured.'))
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        report['browser'] = browser.version
        page = browser.new_page(viewport=dict(width=360,height=204))
        page.goto(url.rstrip('/')+'/health')
        report['revision'] = page.evaluate(OPEN.replace('gyumri','saffron-tideworks'))
        assert report['revision']==recording['revision']
        poses = [recording['poses'][f'a7>c5/{stance}/15/{offset}']
                 for stance in ['SS','CS'] for offset in range(-550,551,50)]
        report['saffron'] = run(page,poses,False)
        voyage = [dict(camera=dict(id='explore',x=12,y=0,z=-12,yaw=0,
                                  skiff=dict(stage=name,elapsed=ms,slot=1,still=False)),
                       actors=[],timeMs=4500+ms)
                  for name,duration in [('loaded',2600),('screen',1200),('delivered',4500)]
                  for ms in range(0,duration,120)]
        report['voyage'] = run(page,voyage,True)
        page.close()
        page = browser.new_page(viewport=dict(width=360,height=204))
        page.goto(url.rstrip('/')+'/health')
        report['library'] = page.evaluate(OPEN.replace('gyumri','cinder-library'))
        spawns=page.evaluate("async()=> (await (await fetch('/assets/maps/cinder-library.json')).json()).spawns")
        seats={team[0]+str(i):p for team,items in spawns.items() for i,p in enumerate(items,1)}
        controls,_ = static_cases(seats)
        control = controls['a7>c5/SS/14']
        c = control['camera']
        poses = [{**control,'camera':{**c,'yaw':c['yaw']+.03*math.sin(i*.26)},'timeMs':4500+i*1000/60}
                 for i in range(46)]
        report['cinder'] = run(page,poses,False)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('ledger',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    write(args.output,check(args.url,args.ledger))
