"""Scout the existing Resonance walk. Does the player see where to go after the score?"""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from clasp_views import ART, save
from frontline_render_check import OPEN
from prismline_art import LOAD

WORLD="""async ()=>{
  const {sectors}=await import('/assets/sector-profiles.js');
  return Object.keys(sectors).find(k=>sectors[k].name==='Resonance');
}"""

ROUTE="""async world=>{
  const {SoloCamera}=await import('/solo-camera.js');
  const {connectCityWalk}=await import('/city-walk-guide.js');
  const button=document.createElement('button'),restart=button.cloneNode();
  const guide=connectCityWalk({button,restart}).describe(world);
  const {x,z,name}=guide.stops[2];
  if(name!=='Music stand')throw Error('Third stop changed');
  const start=[x,z],lane=[-27.10,-.15],shop=[-27.10,5.2],bench=[-22.55,5.65];
  const braces=[-23.48,4.94],strings=[-21.62,5.40],door=[-21.14,5.40];
  const path=[start,[x,-.15],lane,shop,[-24.15,5.2],bench,braces,strings,door,[-21.14,8.68]];
  const results=[];
  for(const crouch of [false,true])for(const reverse of [false,true]){
    const pts=reverse?path.slice().reverse():path;
    const cam=new SoloCamera(view.layout,{x:pts[0][0],z:pts[0][1]});
    cam.setKey('KeyW',true);
    cam.setKey('KeyC',crouch);
    let ticks=0,travel=0;
    const speed=crouch?3:6;
    for(const [u,v] of pts.slice(1)){
      const dx=u-cam.x,dz=v-cam.z,distance=Math.hypot(dx,dz);
      cam.turn(Math.atan2(dx,dz)-cam.yaw);
      travel+=distance;
      for(let left=distance;left>1e-8;left-=speed/60){
        const dt=Math.min(1/60,left/speed);
        const ox=cam.x,oz=cam.z;
        const pose=cam.step(dt);
        ticks++;
        if(Math.abs(Math.hypot(pose.x-ox,pose.z-oz)-speed*dt)>1e-7 ||
           pose.crouching!==crouch||pose.y!==0)throw Error('Blocked en route to '+[u,v]);
      }
      if(Math.hypot(cam.x-u,cam.z-v)>1e-7)throw Error('Missed waypoint');
    }
    results.push({crouch,reverse,ticks,metres:+travel.toFixed(4)});
  }
  const shots={};
  function add(key,[x,z],yaw,zoom=1){
    shots[key]={x,y:0,z,yaw,crouch:false,zoom,active:false};
  }
  add('score',start,0);
  add('gate',start,Math.atan2(-25.34-x,-.15-z));
  add('lane',lane,0);
  add('sign',shop,Math.PI/2);
  add('bench',bench,Math.PI);
  add('braces',braces,Math.PI,2);
  add('strings',strings,Math.PI,2);
  add('exit',door,0);
  return {start:name,path,walks:results,shots};
}"""


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    with sync_playwright() as p,p.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        page.goto(args.url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        world=page.evaluate(WORLD)
        revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),world)
        report=page.evaluate(ROUTE,world)
        print(revision,report['walks'])
        images=page.evaluate(ART,report['shots'])
    args.out.mkdir(parents=True,exist_ok=True)
    for name,png in images.items():
        save(args.out,name,png,report['shots'][name])
    report['mapRevision']=revision
    (args.out/'cameras.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
