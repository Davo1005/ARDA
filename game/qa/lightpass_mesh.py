"""Compare the two packaged scene builders inside the same local match layout."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import digest

MODULES = ('depot-renderer.js', 'world-surfaces.js')
PRIOR_SURFACES = 'e7134687afcdb7d910cce170a46a553623b8228a3a727cd59abfa0463f1ee4d4'
PROBE = """async ({world,order})=>{
  const {ArenaView}=await import('/arena.js');
  const view=new ArenaView(document.createElement('canvas'));
  const layout=await (await fetch('/api/arena?world='+world)).json();
  if(layout.world!==world)throw Error('layout');
  await view.setArena(layout);
  const scene=view.scene;
  if(!scene || !view.depot)throw Error('renderer '+world);
  const times=[[],[]],models=[],builds=[];
  const hash=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),
    v=>v.toString(16).padStart(2,'0')).join('');
  const textHash=x=>hash(new TextEncoder().encode(JSON.stringify(x)));
  async function fingerprint(g){
    return {
      vertices:g.data.length/8,
      data:await hash(g.data),normal:await hash(g.normalData),
      batches:await textHash(g.batches.map(b=>[b.first,b.count,b.emissive,b.decal,b.x,b.z,b.radiusX,b.radiusZ])),
      light:g.light
    };
  }
  const check=async m=>{
    const result={};
    const start=performance.now(),g=m.worldTriangles(scene,world);
    result.firstUs=Math.round((performance.now()-start)*1000);
    result.mesh=await fingerprint(g);
    result.index=g.exposure.gridSize();
    // Exercise both sides of integer cell edges, including negative
    // coordinates. Test the height of a standing, low and elevated player.
    const [dx,dy,dz]=scene.lighting.direction;
    const values=[];
    for(const y of [.68,1.33,3.2]){
      for(let x=-32;x<=32;x++)for(let z=-32;z<=32;z++){
        for(const delta of [-1e-6,0,1e-6])
          values.push(g.exposure(x+y*dx/dy+delta,z+y*dz/dy-delta,y));
      }
    }
    if(values.some(v=>!(v>=0&&v<=1)))throw Error('invalid light');
    result.shade=await hash(new Float64Array(values));
    result.shaded=values.filter(v=>v<1).length;
    result.samples=values.length;
    if(world==='seoul'){
      const joined=scene.joinedTrayScene(),mask={};
      for(let i=0;i<2;i++){
        const tray=m.trayInspection(scene,world,mask);
        const full=await fingerprint(tray(scene)),bare=await fingerprint(tray(joined));
        if(full.data!==result.mesh.data || full.normal!==result.mesh.normal)throw Error('tray');
        if(i===0)result.bare=bare;
        else if(JSON.stringify(bare)!==JSON.stringify(result.bare))throw Error('mask');
      }
      result.mask=await hash(mask.bits);
    }
    return result;
  };
  for(const tag of ['before','after'])
    builds.push(await import('/depot-renderer.js?lightpass='+tag));
  for(const i of order.slice(0,2)) models[i]=await check(builds[i]);
  for(const i of order){
    const start=performance.now(),g=builds[i].worldTriangles(scene,world);
    times[i].push(Math.round((performance.now()-start)*1000));
    if(g.data.length!==models[i].mesh.vertices*8)throw Error('size');
  }
  return {world, revision:layout.mapRevision,models,times,order};
}"""


def capture(before, after, receipts):
    from verify_web_package import hashes
    for game, receipt in zip((before, after), receipts):
        inventory = game/'SHA256SUMS'
        assert digest(inventory) == receipt['inventorySha256']
        files = {s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()}
        assert hashes(game) == dict(files, SHA256SUMS=receipt['inventorySha256'])
        assert files['PrismYard.Server.dll'] == receipt['serverSha256']
    return replay(before, after/'wwwroot', receipts)


def replay(game, candidate, receipts):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment, local_game
    sources, files = {}, []
    for root, tag in zip((game/'wwwroot',candidate),('before','after')):
        files.append({k:digest(root/k) for k in MODULES})
        for key in MODULES:
            js = (root/key).read_text('utf8')
            if key == MODULES[0]:
                assert js.count('"./world-surfaces.js"') == 1
                js = js.replace('"./world-surfaces.js"', '"./world-surfaces.js?lightpass='+tag+'"')
            else:
                # Count references after timing. The accessor leaves the
                # projection, insertion order and light tests untouched.
                hook = "lightLookups.set(scene,exposure);"
                assert js.count(hook)==1
                js=js.replace(hook, """exposure.gridSize=()=>{
    let count=0,refs=0,peak=0;
    const add=list=>{count++;refs+=list.length;peak=Math.max(peak,list.length)};
    for(const column of cells.values()){
      if(Array.isArray(column))add(column);
      else for(const group of column.values())add(group);
    }
    return [count,refs,peak];
  };
  """+hook)
            sources[key+'?lightpass='+tag] = js

    def route(request):
        name = request.request.url.split('/')[-1]
        request.fulfill(content_type='text/javascript',body=sources[name])

    rows = []
    with TemporaryDirectory() as temp, sync_playwright() as pw:
        work = Path(temp)
        with local_game(work,game,environment(work)) as server, pw.chromium.launch(channel='chrome') as browser:
            version = browser.version
            for n,world in enumerate(sorted(receipts[0]['worlds'])):
                page = browser.new_page()
                page.route('**/*?lightpass=*',route)
                page.goto(f'http://127.0.0.1:{server.port}/health')
                row = page.evaluate(PROBE,dict(world=world,order=[n%2,1-n%2,1-n%2,n%2]))
                rows.append(row)
                page.close()
                print(world, row['times'], flush=True)
                check_world(row,n,receipts[0]['worlds'])
    return dict(archives=[r['sha256'] for r in receipts], chrome=version, sources=files, rows=rows)


def check_world(row, n, worlds):
    key = sorted(worlds)[n]
    assert row['world'] == key and row['revision'] == worlds[key]
    assert row['order'] == [n%2,1-n%2,1-n%2,n%2]
    a,b = row['models']
    for model in (a,b):
        cells,refs,peak=model['index']
        assert 0<cells<=refs and 0<peak<=refs
    for field in ('mesh','shade','samples','shaded','bare','mask'):
        assert a.get(field)==b.get(field), (key,field)
    assert a['samples']==38025 and 0<=a['shaded']<=a['samples']
    assert a['mesh']['vertices']>0 and a['mesh']['vertices']%3==0
    stamps = [a['shade']]
    if key=='seoul':
        stamps.append(a['mask'])
        assert 0<a['bare']['vertices']<a['mesh']['vertices']
    for mesh in [a['mesh']]+([a['bare']] if key=='seoul' else []):
        stamps.extend(mesh[field] for field in ('data','normal','batches'))
    assert all(re.fullmatch('[a-f0-9]{64}',s) for s in stamps)
    for m,times in zip((a,b), row['times'], strict=True):
        assert len(times)==2 and all(type(x) is int and 0<x<30000000 for x in [m['firstUs'],*times])


def verify(data, old, new, pins):
    # The scene layouts come from the earlier server. Both renderers
    # receive the exact same instance objects. The shared renderer's
    # bytes participate in the revision of every arena.
    assert len(data['rows']) == len(new['worlds']) == 24
    assert old['worlds'].keys() == new['worlds'].keys()
    assert all(old['worlds'][k] != v for k,v in new['worlds'].items())
    assert data['archives']==[old['sha256'],new['sha256']]
    assert data['sources']==[{k:p[k] for k in MODULES} for p in pins]
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome'])
    for n,row in enumerate(data['rows']):
        check_world(row,n,old['worlds'])
    def totals(i):
        return sum(median(r['times'][i]) for r in data['rows'])/1000
    return dict(worlds=24, samples=24*38025,
                vertices=sum(r['models'][0]['mesh']['vertices'] for r in data['rows']),
                priorMs=totals(0),currentMs=totals(1),
                faster=sum(sum(r['times'][1])<sum(r['times'][0]) for r in data['rows']))


if __name__ == '__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('before','after','output'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.output.exists():
        parser.error('Enable assertions and select a new output file.')
    root=Path(__file__).resolve().parents[1]/'verification/arda-worlds'
    stages=(root/'entryfire',root/'lightpass')
    receipts=[json.loads((s/'player.json').read_bytes()) for s in stages]
    pins=[json.loads((s/'release.json').read_bytes())['changedFiles'] for s in stages]
    pins[0][MODULES[1]]=PRIOR_SURFACES
    result=capture(args.before.resolve(),args.after.resolve(),receipts)
    print(verify(result,*receipts,pins))
    args.output.write_bytes((json.dumps(result,indent=2)+'\n').encode())
