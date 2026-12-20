"""Capture the actual 25 Hz tile animation and compare the two gate signs."""
import argparse
import base64
import hashlib
import io
import math
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
from skiff_film import OPEN, LOAD, RENDER, write


def digest(frame):
    return hashlib.sha256(frame.tobytes()).hexdigest()


def record(browser,url,out,edition):
    page=browser.new_page()
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    rev=page.evaluate(LOAD.replace('width:640px;height:360px','width:960px;height:540px')
                      .replace('view.art.skyline','view.art?.skyline'),'gyumri')
    report=dict(revision=rev,files={},legacy={})

    bench=dict(x=-25.322,y=0,z=-19.025,yaw=4.023461)
    js=RENDER.replace('x:12,y:0,z:-12,yaw:0,skiff','...skiff').replace(
        'player,[],0,4500','player,[],player.yaw,4500')

    def render(stage=None,elapsed=0,still=False,pose=bench):
        camera=dict(**pose)
        if stage:
            camera['glaze']=dict(stage=stage,elapsed=elapsed,still=still)
            camera.update(kilnFired=True,kilnStill=still)
        png=page.evaluate(js,camera)
        return Image.open(io.BytesIO(base64.b64decode(png))).convert('RGB')

    def save(name,frame):
        path=out/(name+'.webp')
        frame.save(path,lossless=True,method=2)
        assert digest(frame)==digest(Image.open(path).convert('RGB'))
        report['files'][path.name]=hashlib.sha256(path.read_bytes()).hexdigest()

    for name,pose in [('stand',bench),('rack',dict(x=-24.55,z=-18.39,y=0,crouching=True,yaw=4.023461)),
                      ('jar',dict(x=-24.982,z=-22.459,y=0,crouching=True,yaw=math.pi/2)),
                      ('turn',dict(x=5.5,z=-20.75,y=0,yaw=math.atan2(1.95-5.5,2.21))),
                      ('back',dict(x=-6,z=-20.75,y=0,yaw=math.atan2(4.05,2.21)))]:
        shot=render(pose=pose)
        if name not in ('turn','back'):
            report['legacy'][name]=digest(shot)
        save(edition+'-'+name,shot)
    if edition=='before':
        page.close()
        return report
    report['poses']=page.evaluate("""()=>{
      const player={x:-25.322,y:0,z:-19.025,yaw:4.023461,kilnFired:true};
      const draw=active=>view.scene.viewFaces(player,1.33,{player,active,now:4500,yaw:player.yaw,players:[]});
      const original=JSON.stringify(draw(true));
      let samples=0;
      for(const [stage,end] of [['seal',0],['choose',1400],['one',800],['two',800],['whole',4040]]){
        player.glaze={stage,elapsed:0,still:false};
        for(let t=0;t<=end;t+=40){
          player.glaze.elapsed=t;
          if(JSON.stringify(draw(true))!==original)throw Error('Glaze in active match');
          const faces=draw(false);
          if(!faces?.length || faces.some(f=>f.points.some(p=>!p.every(Number.isFinite))))
            throw Error('Invalid relief geometry');
          samples++;
        }
      }
      return samples;
    }""")
    assert report['poses']==181,report['poses']
    frames=[render('seal')]
    save('seal',frames[0])
    durations=[720]
    stages={}
    for stage in ('one','two'):
        shot=render(stage,800)
        assert digest(shot)==digest(render(stage,0,True))
        save(stage,shot)
    for stage,end,photos in [('choose',1400,{640:'hinges'}),('whole',4040,{1000:'loose',2040:'fit',2640:'wing',3320:'flash'})]:
        stages[stage]=len(frames)
        for tick in range(0,end,40):
            shot=render(stage,tick)
            if tick in photos:
                save(photos[tick],shot)
            frames.append(shot)
            durations.append(40)
        final=render(stage,end)
        assert digest(final)==digest(render(stage,0,True))==digest(render(stage,9000))
        save(stage,final)
        frames.append(final)
        durations.append(1750 if stage=='whole' else 1120)
    page.close()
    hashes=[digest(im) for im in frames]
    assert len(set(hashes))>=123,len(set(hashes))
    path=out/'sunplume.webp'
    frames[0].save(path,save_all=True,append_images=frames[1:],lossless=True,
                   method=2,duration=durations,loop=0)
    report['files'][path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    with Image.open(path) as film:
        actual=[]
        for i in range(film.n_frames):
            film.seek(i)
            actual.append(digest(film.convert('RGB')))

    def distinct(values):
        return [v for i,v in enumerate(values) if i==0 or values[i-1]!=v]
    assert distinct(actual)==distinct(hashes)
    return dict(**report,pose=[-25.322,0,-19.025,4.023461],zoom=2,stageStarts=stages,durationMs=durations,
                sampledRgb=hashes,decodedFrames=len(actual),uniqueFrames=len(set(hashes)),stillMatches=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('old')
    cli.add_argument('new')
    cli.add_argument('folder',type=Path)
    args=cli.parse_args()
    args.folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as browser:
        a=record(browser,args.old,args.folder,'before')
        b=record(browser,args.new,args.folder,'after')
    assert a['legacy']==b['legacy'] and a['revision']!=b['revision']
    for shot in ('turn','back'):
        assert a['files'][f'before-{shot}.webp']!=b['files'][f'after-{shot}.webp']
    write(args.folder/'film.json',dict(before=a,after=b))
    print('Matched',len(a['legacy']),'original scenes and',b['uniqueFrames'],'distinct tile frames')
