"""Visit all cover positions and compare them with the same camera on the previous build."""
import argparse
import base64
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_cover_check import COVER
from switchyard_cover_check import ACTORS
from frontline_render_check import OPEN, FRAME, PAIR, write


VISIT = """async key=>{
    const {coverView}=await import('/frontline-tour.js');
    const {SoloCamera}=await import('/solo-camera.js');
    const map=await (await fetch('/api/arena?world='+key)).json();
    await view.setArena(map);
    const stop=coverView(key,view.scene);
    const {x,z,yaw}=stop;
    const camera=new SoloCamera(map,stop);
    const clearance=Math.min(map.halfSize-Math.max(Math.abs(x),Math.abs(z)),...map.blocks.map(b=>
        Math.max(Math.abs(x-b.x)-b.w/2,Math.abs(z-b.z)-b.d/2)));
    if(clearance<=.45||camera.y!==0)throw Error(key+' blocked arrival');
    // The labels stayed in place when two cases gained thicker bindings.
    const label={'salt-archive':[6,30.4,-6.15],'cinder-library':[3,4,-19]}[key];
    const target=view.scene.frontline.cover.findIndex((b,i)=>{
        const [index,fx,fz]=label??[i,b.x,b.z];
        return index===i && Math.abs(fx-b.x)<=b.w/2 && Math.abs(fz-b.z)<=b.d/2 &&
            Math.abs(Math.atan2(fx-x,fz-z)-yaw)<1e-6;
    });
    if(target<0)throw Error(key+' missing target');
    camera.setKey('KeyW',true);
    for(let i=0;i<10;i++)camera.step(1/60);
    const moved=Math.hypot(camera.x-x,camera.z-z);
    if(!Number.isFinite(moved)||moved<.75)throw Error(key+' blocked movement '+moved);
    return {stop,target,clearance,moved};
}"""


def check_hoist(pages, retained=False):
    # These were the two exposed Sill pairs. Keep the camera on the original
    # spawn and compare the depth-tested actor with its full silhouette.
    result = []
    for endpoint in ((25, 7), (28, 10)):
        for a, b in [((5, -29), endpoint), (endpoint, (5, -29))]:
            yaw = math.atan2(b[0]-a[0], b[1]-a[1])
            camera = dict(id='observer', x=a[0], y=0, z=a[1], yaw=yaw)
            target = dict(x=b[0], z=b[1], crouching=False)
            config = dict(camera=camera, targets=[target])
            before, after = [page.evaluate(ACTORS, config)['samples'] for page in pages]
            assert len(before) == len(after) == 3
            for old, new in zip(before, after):
                assert old['silhouette'] == new['silhouette'] > 0
                if retained:
                    assert old['visible'] == new['visible'] == 0
                else:
                    assert old['visible'] > 0 and new['visible'] == 0
            result.append(dict(camera=camera, before=before, after=after))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('current')
    parser.add_argument('prior')
    parser.add_argument('output', type=Path)
    parser.add_argument('--original', help='Pre-Frontlines server for the historical slider')
    parser.add_argument('--retained', action='store_true',
                        help='Require unchanged Kiln and Saffron screens and already blocked hoist shots in both builds')
    paint = parser.add_mutually_exclusive_group()
    paint.add_argument('--repainted-kiln', dest='repainted', action='store_const', const='kiln-arcade')
    paint.add_argument('--repainted-saffron', dest='repainted', action='store_const', const='saffron-tideworks')
    paint.add_argument('--repainted-reedline', dest='repainted', action='store_const', const='reedline-conservatory')
    paint.add_argument('--repainted-cinder', dest='repainted', action='store_const', const='cinder-library')
    paint.add_argument('--repainted-salt', dest='repainted', action='store_const', const='salt-archive')
    paint.add_argument('--repainted-opal', dest='repainted', action='store_const', const='opal-viaduct')
    paint.add_argument('--repainted-rain', dest='repainted', action='store_const', const='rain-gardens')
    paint.add_argument('--repainted-cloudbell', dest='repainted', action='store_const', const='cloudbell-conservatory')
    paint.add_argument('--repainted-frostwheel', dest='repainted', action='store_const', const='montreal')
    paint.add_argument('--repainted-spindle', dest='repainted', action='store_const', const='cape-town')
    paint.add_argument('--repainted-cerulean', dest='repainted', action='store_const', const='lisbon')
    paint.add_argument('--repainted-rosevault', dest='repainted', action='store_const', const='yerevan')
    paint.add_argument('--repainted-coil', dest='repainted', action='store_const', const='tokyo')
    paint.add_argument('--repainted-worlds', nargs='+', help='Allow cover art changes only on these revised worlds')
    parser.add_argument('--renderer-only', nargs='+', help='Require new revisions with identical cover views')
    args = parser.parse_args()
    shared = set(args.renderer_only or ())
    painted = set(args.repainted_worlds or ([args.repainted] if args.repainted else []))
    if painted & shared:
        parser.error('Supply a separate repaint for renderer-only checks')
    if (painted or shared) and not args.retained:
        parser.error('Screen repaint checks require --retained')
    args.output.mkdir(exist_ok=True, parents=True)
    rows = []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        pages = [browser.new_page(), browser.new_page()]
        for page, url in zip(pages, [args.prior, args.current]):
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(OPEN)
        current = pages[1]
        if args.original:
            original = browser.new_page()
            original.goto(args.original.rstrip('/') + '/health')
            original.evaluate(OPEN)
        keys = current.evaluate("async()=>Object.keys((await import('/assets/sector-profiles.js')).approaches)")
        assert len(keys) == 24 and (shared | painted).issubset(keys)
        for n, key in enumerate(keys, 1):
            row = current.evaluate(VISIT, key)
            pose = {k: row['stop'][k] for k in ('x', 'z', 'yaw')}
            frame = dict(world=key, pose=dict(y=0, **pose), software=False, updated=True)
            old, new = [page.evaluate(FRAME, frame) for page in pages]
            row['name'] = new['name']
            row['key'] = key
            row['before'] = old['revision']
            row['after'] = new['revision']
            row['comparison'] = f'cover-{n:02}.jpg'
            if painted or shared:
                assert (old['revision'] != new['revision']) == (key in painted or key in shared), key
                assert row['stop'] == pages[0].evaluate(VISIT, key)['stop'], key
                row['pictureChanged'] = old['jpeg'] != new['jpeg']
                if key not in painted:
                    assert not row['pictureChanged'], key
            if key in ('saffron-tideworks', 'kiln-arcade'):
                # Both modes require a new revision. The check above already
                # requires identical image bytes for renderer-only changes.
                if key in painted or key in shared:
                    assert pages[0].evaluate(COVER) == current.evaluate(COVER), key
                elif args.retained:
                    assert new['revision'] == old['revision'] and new['jpeg'] == old['jpeg']
                else:
                    assert new['jpeg'] != old['jpeg']
                row['alignedPanels'] = current.evaluate(COVER)
            if key == 'saffron-tideworks':
                row['spawnVisibility'] = check_hoist(pages, args.retained)
            if args.original:
                if key in ('saffron-tideworks', 'kiln-arcade', 'salt-archive'):
                    row['latest'] = f'latest-{n:02}.jpg'
                    pair = current.evaluate(PAIR, [old['jpeg'], new['jpeg'], new['name']])
                    (args.output / row['latest']).write_bytes(base64.b64decode(pair))
                old = original.evaluate(FRAME, dict(frame, updated=False))
                row['originalRevision'] = old['revision']
            pair = current.evaluate(PAIR, [old['jpeg'], new['jpeg'], new['name']])
            (args.output / row['comparison']).write_bytes(base64.b64decode(pair))
            rows.append(row)
            print('PASS', key, row['target'], round(row['moved'], 3), flush=True)
    write(args.output / 'cover.json', rows)


if __name__ == '__main__':
    main()
