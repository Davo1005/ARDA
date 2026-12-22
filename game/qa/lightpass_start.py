"""Profile Yerevan cold WebGL entry and replay its sunlight queries after play."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

PRIOR = '07f96022763a20d69c7c50718adfe0cff4a9165f'

# Production entry stays on the original modules. Observe boundaries of
# setScene, the two buffer submissions, uniforms, and the shadow draw. These
# are host-side durations. No readback, finish or GPU fence inside the clock.
WATCH = """async()=>{
  await (ENTRY_WATCH)();
  const {DepotRenderer}=await import('/depot-renderer.js');
  const {WorldSunlight}=await import('/world-sunlight.js');
  const proto=DepotRenderer.prototype;
  const init=proto.initialize,setup=proto.setScene,bake=WorldSunlight.prototype.bake;
  const now=()=>Math.round(performance.now()*1000);
  const marks={},uploads=[],uniforms=[],data=[],bad=[];
  let scene,geometry,renderer,ranges;
  proto.initialize=function(){
    if(this.world!=='yerevan'||marks.init)return init.apply(this,arguments);
    marks.init=now();
    const result=init.apply(this,arguments);
    marks.ready=now();
    return result;
  };
  proto.setScene=function(model,world){
    if(world!=='yerevan'||marks.scene)return setup.apply(this,arguments);
    scene=model;
    renderer=this;
    const gl=this.gl,restore=[];
    function watch(target,key,stamp){
      const descriptor=Object.getOwnPropertyDescriptor(target,key);
      let value=target[key];
      Object.defineProperty(target,key,{configurable:true,enumerable:true,
        get:()=>value,set:v=>{value=v;marks[stamp]=now()}});
      restore.push(()=>Object.defineProperty(target,key,descriptor?{...descriptor,value}:
        {value,writable:true,configurable:true,enumerable:true}));
    }
    function hook(key,fn){
      const original=gl[key],own=Object.hasOwn(gl,key);
      gl[key]=function(...args){return fn(original,args)};
      restore.push(()=>{if(own)gl[key]=original;else delete gl[key]});
    }
    watch(this.mechanics,'exposure','geometryEnd');
    watch(this,'count','cameraStart');
    watch(this,'batches','cameraEnd');
    hook('bindBuffer',(fn,args)=>{
      const target=args[1];
      if(!marks.bake){
        if(target===this.staticBuffer)marks.verticesBound=now();
        if(target===this.normalBuffer)marks.normalsBound=now();
      }
      return fn.apply(gl,args);
    });
    hook('bufferData',(fn,args)=>{
      const t=now();
      const result=fn.apply(gl,args),end=now();
      if(args[0]!==gl.ARRAY_BUFFER||args[2]!==gl.STATIC_DRAW)bad.push('upload');
      data.push(args[1]);
      uploads.push([t,end,args[1].byteLength]);
      return result;
    });
    for(const key of ['uniform3fv','uniform4fv','uniform1i']){
      hook(key,(fn,args)=>{
        const t=now(),result=fn.apply(gl,args),end=now();
        const name=Object.keys(this.uniforms).find(k=>this.uniforms[k]===args[0])??
          (args[0]===this.sunlight.extentUniform?'extentPass':'lightPass');
        uniforms.push([name,t,end]);
        return result;
      });
    }
    hook('texImage2D',(fn,args)=>{
      if(marks.bake&&!marks.baked)marks.shadowTexture=now();
      return fn.apply(gl,args);
    });
    hook('drawArrays',(fn,args)=>{
      const t=now(),result=fn.apply(gl,args),end=now();
      if(marks.bake&&!marks.baked){
        marks.shadowDraw=t;
        marks.shadowSubmitted=end;
        if(args[0]!==gl.TRIANGLES||args[1]!==0||args[2]!==this.count)bad.push('shadow');
      }
      return result;
    });
    marks.scene=now();
    try{return setup.apply(this,arguments)}
    finally{
      marks.sceneEnd=now();
      for(const undo of restore)undo();
      ranges=this.batches.length;
    }
  };
  WorldSunlight.prototype.bake=function(buffer,g){
    if(this!==renderer?.sunlight)return bake.apply(this,arguments);
    geometry=g;
    marks.bake=now();
    const result=bake.apply(this,arguments);
    marks.baked=now();
    return result;
  };
  async function fingerprint(array){
    const bytes=new Uint8Array(await crypto.subtle.digest('SHA-256',array));
    return Array.from(bytes,x=>x.toString(16).padStart(2,'0')).join('');
  }
  window.lightScene=()=>scene;
  window.lightHash=async g=>[await fingerprint(g.data),await fingerprint(g.normalData)];
  window.readLight=async()=>{
    if(geometry.data!==data[0]||geometry.normalData!==data[1])bad.push('source');
    return {marks,uploads,uniforms,bad,ranges,vertices:renderer.count,materials:geometry.batches.length,
      geometry:await lightHash(geometry)};
  };
}"""

# A separate, local-only replay after all timed shots. Alias just the imported
# lookup in a copy served to this page. The real worldTriangles function text,
# vertex buffer and normal buffer must be identical to the live render.
LOOKUP = """
function createSceneLightLookup(scene){
  const real=lightpassOriginal(scene);
  return (x,z,y)=>{
    const t=globalThis.lightRays;
    if(t.replay)return t.values[t.index++];
    const value=real(x,z,y);
    t.points.push(x,z,y);
    t.values.push(value);
    return value;
  };
}
"""

REPLAY = """async()=>{
  const original=await import('/depot-renderer.js');
  const probe=await import('/lightpass-observe.js');
  const {createSceneLightLookup}=await import('/world-surfaces.js');
  const scene=lightScene(),lookup=createSceneLightLookup(scene);
  const t=window.lightRays={points:[],values:[],replay:false,index:0};
  const captured=probe.worldTriangles(scene,'yerevan');
  const rays=t.values.length,points=new Float64Array(t.points);
  const out={sameCode:original.worldTriangles.toString()===probe.worldTriangles.toString(),
    capture:await lightHash(captured),rays,shaded:t.values.filter(v=>v<1).length,
    coordinates:await crypto.subtle.digest('SHA-256',points).then(b=>
      Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,'0')).join('')),samples:[]};
  t.replay=true;
  const now=()=>Math.round(performance.now()*1000);
  function sample(){
    let changed=0,shaded=0;
    const start=now();
    for(let i=0;i<rays;i++){
      const j=3*i,s=lookup(points[j],points[j+1],points[j+2]);
      if(s!==t.values[i])changed++;
      if(s<1)shaded++;
    }
    return {lightUs:now()-start,changed,shaded};
  }
  async function mesh(fn){
    t.index=0;
    const start=now(),geo=fn(scene,'yerevan'),us=now()-start;
    return {us,consumed:t.index,hash:await lightHash(geo)};
  }
  for(let i=0;i<3;i++){
    const first=i%2?'full':'recorded';
    const result=sample();
    for(const key of [first,first==='full'?'recorded':'full'])
      result[key]=await mesh(key==='full'?original.worldTriangles:probe.worldTriangles);
    out.samples.push(result);
  }
  delete window.lightRays;
  return out;
}"""


def observe_replay(page, source):
    needle = 'import {sceneSurfaces,createSceneLightLookup} from "./world-surfaces.js";'
    assert source.count(needle) == 1
    module = source.replace(needle, needle.replace('Lookup}', 'Lookup as lightpassOriginal}')) + LOOKUP
    page.route('**/lightpass-observe.js', lambda route: route.fulfill(
        status=200, content_type='text/javascript', body=module))
    return page.evaluate(REPLAY)


def run(game, receipt, out):
    from playwright.sync_api import sync_playwright
    from shiftfire_sound import digest, environment, hashes, local_game
    import entryfire_start as entry

    stamp = digest(game/'SHA256SUMS')
    expected = {s[66:]: s[:64] for s in (game/'SHA256SUMS').read_text('utf8').splitlines()}
    assert stamp == receipt['inventorySha256'] and expected['PrismYard.Server.dll'] == receipt['serverSha256']
    assert hashes(game) == dict(expected, SHA256SUMS=stamp)
    module = game/'wwwroot/depot-renderer.js'
    source = module.read_text('utf8')
    rows = []
    original = entry.WATCH
    entry.WATCH = WATCH.replace('ENTRY_WATCH', original)
    try:
        with TemporaryDirectory() as temp, sync_playwright() as pw:
            work = Path(temp)
            with local_game(work, game, environment(work)) as host:
                for mode in entry.MODES:
                    with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
                        version = browser.version
                        pair = entry.room(browser, f'http://127.0.0.1:{host.port}', mode, receipt, out)
                        pages = {c.pages[0].evaluate('mine.team'): c.pages[0] for c in browser.contexts}
                        for row in pair:
                            light = pages[row['team']].evaluate('readLight()')
                            row['light'] = light
                            print(mode, row['team'], intervals(light), flush=True)
                        rows.extend(pair)
                        if mode == entry.MODES[-1]:
                            replay = observe_replay(pages['cyan'], source)
    finally:
        entry.WATCH = original
    assert hashes(game) == dict(expected, SHA256SUMS=stamp)
    return dict(commit=receipt['commit'], archiveSha256=receipt['sha256'], serverSha256=receipt['serverSha256'],
                inventorySha256=stamp, revision=receipt['worlds']['yerevan'], reference=receipt['commit'] == PRIOR,
                world='yerevan', chrome=version, loopbackOnly=True, cacheDisabled=True, memoryHintGB=2, cpu=2,
                settings=[65, False, False, False], rows=rows, moduleSha256=digest(module), replay=replay)


def intervals(light):
    m = light['marks']
    vertex, normal = light['uploads']
    sun = next(item for item in light['uniforms'] if item[0] == 'surfaceSun')
    return dict(geometryUs=m['geometryEnd']-m['scene'], cameraUs=m['cameraEnd']-m['cameraStart'],
                vertexUs=vertex[1]-vertex[0], gapUs=m['bake']-vertex[1], normalUs=normal[1]-normal[0],
                surfaceSunUs=sun[2]-sun[1], bakeUs=m['baked']-m['bake'])


# Immutable Yerevan startup buffer fingerprints measured on 07f96022.
# The query stream may shrink when a face reuses its own corner lighting.
EXPECTED = [
    '2ced2b400c809ba9cad10321ed6f9e84d4c887a23fe927ecd0073c644adde594',
    'e6e9b9b07b9785568d4b1a6719827f8ab7fd1a61188f397f4b01bc2ebf0c1f5c',
]
UNIFORMS = ['surfaceSun', 'extentPass', 'lightPass', 'shadowMap', 'shadowLight',
            'shadowExtent', 'atmosphere', 'reliefFootprint', 'machineFootprint', 'wetAccent']


def check_live(row):
    light = row['light']
    assert not light['bad'] and light['geometry'] == EXPECTED
    assert light['vertices'] == 403641 and light['materials'] == 257 and light['ranges'] == 2068
    m = light['marks']
    vertex, normal = light['uploads']
    assert vertex[2] == light['vertices']*8*4 and normal[2] == light['vertices']*3*4
    uniforms = light['uniforms']
    assert [item[0] for item in uniforms] == UNIFORMS
    stamps = [t for _, start, end in uniforms for t in (start, end)]
    timeline = [row['marks']['lighting'], m['init'], m['scene'], m['geometryEnd'], m['cameraStart'],
                m['cameraEnd'], m['verticesBound'], *vertex[:2], m['normalsBound'], *normal[:2],
                *stamps[:2], m['bake'], m['shadowTexture'], *stamps[2:6], m['shadowDraw'],
                m['shadowSubmitted'], m['baked'], *stamps[6:], m['sceneEnd'], m['ready'],
                row['marks']['renderer']]
    assert all(type(t) is int and t > 0 for t in timeline)
    assert timeline == sorted(timeline)
    phases = intervals(light)
    assert all(value > 0 for key, value in phases.items() if key != 'surfaceSunUs')
    assert phases['normalUs'] + phases['surfaceSunUs'] <= phases['gapUs']
    return phases


def check_replay(replay):
    assert replay['capture'] == EXPECTED and replay['sameCode']
    assert re.fullmatch('[0-9a-f]{64}', replay['coordinates'])
    assert 0 < replay['shaded'] < replay['rays'] <= 403641
    assert len(replay['samples']) == 3
    for sample in replay['samples']:
        assert sample['changed'] == 0 and sample['shaded'] == replay['shaded']
        assert 0 < sample['lightUs'] and sample['full']['us'] > 0 and sample['recorded']['us'] > 0
        assert sample['full']['hash'] == sample['recorded']['hash'] == EXPECTED
        assert sample['full']['consumed'] == 0 and sample['recorded']['consumed'] == replay['rays']


def verify(data, folder):
    """Check live first shots, phase ordering and byte-identical lighting replays offline."""
    import runpy
    from statistics import median

    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert data['reference'] is (data['commit'] == PRIOR)
    assert re.fullmatch('[0-9a-f]{64}', data['moduleSha256'])
    # The reused gate names its own historical package as the reference.
    entry = runpy.run_path(str(Path(__file__).with_name('entryfire_start.py')))
    startup = entry['verify'](dict(data, reference=data['commit'] == entry['PRIOR']), folder)
    live = [check_live(r) for r in data['rows']]
    check_replay(data['replay'])
    samples = data['replay']['samples']
    medians = {k: median(p[k] for p in live) for k in live[0]}
    return dict(shots=startup['shots'], frames=startup['frames'], images=startup['images'],
                wrongFrames=0, liveMedianUs=medians, rays=data['replay']['rays'], shaded=data['replay']['shaded'],
                isolatedLightUs=median(t['lightUs'] for t in samples),
                fullUs=median(t['full']['us'] for t in samples),
                recordedUs=median(t['recorded']['us'] for t in samples),
                normalUploadUs=[p['normalUs'] for p in live])


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for field in ('game', 'receipt', 'out'):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use a new directory outside the game with assertions enabled.')
    receipt = json.loads(args.receipt.read_bytes())
    args.out.mkdir(parents=True)
    data = run(args.game.resolve(), receipt, args.out)
    print(verify(data, args.out))
    (args.out/'summary.json').write_bytes((json.dumps(data, separators=(',', ':'))+'\n').encode())
