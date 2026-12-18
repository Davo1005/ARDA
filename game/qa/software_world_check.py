"""Render the same decoded scene with two SoftwareWorld implementations."""
import argparse
import hashlib
import statistics
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from rosevault_fallback_check import DECODE


COMPARE = """async world=>{
  const [{SoftwareWorld:Old},{SoftwareWorld:New},{worldTriangles},{approaches}]=await Promise.all([
    import('/world-renderer.js?prior'),import('/world-renderer.js'),
    import('/depot-renderer.js'),import('/assets/sector-profiles.js')]);
  const arena=await(await fetch('/api/arena?world='+world)).json();
  await view.setArena(arena);
  if(view.depot)throw Error('Expected Canvas');
  const geometry=worldTriangles(view.scene,world);
  const previous=new Old(geometry),candidate=new New(geometry);
  const eye={id:'renderer-witness',...approaches[world]};
  const sample=(sw,args)=>{
    const start=performance.now();
    sw.draw(...args);
    return +(performance.now()-start).toFixed(2);
  };
  let captured;
  // Both rasterizers receive the exact same effects and motion sample.
  view.software={draw(...args){captured=args;}};
  const frames=[];
  function compare(turn,zoom,crouching,swap,record){
    view.exploreMagnified=zoom===2;
    view.render({...eye,crouching},[],eye.yaw+turn,4500,false);
    const [a,b]=swap?[candidate,previous]:[previous,candidate];
    const first=sample(a,captured),second=sample(b,captured);
    const d1=new Uint32Array(a.depth.buffer),d2=new Uint32Array(b.depth.buffer);
    let visible=0;
    for(let i=0;i<a.pixels.length;i++){
      if(a.pixels[i]!==b.pixels[i] || d1[i]!==d2[i])
        throw Error(world+' at '+turn+' differs at pixel '+i);
      if(d1[i])visible++;
    }
    // At an outer boundary a turn can frame only the painted skyline.
    // Still compare every bit and take a second view towards the approach.
    if(!visible && Math.abs(turn)<1)throw Error('Empty approach in '+world);
    if(record)frames.push({turn,zoom,crouching,visible,first:swap?'candidate':'prior',
      priorMs:swap?second:first,candidateMs:swap?first:second});
  }
  compare(-.12,1,false,false,false);
  compare(-.06,1,false,true,false);
  if(world==='yerevan'){
    for(let round=0;round<4;round++)
      for(let i=0;i<18;i++)compare(+(i*.03).toFixed(2),1,false,!!((round+i)%2),true);
  }
  for(const [i,angle] of [0,1.58,3.16,4.74].entries()){
    compare(angle,1,false,!!(i%2),true);
    compare(angle,2,true,!(i%2),true);
  }
  const sky=frames.filter(f=>!f.visible);
  for(const {turn,zoom,crouching} of sky){
    compare(+(Math.sin(turn)*.25+.05).toFixed(4),zoom,crouching,true,true);
  }
  return {world,revision:arena.mapRevision,width:previous.w,height:previous.h,frames};
}"""


def check(before, after, output):
    with sync_playwright() as driver, driver.chromium.launch(channel="chrome", args=["--disable-webgl"]) as browser:
        request = driver.request.new_context()

        def get(host, path):
            response = request.get(host.rstrip('/') + '/' + path)
            assert response.ok, path
            return response.body()

        prior, current = (get(host, 'world-renderer.js') for host in (before, after))
        results = []
        for world in request.get(after.rstrip('/') + '/api/worlds').json()['worlds']:
            page = browser.new_page()
            try:
                page.route('**/world-renderer.js?prior', lambda r: r.fulfill(body=prior, content_type='text/javascript'))
                page.goto(after.rstrip('/') + '/health')
                page.evaluate(OPEN)
                page.evaluate(DECODE)
                result = page.evaluate(COMPARE, world['key'])
                assert result['revision'] == world['mapRevision']
                if world['key'] == 'yerevan':
                    for edition in ('prior', 'candidate'):
                        result[edition+'TurnMedianMs'] = statistics.median(
                            f[edition+'Ms'] for f in result['frames'][:72])
                results.append(result)
                print(world['key'], len(result['frames']), flush=True)
            finally:
                page.close()
        assert len(results) == 24
        output.parent.mkdir(parents=True, exist_ok=True)
        write(output, dict(browser=browser.version, priorRenderer=hashlib.sha256(prior).hexdigest(),
                           candidateRenderer=hashlib.sha256(current).hexdigest(), results=results,
                           method='Each pair uses candidate art, the same decoded materials and camera, and '
                                  'alternating execution order. Check every pixel and depth bit before compositing. '
                                  'Times cover SoftwareWorld.draw including submission, without readback or presentation. '
                                  'The first 72 Rosevault frames are four 18-step turns. Eight frames of '
                                  'each map check four headings standing at 1× and crouched at 2×. Each empty depth buffer adds a check towards the approach.'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    options = parser.parse_args()
    check(options.before, options.after, options.output)
