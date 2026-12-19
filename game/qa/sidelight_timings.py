"""Time the same moving views at Rosevault's last two inspection stops."""
import argparse
import statistics
from pathlib import Path

from playwright.sync_api import sync_playwright

from equipment_comparison import OPEN, LOAD, write
from sidelight_check import CAMERAS, WAYBILL_GEOMETRY


RENDER = """({pose, zoom, first, count}) => {
  const renderer=view.depot, gl=renderer.gl;
  view.environmentDetail=1;
  view.exploreMagnified=zoom===2;
  const frame={...pose, id:'sidelight-camera', crouching:zoom===2};
  const samples=[];
  for(let i=first;i<first+count;i++){
    const yaw=pose.yaw+.03*Math.sin(i*.26);
    renderer.lastView=null;
    renderer.stillReady=false;
    const start=performance.now();
    view.render(frame,[],yaw,4500+i*1000/60,false);
    gl.finish();
    samples.push(performance.now()-start);
  }
  if(gl.getError()!==gl.NO_ERROR || view.canvas.width!==800 || view.canvas.height!==450)
    throw Error('Invalid station render');
  return samples;
}"""


def measure(before_url, after_url, target):
    setup = LOAD.replace('/* CAMERAS */', CAMERAS).replace('/* GEOMETRY */', WAYBILL_GEOMETRY)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        pages = [browser.new_page() for _ in range(2)]
        info = []
        for page, url in zip(pages, (before_url, after_url)):
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(OPEN)
            info.append(page.evaluate(setup, dict(world='yerevan', weather='dust')))
        assert info[0]['revision'] != info[1]['revision']
        assert info[0]['cover'] == info[1]['cover']
        results = []
        for name, pose in info[0]['poses'].items():
            assert all(pose[k] == info[1]['poses'][name][k] for k in ('x', 'y', 'z', 'yaw'))
            for zoom in (1, 2):
                for page in pages:
                    page.evaluate(RENDER, dict(pose=pose, zoom=zoom, first=-4, count=4))
                # Each edition leads two blocks. Both see identical timestamps.
                values = [[], []]
                for i in range(4):
                    for edition in ((0, 1) if i % 2 == 0 else (1, 0)):
                        samples = pages[edition].evaluate(
                            RENDER, dict(pose=pose, zoom=zoom, first=i*6, count=6))
                        values[edition].extend(samples)
                results.append(dict(stop=name, zoom=zoom, beforeMs=values[0], afterMs=values[1]))
        stats = {}
        for edition in ('beforeMs', 'afterMs'):
            values = sorted(t for row in results for t in row[edition])
            assert len(values) == 192 and min(values) > 0
            stats[edition] = dict(samples=len(values), median=round(statistics.median(values), 3),
                                  p95=round(values[182], 3))
        write(target, dict(browser=browser.version, before=info[0]['revision'], after=info[1]['revision'],
                           method='800 × 450 High, empty inspection view. Four warmup frames per pose. '
                                  'Four six-frame blocks with alternating lead, slight yaw movement, '
                                  'no still-frame reuse. CPU wall time through WebGL finish in ms. '
                                  'Shared desktop timing includes scheduling delays.',
                           stats=stats, blocks=results))
        print(stats)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('report', type=Path)
    args = parser.parse_args()
    measure(args.before_url, args.after_url, args.report)
