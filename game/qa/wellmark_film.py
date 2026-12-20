"""Record the 25 Hz in-game survey animation at a fixed camera for offline comparison."""
import argparse
import base64
import hashlib
import io
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
from frontline_render_check import OPEN, write
from glint_capture import LOAD

RENDER = """survey=>{
    const player={id:'field-camera',x:6.6,y:0,z:19.25,yaw:0,survey};
    view.exploreMagnified=true;
    view.movement?.reset();
    view.depot.lastView=null;
    view.render(player,[],0,4500,false,[],[],[],null);
    if(view.depot.gl.getError()||view.canvas.width!==960||view.canvas.height!==540)
        throw Error('Missing survey render');
    return view.canvas.toDataURL('image/png').split(',')[1];
}"""


def capture(page, output):
    def render(stage, slot, t, still=False):
        encoded = page.evaluate(RENDER, dict(stage=stage,slot=slot,elapsed=t,still=still))
        return Image.open(io.BytesIO(base64.b64decode(encoded))).convert('RGB')

    def digest(frame):
        return hashlib.sha256(frame.tobytes()).hexdigest()

    page.evaluate('''()=>{
        const canvas={}, player={survey:{stage:'water',slot:2,elapsed:0,still:false}};
        const draw=active=>view.scene.viewFaces(null,null,{canvas,player,active});
        const plain=view.scene.viewFaces(null,null,{canvas,player:{},active:true});
        if(JSON.stringify(draw(true))!==JSON.stringify(plain))throw Error('In a live round');
        for(let i=0;i<96;i++){
            player.survey.elapsed=i*40;
            const faces=draw(false);
            if(!faces?.length || faces.some(f=>f.points.some(p=>!p.every(Number.isFinite))))
                throw Error('Invalid survey geometry at '+i);
        }
    }''')
    dry = render('map',None,0)
    wrong = [render('wrong',i,400) for i in [0,1]]
    assert len({digest(im) for im in [dry,*wrong]}) == 3
    for i, shot in enumerate(wrong):
        assert digest(shot) == digest(render('wrong',i,0,True))
        shot.save(output/f'try-{i+1}.webp',lossless=True)
    frames = [render('water',2,i*40) for i in range(96)]
    hashes = [digest(im) for im in frames]
    assert len(set(hashes))>=75, len(set(hashes))
    assert hashes[-1] == digest(render('water',2,0,True)) == digest(render('water',2,10000))
    assert digest(dry) == digest(render('map',None,0,True))
    path = output/'village.webp'
    frames[0].save(path, save_all=True, append_images=frames[1:], lossless=True, method=3,
                   duration=[900]+[40]*94+[2100], loop=0)
    # The encoder may combine consecutive identical images. Compare the decoded sequence.
    def distinct(values):
        return [v for i,v in enumerate(values) if i==0 or values[i-1]!=v]
    with Image.open(path) as film:
        actual = []
        for i in range(film.n_frames):
            film.seek(i)
            actual.append(digest(film.convert('RGB')))
    assert distinct(actual) == distinct(hashes)
    return dict(pose=[6.6,0,19.25,0],zoom=2,sampleMs=40,sampledRgb=hashes,decodedFrames=len(actual),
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
                               .replace('view.art.skyline','view.art?.skyline'), 'salt-archive')
        report=capture(page,args.output)
        write(args.output/'replay.json',dict(revision=revision,**report))
        print(report['uniqueFrames'],'distinct frames and the reduced-motion finish verified')
