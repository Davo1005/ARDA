"""Time the open book and the flight on an isolated desktop renderer."""
import argparse
import math
from pathlib import Path
from statistics import median

from playwright.sync_api import sync_playwright
from coalclay_motion_check import OPEN, write

PROFILE = """({poses,enabled,effect,minFaces})=>{
  const screen=document.createElement('canvas');
  screen.width=360;screen.height=204;
  const ctx=screen.getContext('2d',{willReadFrequently:true});
  const renderer=view.depot,gl=renderer.gl;
  renderer.environmentDetail=1;
  renderer.smoothSmallScreens=false;
  const rows=[];
  // Read these settings after a warmup so allocating a larger surface stays out of the sample.
  for(let i=-5;i<poses.length;i++){
    const {actors,camera,timeMs}=poses[Math.max(i,0)];
    const player=!enabled?{...camera,[effect]:undefined}:camera;
    renderer.lastView=null;renderer.stillReady=false;
    ctx.clearRect(0,0,360,204);
    const start=performance.now();
    const eye=boardingEyeHeight(player);
    const faces=view.scene.viewFaces?.(player,eye,{now:timeMs,player,players:actors,active:false,
                                                   canvas:screen,yaw:player.yaw}) ?? [];
    if(enabled&&faces.length<minFaces)throw Error('Missing model for '+effect);
    if(!renderer.draw(ctx,player,actors,player.yaw,timeMs,510,eye,faces,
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


def run(page, poses, effect='paperMoth', min_faces=600):
    tracks = []
    for i in range(4):
        pair = {}
        for enabled in ([False,True] if i%2==0 else [True,False]):
            pair['on' if enabled else 'off'] = page.evaluate(
                PROFILE,dict(poses=poses,enabled=enabled,effect=effect,minFaces=min_faces))
        tracks.append(pair)
    totals = {k:dict(submit=summary(x[0] for r in tracks for x in r[k]),
                     finish=summary(x[1] for r in tracks for x in r[k])) for k in ('off','on')}
    totals['paired'] = summary(median(p['on'][j][1] for p in tracks)-median(p['off'][j][1] for p in tracks)
                               for j in range(len(poses)))
    print(totals,flush=True)
    return dict(stats=totals,tracks=tracks)



if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        page = browser.new_page(viewport=dict(width=360,height=204))
        page.goto(args.url.rstrip('/')+'/health')
        revision = page.evaluate(OPEN.replace('gyumri','cinder-library'))
        poses = [dict(camera=dict(id='explore',x=16,y=0,z=4,yaw=0,
                                  paperMoth=dict(stage=name,elapsed=ms,slot=1,still=False)),
                      actors=[],timeMs=4500+ms)
                 for name,duration in [('ready',1450),('shield',1380),('sent',4800)]
                 for ms in range(0,duration,120)]
        write(args.output,dict(revision=revision,browser=browser.version,
            method='Four alternating passes. Same 360x204 desktop view, 2x High, smoothing off. '
                   'Off is the empty courtyard. On includes the model. Submit and synchronous finish '
                   'with a one-pixel readback, in milliseconds.',**run(page,poses)))
