"""Compare the marked street, ten steps and market-to-workshop walk in both directions."""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import write

WALK = """async () => {
    const {SoloCamera,walkSurfaceHeight} = await import('/solo-camera.js');
    const map = await (await fetch('/api/arena?world=montreal')).json();
    const tracks = [], paths = {
        workshop:[[-7.407,-13.4],[-7.407,-2],[7,-2],[7,3],[22.15,3],[22.15,14.4],[23.62,14.4],[23.62,18.7]]
    };
    for (const z of [8.618,9.7,10.782])
        paths['stairs-'+z] = [[-7.407,-13.4],[-7.407,z],[3.4,z]];
    for (const [name,route] of Object.entries(paths)) {
        for (const reverse of [false,true]) {
            const points = reverse ? [...route].reverse() : route;
            for (const [pace,key] of [['walk',null],['crouch','KeyC'],['run','ShiftLeft']]) {
                const [x,z] = points[0], camera = new SoloCamera(map,{x,z});
                camera.setKey('KeyW',true);
                if (key) camera.setKey(key,true);
                const frames = [], treads = new Set(), corners = [];
                for (const [tx,tz] of points.slice(1)) {
                    const yaw = Math.atan2(tx-camera.x,tz-camera.z);
                    camera.turn(yaw-camera.yaw);
                    let gap = Math.hypot(tx-camera.x,tz-camera.z);
                    while (gap>.077) {
                        const p = camera.step(1/60);
                        const remaining = Math.hypot(tx-p.x,tz-p.z);
                        const ground = walkSurfaceHeight(map.walkSurfaces,p.x,p.z) ?? 0;
                        if (remaining>=gap || Math.abs(ground-p.y)>1e-6 ||
                            p.crouching!==(pace==='crouch') || p.sprinting!==(pace==='run'))
                            throw Error('Cannot traverse '+[name,reverse,pace,tx,tz,JSON.stringify(p),gap,remaining]);
                        gap = remaining;
                        if (p.z>8.2 && p.z<11.2 && p.x>=-7 && p.x<1)
                            treads.add(Math.floor((p.x+7)/.8));
                        frames.push([p.x,p.y,p.z]);
                    }
                    corners.push(frames.length);
                }
                if (name!=='workshop' && treads.size!==10)
                    throw Error('Incomplete stair walk '+name);
                tracks.push({name,reverse,pace,points,corners,treads:treads.size,frames});
            }
        }
    }
    return {revision:map.mapRevision,tracks};
}"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    builds = []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for url in (args.before, args.after):
            page = browser.new_page()
            page.goto(url.rstrip('/') + '/health')
            builds.append(page.evaluate(WALK))
            page.close()
    before, after = builds
    assert len(after['tracks']) == 24 and before['tracks'] == after['tracks']
    for trial in after['tracks']:
        frames = trial.pop('frames')
        trial['matchingFrames'] = len(frames)
        trial['peakMetres'] = max(frame[1] for frame in frames)
        trial['sha256'] = hashlib.sha256(json.dumps(frames, separators=(',', ':')).encode()).hexdigest()
    total = sum(t['matchingFrames'] for t in after['tracks'])
    write(args.output, dict(before=before['revision'], after=after['revision'], hz=60,
                            matchingFrames=total, trials=after['tracks']))
    print(f'PASS 24 two-way street and workshop trials, {total} matching frames.')


if __name__ == '__main__':
    main()
