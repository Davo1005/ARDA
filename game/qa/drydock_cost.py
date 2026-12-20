"""Drydock · compare matched rain frames with a second copy of the earlier player."""
import argparse
from itertools import permutations
from math import atan2
from pathlib import Path

from playwright.sync_api import sync_playwright

from bluewire_views import LOAD, OPEN, write
from drydock_views import WORLD, VIEWS
from wellmark_timings import TIME, paired


def pose(name):
    if name == 'entry':
        return {k: VIEWS[name][k] for k in ('x', 'y', 'z', 'yaw', 'crouching')}
    x, y, z, u, v = VIEWS[name]
    return dict(x=x, y=y, z=z, yaw=atan2(u-x, v-z), crouching=False)


CAMERAS = {name: pose(name) for name in ('entry', 'door', 'stairs', 'outside')}
ORDERS = list(permutations(('before', 'after', 'control')))
# Preserve the A2 stance and clock. The Canvas readback flushes its own
# backing store in place of the WebGL readback in the shared timing loop.
GPU = TIME.replace('crouching:zoom===2', 'crouching:pose.crouching').replace('4500+i', '16618+i')
SOFTWARE = GPU.replace('const r=view.depot,gl=r.gl', 'const r=depot,gl=r.gl').replace(
    'gl.finish();gl.readPixels(400,225,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel)',
    'view.ctx.getImageData(400,225,1,1)')


def sample(browser, before, after, engine):
    script = GPU if engine == 'webgl' else SOFTWARE
    load = LOAD.replace('view.art.skyline', 'view.art?.skyline').replace(
        '640px;height:360px', '800px;height:450px')
    pages, editions, rows = {}, {}, []
    for tag in ORDERS[0]:
        page = pages[tag] = browser.new_page()
        page.goto((after if tag == 'after' else before).rstrip('/') + '/health')
        page.evaluate(OPEN)
        editions[tag] = page.evaluate(load, WORLD)
        assert page.evaluate("typeof view.scene.drawRain==='function'") == (tag == 'after')
        if engine == 'canvas':
            page.evaluate('window.depot=view.depot;view.depot=null')
    assert editions['before'] == editions['control'] != editions['after']
    for i, (name, camera) in enumerate(CAMERAS.items()):
        args = dict(pose=camera, zoom=1, tier=1, swing=False)
        for page in pages.values():
            page.evaluate(script, dict(args, first=-4, count=4))
            assert page.evaluate('Boolean(view.software)') == (engine == 'canvas')
        for block in range(6):
            row = dict(view=name, order=ORDERS[(block+i) % 6], first=block*6)
            for tag in row['order']:
                row[tag] = pages[tag].evaluate(script, dict(args, first=row['first'], count=6))
            rows.append(row)
        print(engine, name, flush=True)
    for page in pages.values():
        page.close()
    return editions, rows


def summarize(rows):
    return dict(game=paired(rows), control=paired([dict(r, after=r['control']) for r in rows]))


def report(args):
    measurements = {}
    with sync_playwright() as pw:
        for engine in ('webgl', 'canvas'):
            with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
                revisions, rows = sample(browser, args.before, args.after, engine)
                version = browser.version
                summary = summarize(rows)
                measurements[engine] = dict(summary=summary, samples=rows, byView={
                    k: summarize([r for r in rows if r['view'] == k]) for k in CAMERAS})
                print(engine, summary, flush=True)
                if engine == 'webgl':
                    original = revisions
                else:
                    assert revisions == original
    return dict(browser=version, revisions=revisions, views=CAMERAS, size=[800, 450],
                measurements=measurements)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    options = parser.parse_args()
    write(options.output, report(options))
