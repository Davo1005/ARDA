"""Compare the two live editions against all four private camera paths."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

from PIL import Image
from playwright.sync_api import sync_playwright

from filigree_trial import ASSET, capture, compare, paths
from northreed_return import measure

BOX = (100, 0, 260, 112)


def sheet(series):
    left, top, right, bottom = BOX
    w, h = right-left, bottom-top
    grid = Image.new('RGB', (8*w, 8*h))
    for i, frame in enumerate(series):
        grid.paste(frame.crop(BOX), (i % 8 * w, i // 8 * h))
    return grid


def run(before, after, folder):
    trials = [json.loads((folder / filename).read_bytes()) for filename in ('trial.json', 'across.json')]
    expected = {}
    for trial in trials:
        variant = trial['variants']['14']
        assert sha256(urlopen(before.rstrip('/') + ASSET).read()).hexdigest() == trial['original']
        assert sha256(urlopen(after.rstrip('/') + ASSET).read()).hexdigest() == variant['source']
        expected.update(variant['paths'])
        paths.update(trial['cameras'])
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        left, a = capture(browser, before, 298)
        right, b = capture(browser, after, 304)
    assert right != left and all(left == r['revision'] for r in trials)
    summary = compare(a, b)
    assert summary == expected and len(summary) == 8
    files, names = {}, {}
    for key, series in summary.items():
        if key.startswith('north-'):
            assert series['total'] == 0
        else:
            assert series['minimum'] > 0
        for i, (v, w) in enumerate(zip(a[key], b[key], strict=True)):
            delta = measure(v, w)
            assert delta['pixels'] == measure(v.crop(BOX), w.crop(BOX))['pixels'], (key, i, delta)
        pair = names[key] = []
        previous = None
        for tag, sequence in [('before', a[key]), ('after', b[key])]:
            grid = sheet(sequence)
            if previous == grid.tobytes():
                pair.append(pair[0])
                continue
            previous = grid.tobytes()
            path = folder / f'{key}-{tag}.webp'
            grid.save(path, lossless=True, method=2)
            assert Image.open(path).convert('RGB').tobytes() == previous
            files[path.name] = sha256(path.read_bytes()).hexdigest()
            pair.append(path.name)
    result = dict(before=left, after=right, crop=BOX, files=files, names=names,
                  counts={k: v['counts'] for k,v in summary.items()})
    code = 'const motion = ' + json.dumps(result, separators=(',', ':')) + ';\n'
    (folder / 'frames.js').write_bytes(code.encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    run(args.before, args.after, args.folder)
