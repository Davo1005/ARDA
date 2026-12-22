"""Measure the lifetime of city sunlight lookups in a single WebGL view."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1] / 'verification' / 'arda-worlds'
OLD = '16d06c8c4d63620dbd191f007eea4e48d88cd9d4'
SURFACE = 'world-surfaces.js'

SETUP = """async () => {
  const {ArenaView} = await import('/arena.js');
  const {createSceneLightLookup} = await import('/world-surfaces.js');
  const {DepotRenderer} = await import('/depot-renderer.js');
  const canvas = document.createElement('canvas');
  document.body.replaceChildren(canvas);
  canvas.style.cssText='display:block;width:800px;height:450px';
  const view = new ArenaView(canvas), refs = [];
  const now = () => Math.round(performance.now()*1000);
  let arrays, uploads, duration;
  const original = DepotRenderer.prototype.setScene;
  DepotRenderer.prototype.setScene = function(...args) {
    const gl = this.gl, upload = gl.bufferData;
    gl.bufferData = function(...values) {
      const begin = now();
      const result = upload.apply(gl,values);
      const end = now();
      if(values[0]===gl.ARRAY_BUFFER && values[2]===gl.STATIC_DRAW) {
        arrays.push(values[1]);
        uploads.push([values[1].byteLength, end-begin]);
      }
      return result;
    };
    const t = now();
    try { return original.apply(this,args); }
    finally {duration=now()-t; delete gl.bufferData;}
  };
  // Hold a weak reference to each result. Nothing in the test retains a
  // scene or its lookup after the application moves on to the next map.
  window.retained = () => refs.flatMap((ref,i)=>ref.deref()?[i]:[]);
  window.visit = async world => {
    arrays=[]; uploads=[];
    const response=await fetch('/api/arena?world='+world);
    const layout=await response.json();
    const t=now();
    await view.setArena(layout);
    const elapsed=now()-t;
    if(!view.depot || !view.scene || view.depot.gl.isContextLost())throw Error('renderer');
    const exposure=view.lightAt;
    const same=exposure===view.depot.mechanics.exposure &&
        exposure===createSceneLightLookup(view.scene);
    refs.push(new WeakRef(exposure));
    const saved=arrays;
    arrays=null;
    const digest=async a=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',a)),
        v=>v.toString(16).padStart(2,'0')).join('');
    const hashes=await Promise.all(saved.map(digest));
    return {world:layout.world,revision:layout.mapRevision,elapsed,duration,uploads,hashes,same};
  };
  window.drawView = async team => {
    // Use a fixed view and clock for every package and repeat.
    const actor={id:'visit',team,x:team==='cyan'?-2:2,y:0,z:team==='cyan'?12:-12,
                 yaw:team==='cyan'?0:Math.PI,crouching:false,grounded:true};
    for(let i=0;i<3;i++){
      await new Promise(r=>requestAnimationFrame(r));
      view.render(actor,[],actor.yaw,4500,false);
    }
    return canvas.toDataURL('image/webp',.92);
  };
}"""


def read(path):
    return json.loads(path.read_bytes())


def walk(worlds):
    # End each lap on Yerevan so retained sizes have the same live scene.
    others = sorted(set(worlds) - {'yerevan'})
    return [*others, 'yerevan', *others, 'yerevan']


def capture(game, receipt, out):
    from base64 import b64decode
    from playwright.sync_api import sync_playwright
    from verify_web_package import hashes, local_game, environment
    inventory = game / 'SHA256SUMS'
    before = {line[66:]: line[:64] for line in inventory.read_text('utf8').splitlines()}
    assert sha256(inventory.read_bytes()).hexdigest() == receipt['inventorySha256']
    assert hashes(game) == dict(before, SHA256SUMS=receipt['inventorySha256'])
    assert before['PrismYard.Server.dll'] == receipt['serverSha256']
    rows, images = [], {}
    with TemporaryDirectory() as temp, sync_playwright() as pw:
        work = Path(temp)
        with local_game(work, game, environment(work)) as server, pw.chromium.launch(
                channel='chrome', args=['--mute-audio']) as browser:
            version = browser.version
            page = browser.new_page(viewport=dict(width=840, height=490))
            page.goto(f'http://127.0.0.1:{server.port}/health')
            cdp = page.context.new_cdp_session(page)

            def memory():
                m = cdp.send('Runtime.getHeapUsage')
                return [int(m[k]) for k in ('usedSize', 'backingStorageSize')]

            def collect():
                cdp.send('HeapProfiler.collectGarbage')
                return memory()

            page.evaluate(SETUP)
            start = collect()
            for i, world in enumerate(walk(receipt['worlds'])):
                row = page.evaluate('world=>visit(world)', world)
                row['sample'] = memory()
                row['collected'] = collect()
                row['live'] = page.evaluate('retained()')
                if world in ('yerevan','melbourne') and i>=24:
                    for team in ('cyan','amber'):
                        url = page.evaluate('team=>drawView(team)', team)
                        assert url.startswith('data:image/webp;base64,')
                        photo = b64decode(url.split(',')[1])
                        name = world+'-'+team+'.webp'
                        (out / name).write_bytes(photo)
                        images[name] = sha256(photo).hexdigest()
                print(i, world, row['collected'][0]//1048576, len(row['live']), flush=True)
                rows.append(row)
            page.close()
    assert hashes(game) == dict(before, SHA256SUMS=receipt['inventorySha256'])
    return dict(commit=receipt['commit'], archive=receipt['sha256'], chrome=version,
                module=before['wwwroot/'+SURFACE], start=start, images=images, rows=rows)


def verify(data, folder, receipt, pins):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert data['commit'] == receipt['commit'] and data['archive'] == receipt['sha256']
    assert data['module'] == pins[SURFACE]
    assert len(data['chrome'].split('.')) == 4
    expected = read(ROOT / 'lightpass/mesh.json')['rows']
    rows = data['rows']
    worlds = list(receipt['worlds'])
    assert [r['world'] for r in rows] == walk(worlds)
    assert len(expected) == len(worlds) == 24
    assert len(rows) == 48
    for i, row in enumerate(rows):
        world = row['world']
        assert row['same'] and row['revision'] == receipt['worlds'][world]
        baseline = expected[i % 24]
        assert world == baseline['world']
        mesh = baseline['models'][1]['mesh']
        assert row['hashes'] == [mesh['data'], mesh['normal']]
        assert [t[0] for t in row['uploads']] == [mesh['vertices']*k for k in (32, 12)]
        times = [t[1] for t in row['uploads']]
        assert all(type(n) is int and n >= 0 for n in times)
        assert 0 <= sum(times) <= row['duration'] <= row['elapsed']
        assert row['live'] == sorted(set(row['live'])) and row['live'][-1] == i
        assert row['live'][0] >= 0
        for sample in (row['collected'],row['sample'],data['start']):
            assert len(sample) == 2 and all(type(n) is int and n > 0 for n in sample)
    live = [len(r['live']) for r in rows]
    # The two visits to a world can share one lookup in the old renderer.
    # The current view must release old grids even when all modules stay loaded.
    if receipt['commit'] == OLD:
        assert live[23] >= 16 and live[-1] >= 32
    else:
        assert max(live) <= 2 and live[23] == live[-1] == 1
        assert all(i - min(r['live']) <= 1 for i,r in enumerate(rows))
    assert set(data['images']) == {f'{w}-{t}.webp' for w in ('melbourne','yerevan') for t in ('cyan','amber')}
    for name, digest in data['images'].items():
        image = (folder / name).read_bytes()
        assert image[8:12] == b'WEBP' and sha256(image).hexdigest() == digest

    def mib(n):
        return round(n / 1048576, 2)

    return dict(visits=len(rows), afterLapsMiB=[mib(rows[i]['collected'][0]) for i in (23,47)],
                highestSampleMiB=mib(max(r['sample'][0] for r in rows)),
                maxNormalUploadMs=max(r['uploads'][1][1] for r in rows)/1000,
                medianNormalUploadMs=median(r['uploads'][1][1] for r in rows)/1000,
                medianVisitMs=[median(r['elapsed'] for r in group)/1000 for group in (rows[:24],rows[24:])],
                liveIndices=[live[23], live[-1]], maxLive=max(live))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for key in ('game','receipt','out'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and choose a new directory outside the game.')
    args.out.mkdir(parents=True)
    receipt = read(args.receipt)
    result = capture(args.game.resolve(),receipt,args.out.resolve())
    (args.out/'summary.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(verify(result,args.out,receipt,read(args.receipt.with_name('release.json'))['changedFiles']))
