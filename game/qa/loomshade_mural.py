"""Coil Market repair wall at the original standing camera and the Gate control."""
import argparse
from base64 import b64decode
import gzip
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from shutterfin_mural import CASES, OPEN, LOAD_800, PREPARE, TIME, VIEWS, paired, write
from gillmark_views import SHAPES


WHOLE = ('published', *CASES, 'noGate')
PARTS = ('published', 'full', 'noLeft', 'noRight', 'noLetter', 'noFigures', 'noMural', 'noGate')
SCHEDULE = (WHOLE, WHOLE[::-1], PARTS, PARTS[::-1])
WORLD = 'tokyo'
FRAMES = {k:dict(pose=dict(x=x, z=z, y=0, yaw=yaw), tier=1, zoom=1, swing=False)
          for k, (x, z, yaw) in VIEWS.items() if k in ('shelter', 'gate')}
OMIT = PREPARE.replace("if(variant==='noSigns'", """
    if(variant==='noGate' && m.id==='tokyo-fish-gate-print')return {...m,faces:[]};
    if(variant==='noSigns'""").replace("if(variant==='noMural')", """
      if(variant==='noLeft')return i<sky || i>=m.middle;
      if(variant==='noRight')return i<m.middle || i>=stamps;
      if(variant==='noLetter')return i<figures || i>=letter;
      if(variant==='noMural')""")
READY = """()=>{
    const r=view.depot, gl=r.gl, dbg=gl.getExtension('WEBGL_debug_renderer_info');
    return {extent:r.sunlight.extent, light:r.sunlight.light, removed:0, triangles:r.count/3,
            renderer:dbg?gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER)};
}"""


def mark(route):
    # Match the Shutterfin ranges and mark the join between the two winged seals.
    response = route.fetch()
    src = response.text()
    for call in ('skyline(kit);', 'wings(kit,180,66,27);', 'courier(kit);', 'envelope(kit,-3,20,34);'):
        assert src.count(call) == 1
        src = src.replace(call, call + ' (m.boundaries??=[]).push(m.faces.length);')
    left = 'wings(kit,-180,66,27);'
    assert src.count(left) == 1
    route.fulfill(response=response, body=src.replace(left, left + ' m.middle=m.faces.length;'))


def sequence(modes, i, reverse):
    pivot = i % len(modes)
    order = modes[pivot:] + modes[:pivot]
    return order[::-1] if (i >= len(modes)) != reverse else order


def trial(browser, url, root, index):
    pages, checks, errors = {}, {}, []
    modes = SCHEDULE[index]
    reverse = bool(index % 2)
    for mode in modes:
        page = pages[mode] = browser.new_page()
        page.on('pageerror', lambda error: errors.append(str(error)))
        if mode != 'published':
            page.route('**/worlds/tokyo/shelter.js*', mark)
        page.goto(url.rstrip('/') + '/health')
        page.evaluate(OPEN)
        rev = page.evaluate(LOAD_800, WORLD)
        shapes = page.evaluate(SHAPES)['found']
        info = page.evaluate(READY)
        if mode != 'published':
            info.update(page.evaluate(OMIT, mode))
        checks[mode] = dict(revision=rev, scene=sha256(json.dumps(shapes, sort_keys=True).encode()).hexdigest(),
                            mural=shapes['goldfold-shelter'], gate=shapes['tokyo-fish-gate-print'],
                            yard=shapes['tokyo-umbrella-yard'], **info)
    print('Loaded', index, {m:d['removed'] for m,d in checks.items()}, flush=True)
    runs, pictures = {}, {}
    for name in ('shelter', 'gate'):
        selected = modes
        frame = FRAMES[name]
        for mode in selected:
            pages[mode].evaluate(TIME, dict(frame, first=-8, count=8))
        rows = runs[name] = []
        for i in range(2 * len(selected)):
            order = sequence(selected, i, reverse)
            block = {m:pages[m].evaluate(TIME, dict(frame, first=i*6, count=6)) for m in order}
            rows.append(dict(order=order, samples=block))
        print('Completed', index, name, flush=True)
        pictures[name] = {}
        for mode in selected:
            page = pages[mode]
            signature = page.evaluate(TIME,dict(frame, first=0, count=1, hash=True))
            pictures[name][mode] = signature
            encoded = page.evaluate("view.canvas.toDataURL('image/png').split(',')[1]")
            (root / f'{index}-{name}-{mode}.png').write_bytes(b64decode(encoded))
    assert not errors, errors
    return dict(order=modes, browser=browser.version, checks=checks, pictures=pictures, runs=runs)


def run(url, root):
    root.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw:
        for i in range(len(SCHEDULE)):
            with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
                sample = trial(browser, url, root, i)
                write(root / f'order-{i}.json', sample)


def deltas(shot, baseline):
    red, green, blue = ImageChops.difference(shot.convert('RGB'), baseline.convert('RGB')).split()
    image = ImageChops.lighter(red, ImageChops.lighter(green, blue))
    hist = image.histogram()
    bounds = image.getbbox()
    return dict(pixels=sum(hist[1:]), contrast32=sum(hist[32:]), bounds=list(bounds) if bounds else None)


def frame_checks(root, runs, output=None):
    changes = {}
    for camera in ('shelter', 'gate'):
        base = Image.open(root / f'0-{camera}-published.png').convert('RGBA')
        assert base.size == (800, 450)
        if output:
            base.save(output / f'{camera}.webp', lossless=True, method=2)
        measured = changes[camera] = {}
        for index, run in enumerate(runs):
            for mode in run['order']:
                raw = Image.open(root / f'{index}-{camera}-{mode}.png').convert('RGBA')
                assert raw.size == base.size
                assert sha256(raw.tobytes()).hexdigest() == run['pictures'][camera][mode]
                result = deltas(raw, base)
                assert result == measured.setdefault(mode, result)
    return changes


def controls(rows):
    def match(variant, reference):
        return paired([dict(before=row['samples'][variant], after=row['samples'][reference]) for row in rows
                       if variant in row['samples']])

    variants = sorted({k for row in rows for k in row['samples']} - {'published'})
    return {m:dict(reference=match(m, 'published'), rebuilt=match(m, 'full') if m != 'full' else None)
            for m in variants}


def differences(comparison):
    return {k:row['reference']['pairedBlockMedianDelta'] for k,row in comparison.items()}


def report(data):
    base = Path(__file__).resolve().parents[1] / 'verification/arda-worlds'
    release = json.loads((base / 'loomshade/checks/regression.json').read_bytes())
    history = [json.loads((base / 'shutterfin' / name).read_bytes()) for name in ('mural.json', 'mural-repeat.json')]
    gate = json.loads((base / 'gillmark/views/comparison.json').read_bytes())['changed']
    runs = data['runs']
    assert len(runs) == 4
    full = runs[0]['checks']['published']
    assert full['revision'] == release['stations']['revisions'][WORLD][1]
    assert full['gate'] == gate['tokyo-fish-gate-print'][1] and full['yard'] == gate['tokyo-umbrella-yard'][1]
    assert full['removed'] == 0 and full['mural'][0] == 679
    removed = {}
    orders, comparisons = [], {}
    for index, (trial, modes) in enumerate(zip(runs, SCHEDULE, strict=True)):
        assert trial['browser'] == runs[0]['browser'] and trial['order'] == list(modes)
        assert set(trial['checks']) == set(modes)
        for mode, detail in trial['checks'].items():
            assert detail == dict(full, removed=detail['removed'])
            assert removed.setdefault(mode, detail['removed']) == detail['removed']
        order = dict(loaded=trial['order'])
        for name in ('shelter', 'gate'):
            pictures = trial['pictures'][name]
            assert set(pictures) == set(modes) and pictures['full'] == pictures['published']
            assert all((sig == pictures['published']) == (data['changes'][name][m]['pixels'] == 0)
                       for m,sig in pictures.items())
            rows = trial['runs'][name]
            assert len(rows) == 16
            for i, row in enumerate(rows):
                assert row['order'] == list(sequence(modes, i, bool(index%2)))
                assert list(row['samples']) == row['order']
                for sample in row['samples'].values():
                    assert len(sample['out']) == 6 and sample['idle'] >= 0
                    assert all(0 <= sent <= complete and complete > 0 for sent,complete in sample['out'])
            values = controls(rows)
            order[name] = dict(deltaMs=differences(values),
                               rebuiltMs={m:c['rebuilt']['pairedBlockMedianDelta'] for m,c in values.items()
                                          if m != 'full'})
        orders.append(order)
    assert removed['full'] == 0 and removed['noGate'] == 440
    assert removed['noLeft'] + removed['noRight'] + removed['noLetter'] == removed['noEmblems']
    assert removed['noFigures'] + removed['noEmblems'] + removed['noSkyline'] == 679
    for prior in history:
        for creation in ('forward','reverse'):
            earlier = prior[creation]
            assert earlier['camera'] == FRAMES['shelter']
            # The signs are a separate pair of meshes, revised since Shutterfin.
            for variation in CASES:
                previous = earlier['info'][variation]['removed']
                if variation == 'noSigns':
                    assert (previous, removed[variation]) == (289, 317)
                else:
                    assert removed[variation] == previous
    for name in ('shelter', 'gate'):
        comparisons[name] = controls([row for trial in runs for row in trial['runs'][name]])
    return dict(publication=release['assemblies']['after'], revision=full['revision'],
                renderer=full['renderer'], browser=runs[0]['browser'], cameras=FRAMES,
                size=[800,450], geometry=full, removed=removed, pictures=data['changes'],
                orders=orders, measuredFrames=4*2*16*8*6, comparisons=comparisons)


def seal(root, output):
    runs = [json.loads((root / f'order-{i}.json').read_bytes()) for i in range(len(SCHEDULE))]
    output.mkdir(parents=True, exist_ok=True)
    data = dict(runs=runs, changes=frame_checks(root, runs, output))
    result = report(data)
    raw = gzip.compress(json.dumps(data, allow_nan=False, separators=(',', ':')).encode(), mtime=0)
    (output / 'samples.json.gz').write_bytes(raw)
    write(output / 'timing.json', dict(result, samplesSha256=sha256(raw).hexdigest()))
    verify(output)


def verify(folder):
    summary = json.loads((folder / 'timing.json').read_bytes())
    raw = (folder / 'samples.json.gz').read_bytes()
    assert sha256(raw).hexdigest() == summary.pop('samplesSha256')
    data = json.loads(gzip.decompress(raw))
    assert report(data) == summary
    for name in ('shelter', 'gate'):
        with Image.open(folder / f'{name}.webp') as im:
            assert im.size == (800,450)
            signature = sha256(im.convert('RGBA').tobytes()).hexdigest()
        assert all(trial['pictures'][name]['published'] == signature for trial in data['runs'])
        print(name, differences(summary['comparisons'][name]))


def main():
    if not __debug__:
        raise RuntimeError('Run Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    tasks = parser.add_subparsers(dest='task', required=True)
    capture = tasks.add_parser('capture')
    capture.add_argument('url')
    capture.add_argument('scratch', type=Path)
    export = tasks.add_parser('seal')
    export.add_argument('scratch', type=Path)
    export.add_argument('destination', type=Path)
    tasks.add_parser('verify').add_argument('destination', type=Path)
    args = parser.parse_args()
    if args.task == 'capture':
        run(args.url, args.scratch.resolve())
    elif args.task == 'seal':
        seal(args.scratch, args.destination)
    else:
        verify(args.destination)


if __name__ == '__main__':
    main()
