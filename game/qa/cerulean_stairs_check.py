"""Replay both directions of the Cerulean Lift stair in three lanes at each movement pace."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import write

WALK = """async () => {
    const {SoloCamera,walkSurfaceHeight} = await import('/solo-camera.js');
    const layout = await (await fetch('/api/arena?world=lisbon')).json();
    const trials = [];
    for (const x of [10.9, 13, 15.1]) {
        for (const uphill of [true,false]) {
            const z = uphill ? -4.6 : 20.5;
            const yaw = uphill ? 0 : Math.PI;
            const direction = uphill ? 1 : -1;
            for (const [pace,key] of [['walk',null], ['crouch','KeyC'], ['run','ShiftLeft']]) {
                const camera = new SoloCamera(layout, {x,z,yaw});
                camera.setKey('KeyW',true);
                if (key) camera.setKey(key,true);
                const track = [], marks = new Set();
                for (let tick=0; tick<600; tick++) {
                    const point = camera.step(1/60);
                    const height = walkSurfaceHeight(layout.walkSurfaces,point.x,point.z) ?? 0;
                    const step = Math.floor((point.z+1)/.75);
                    if (step>=0 && step<24) marks.add(step);
                    if (Math.abs(point.y-height)>1e-6 || Math.abs(point.x-x)>1e-6 ||
                        point.crouching!==(pace==='crouch') || point.sprinting!==(pace==='run') ||
                        (point.z-(track.length?track.at(-1)[0]:z))*direction<.049)
                        throw Error('Deviation at '+[x,z,pace,tick,JSON.stringify(point)]);
                    track.push([point.z,point.y]);
                    if (uphill ? point.z>=19 : point.z<=-3) break;
                }
                if (marks.size!==24 || Math.abs(camera.y-(uphill?3.6:0))>1e-6)
                    throw Error('Incomplete stair traversal');
                trials.push({x,uphill,pace,track});
            }
        }
    }
    // The far right rail leads into the landing lamp. Verify contact
    // and a sidestep toward the marked lane, then continue uphill.
    const edge = new SoloCamera(layout, {x:15.65,z:15,yaw:0});
    edge.setKey('KeyW',true);
    for (let i=0;i<35;i++) edge.step(1/60);
    const lampStop = edge.z;
    edge.setKey('KeyW',false);
    edge.setKey('KeyA',true);
    for (let i=0;i<8;i++) edge.step(1/60);
    edge.setKey('KeyA',false);
    edge.setKey('KeyW',true);
    for (let i=0;i<25;i++) edge.step(1/60);
    if (Math.abs(lampStop-17.43)>.001 || edge.z<19.9 || Math.abs(edge.y-3.6)>.00001)
        throw Error('Lamp or bypass changed '+[lampStop,edge.z,edge.y,edge.x]);
    return {revision:layout.mapRevision,trials,lampStop,bypassZ:edge.z};
}"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    reports = []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for url in (args.before, args.after):
            page = browser.new_page()
            page.goto(url.rstrip('/') + '/health')
            reports.append(page.evaluate(WALK))
            page.close()
    before, after = reports
    for field in ('trials', 'lampStop', 'bypassZ'):
        assert before[field] == after[field]
    for trial in after['trials']:
        track = trial.pop('track')
        trial.update(frames=len(track), endZ=track[-1][0], endHeight=track[-1][1])
    write(args.output, dict(before=before['revision'], after=after['revision'],
                            method='Compare every 60 Hz position and foot height on all 24 treads. '
                                   'Three lanes, two directions and three paces, no jumping.',
                            trials=after['trials'], lampContactZ=after['lampStop'], bypassZ=after['bypassZ']))
    print('PASS all 18 stair runs')


if __name__ == '__main__':
    main()
