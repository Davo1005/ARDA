"""Replay alternative internal widths on the earlier Coil Market renderer."""
import argparse
import gzip
import json
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright

PROOF = Path(__file__).resolve().parent
FOLDLINE = PROOF.parent / 'foldline'
sys.path.insert(0, str(FOLDLINE / 'source'))
import capture

DISPLAY = dict(width=360, height=204, smooth=True)
SAMPLE = """frames=>frames.map(frame=>{
  const shot=stepSample(frame);
  return [shot.onBody,shot.alpha,shot.peak,view.depot.surface.width];
})"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    raw = json.loads(gzip.decompress((PROOF / 'before-coil-frames.json.gz').read_bytes()))
    poses, aliases, _ = capture.framesets(raw)
    reference = json.loads((FOLDLINE / 'coil-frames.json').read_bytes())
    original = 'const rasterWidth=inkLandscape ? Math.round(width*23/10) : width;'
    replacement = 'const rasterWidth=window.sampleWidth??width;'
    probe = (FOLDLINE / 'source/probe.js').read_text('utf-8-sig')
    host = args.before_url.rstrip('/')
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        page = browser.new_page(viewport={'width': 360, 'height': 204})
        page.goto(host + '/health')
        js = page.request.get(host + '/depot-renderer.js').text()
        assert js.count(original) == 1
        # Only this test page substitutes the horizontal raster width.
        page.route('**/depot-renderer.js', lambda route: route.fulfill(
            body=js.replace(original, replacement), content_type='application/javascript'))
        assert page.evaluate(capture.LOAD) == raw['revision']

        def sample(width, keys):
            page.evaluate('w=>{window.sampleWidth=w}', width)
            page.evaluate(probe, DISPLAY)
            rows = {}
            for i in range(0, len(keys), 16):
                block = keys[i:i+16]
                result = page.evaluate(SAMPLE, [poses[aliases[k]] for k in block])
                assert all(row[3] == width for row in result)
                rows.update(zip(block, result, strict=True))
            return rows

        def paired(width, keys):
            saved = reference['samples']['after']['360-on']
            return {k: [reference['atlas'][saved[k]][4], row[0]]
                    for k, row in sample(width, keys).items()}

        focus = ['moving/a8>c8/SC/102/west/duel/0']
        focus += [f'moving/a8>c8/CC/{idx}/west/duel/{tick}'
                  for idx in (99, 16, 104) for tick in range(11, 16)]
        windows = {width: sample(width, focus)
                   for width in (360, 450, 540, 630, 720, 828, 900, 1080, 1440)}
        starts = [k for k in aliases if k.endswith('/0') and '/west/' in k]
        trials = {width: dict(spawn=paired(width, starts)) for width in (450, 900)}
        trials[450]['west'] = paired(450, [k for k in aliases if '/west/duel/' in k])
        for name, values in [('width-test', windows), ('trial-widths', trials)]:
            output = (json.dumps(values, ensure_ascii=False, indent=2) + '\n').encode()
            (args.out / (name + '.json')).write_bytes(output)
            print(name, 'matches stored run', output == (PROOF / (name + '.json')).read_bytes())


if __name__ == '__main__':
    main()
