"""Compare both faces of the court portal and the first clear Frostwheel sightline."""
import argparse
import base64
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import write
from icewire_check import PAIR
from lampline_check import GAIT, OPEN, actor, load, query
from spokeline_check import CONTACT as CROSSINGS, obstruction
from vellum_check import SETUP

WORLD = 'montreal'
# The first eight clear ticks had no visible rival from the court side.
CONTACT = {k: v.copy() for k, v in CROSSINGS.items() if k[0] in ('c7a2', 'c8a2')}
CONTACT['c7a2', 'ba'].update(dict.fromkeys(range(343, 351)))

# Eye and target in X/Z metres. The unchanged street door is a visual control.
CLOSE = {
    'court': (21.61, 3, 14, 3),
    'hall': (6.76, 3, 14, 3),
    'south-post': (16.58, .97, 14, .97),
    'north-post': (16.58, 5.03, 14, 5.03),
    'return-south': (11.61, .97, 14, .97),
    'return-north': (11.61, 5.03, 14, 5.03),
    'court-south': (15.39, -1.8, 14, 1.01),
    'court-north': (15.39, 7.83, 14, 4.99),
    'lane-south': (14.71, -6.08, 14, 1.01),
    'lane-north': (14.71, 9.08, 14, 4.99),
    'street': (-7.26, -2, 0, -2),
    'street-hall': (7.26, -2, 0, -2),
}


def views(page, nav, edition, revision):
    poses, details = {}, {}
    for name, (x, z, tx, tz) in CLOSE.items():
        camera = dict(id='archlight-camera', x=x, y=0, z=z, yaw=math.atan2(tx-x, tz-z), crouching=False)
        poses[name] = dict(camera=camera, actors=[], timeMs=4500)
        details[name] = dict(site=name)
    source = load(nav / f'{edition}-frostwheel-contact.json')
    assert source['world'] == WORLD and source['tickRate'] == 60 and source['mapRevision'] == revision
    for race in source['assignments']:
        seq = race['samples']
        pair = seq[0]['cyan']['id'] + seq[0]['amber']['id']
        assignment = (race['cyanMark'] + race['amberMark']).lower()
        selected = CONTACT.get((pair, assignment))
        if not selected:
            continue
        frames = seq[:max(selected)+1]
        assert all(f['tick'] == i for i, f in enumerate(frames))
        for side, other, ray in [('cyan', 'amber', 'cyanToAmber'), ('amber', 'cyan', 'amberToCyan')]:
            targets = [dict(tick=i, actor=actor(f[other])) for i, f in enumerate(frames)]
            presented = page.evaluate(GAIT, targets)
            for tick, expected in sorted(selected.items()):
                camera, aim = actor(frames[tick][side]), frames[tick][ray]
                key = f"{assignment}-{pair}-{camera['id']}-aim-{tick}"
                assert key not in poses
                poses[key] = query({**camera, 'yaw': aim['aimYaw']}, presented[tick], tick)
                hit = obstruction(aim)
                assert hit == (expected[side] if isinstance(expected, dict) else expected)
                assert aim['pulseReaches'] == aim['torsoSight'] == (hit is None)
                details[key] = dict(tick=tick, assignment=assignment, seat=camera['id'],
                                    pair=pair, held=False, pulse=aim['pulseReaches'],
                                    sight=aim['torsoSight'], hit=[] if hit is None else [hit])
    assert len(poses) == len(CLOSE) + 2 * sum(map(len, CONTACT.values()))
    return poses, details


STONES = """()=>{
    const scene=view.scene;
    const hall=scene.meshes.find(m=>m.id==='montreal-market-hall');
    const isJamb=f=>['sillStone','ashlar'].includes(f.material) && f.indices.every(i=>{
        const [x,y,z]=hall.vertices[i];
        return x>13.56 && x<14.52 && y>=0 && y<3.27 &&
            ((z>.33 && z<1.19) || (z>4.81 && z<5.67));
    });
    const faces=hall.faces.filter(f=>!isJamb(f));
    const plain={...scene,meshes:scene.meshes.map(m=>m===hall?{...m,faces}:m)};
    window.suppress=webgl=>{
        setPass(webgl);
        view.scene=plain;
        view.software=null;
        if(webgl)view.depot.setScene(plain,'montreal');
    };
    return {removed:hall.faces.length-faces.length};
}"""

# Read the natural image twice with identical 60 Hz camera and 20 Hz
# presentation, removing only the peer for the second render.
RIVAL = """q=>{
    const pixels=()=>{
        if(!view.depot)return view.software.image.data.slice();
        // Avoid the browser switching the game canvas to CPU rendering
        // between the two frames after repeated full-frame readbacks.
        if(!window.sampleCtx){
            const c=document.createElement('canvas');
            c.width=1280;c.height=720;
            window.sampleCtx=c.getContext('2d',{willReadFrequently:true});
        }
        sampleCtx.drawImage(view.canvas,0,0);
        return sampleCtx.getImageData(0,0,1280,720).data;
    };
    draw(q);
    const occupied=pixels();
    draw({...q,actors:[]});
    const empty=pixels(), support=[];
    for(let i=0;i<empty.length;i+=4){
        if(occupied[i]!==empty[i]||occupied[i+1]!==empty[i+1]||occupied[i+2]!==empty[i+2])
            support.push(i/4);
    }
    return support;
}"""


def prepare(page, poses):
    setup = page.evaluate(SETUP.replace('/* REGION */', '()=>null'), dict(
        poses=poses, world=WORLD, ids=[], prefix='', labels=[], existing={}))
    return page.evaluate(STONES), setup['blocks'], setup['surfaces']


# Preserve the exact field of view and placement in each magnified crop.
CROP = """async ({prior,title})=>{
    const img=new Image();
    img.src=prior;
    await img.decode();
    const board=document.createElement('canvas');
    board.width=1282;board.height=400;
    const ctx=board.getContext('2d');
    ctx.fillStyle='#101c23';ctx.fillRect(0,0,1282,400);
    ctx.imageSmoothingEnabled=false;
    for(const [i,image] of [img,view.canvas].entries()){
        const x=i*642;
        ctx.drawImage(image,480,270,320,180,x,40,640,360);
        ctx.font='600 17px system-ui';ctx.fillStyle=i?'#91ffd6':'#ccdadf';
        ctx.fillText(i?'AFTER':'BEFORE',x+16,27);
        ctx.fillStyle='#f6f9fa';
        ctx.fillText(title+' · 4× crop',x+111,27);
    }
    return board.toDataURL('image/jpeg',.92).split(',')[1];
}"""


def photograph(old, new, mode, poses, report, output):
    webgl = mode == 'WebGL'
    for page in (old, new):
        page.evaluate('gpu=>setPass(gpu)', webgl)
    for key, q in poses.items():
        row = report['details'][key]
        title = f'{mode} · {key.upper().replace("-", " ")}'
        if 'pulse' in row:
            title += ' · clear' if row['pulse'] else ' · blocked'
        prior = old.evaluate("q=>{draw(q);return view.canvas.toDataURL()}", q)
        photo = new.evaluate(PAIR, dict(key=key, prior=prior, q=q, title=title))
        filename = f'{mode.lower()}-{key}.jpg'
        (output / filename).write_bytes(base64.b64decode(photo))
        report['photos'].append(filename)
        if row.get('tick') in (341, 342, 349, 350):
            data = new.evaluate(CROP, dict(prior=prior, title=title))
            (output / ('crop-' + filename)).write_bytes(base64.b64decode(data))
            report['crops'].append('crop-' + filename)
    return new.evaluate("""()=>{
        const results=Object.fromEntries(Object.entries(deltas).map(([key,{changed}])=>[key,{changed}]));
        window.deltas={};
        return results;
    }""")


def reference_masks(old, new, mode, report):
    # Use identical fresh renderers for the counterfactual pass, before
    # either publication has drawn a frame or cached an occupied view.
    for page in (old, new):
        page.evaluate('gpu=>suppress(gpu)', mode == 'WebGL')
    references = {}
    for key, row in report['details'].items():
        if 341 <= row.get('tick', 0) <= 350:
            q = report['poses'][key]
            first = old.evaluate(RIVAL, q)
            assert first == new.evaluate(RIVAL, q), (mode, key)
            references[key] = set(first)
    return references


def compare(old, new, mode, report, references):
    shots = report['renders'][mode]
    for key in ('street', 'street-hall', 'return-south', 'return-north'):
        if shots[key]['changed']:
            report['issues'].append(f'{mode} {key} changed')
    for key in ('court', 'south-post', 'north-post', 'court-south', 'court-north', 'lane-south', 'lane-north'):
        if shots[key]['changed'] < 128:
            report['issues'].append(f'{mode} {key} lost stone relief')
    timed = {k: q for k, q in report['poses'].items() if q['actors']}
    for key, q in timed.items():
        before = set(old.evaluate(RIVAL, q))
        after = set(new.evaluate(RIVAL, q))
        shots[key].update(before=len(before), after=len(after),
                          gained=len(after - before), lost=len(before - after))
        if before - after:
            report['issues'].append(f'{mode} {key} lost rival pixels')
        if key not in references:
            continue
        row = report['details'][key]
        reference = references[key]
        shot = shots[key]
        shot['withoutJambs'] = len(reference)
        shot['missing'] = len(reference - after)
        shot['extra'] = len(after - reference)
        if row['seat'] == 'a2' and row['tick'] < 350:
            assert shot['before'] == 0
        if shot['after'] < max(1, .98 * len(reference)):
            report['issues'].append(f'{mode} {key} missing silhouette')
        if (row['seat'] == 'a2' or row['tick'] == 342) and after != reference:
            report['issues'].append(f'{mode} {key} still obstructed')


def check(before, after, nav, output):
    output.mkdir(exist_ok=True, parents=True)
    report = dict(issues=[], renders={}, photos=[], crops=[], method=(
        'Matched 1280 × 720 views at 60 Hz, with the rival presented at 20 Hz. '
        'Changed counts pixels with a channel difference of at least 32 in the full frame. '
        'Before and after count natural RGB differences with and without the peer in the same scene, '
        'including visible equipment and shadow. WebGL is 1280 × 720. Canvas uses its 640 × 360 '
        'software buffer before enlargement. Clear and blocked describe the native pulse. '
        'The 4× crops show the centre of the full comparisons. Only diagnostic renders suppress '
        'the 168 jamb faces, leaving all structural walls and painted signs intact.'))
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        pages = [browser.new_page(viewport=dict(width=1280, height=720)) for _ in range(2)]
        for version, page, url in zip(('before', 'after'), pages, (before, after), strict=True):
            page.goto(url.rstrip('/') + '/health')
            revision = report[version] = page.evaluate(OPEN.replace('gyumri', WORLD))
            poses, details = views(page, nav, version, revision)
            assert report.setdefault('poses', poses) == poses
            assert report.setdefault('details', details) == details
            stones, blocks, surfaces = prepare(page, poses)
            assert stones['removed'] == 168
            report[version+'Art'] = dict(**stones, blocks=blocks, surfaces=surfaces)
        assert report['beforeArt'] == report['afterArt']
        for mode in ('WebGL', 'Canvas'):
            references = reference_masks(*pages, mode, report)
            report['renders'][mode] = photograph(*pages, mode, poses, report, output)
            compare(*pages, mode, report, references)
            print(mode, len(poses), 'views', report['issues'], flush=True)
    write(output / 'archlight.json', report)
    assert len(report['photos']) == 2 * len(poses) and len(report['crops']) == 16
    assert not report['issues'], report['issues']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--nav', type=Path, required=True, help='Matching native contact records')
    args = parser.parse_args()
    check(args.before, args.after, args.nav, args.output)
