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

BOX = (76, 0, 284, 136)


def sheet(series):
    left, top, right, bottom = BOX
    w, h = right-left, bottom-top
    grid = Image.new('RGB', (8*w, 8*h))
    for i, frame in enumerate(series):
        grid.paste(frame.crop(BOX), (i % 8 * w, i // 8 * h))
    return grid


def verify_pilots(browser, url, source, study, baseline):
    anchor = b'  return frame;'
    assert source.count(anchor) == 1
    for name, trial in study['variants'].items():
        additions = trial['add']
        insert = ('\n'.join(additions) + '\n').encode()
        code = source.replace(anchor, insert + anchor)
        assert sha256(code).hexdigest() == trial['source'], name
        revision, frames = capture(browser, url, 304 + len(additions) * 6, code)
        assert revision == study['before']
        assert compare(baseline, frames) == trial['paths'], name


def run(before, after, folder, pilots=False):
    from filigree_across import view
    folder.mkdir(parents=True,exist_ok=True)
    paths['across']=[view(5.95+i*.02,-22.32) for i in range(61)]
    paths['wall']=[view(6.72,-16.5-i*.043) for i in range(61)]
    study=json.loads((folder/'study.json').read_bytes())
    expected=study['variants']['e']['paths']
    source = urlopen(before.rstrip('/') + ASSET).read()
    assert sha256(source).hexdigest() == study['original']
    assert sha256(urlopen(after.rstrip('/') + ASSET).read()).hexdigest()==study['final']
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        left, a = capture(browser, before, 304)
        if pilots:
            verify_pilots(browser, before, source, study, a)
        right, b = capture(browser, after, 310)
    assert right != left and left==study['before']
    summary = compare(a, b)
    assert summary == expected and len(summary) == 8
    files, names = {}, {}
    for key, series in summary.items():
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
    parser.add_argument('--pilots', action='store_true', help='Also repeat the six private trials on the earlier build')
    args = parser.parse_args()
    run(args.before, args.after, args.folder, args.pilots)
