"""Replay the public Sunletter controls and record the unmodified player viewport."""
import argparse
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

import sailframe_checks as suite
from platform_tour_check import OBSERVE
from sunletter_tour_check import STOPS

WORLD = 'observatory'
ROUTE = [('letter', 'Send a letter'), ('lane', 'Follow trail'), ('wax', 'Find mirrors')]
CAPTURE = {'lane', 'wax'}
TARGET = """() => {
    const {scene, layout} = window.sunletterView;
    const id = 'frontline-screen-2';
    const mesh = scene.meshes.find(m => m.id === id);
    const instance = scene.instances.find(m => m.mesh === id);
    const [tx,ty,tz] = instance.position;
    const [sx,sy,sz] = instance.scale;
    const c = Math.cos(instance.rotationY), s = Math.sin(instance.rotationY);
    const idx = layout.blocks.findIndex(b => b.x === tx && b.z === tz);
    const faces = mesh.faces.map((f,i)=>({material:f.material,index:i,
        vertices:f.indices.map(n=>mesh.vertices[n])}))
        .filter(f=>f.material==='flRubber' && f.vertices.every(([x,y])=>Math.abs(x-.5)<1e-6 && y>.35));
    if (faces.length !== 1) throw Error('Ambiguous end cap '+faces.length);
    const face = faces[0];
    const steel = mesh.faces.map((f,i)=>({material:f.material,index:i,
        vertices:f.indices.map(n=>mesh.vertices[n])}))
        .filter(f=>f.material==='flSteel' && f.vertices.every(([x,y])=>Math.abs(x-.5)<1e-6));
    const overlaps = steel.filter(f=>face.vertices.every(p=>[1,2].every(i=>
        Math.min(...f.vertices.map(v=>v[i]))<=p[i] && Math.max(...f.vertices.map(v=>v[i]))>=p[i])));
    if (overlaps.length !== 1) throw Error('Expected one coplanar face');
    const backing = overlaps[0];
    const corners = face.vertices.map(([x,y,z])=>[tx+c*x*sx+s*z*sz,ty+y*sy,tz-s*x*sx+c*z*sz]);
    const path = scene.meshes.find(m=>m.id==='parallax-alignment');
    const trail = path.faces.filter(f=>f.material==='apPath').map(f=>f.indices.map(i=>path.vertices[i]));
    return {blockIndex:idx,block:layout.blocks[idx],instance,face,backing,corners,trailMarkers:trail.length};
}"""





def capture(browser, url, out, width, height):
    touch = width == 360
    page = browser.new_page(viewport={'width': width, 'height': height},
                            is_mobile=touch, has_touch=touch, device_scale_factor=1)
    page.set_default_timeout(20000)
    session = page.context.new_cdp_session(page)
    errors, frames = [], []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(url + '/?world=' + WORLD, wait_until='domcontentloaded')

    def press(name):
        button = page.locator('#' + name)
        expect(button).to_be_in_viewport()
        if touch:
            button.tap()
        else:
            button.press('Enter')

    press('arda-intro-skip')
    page.evaluate(OBSERVE.replace("window.arena =", "window.sunletterView=this; window.arena ="))
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key', WORLD, timeout=18000)
    press('inspect-lobby')
    page.wait_for_function("window.arena?.world==='observatory' && window.visit?.zoom===false")
    origin = page.evaluate('visit')
    revision = page.evaluate('arena.mapRevision')
    target = page.evaluate(TARGET)
    assert target['blockIndex'] == 7 and target['trailMarkers'] == 7
    for step, action in ROUTE:
        name, x, z, phrase, phase = STOPS[step]
        expect(page.locator('#inspect-story')).to_have_text(action)
        press('inspect-story')
        clue = page.locator('#inspect-arrival-text')
        expect(clue).to_contain_text(name + ' · ')
        expect(clue).to_contain_text(phrase)
        expect(page.locator('#inspect-sun')).to_have_attribute('data-stage', phase)
        page.wait_for_function('([x,z])=>visit.zoom && Math.hypot(visit.x-x,visit.z-z)<1e-5', arg=[x, z])
        if step not in CAPTURE:
            continue
        for zoom in (2, 1):
            if zoom == 1:
                press('inspect-magnify')
                page.wait_for_function('!visit.zoom')
            page.evaluate('document.fonts.ready.then(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true)))))')
            page.wait_for_timeout(500)
            camera = page.evaluate('visit')
            rect = page.locator('#inspect-view').bounding_box()
            assert rect['width'] > 0 and rect['height'] > 0 and rect['y'] + rect['height'] <= height
            shot = session.send('Page.captureScreenshot', {'format': 'webp', 'quality': 94, 'fromSurface': True})
            raw = b64decode(shot['data'])
            filename = f'{width}-{step}-{zoom}x.webp'
            assert camera == page.evaluate('visit'), (camera, page.evaluate('visit'))
            (out / filename).write_bytes(raw)
            frames.append(dict(step=step, action=action, camera=camera, frame=rect, clue=clue.inner_text(),
                               file=filename, sha256=sha256(raw).hexdigest()))
        press('inspect-magnify')
        page.wait_for_function('visit.zoom')
    press('inspect-frontline')
    page.wait_for_function('p=>Object.keys(p).every(k=>p[k]===visit[k])', arg=origin)
    assert not errors, errors
    page.close()
    return dict(width=width, height=height, input='touch' if touch else 'keyboard', revision=revision,
                origin=origin, returned=True, frames=frames), target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('publication', type=Path)
    parser.add_argument('scratch', type=Path)
    args = parser.parse_args()
    package, root = args.publication.resolve(), args.scratch.resolve()
    out = root / 'photos'
    out.mkdir(parents=True, exist_ok=True)
    with suite.serve(package, root, 7257) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
            records = [capture(browser, url, out, w, h) for w, h in [(360, 740), (1120, 790)]]
            version = browser.version
    runs = [r[0] for r in records]
    target = records[0][1]
    assert target == records[1][1]
    assert runs[0]['revision'] == runs[1]['revision']
    for left, right in zip(*(run['frames'] for run in runs), strict=True):
        assert (left['step'], left['camera'], left['clue']) == (right['step'], right['camera'], right['clue'])
    report = dict(world=WORLD, chrome=version, assembly=sha256((package / 'PrismYard.Server.dll').read_bytes()).hexdigest(),
                  target=target, runs=runs)
    (out / 'photos.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print('Matched camera positions', len(runs[0]['frames']), 'across both viewports.')


if __name__ == '__main__':
    main()
