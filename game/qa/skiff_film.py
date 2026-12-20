"""Record the 25 Hz in-game skiff animation at a fixed camera for offline comparison."""
import argparse
import base64
import hashlib
import io
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
from frontline_render_check import OPEN, write
from glint_capture import LOAD

RENDER = """skiff=>{
    const player={id:'field-camera',x:12,y:0,z:-12,yaw:0,skiff};
    view.exploreMagnified=true;
    view.movement?.reset();
    view.depot.lastView=null;
    view.render(player,[],0,4500,false,[],[],[],null);
    if(view.depot.gl.getError()||view.canvas.width!==960||view.canvas.height!==540)
        throw Error('Missing skiff render');
    return view.canvas.toDataURL('image/png').split(',')[1];
}"""


def capture(page, output):
    def render(stage, slot, t, still=False):
        encoded = page.evaluate(RENDER, dict(stage=stage,slot=slot,elapsed=t,still=still))
        return Image.open(io.BytesIO(base64.b64decode(encoded))).convert('RGB')

    def digest(frame):
        return hashlib.sha256(frame.tobytes()).hexdigest()

    page.evaluate('''()=>{
        const canvas={}, player={x:12,y:0,z:-12,yaw:0};
        const draw=active=>view.scene.viewFaces(player,1.33,{canvas,player,active,now:4500,yaw:0,players:[]});
        const plain=draw(true);
        for(const [stage,end] of Object.entries({cargo:0,wrong:360,loaded:2600,caught:1100,screen:1200,delivered:4500})){
            player.skiff={stage,slot:stage==="wrong"?2:1,elapsed:0,still:false};
            if(JSON.stringify(draw(true))!==JSON.stringify(plain))throw Error('Model leaked into live round');
            for(let i=0;i<=Math.ceil(end/40);i++){
                player.skiff.elapsed=i*40;
                const faces=draw(false);
                if(!faces?.length || faces.some(f=>f.points.some(p=>!p.every(Number.isFinite))))
                    throw Error('Invalid geometry at '+stage+' '+i);
            }
        }
    }''')
    start = render('cargo',None,0)
    assert digest(start)==digest(render('cargo',None,800,True))
    frames, durations = [start], [850]
    controls = {digest(start)}
    for stage, slot in [('wrong',0), ('wrong',2), ('caught',1)]:
        shot = render(stage,slot,4800)
        assert digest(shot)==digest(render(stage,slot,0,True))
        controls.add(digest(shot))
        shot.save(output/f'{stage}-{slot+1}.webp',lossless=True)
    assert len(controls)==4
    stages = {}
    for stage,end,pause in [('loaded',2600,550), ('screen',1200,500), ('delivered',4500,2000)]:
        stages[stage] = len(frames)
        for tick in range(0,end,40):
            frames.append(render(stage,1,tick))
            durations.append(min(end-tick,40))
        final = render(stage,1,end+50)
        assert digest(final)==digest(render(stage,1,0,True))==digest(render(stage,1,10000))
        frames.append(final)
        durations.append(pause)
    hashes = [digest(im) for im in frames]
    assert len(set(hashes))>=160, len(set(hashes))
    path = output/'crossing.webp'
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
    return dict(pose=[12,0,-12,0],zoom=2,stageStarts=stages,durationMs=durations,sampledRgb=hashes,decodedFrames=len(actual),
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
                               .replace('view.art.skyline','view.art?.skyline'), 'saffron-tideworks')
        report=capture(page,args.output)
        write(args.output/'replay.json',dict(revision=revision,**report))
        print(report['uniqueFrames'],'distinct frames and the reduced-motion finish verified')
