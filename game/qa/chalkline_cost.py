"""Time the clinic approach, crossing and return in alternating player builds."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import gzip
import json

from playwright.sync_api import sync_playwright

from bluewire_views import LOAD, OPEN, WORLD, pictures, write
from glasswing_cost import ORDERS, summarize

VIEWS = {name: pose for name, pose in pictures().items() if name in ('corner', 'northbound', 'return')}
MODES = {'webgl': (800, 450), 'narrow': (360, 204), 'canvas': (640, 360)}

MEASURE = """({pose, zoom, tier, first, width, height, canvas}) => {
  const renderer = view.depot;
  const pixel = new Uint8Array(4), out = [];
  const actor = {...pose, id: 'clinic-camera', crouching: zoom === 2};
  view.exploreMagnified = zoom === 2;
  view.environmentDetail = tier;
  if (canvas) view.depot = null;
  const wait = () => {
    if (canvas) {
      view.ctx.getImageData(width / 2, height / 2, 1, 1);
    } else {
      const gl = renderer.gl;
      gl.finish();
      gl.readPixels(width / 2, height / 2, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel);
    }
  };
  try {
    for (let i = first; i < first + 6; i++) {
      renderer.lastView = null;
      renderer.stillReady = false;
      const yaw = pose.yaw + .03 * Math.sin(i * .26);
      const start = performance.now();
      view.render(actor, [], yaw, 4500 + i * 1000 / 60, false);
      const submitted = performance.now();
      wait();
      out.push([+(submitted - start).toFixed(3), +(performance.now() - start).toFixed(3)]);
    }
    if (view.canvas.width !== width || view.canvas.height !== height ||
        (canvas && !view.software) || renderer.gl.getError()) throw Error('Unexpected drawing surface');
    const t = performance.now();
    wait();
    return {out, idle: +(performance.now() - t).toFixed(3)};
  } finally {
    view.depot = renderer;
  }
}"""


def capture(browser, urls, name, reverse):
    width, height = MODES[name]
    load = LOAD.replace('view.art.skyline', 'view.art?.skyline').replace(
        '640px;height:360px', f'{width}px;height:{height}px')
    pages, revisions, samples = {}, {}, []
    for tag in ORDERS[-1 if reverse else 0]:
        page = pages[tag] = browser.new_page()
        page.goto(urls[tag].rstrip('/') + '/health')
        page.evaluate(OPEN)
        revisions[tag] = page.evaluate(load, WORLD)
        assert page.evaluate('view.scene.meshes.find(m => m.id === "fanlight-frame").faces.length') == 310
    assert revisions['before'] == revisions['control'] != revisions['after']
    for index, (view, pose) in enumerate(VIEWS.items()):
        for zoom in (1, 2):
            for tier in (0, 1):
                settings = dict(width=width, height=height, canvas=name == 'canvas',
                                pose=pose, zoom=zoom, tier=tier)
                for page in pages.values():
                    page.evaluate(MEASURE, dict(settings, first=-6))
                for i in range(6):
                    order = ORDERS[(i + index + zoom + tier) % 6]
                    if reverse:
                        order = order[::-1]
                    row = dict(view=view, tier=tier, zoom=zoom, order=order, reverse=reverse, first=i*6)
                    for tag in order:
                        row[tag] = pages[tag].evaluate(MEASURE, dict(settings, first=row['first']))
                    samples.append(row)
    for page in pages.values():
        page.close()
    return revisions, samples


def save(output, results):
    samples = {name:data['blocks'] for name,data in results['modes'].items()}
    counts = {name:dict(size=data['size'], blocks=len(data['blocks']), summary=data['summary'])
              for name,data in results['modes'].items()}
    archive = output.with_suffix('.blocks.json.gz')
    archive.write_bytes(gzip.compress(json.dumps(samples,separators=(',',':')).encode(),mtime=0))
    write(output, dict(results, modes=counts, archive=archive.name,
                       archiveSha256=sha256(archive.read_bytes()).hexdigest()))


def measure(before, after, output):
    reports = {}
    urls = dict(before=before, after=after, control=before)
    with sync_playwright() as pw:
        for mode in MODES:
            rows = []
            for reverse in (False, True):
                with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
                    versions, run = capture(browser, urls, mode, reverse)
                    if not reports and not rows:
                        expected = versions
                    assert versions == expected
                    rows.extend(run)
                    print(mode, reverse, len(rows), flush=True)
            summary = summarize(rows)
            reports[mode] = dict(size=MODES[mode], blocks=rows, summary=summary)
            print(mode, summary['game']['pairedBlockMedianDelta'], summary['control']['pairedBlockMedianDelta'])
            save(output, dict(browser=browser.version, revisions=expected, poses=VIEWS, modes=reports))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    measure(args.before, args.after, args.output)
