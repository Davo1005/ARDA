"""Record existing cover, crew and machine access with real actor depth and raw RGBA."""
from pathlib import Path
from sys import argv
from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from switchyard_cover_check import ACTORS

SWEEP = """async world => {
  const {coverView,crewView,machineLog}=await import('/frontline-tour.js');
  const {SoloCamera}=await import('/solo-camera.js');
  const map=await (await fetch('/api/arena?world='+world)).json();
  if(map.world!==world) throw Error('wrong map');
  await view.setArena(map);
  const g=view.ctx,c=view.canvas;
  const rows={};
  for(const [type,pose] of Object.entries({cover:coverView,crew:crewView,machine:machineLog})){
    const stop=pose(world,view.scene);
    const {x,z,yaw,name}=stop;
    const clearance=Math.min(map.halfSize-Math.max(Math.abs(x),Math.abs(z)),...map.blocks.map(b=>
      Math.max(Math.abs(x-b.x)-b.w/2,Math.abs(z-b.z)-b.d/2)));
    const walker=new SoloCamera(map,stop);
    if(clearance<=.45||walker.y!==0)throw Error(world+' blocked '+type);
    walker.setKey('KeyW',true);
    for(let i=0;i<10;i++)walker.step(1/60);
    const moved=Math.hypot(walker.x-x,walker.z-z);
    if(!(moved>=.75))throw Error(world+' cannot step '+type);
    const hashes=[];
    for(const zoom of [false,true]){
      view.exploreMagnified=zoom;
      const p={x,z,y:zoom?(stop.detailHeight??0):0,yaw,id:'observer',crouching:zoom && !stop.detailHeight && (stop.lowPanel??(type!=='cover'))};
      view.render(p,[],yaw,4500,false);
      if(c.width!==800||c.height!==450||view.depot.gl.getError())throw Error('render '+world);
      const pixels=g.getImageData(0,0,c.width,c.height).data;
      const hash=await crypto.subtle.digest('SHA-256',pixels);
      hashes.push(Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,'0')).join(''));
    }
    view.exploreMagnified=false;
    rows[type]={x,z,yaw,name,clearance,moved,hashes};
    if(type==='machine'){
      for(let i=0;i<11;i++)walker.step(1/60);
      if(Math.hypot(walker.x-x,walker.z-z)<2)throw Error('position '+world);
      rows.actor={x:walker.x,z:walker.z};
    }
  }
  return {revision:map.mapRevision,...rows};
}"""


def sweep(url, out):
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page = browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        keys = page.evaluate("async()=>Object.keys((await import('/assets/sector-profiles.js')).approaches)")
        assert len(keys) == 24
        rows = {}
        for key in keys:
            row = page.evaluate(SWEEP, key)
            p = row['machine']
            actor = row['actor']
            probes = dict(camera=dict(id='observer',x=p['x'],y=0,z=p['z'],yaw=p['yaw']),
                          targets=[dict(**actor,crouching=v) for v in (False,True)])
            row['samples'] = page.evaluate(ACTORS, probes)['samples']
            assert len(row['samples']) == 6 and all(s['visible'] > 0 for s in row['samples'])
            rows[key] = row
        write(out, rows)
    print('Access and poses on',len(rows),'maps, six mask probes per map')


if __name__ == '__main__':
    sweep(argv[1], Path(argv[2]))
