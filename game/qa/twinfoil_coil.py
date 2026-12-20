"""Warm, synchronous 800 × 450 return draws with a fitted doorway and equipped courier."""
import argparse
import gzip
from hashlib import sha256
import itertools
import json
from pathlib import Path
import subprocess

from playwright.sync_api import sync_playwright

from gillmark_cost import DRAW, VANTAGES, OPEN, LOAD, MARKET, paired, write
from gillmark_views import SHAPES, capture as capture_gate, pictures

PAGE = LOAD.replace('view.art.skyline', 'view.art?.skyline').replace('640px;height:360px', '800px;height:450px')
CAST = VANTAGES['return']
CLOTH = 'tokyo-fish-gate-print'
YARD = 'tokyo-umbrella-yard'
MODES = ('off', 'sham', 'full')
ORDERS = list(itertools.permutations(MODES))
LOADS = [variant for seq in ORDERS if seq.index('off') < seq.index('full') for variant in (seq, seq[::-1])]
PREPARE = """async ({mode,cast})=>{
    if(!view.depot.mechanics.crewOutfit)throw Error('Missing courier');
    window.cast=cast;
    const p=cast[0];
    if(view.layout.blocks.some(b=>Math.abs(p.x-b.x)<b.w/2+.45 && Math.abs(p.z-b.z)<b.d/2+.45))
      throw Error('Blocked courier');
    const print=view.scene.meshes.find(m=>m.id==='tokyo-fish-gate-print');
    const layers={};
    for(const f of print.faces){
      const [x,,z]=print.vertices[f.indices[0]], dx=Math.sign(x-45.45), dz=Math.sign(z+11.36);
      const key=(dx<0?'west':'east')+(dx===dz?'Eye':'Carp');
      const section=layers[key]??={triangles:0,faces:0};
      section.triangles+=f.indices.length-2;
      section.faces++;
    }
    const r=view.depot,sun=r.sunlight,{texture,extent,light,bake}=sun;
    const n=r.count, meshes=view.scene.meshes.map(m=>{
      if(m.id!=='tokyo-fish-gate-print')return m;
      // Sham removes a nonexistent material. Full retains the original face array.
      return {...m,faces:mode==='full'?m.faces:m.faces.filter(f=>mode==='sham' && f.material!=='no-such-dye')};
    });
    sun.bake=()=>{};
    try{r.setScene({...view.scene,meshes},view.world)}finally{sun.bake=bake}
    if(texture!==sun.texture || extent!==sun.extent || light!==sun.light)
      throw Error('Lighting changed');
    await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
    const gl=r.gl,dbg=gl.getExtension('WEBGL_debug_renderer_info');
    return {layers,removed:(n-r.count)/3,triangles:r.count/3,light,extent,
            renderer:dbg?gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER)};
}"""


def trial(browser, url, index):
    reverse = index % 2
    pages, checks, errors = {}, {}, []
    for mode in LOADS[index]:
        page = pages[mode] = browser.new_page()
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(url.rstrip('/') + '/health')
        page.evaluate(OPEN)
        version = page.evaluate(PAGE, MARKET)
        meshes = page.evaluate(SHAPES)['found']
        data = page.evaluate(PREPARE, dict(mode=mode, cast=CAST['actors']))
        assert data['removed'] == (440 if mode == 'off' else 0), data
        checks[mode] = dict(revision=version, print=meshes[CLOTH], gate=meshes[YARD], **data)
    rows = []
    for tier in (1, .5, 0):
        for zoom in (1, 2):
            args = dict(pose=CAST['camera'], zoom=zoom, tier=tier, swing=False)
            for page in pages.values():
                page.evaluate(DRAW, dict(args, first=-6, count=6))
            for i in range(12):
                order = ORDERS[i % 6]
                if reverse:
                    order = order[::-1]
                first = 6 * (i % 6)
                samples = {m: pages[m].evaluate(DRAW, dict(args, first=first, count=6)) for m in order}
                rows.append(dict(tier=tier, zoom=zoom, first=first, order=order, samples=samples))
            print('Completed', reverse, tier, zoom, flush=True)
    stamps = {}
    for zoom in (1, 2):
        args = dict(pose=CAST['camera'], zoom=zoom, tier=1, swing=False, first=0, count=1, hash=True)
        stamps[str(zoom)] = {m:p.evaluate(DRAW, args) for m,p in pages.items()}
    empty = {}
    for m, page in pages.items():
        page.evaluate("window.cast=[]")
        empty[m] = page.evaluate(DRAW, dict(pose=CAST['camera'], zoom=1, tier=1, swing=False, first=0, count=1, hash=True))
    assert not errors, errors
    return dict(order=list(pages), browser=browser.version, checks=checks, frames=stamps, empty=empty, rows=rows)


def run(url, root):
    root.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        for i in range(len(LOADS)):
            with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
                record = trial(browser, url, i)
                write(root / f'order-{i}.json', record)
                print(record['order'], flush=True)


def inspect(url, root):
    poses = {k:p for k,p in pictures().items() if k in ('red', 'blue', 'foot', 'west', 'east')}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        frames, _ = capture_gate(browser, url, root / 'photos', poses)
    write(root / 'photos.json', frames)


def comparisons(rows):
    result = {}
    for key, left, right in (('print', 'off', 'full'), ('noop', 'sham', 'full'), ('retained', 'off', 'sham')):
        series = [dict(before=r['samples'][left], after=r['samples'][right]) for r in rows]
        result[key] = paired(series)
    return result


def deltas(rows):
    return {k: v['pairedBlockMedianDelta'] for k, v in comparisons(rows).items()}


def report(data):
    def read(file):
        return json.loads(file.read_bytes())

    base = Path(__file__).resolve().parents[1] / 'verification/arda-worlds'
    reference = base / 'gillmark'
    original = read(reference / 'timing.json')
    assert CAST == original['views']['return'] and original['size'] == [800, 450]
    changes = read(reference / 'views/comparison.json')['changed']
    old = read(reference / 'routes/posts.json')['after']
    assert old == data['door']
    assert old['gate']['width'] == 2.04 and old['boxes'][0]['x'] == [45.36, 45.5415]
    assert old['print']['triangles'] == 440 and len(old['print']['colors']) == 8
    assert len(old['passage']) == 12
    for line in old['passage']:
        assert [(r['from'], r['to'], r['passed']) for r in line['spans']] == [
            (-571, -571, False), (-570, 570, True), (571, 571, False)]
    release = read(base / 'twinfoil/checks/regression.json')
    revision = release['stations']['revisions'][MARKET][1]
    photos = data['photos']
    assert photos['mapRevision'] == revision
    earlier = read(reference / 'views/comparison.json')['editions']['after']['files']
    assert set(photos['files']) == {f'{name}-{mode}.webp' for name in ('red','blue','west','east','foot')
                                    for mode in ('webgl', 'canvas')}
    assert all(earlier[f] == h for f, h in photos['files'].items())
    assert len(data['runs']) == len(LOADS) == 6
    full = data['runs'][0]['checks']['full']
    assert full['revision'] == revision
    assert full['print'] == changes[CLOTH][1] and full['gate'] == changes[YARD][1]
    assert sum(part['faces'] for part in full['layers'].values()) == 184
    for subject in ('Carp', 'Eye'):
        assert full['layers']['west' + subject] == full['layers']['east' + subject]
    assert sum(part['triangles'] for part in full['layers'].values()) == 440
    orders, all_rows = [], []
    for index, run in enumerate(data['runs']):
        reverse = index % 2
        assert run['order'] == list(LOADS[index])
        assert run['browser'] == data['runs'][0]['browser']
        for mode in MODES:
            removed = 440 if mode == 'off' else 0
            assert run['checks'][mode] == dict(full, removed=removed, triangles=full['triangles'] - removed)
        for stamp in [run['frames']['1'], run['frames']['2'], run['empty']]:
            assert stamp['full'] == stamp['sham']
        assert run['frames']['2']['full'] == run['frames']['2']['off']
        assert run['frames']['1']['full'] != run['frames']['1']['off']
        assert run['frames']['1']['full'] != run['empty']['full']
        assert run['frames'] == data['runs'][0]['frames'] and run['empty'] == data['runs'][0]['empty']
        assert run['empty']['full'] != run['empty']['off']
        rows = run['rows']
        assert len(rows) == 72
        for i, row in enumerate(rows):
            order = ORDERS[i % 6]
            assert row['order'] == list(order[::-1] if reverse else order)
            assert (row['tier'], row['zoom'], row['first']) == ((1,.5,0)[i//24], 1+(i//12)%2, (i%6)*6)
            assert list(row['samples']) == row['order']
            for record in row['samples'].values():
                assert len(record['out']) == 6 and record['idle'] >= 0
                assert all(0 <= sent <= done and done > 0 for sent, done in record['out'])
        orders.append(dict(loaded=run['order'], comparisons=comparisons(rows)))
        all_rows.extend(rows)
    # Each loaded-first group contains all three positions of the control tab.
    grouped = {}
    for m in ('off', 'full'):
        group = [r for trial in data['runs'] if trial['order'].index(m) <
                 trial['order'].index('full' if m == 'off' else 'off') for r in trial['rows']]
        assert len(group) == 216
        grouped[m] = comparisons(group)
    by_zoom = {}
    for z in (1, 2):
        subset = [r for r in all_rows if r['zoom'] == z]
        by_zoom[str(z)] = dict(
            blocks=len(subset), pooled=deltas(subset),
            byLaunch=[deltas([r for r in trial['rows'] if r['zoom'] == z]) for trial in data['runs']],
            earlier={mode: deltas([r for trial in data['runs'] if trial['order'].index(mode) <
                                   trial['order'].index('off' if mode == 'full' else 'full')
                                   for r in trial['rows'] if r['zoom'] == z])
                     for mode in ('off', 'full')})
    cells = [dict(tier=tier, zoom=zoom, deltaMs=deltas([row for row in all_rows
                                                      if row['tier'] == tier and row['zoom'] == zoom]))
             for tier in (1, .5, 0) for zoom in (1, 2)]
    return dict(browser=data['runs'][0]['browser'], publication=release['assemblies']['after'],
                revision=revision, photographs=photos, returnView=CAST, size=[800,450], renderer=full['renderer'],
                triangles=full['triangles'], parts=full['layers'], printed=440, passed=13692, blocked=24,
                orders=orders, first=grouped, total=comparisons(all_rows), byZoom=by_zoom, bySetting=cells)


def seal(root, destination):
    photos = json.loads((root / 'photos.json').read_bytes())
    for name, expected in photos['files'].items():
        assert sha256((root / 'photos' / name).read_bytes()).hexdigest() == expected
    dataset = dict(photos=photos, door=json.loads((root / 'post.json').read_bytes()),
                   runs=[json.loads((root / f'order-{i}.json').read_bytes()) for i in range(len(LOADS))])
    raw = gzip.compress(json.dumps(dataset, separators=(',', ':'), allow_nan=False).encode(), mtime=0)
    summary = report(dataset)
    destination.mkdir(parents=True, exist_ok=True)
    (destination / 'samples.json.gz').write_bytes(raw)
    write(destination / 'timing.json', dict(summary, samplesSha256=sha256(raw).hexdigest()))
    verify(destination)


def verify(destination):
    summary = json.loads((destination / 'timing.json').read_bytes())
    raw = (destination / 'samples.json.gz').read_bytes()
    assert sha256(raw).hexdigest() == summary.pop('samplesSha256')
    assert report(json.loads(gzip.decompress(raw))) == summary
    for record in [*summary['orders'], dict(loaded=['both'], comparisons=summary['total'])]:
        print(record['loaded'], {k:v['pairedBlockMedianDelta'] for k,v in record['comparisons'].items()})


def main():
    if not __debug__:
        raise RuntimeError('Run with Python assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    tasks = parser.add_subparsers(dest='task', required=True)
    capture = tasks.add_parser('capture')
    capture.add_argument('url')
    capture.add_argument('publication', type=Path)
    capture.add_argument('scratch', type=Path)
    export = tasks.add_parser('seal')
    export.add_argument('scratch', type=Path)
    export.add_argument('destination', type=Path)
    tasks.add_parser('verify').add_argument('destination', type=Path)
    args = parser.parse_args()
    if args.task == 'capture':
        root = args.scratch.resolve()
        root.mkdir(parents=True, exist_ok=True)
        dll = args.publication / 'PrismYard.Server.dll'
        archive = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/twinfoil/checks/regression.json'
        assert sha256(dll.read_bytes()).hexdigest() == json.loads(archive.read_bytes())['assemblies']['after']
        subprocess.run(['node', str(Path(__file__).with_name('gillmark_routes.mjs')),
                        str(args.publication.resolve()), str(root / 'post.json')], check=True)
        run(args.url, root)
        inspect(args.url, root)
    elif args.task == 'seal':
        seal(args.scratch, args.destination)
    else:
        verify(args.destination)


if __name__ == '__main__':
    main()
