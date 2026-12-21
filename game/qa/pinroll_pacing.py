"""Time a moving Canvas camera without forcing per-frame pixel downloads."""
from argparse import ArgumentParser
from json import dumps, loads
from math import ceil, isfinite
from statistics import median
from playwright.sync_api import sync_playwright
from pinroll_views import ROOT, WORLD, cameras
from quilltip_cost import LOAD, OPEN

FILE = ROOT/'pacing.json'
ROUTES = ('drum', 'reverse', 'crew')
FRAMES = 36
RENDER = """async ({pose, zoom, count}) => {
  view.depot = null;
  view.exploreMagnified = zoom === 2;
  const actor = {...pose, id:'radio-camera', crouching:false};
  const tick = () => new Promise(resolve => requestAnimationFrame(() => resolve(performance.now())));
  const rows = [];
  let start = await tick();
  for (let i = -6; i < count; ++i) {
    const yaw = pose.yaw + .03 * Math.sin(i * .26);
    view.render(actor, [], yaw, 4500 + i * 1000 / 60, false);
    const done = performance.now();
    const next = await tick();
    if (!view.software || view.depot || view.canvas.width !== 640 || view.canvas.height !== 360 ||
        document.visibilityState !== 'visible') throw Error('Unexpected display');
    if (i >= 0) rows.push([+(done-start).toFixed(3), +(next-start).toFixed(3)]);
    start = next;
  }
  return rows;
}"""


def summary(rows):
    def stats(values):
        return dict(median=round(median(values), 3), p95=sorted(values)[ceil(.95*len(values))-1])
    assert all(0 < draw <= step and isfinite(step) for draw,step in rows)
    return dict(frames=len(rows), render=stats([r[0] for r in rows]), interval=stats([r[1] for r in rows]))


def verify(data):
    assert data['revision'] == loads((ROOT/'release.json').read_bytes())['worlds'][WORLD]
    assert data['size']==[640,360] and data['tier']==1
    cases = [(r,z) for r in ROUTES for z in (1,2)]
    assert [(b['route'],b['zoom']) for b in data['blocks']] == cases + cases[::-1]
    rows = []
    for block in data['blocks']:
        assert len(block['samples']) == FRAMES
        assert block['summary']==summary(block['samples'])
        rows.extend(block['samples'])
    assert data['summary']==summary(rows)
    print(data['summary'])


def capture(url):
    poses = cameras()
    blocks = []
    with sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            page = browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            version = page.evaluate(LOAD, WORLD)
            cases = [(r,z) for r in ROUTES for z in (1,2)]
            for name, zoom in cases + cases[::-1]:
                samples = page.evaluate(RENDER, dict(pose=poses[name],zoom=zoom,count=FRAMES))
                blocks.append(dict(route=name,zoom=zoom,samples=samples,summary=summary(samples)))
            return dict(browser=browser.version,revision=version,size=[640,360],tier=1,
                        blocks=blocks,summary=summary([r for block in blocks for r in block['samples']]))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','verify'))
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    parser.add_argument('--save',action='store_true',help='replace the archived measurements')
    args=parser.parse_args()
    data=capture(args.url) if args.action=='capture' else loads(FILE.read_bytes())
    verify(data)
    if args.action=='capture' and args.save:
        FILE.write_bytes((dumps(data,indent=2)+'\n').encode())
