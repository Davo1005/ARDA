"""Capture identical player views from two local builds and verify both renderer paths."""
import argparse
import base64
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

OPEN = """async () => {
  const {ArenaView}=await import('/arena.js');
  const canvas=document.createElement('canvas');
  canvas.style.cssText='width:800px;height:450px;display:block';
  document.body.replaceChildren(canvas);
  window.view=new ArenaView(canvas);
}"""

FRAME = """async ({world,pose,updated,software,profile=false}) => {
  const arena=await (await fetch('/api/arena?world='+world)).json();
  if(arena.world!==world)throw Error('Mismatched layout');
  await view.setArena(arena);
  const v=view,c=v.canvas,g=v.ctx,p={id:'field-camera',...pose};
  if(!!v.scene.frontline!==updated)throw Error('Scene mismatch: '+world);
  if(!!v.depot===software)throw Error('Renderer mismatch: '+world);
  const frame=(rotation=0)=>v.render(p,[],p.yaw+rotation,4500,false);
  frame();
  await new Promise(resolve=>setTimeout(resolve,180));
  if(updated){
    const {cover,walkSurfaces}=v.scene.frontline;
    const models=new Map(v.scene.meshes.map(m=>[m.id,m]));
    for(const [i,name] of ['frontline-salvage','frontline-foundry'].entries()){
      const obj=v.scene.instances.find(x=>x.mesh===name);
      const block=cover[i];
      if(obj.position[0]!==block.x||obj.position[2]!==block.z||obj.scale[1]!==block.h)
        throw Error('Misaligned solid '+world);
      if(models.get(name).vertices.some(([x,y,z])=>Math.abs(x)>.508||Math.abs(z)>.508||y<-.01||y>1.01))
        throw Error('Out of bounds '+world+' '+name);
    }
    for(const s of walkSurfaces){
      if(Math.abs(v.floorAt.heightAt(s.x,s.z)-(s.startY+s.endY)/2)>.001)throw Error('Bad slope');
    }
    if(Object.values(models.get('frontline-crossing').vertices).flat().some(x=>!Number.isFinite(x)))
      throw Error('Deck geometry');
    v.environmentDetail=0;
    frame(.31);
    v.environmentDetail=1;
  }
  const times=[],phases=profile?[]:undefined;
  const sw=v.software,submit=sw?.draw;
  let raster;
  if(profile)sw.draw=function(...args){
    const stamp=performance.now();
    submit.apply(this,args);
    raster=performance.now()-stamp;
  };
  for(const a of (software?[.08,0]:[.09,-.07,.025,0])){
    const start=performance.now();
    frame(a);
    const submitted=profile?performance.now():0;
    g.getImageData(400,225,1,1);
    const read=performance.now();
    times.push(Math.round((read-start)*10)/10);
    if(profile)phases.push({renderMs:+(submitted-start).toFixed(2),softwareMs:+raster.toFixed(2),
                            readbackMs:+(read-submitted).toFixed(2)});
  }
  if(profile)sw.draw=submit;
  if(v.depot?.gl.getError())throw Error('GL error '+world);
  if(software&&!v.software)throw Error('Missing fallback '+world);
  const pixels=g.getImageData(0,0,800,450).data;
  const colors=new Set();
  for(let i=0;i<pixels.length;i+=404)colors.add(pixels[i]*65536+pixels[i+1]*256+pixels[i+2]);
  if(colors.size<24)throw Error('Empty view '+world);
  return {jpeg:software?null:c.toDataURL('image/jpeg',.93), revision:arena.mapRevision,
    pose, times, phases, colors:colors.size, name:v.scene.atmosphere?.name, weather:v.scene.atmosphere?.weather,
    sheltered:v.sheltered};
}"""

PAIR = """async ([prior,newFrame,name])=>{
  const canvas=document.createElement('canvas');canvas.width=1602;canvas.height=500;
  const pen=canvas.getContext('2d');pen.fillStyle='#121b22';pen.fillRect(0,0,1602,500);
  for(const [i,url] of [prior,newFrame].entries()){
    const img=new Image();img.src=url;await img.decode();const x=i*802;
    pen.drawImage(img,x,50);
    pen.font='600 18px system-ui';pen.fillStyle=i?'#83f0de':'#c1cdd3';
    pen.fillText(i?'AFTER':'BEFORE',x+18,32);
    pen.font='500 18px system-ui';pen.fillStyle='#f8faf9';pen.fillText(name,x+120,32);
  }
  return canvas.toDataURL('image/jpeg',.94).split(',')[1];
}"""


def write(path, data):
    path.write_bytes((json.dumps(data, indent=2, ensure_ascii=False)+'\n').encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('current')
    parser.add_argument('prior')
    parser.add_argument('output', type=Path)
    parser.add_argument('--channel', default='chrome')
    parser.add_argument('--only')
    parser.add_argument('--mode', choices=['webgl', 'fallback', 'both'], default='both')
    opt = parser.parse_args()
    opt.output.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as driver:
        for software in [False, True]:
            if opt.mode != 'both' and (opt.mode == 'fallback') != software:
                continue
            errors = []
            with driver.chromium.launch(channel=opt.channel, args=[
                '--disable-webgl' if software else '--enable-unsafe-swiftshader'
            ]) as browser:
                def open_view(host):
                    page = browser.new_page()
                    page.on('pageerror', lambda exc: errors.append(str(exc)))
                    page.goto(host+'/health')
                    page.evaluate(OPEN)
                    return page
                current = open_view(opt.current)
                prior = None if software else open_view(opt.prior)
                views = current.evaluate("async()=> (await import('/assets/sector-profiles.js')).approaches")
                assert len(views) == 24
                rows = {}
                for i, (key, pose) in enumerate(views.items(), 1):
                    if opt.only and key not in opt.only.split(','):
                        continue
                    arg = dict(world=key, pose=pose, software=software)
                    row = current.evaluate(FRAME, dict(arg, updated=True))
                    after = row.pop('jpeg')
                    if prior:
                        old = prior.evaluate(FRAME, dict(arg, updated=False))
                        assert old['revision'] != row['revision']
                        row['beforeRevision'] = old['revision']
                        row['beforeTimes'] = old['times']
                        pair = current.evaluate(PAIR, [old['jpeg'], after, row['name']])
                        row['comparison'] = f'sector-{i:02d}.jpg'
                        (opt.output / row['comparison']).write_bytes(base64.b64decode(pair))
                    rows[key] = row
                    print(i, row['name'], row['colors'], row['times'], flush=True)
                assert not errors, errors
                report = dict(engine=browser.version, resolution=[800,450],
                              timing="Frame and 1 px Canvas readback in ms for changing headings. Includes browser scheduling. Not a target GPU benchmark.",
                              sectors=rows)
                write(opt.output / ('fallback.json' if software else 'webgl.json'), report)


if __name__ == '__main__':
    main()
