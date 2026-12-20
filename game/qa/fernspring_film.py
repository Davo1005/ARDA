"""Record the 25 Hz in-game bellows, verify every pressure transition and measure the full motion."""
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

RENDER = """bellows=>{
    const player={id:'field-camera',x:-3.66,y:.29,z:14.9,yaw:Math.PI,bellows};
    view.exploreMagnified=true;
    view.movement?.reset();
    view.depot.lastView=null;
    view.render(player,[],player.yaw,4500,false,[],[],[],null);
    if(view.depot.gl.getError()||view.canvas.width!==960||view.canvas.height!==540)
        throw Error('Missing bellows render');
    return view.canvas.toDataURL('image/png').split(',')[1];
}"""


def capture(page, output):
    def render(stage, level, previous, t, still=False):
        encoded = page.evaluate(RENDER, {'stage':stage,'level':level,'from':previous,'elapsed':t,'still':still})
        return Image.open(io.BytesIO(base64.b64decode(encoded))).convert('RGB')

    def digest(frame):
        return hashlib.sha256(frame.tobytes()).hexdigest()

    geometry = page.evaluate('''async ()=>{
        const {bellowsStory,storyOptions}=await import('/frontline-tour.js');
        const story=bellowsStory();
        const canvas={}, player={x:-3.66,y:.29,z:14.9,yaw:Math.PI};
        const draw=active=>view.scene.viewFaces(player,1.62,{canvas,player,active,now:4500,yaw:player.yaw,players:[]});
        const plain=JSON.stringify(draw(true));
        const duration={idle:0,pump:800,bleed:720,under:850,over:850,bloom:4400};
        let samples=0, peakFaces=0, transitions=0;
        const visited=new Set([0]);
        for(const step of visited){
            const {level,bellows}=story.views[step];
            const actions=storyOptions(story,{storyStep:step});
            const expected=bellows==='bloom'?[['Replay','bloom',3],['Again','idle',0]]:[
                ['Pump','pump',Math.min(level+1,5)],
                ['Lock',level<3?'under':level>3?'over':'bloom',level],
                ['Bleed','bleed',Math.max(level-1,0)]
            ];
            if(actions.length!==expected.length)throw Error('Action count at '+step);
            for(const [i,action] of actions.entries()){
                const next=story.views[action.step];
                if([action.label,next.bellows,next.level].join()!==expected[i].join())
                    throw Error('Pressure transition at '+step+' '+i);
                visited.add(action.step);
                transitions++;
            }
            const from=bellows==='pump'?level-1:bellows==='bleed'?level+1:level;
            player.bellows={stage:bellows,from,level,elapsed:0,still:false};
            if(JSON.stringify(draw(true))!==plain)throw Error('Bellows leaked into a live round');
            for(let i=0;i<=Math.ceil(duration[bellows]/40);i++){
                player.bellows.elapsed=i*40;
                const faces=draw(false);
                const pressure=view.scene.bellowsPressure(player.bellows);
                if(!Number.isFinite(pressure)||pressure<0||pressure>5)throw Error('Unsafe pressure value');
                samples++;
                peakFaces=Math.max(peakFaces,faces.length);
                if(!faces?.length || faces.some(f=>f.points.some(p=>!p.every(Number.isFinite))))
                    throw Error('Invalid geometry at '+step+' '+i);
            }
            if(Math.abs(view.scene.bellowsPressure(player.bellows)-level)>.00001)
                throw Error('Wrong final pressure at '+step);
        }
        if(visited.size!==story.views.length)throw Error('Unreachable pressure state');
        return {samples,peakFaces,states:visited.size,transitions,matchUnchanged:true};
    }''')
    start = render('idle',0,0,0)
    assert digest(start)==digest(render('idle',0,0,800,True))
    frames, durations = [start], [850]
    controls = {digest(start)}
    for stage,level,previous in [('under',1,1),('over',5,5),('bleed',4,5)]:
        shot = render(stage,level,previous,1200)
        assert digest(shot)==digest(render(stage,level,previous,0,True))
        controls.add(digest(shot))
    assert len(controls)==4
    stages = {}
    for stage,level,previous,end,pause in [('pump',1,0,800,210), ('pump',2,1,800,210),
                                          ('pump',3,2,800,650), ('bloom',3,3,4400,1700)]:
        stages[f'{stage}-{level}'] = len(frames)
        for tick in range(0,end,40):
            frames.append(render(stage,level,previous,tick))
            durations.append(min(end-tick,40))
        final = render(stage,level,previous,end+50)
        assert digest(final)==digest(render(stage,level,previous,0,True))==digest(render(stage,level,previous,10000))
        frames.append(final)
        durations.append(pause)
    hashes = [digest(im) for im in frames]
    assert len(set(hashes))>=110, len(set(hashes))
    path = output/'unfurl.webp'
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
    return dict(geometry=geometry,pose=[-3.66,.29,14.9,3.141592653589793],zoom=2,stageStarts=stages,durationMs=durations,sampledRgb=hashes,decodedFrames=len(actual),
                uniqueFrames=len(set(hashes)),stillMatches=True,sha256=hashlib.sha256(path.read_bytes()).hexdigest())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('output',type=Path)
    parser.add_argument('--part',choices=('capture','profile','both'),default='both')
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        if args.part!='profile':
            page=browser.new_page()
            page.goto(args.url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            revision=page.evaluate(LOAD.replace('width:640px;height:360px','width:960px;height:540px')
                                   .replace('view.art.skyline','view.art?.skyline'), 'cloudbell-conservatory')
            report=capture(page,args.output)
            write(args.output/'replay.json',dict(revision=revision,**report))
            print(report['uniqueFrames'],'distinct frames and the reduced-motion finish verified')

            page.close()
        if args.part=='capture':
            raise SystemExit(0)
        page = browser.new_page(viewport=dict(width=360,height=204))
        page.goto(args.url.rstrip('/')+'/health')
        version = page.evaluate(OPEN_PROFILE.replace('gyumri','cloudbell-conservatory'))
        if args.part=='both':
            assert version == revision, (version, revision)
        poses = [dict(camera=dict(id='explore',x=-3.66,y=.29,z=14.9,yaw=3.141592653589793,
                                 bellows={'stage':name,'level':level,'from':previous,'elapsed':ms,'still':False}),
                      actors=[],timeMs=4500+ms)
                 for name,level,previous,duration in [('pump',3,2,800),('under',1,1,850),('over',5,5,850),
                                                      ('bleed',4,5,720),('bloom',3,3,4400)]
                 for ms in range(0,duration,120)]
        write(args.output/'performance.json',dict(revision=version,browser=browser.version,
            method='Four alternating passes of the same 360x204 High desktop camera, 2x, smoothing off. '
                   'Off is the original vent. On adds the bellows and ferns. Timings include '
                   'submission and synchronous finish with a one-pixel readback in milliseconds.',
            **run(page,poses,effect='bellows',min_faces=100)))
