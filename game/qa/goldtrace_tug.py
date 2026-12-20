"""Record the two public Transfer hose visits and compare the rendered tug."""
import argparse
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

import sailframe_checks as suite
from platform_tour_check import OBSERVE
from sounding_tour_check import STOPS

WORLD = 'harbor'
ROUTE = [('locker', 'Signal tug', True), ('hoist', 'Fish', True), ('pump', 'Tug glass', False),
         ('water', 'Raise flag', False), ('clear', 'Lower flag', False)]

# Read the actual scene and viewport, without adding objects or redirecting the camera.
PROBE = """async () => {
    const {scene, canvas, ctx} = window.tugView;
    const mesh = scene.meshes.find(m => m.id === 'frontline-folio');
    const instance = scene.instances.find(i => i.mesh === mesh.id);
    const panes = mesh.faces.map((f,index) => ({index, material:f.material, vertices:f.indices.map(i=>mesh.vertices[i])}))
        .filter(f=>f.material==='flGlass' && f.vertices.length===4 &&
                Math.abs(f.vertices[0][0]+10.512)<1e-5 && Math.abs(f.vertices[0][1]-1.72)<1e-5 &&
                Math.abs(f.vertices[0][2]+17.051)<1e-5);
    if (panes.length!==1) throw Error('Ambiguous tug window '+panes.length);
    const {width, height} = canvas, p=window.visit;
    const f = Math.min(width*.77,height*1.25)*(p.zoom?2:1), s=Math.sin(p.yaw), c=Math.cos(p.yaw);
    const corners = panes[0].vertices.map(([x,y,z])=>{
        const dx=x-p.x, dz=z-p.z, depth=dx*s+dz*c;
        return [width*.5+f*(dx*c-dz*s)/depth,height*.5-f*(y-1.33)/depth];
    });
    const bounds = [0,1].map(i=>[Math.floor(Math.min(...corners.map(pt=>pt[i]))),
                                Math.ceil(Math.max(...corners.map(pt=>pt[i])))]);
    const [[x0,x1],[y0,y1]]=bounds;
    if (x0<0 || y0<0 || x1>width || y1>height || p.crouch || p.y!==0) throw Error('Window outside camera');
    async function hash(bytes){
        const digest = await crypto.subtle.digest('SHA-256',bytes);
        return Array.from(new Uint8Array(digest),n=>n.toString(16).padStart(2,'0')).join('');
    }
    const full = ctx.getImageData(0,0,width,height).data;
    const earlier = window.tugSamples ??= {};
    let difference = null;
    if (earlier[p.zoom]) {
        const old = earlier[p.zoom];
        if (old.width === width && old.height === height) {
            let changed=0, inPane=0, left=width, right=-1, top=height, bottom=-1;
            for (let i=0; i<full.length; i+=4) {
                if (full[i]===old.data[i] && full[i+1]===old.data[i+1] &&
                    full[i+2]===old.data[i+2] && full[i+3]===old.data[i+3]) continue;
                const x=(i/4)%width,y=Math.floor(i/4/width);
                changed++;
                if(x>=x0&&x<x1&&y>=y0&&y<y1) inPane++;
                left=Math.min(left,x); right=Math.max(right,x);
                top=Math.min(top,y); bottom=Math.max(bottom,y);
            }
            difference = {changed,inPane,bounds:changed ? [left,top,right,bottom] : null};
        }
    } else earlier[p.zoom] = {width,height,data:full};
    const pane = ctx.getImageData(x0,y0,x1-x0,y1-y0).data;
    return {target:{instance, ...panes[0]},width,height,bounds,difference,
            rgba:await hash(full),windowRgba:await hash(pane)};
}"""


def capture(browser, url, out, width, height):
    touch = width == 360
    page = browser.new_page(viewport={'width': width, 'height': height},
                            is_mobile=touch, has_touch=touch, device_scale_factor=1)
    page.set_default_timeout(18000)
    session = page.context.new_cdp_session(page)
    errors, frames, controls = [], [], []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(url + '/?world=' + WORLD, wait_until='domcontentloaded')

    def press(name):
        control = page.locator('#' + name)
        expect(control).to_be_in_viewport()
        if touch:
            control.tap()
        else:
            control.press('Enter')

    press('arda-intro-skip')
    page.evaluate(OBSERVE.replace('window.arena =', 'window.tugView=this; window.arena ='))
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key', WORLD, timeout=18000)
    press('inspect-lobby')
    page.wait_for_function("window.arena?.world==='harbor' && window.visit?.zoom===false")
    origin, revision = page.evaluate('[visit, arena.mapRevision]')
    expect(page.locator('#inspect-story')).to_have_text('Follow the sand')
    press('inspect-story')
    clue = page.locator('#inspect-arrival-text')
    expect(clue).to_contain_text('Water tug · ')
    badge = page.locator('#inspect-signal')
    target = None
    for step, action, other in ROUTE:
        name, x, z, phrase, phase = STOPS[step]
        control = 'inspect-story-other' if other else 'inspect-story'
        expect(page.locator('#' + control)).to_have_text(action)
        press(control)
        expect(clue).to_contain_text(name + ' · ')
        expect(clue).to_contain_text(phrase)
        expect(badge).to_have_attribute('data-stage', phase)
        expect(badge).to_be_in_viewport()
        page.wait_for_function('([x,z])=>visit.zoom && Math.hypot(visit.x-x,visit.z-z)<1e-5', arg=[x,z])
        water = badge.locator('.pilot-water').is_visible()
        assert water == (step == 'water')
        controls.append(dict(action=action, step=step, phase=phase, waterBadge=water, clue=clue.inner_text()))
        if step not in ('hoist', 'water'):
            continue
        for zoom in (2, 1):
            if zoom == 1:
                page.emulate_media(reduced_motion='reduce')
                press('inspect-magnify')
                page.wait_for_function('!visit.zoom')
            page.evaluate('document.fonts.ready.then(()=>true)')
            page.wait_for_timeout(550)
            camera = page.evaluate('visit')
            view = page.evaluate(PROBE)
            print(width, step, zoom, view['width'], view['height'], view['difference'], flush=True)
            current = view.pop('target')
            if target is None:
                target = current
            assert target == current and camera['zoom'] == (zoom == 2)
            shot = session.send('Page.captureScreenshot', {'format': 'webp', 'quality': 94, 'fromSurface': True})
            raw = b64decode(shot['data'])
            filename = f'{width}-{step}-{zoom}x.webp'
            assert camera == page.evaluate('visit')
            (out / filename).write_bytes(raw)
            frames.append(dict(step=step, zoom=zoom, reducedMotion=zoom == 1, camera=camera, canvas=view, file=filename,
                               sha256=sha256(raw).hexdigest()))
        press('inspect-magnify')
        page.wait_for_function('visit.zoom')
        page.emulate_media(reduced_motion='no-preference')
    press('inspect-frontline')
    expect(badge).to_be_hidden()
    expect(page.locator('#inspect-story')).to_have_text('Follow the sand')
    page.wait_for_function('p=>Object.keys(p).every(k=>p[k]===visit[k])', arg=origin)
    assert not errors, errors
    page.close()
    comparisons = []
    for a,b in zip(frames[:2], frames[2:], strict=True):
        assert a['camera'] == b['camera'] and a['zoom'] == b['zoom']
        first, final = a['canvas'], b['canvas']
        assert first['bounds'] == final['bounds'] and final['difference'] is not None
        comparisons.append(dict(zoom=a['zoom'], sameFrame=first['rgba']==final['rgba'],
                                samePane=first['windowRgba']==final['windowRgba']))
    return dict(width=width, height=height, input='touch' if touch else 'keyboard', revision=revision,
                origin=origin, returned=True, controls=controls, frames=frames, comparison=comparisons), target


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
            records = [capture(browser, url, out, w, h) for w, h in [(360, 740), (1920, 1200)]]
            version = browser.version
    runs = [r[0] for r in records]
    target = records[0][1]
    assert target == records[1][1] and runs[0]['revision'] == runs[1]['revision']
    for left, right in zip(*(run['frames'] for run in runs), strict=True):
        assert (left['step'], left['camera']) == (right['step'], right['camera'])
    report = dict(world=WORLD, chrome=version, assembly=sha256((package / 'PrismYard.Server.dll').read_bytes()).hexdigest(),
                  target=target, runs=runs)
    (out / 'photos.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print([r['comparison'] for r in runs])


if __name__ == '__main__':
    main()
