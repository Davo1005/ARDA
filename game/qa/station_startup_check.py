"""Time a fresh station import and first render with the same camera on two local releases."""
import argparse
from hashlib import sha256
from pathlib import Path
from statistics import median
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write


MODULE = '/assets/worlds/yerevan/station-meshes.js'
MARKER = 'export function finishStationMesh(model){'
# Keep the production call site and module graph. Collect costs once at import,
# with the same wrapper and Playwright request handling on both releases.
WRAPPER = """
export function finishStationMesh(model){
    const start=performance.now();
    const result=prepareModel(model);
    const elapsed=performance.now()-start;
    if(result!==model)(globalThis.stationCosts??={})[model.id]=elapsed;
    return result;
}
"""
MEASURE = """async () => {
    const layout=await (await fetch('/api/arena?world=yerevan')).json();
    const {frontlineStops}=await import('/frontline-tour.js');
    if(window.stationCosts)throw Error('Station already loaded');
    const start=performance.now();
    await view.setArena(layout);
    const ready=performance.now();
    const pose=frontlineStops(layout.world,view.scene)[1];
    view.render({id:'station-camera',...pose},[],pose.yaw,4500,false);
    const data=view.ctx.getImageData(0,0,800,450).data;
    const drawn=performance.now();
    if(!view.depot || view.depot.gl.getError()!==0)throw Error('Station requires working WebGL');
    const hash=await crypto.subtle.digest('SHA-256',data);
    return {readyMs:ready-start,firstFrameMs:drawn-start,revision:layout.mapRevision,
        rgbaSha256:Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,'0')).join(''),
        costs:window.stationCosts,pose:[pose.x,pose.z,pose.yaw]};
}"""


def measure(browser, host, source):
    errors = []
    with browser.new_context(viewport={'width': 800, 'height': 450}) as context:
        page = context.new_page()
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.route('**' + MODULE, lambda route: route.fulfill(body=source, content_type='text/javascript'))
        page.goto(host + '/health')
        page.evaluate(OPEN)
        sample = page.evaluate(MEASURE)
        assert not errors, errors
    costs = sample.pop('costs')
    assert len(costs) == 7
    carriage = costs['shut-carriage-and-passengers']
    sample.update(meshMs=sum(costs.values()), carriageMs=carriage, otherMs=sum(costs.values())-carriage,
                  byMeshMs={name: round(value, 3) for name, value in costs.items()})
    for key in ('meshMs', 'carriageMs', 'otherMs', 'readyMs', 'firstFrameMs'):
        sample[key] = round(sample[key], 3)
    return sample


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('current')
    parser.add_argument('prior')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    origins = {'before': args.prior.rstrip('/'), 'after': args.current.rstrip('/')}
    editions, sources = {}, {}
    for name, host in origins.items():
        with urlopen(host + MODULE, timeout=10) as response:
            raw = response.read()
        source = raw.decode('utf8')
        assert source.count(MARKER) == 1
        sources[name] = source.replace(MARKER, 'function prepareModel(model){') + WRAPPER
        editions[name] = dict(moduleSha256=sha256(raw).hexdigest(), samples=[])
    with sync_playwright() as driver, driver.chromium.launch(channel='chrome') as browser:
        for i in range(6):
            for name in (['before', 'after'] if i % 2 == 0 else ['after', 'before']):
                sample = measure(browser, origins[name], sources[name])
                editions[name]['samples'].append(sample)
                print(i+1, name, sample['meshMs'], sample['firstFrameMs'], flush=True)
        version = browser.version
    for edition in editions.values():
        runs = edition['samples']
        assert len({row['revision'] for row in runs}) == 1
        edition['medianMs'] = {k: round(median(row[k+'Ms'] for row in runs), 3)
                               for k in ('mesh', 'carriage', 'other', 'ready', 'firstFrame')}
    samples = [row for edition in editions.values() for row in edition['samples']]
    assert len({tuple(row['pose']) for row in samples}) == 1
    assert len({row['rgbaSha256'] for row in samples}) == 1, 'First rendered frame changed'
    args.output.parent.mkdir(exist_ok=True, parents=True)
    write(args.output, dict(browser=version, editions=editions,
          method='Six fresh contexts per release in one Chrome process, alternating order. '
                 'The generic view and layout are ready before timing setArena. Ready includes '
                 'scene import, background and renderer setup. First frame includes the first '
                 'station crossing render and 800 × 450 pixel readback. Mesh totals time only '
                 'the seven finishing calls. Excludes menu, sign-in and browser startup.'))


if __name__ == '__main__':
    main()
