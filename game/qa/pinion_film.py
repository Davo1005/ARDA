"""Capture the actual 25 Hz clock flight and compare the bench and lane."""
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
                      .replace('view.art.skyline','view.art?.skyline'),'yerevan')
    report=dict(revision=rev,files={},legacy={})

    bench=dict(x=-15.72,y=.51,z=30.20,yaw=0)

    def render(stage,elapsed=0,level=3,still=False,pose=bench):
        camera=dict(**pose)
        if stage:
            camera['pinion']=dict(stage=stage,elapsed=elapsed,level=level,
                                   **{'from':max(0,level-1)},still=still)
        js=RENDER.replace('x:12,y:0,z:-12,yaw:0,skiff','...skiff').replace(
            'player,[],0,4500','player,[],player.yaw,4500')
        png=page.evaluate(js,camera)
        return Image.open(io.BytesIO(base64.b64decode(png))).convert('RGB')

    def save(name,frame):
        path=out/(name+'.webp')
        frame.save(path,lossless=True,method=2)
        assert digest(frame)==digest(Image.open(path).convert('RGB'))
        report['files'][path.name]=hashlib.sha256(path.read_bytes()).hexdigest()

    for name,pose in [('bench',bench),('jug',dict(x=-35.3,z=33.97,y=.39,yaw=-math.pi/2)),
                      ('return',dict(x=-37.45,z=38.42,y=.93,yaw=math.atan2(-1.98,-3.016)))]:
        shot=render(None,pose=pose)
        if name!='return':
            report['legacy'][name]=digest(shot)
        save(edition+'-'+name,shot)
    if edition=='before':
        page.close()
        return report
    report['poses']=page.evaluate("""()=>{
      const canvas={},player={x:-15.72,y:.51,z:30.20,yaw:0};
      const draw=active=>view.scene.viewFaces(player,1.84,{canvas,player,active,now:4500,yaw:0,players:[]});
      const plain=JSON.stringify(draw(true));
      let samples=0;
      for(const [stage,level,end] of [['wind',0,480],['wind',1,480],['wind',2,480],['wind',3,480],
                                     ['flight',3,4720]]){
        player.pinion={stage,level,elapsed:0,from:Math.max(0,level-1),still:false};
        for(let t=0;t<=end;t+=40){
          player.pinion.elapsed=t;
          if(JSON.stringify(draw(true))!==plain)throw Error('Active match changed');
          const faces=draw(false);
          if(!faces?.length || faces.some(f=>f.points.some(p=>!p.every(Number.isFinite))))
              throw Error('Nonfinite geometry at '+stage+' '+t);
          samples++;
        }
      }
      return samples;
    }""")
    assert report['poses']==171
    frames=[render('wind',0,0)]
    save('wind0',frames[0])
    durations=[720]
    stages={}
    photos={600:'opening',1600:'moon',2760:'flight',3480:'reflection',3960:'arrival'}
    for level in (1,2,3,4):
        stage='flight' if level==4 else 'wind'
        index=min(level,3)
        name='bird' if stage=='flight' else 'wind'+str(index)
        end=4720 if level==4 else 480
        stages[name]=len(frames)
        for tick in range(0,end,40):
            shot=render(stage,tick,index)
            if stage=='flight' and tick in photos:
                save(photos[tick],shot)
            frames.append(shot)
            durations.append(40)
        final=render(stage,end,index)
        assert digest(final)==digest(render(stage,0,index,True))==digest(render(stage,9000,index))
        save(name,final)
        frames.append(final)
        durations.append(1750 if level==4 else 420)
    page.close()
    hashes=[digest(im) for im in frames]
    assert len(set(hashes))>=137,len(set(hashes))
    path=out/'pinion.webp'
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
    return dict(**report,pose=[-15.72,.51,30.2,0],zoom=2,stageStarts=stages,durationMs=durations,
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
    assert a['files']['before-return.webp']!=b['files']['after-return.webp']
    write(args.folder/'film.json',dict(before=a,after=b))
    print('Matched',len(a['legacy']),'original scenes and',b['uniqueFrames'],'distinct clock frames')
