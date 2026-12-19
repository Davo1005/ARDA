"""Distinguish Coil Market's rear locker, lettering and foot shadows in the Pinwheel duels."""
import argparse
import json
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from coil_start_check import HIGH_MASK, LOAD, OPEN, write
from pinwheel_angles import classify
from switchyard_boarding_check import silhouette


DISPLAYS = [(800, 450, False), (360, 204, False), (360, 204, True),
            (334, 585, False), (334, 585, True)]

# Only edit a diagnostic copy of the rendered scene. Keep the low west lip in
# every treatment except noLip, and never feed a test mesh back to the server.
SETUP = """async () => {
    const {mesh,box}=await import('/assets/depot/geometry.js');
    const {printWinderLocker}=await import('/assets/worlds/tokyo/winder.js');
    const scene=view.scene, id='frontline-screen-4', locker=scene.meshes.find(m=>m.id===id);
    const lettering=mesh(id), solid=mesh(id);
    printWinderLocker(lettering);
    box(solid,'flIron',0,.5,0,1,1,1);
    const end=locker.faces.length-lettering.faces.length;
    if(end<=0 || !lettering.faces.every((f,i)=>locker.faces[end+i].material===f.material &&
       f.indices.every((j,k)=>lettering.vertices[j].every((n,axis)=>
          n===locker.vertices[locker.faces[end+i].indices[k]][axis]))))throw Error('Unexpected print layout');
    const base=locker.faces.filter(f=>f.material==='flRubber' &&
        f.indices.every(i=>locker.vertices[i][1]<.12));
    if(base.length!==6 || !scene.instances.some(i=>i.mesh==='frontline-screen-6'))
        throw Error('Missing plinth or low lip');
    const variants={
        noPrint:{...locker,faces:locker.faces.slice(0,end)},
        noBase:{...locker,faces:locker.faces.filter(f=>!base.includes(f))},
        fullBox:solid
    };
    window.treatment=name=>{
        const skip={noLocker:id,noLip:'frontline-screen-6'}[name];
        const instances=scene.instances.filter(i=>i.mesh!==skip);
        if(skip && instances.length!==scene.instances.length-1)throw Error('Bad diagnostic instance');
        const meshes=scene.meshes.map(m=>m===locker && variants[name]?variants[name]:m);
        view.depot.setScene({...scene,meshes,instances},'tokyo');
    };
}"""


def pose(spawns, shot):
    stances = shot['pose'].split('/')[1]
    player = dict(modelId='wayfinder', activeSlot=19, grounded=True, walkPhase=0, walkAmount=0, y=0)
    cam = dict(player, **spawns['amber'][7], id='a8', team='amber', crouching=stances[0] == 'C')
    target = dict(player, **spawns['cyan'][7], id='porter', team='cyan', crouching=stances[1] == 'C')
    distance = cam['z'] - target['z']
    assert distance == 48 and target['x'] == cam['x'] and shot['sweep'] in ('chord', 'legacy')
    offset = shot['metres']
    cam['yaw'] = math.pi + (math.asin(offset / distance) if shot['sweep'] == 'chord'
                            else math.atan2(offset, distance))
    return dict(camera=cam, target=target)


def mask(width, height):
    focal = min(width * .77, height * 1.25)
    js = HIGH_MASK.replace('360', str(width)).replace('204', str(height))
    # Draw the exact same character in both passes. MechanicRenderer.draw
    # returns the triangles for foot shadows after submitting the character.
    for original, replacement in [
        ('4500,255,boardingEyeHeight(camera)', f'4500,{focal},boardingEyeHeight(camera)'),
        ('const yaw=Math.atan2(target.x-camera.x,target.z-camera.z);', 'const yaw=camera.yaw;'),
        ('return draw.apply(this,args);',
         'const shadows=draw.apply(this,args);return window.bodyOnly?[]:shadows;'),
    ]:
        assert js.count(original) == 1, original
        js = js.replace(original, replacement)
    return js


def measure(page, poses, treatment, body_only):
    encoded = page.evaluate("""([poses,name,bodyOnly])=>{
        window.bodyOnly=bodyOnly;
        if(window.current!==name){treatment(name);window.current=name;}
        return poses.map(p=>window.measure(p)[0]);
    }""", [poses, treatment, body_only])
    result = []
    for a, b in encoded:
        visible, clear = silhouette(a), silhouette(b)
        assert clear and not visible & ~clear, 'Invalid unoccluded control'
        result.append(visible.bit_count())
    return result


def check(browser, base, groups, previous):
    page = browser.new_page(viewport={'width': 800, 'height': 585})
    page.goto(base.rstrip('/') + '/health')
    page.evaluate(OPEN)
    arena = page.evaluate(LOAD, 'tokyo')
    page.evaluate(SETUP)
    shots = groups['locker'] + groups['teammate']
    poses = [pose(arena['spawns'], shot) for shot in shots]
    results = {}
    for width, height, smooth in DISPLAYS:
        key = f"{width}-{'on' if smooth else 'off'}"
        page.evaluate('b=>{view.smoothSmallScreens=b;view.depot.smoothSmallScreens=b}', smooth)
        page.evaluate('()=>{window.measure=' + mask(width, height) + '}')
        frame = {}
        for variant in (['actual', 'noPrint', 'noLip', 'fullBox', 'noBase', 'noLocker']
                        if previous else ['actual']):
            samples = poses if variant == 'actual' else poses[:31]
            values = measure(page, samples, variant, False)
            frame[variant] = values
            if variant in ('actual', 'noBase', 'noLocker'):
                frame[variant + 'Body'] = measure(page, samples, variant, True)
            if variant in ('actual', 'noPrint', 'noLip', 'fullBox'):
                assert not any(values[:31]), (key, variant)
            if variant == 'noLocker':
                assert all(values), key
        results[key] = frame
        print(key, {name: sum(map(bool, counts)) for name, counts in frame.items()}, flush=True)
    page.close()
    return dict(revision=arena['revision'], frames=results)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--baseline-revision',
                        help='Use a later publication with the same 54 signed Sightglass control poses.')
    args = parser.parse_args()
    groups = classify(Path(__file__).resolve().parents[1] / 'verification/arda-worlds/pinwheel')
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        before = check(browser, args.before, groups, True)
        after = check(browser, args.after, groups, False)
    assert before['revision'] == (args.baseline_revision or groups['revision'])
    if args.baseline_revision:
        archive = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/sightglass/corner.json'
        signed = json.loads(archive.read_bytes())
        assert signed['order'] == [s['pose'] for s in groups['locker'] + groups['teammate']]
        for key, row in signed['after']['frames'].items():
            for name, values in row.items():
                assert values == before['frames'][key][name], ('Sightglass', key, name)
    for key, row in after['frames'].items():
        for name, values in row.items():
            assert values == before['frames'][key][name], (key, name)
    write(args.output, dict(units='Visible pixels per Wayfinder duel. Body excludes foot shadows.',
                           order=[s['pose'] for s in groups['locker'] + groups['teammate']],
                           treatmentCount=31, before=before, after=after))
