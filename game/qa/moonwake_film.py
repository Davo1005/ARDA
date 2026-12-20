"""Record the 25 Hz in-game nursery flight, compare stills and measure shutter and wing rendering."""
import argparse
import base64
import hashlib
import io
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
from frontline_render_check import OPEN, write
from glint_capture import LOAD
from nightfold_cost import run
from coalclay_motion_check import OPEN as OPEN_PROFILE

RENDER = """moonwake=>{
    const player={id:'field-camera',x:-20,y:.9,z:-2.4,yaw:Math.PI,moonwake};
    view.exploreMagnified=true;
    view.movement?.reset();
    view.depot.lastView=null;
    view.render(player,[],player.yaw,4500,false,[],[],[],null);
    if(view.depot.gl.getError()||view.canvas.width!==960||view.canvas.height!==540)
        throw Error('Missing moonwake render');
    return view.canvas.toDataURL('image/png').split(',')[1];
}"""


def capture(page, output):
    def render(stage, slot, t, still=False):
        encoded = page.evaluate(RENDER, dict(stage=stage,slot=slot,elapsed=t,still=still))
        return Image.open(io.BytesIO(base64.b64decode(encoded))).convert('RGB')

    def digest(frame):
        return hashlib.sha256(frame.tobytes()).hexdigest()

    geometry = page.evaluate('''()=>{
        const canvas={}, player={x:-20,y:.9,z:-2.4,yaw:Math.PI};
        const draw=active=>view.scene.viewFaces(player,2.23,{canvas,player,active,now:4500,yaw:player.yaw,players:[]});
        const plain=draw(true);
        let samples=0, peakFaces=0;
        for(const position of [1,2]){
            const shelter=view.scene.weaveShelterScene(position);
            if(shelter.viewFaces!==view.scene.viewFaces || shelter.moonwakeSites!==view.scene.moonwakeSites)
                throw Error('Lost the nursery at loom position '+position);
        }
        for(const [stage,end] of Object.entries({watch:0,wrong:700,caught:1100,glare:1400,shade:1400,bloom:4600})){
            player.moonwake={stage,slot:stage==="wrong"?0:stage==="bloom"||stage==="caught"?2:null,elapsed:0,still:false};
            if(JSON.stringify(draw(true))!==JSON.stringify(plain))throw Error('Model leaked into live round');
            for(let i=0;i<=Math.ceil(end/40);i++){
                player.moonwake.elapsed=i*40;
                const faces=draw(false);
                samples++;
                peakFaces=Math.max(peakFaces,faces.length);
                if(!faces?.length || faces.some(f=>f.points.some(p=>!p.every(Number.isFinite))))
                    throw Error('Invalid geometry at '+stage+' '+i);
            }
        }
        return {samples,peakFaces,loomPositions:2,matchUnchanged:true};
    }''')
    start = render('watch',None,0)
    assert digest(start)==digest(render('watch',None,800,True))
    frames, durations = [start], [850]
    controls = {digest(start)}
    for stage, slot in [('wrong',0), ('wrong',1), ('caught',2), ('glare',None)]:
        shot = render(stage,slot,4800)
        assert digest(shot)==digest(render(stage,slot,0,True))
        controls.add(digest(shot))
        shot.save(output/f'{stage}-{slot+1 if slot is not None else 0}.webp',lossless=True)
    assert len(controls)==5
    stages = {}
    for stage,slot,end,pause in [('shade',None,1400,800), ('bloom',2,4600,2000)]:
        stages[stage] = len(frames)
        for tick in range(0,end,40):
            frames.append(render(stage,slot,tick))
            durations.append(min(end-tick,40))
        final = render(stage,slot,end+50)
        assert digest(final)==digest(render(stage,slot,0,True))==digest(render(stage,slot,10000))
        frames.append(final)
        durations.append(pause)
    hashes = [digest(im) for im in frames]
    assert len(set(hashes))>=145, len(set(hashes))
    path = output/'flight.webp'
    frames[0].save(path, save_all=True, append_images=frames[1:], lossless=True, method=2,
                   duration=durations, loop=0)
    # The encoder may combine consecutive identical images. Compare the decoded sequence.
    def distinct(values):
        return [v for i,v in enumerate(values) if i==0 or values[i-1]!=v]
    with Image.open(path) as film:
        actual = []
        for i in range(film.n_frames):
            film.seek(i)
            actual.append(digest(film.convert('RGB')))
    assert distinct(actual) == distinct(hashes)
    return dict(geometry=geometry,pose=[-20,.9,-2.4,3.141592653589793],zoom=2,stageStarts=stages,durationMs=durations,sampledRgb=hashes,decodedFrames=len(actual),
                uniqueFrames=len(set(hashes)),stillMatches=True,sha256=hashlib.sha256(path.read_bytes()).hexdigest())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        page=browser.new_page()
        page.goto(args.url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        revision=page.evaluate(LOAD.replace('width:640px;height:360px','width:960px;height:540px')
                               .replace('view.art.skyline','view.art?.skyline'), 'reedline-conservatory')
        report=capture(page,args.output)
        write(args.output/'replay.json',dict(revision=revision,**report))
        print(report['uniqueFrames'],'distinct frames and the reduced-motion finish verified')

        page.close()
        page = browser.new_page(viewport=dict(width=360,height=204))
        page.goto(args.url.rstrip('/')+'/health')
        version = page.evaluate(OPEN_PROFILE.replace('gyumri','reedline-conservatory'))
        assert version == revision, (version, revision)
        poses = [dict(camera=dict(id='explore',x=-20,y=.9,z=-2.4,yaw=3.141592653589793,
                                  moonwake=dict(stage=name,elapsed=ms,slot=slot,still=False)),
                      actors=[],timeMs=4500+ms)
                 for name,slot,duration in [('glare',None,1400),('caught',2,1100),
                                           ('shade',None,1400),('bloom',2,4600)]
                 for ms in range(0,duration,120)]
        write(args.output/'performance.json',dict(revision=revision,browser=browser.version,
            method='Four alternating passes of the same 360x204 High desktop camera, 2x, smoothing off. '
                   'Off is the original nursery. On adds the shutters and moth. Timings include '
                   'submission and synchronous finish with a one-pixel readback in milliseconds.',
            **run(page,poses,effect='moonwake',min_faces=100)))
