"""Capture the actual 25 Hz night voyage and compare the original six stops."""
import argparse
import base64
import hashlib
import io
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
                      .replace('view.art.skyline','view.art?.skyline'),'saffron-tideworks')
    report=dict(revision=rev,files={},legacy={})

    def render(stage,elapsed=0,slot=1,still=False):
        png=page.evaluate(RENDER,dict(stage=stage,slot=slot,elapsed=elapsed,still=still))
        return Image.open(io.BytesIO(base64.b64decode(png))).convert('RGB')

    def save(name,frame):
        path=out/(name+'.webp')
        frame.save(path,lossless=True,method=2)
        assert digest(frame)==digest(Image.open(path).convert('RGB'))
        report['files'][path.name]=hashlib.sha256(path.read_bytes()).hexdigest()

    for stage in ('cargo','wrong','loaded','caught','screen','delivered'):
        shot=render(stage,5000,0 if stage=='wrong' else 1)
        report['legacy'][stage]=digest(shot)
        if stage in ('cargo','delivered'):
            save(edition+'-'+stage,shot)
    if edition=='before':
        page.close()
        return report

    report['poses']=page.evaluate("""()=>{
      const canvas={}, player={x:12,y:0,z:-12,yaw:0};
      const draw=active=>view.scene.viewFaces(player,1.33,{canvas,player,active,now:4500,yaw:0,players:[]});
      const plain=JSON.stringify(draw(true));
      let samples=0;
      for(const [stage,slot,end] of [['signal',null,0],['missed',0,1040],['missed',2,1040],
                ['answer',1,2400],['exposed',1,1480],['home',1,5240]]){
        player.skiff={stage,slot,elapsed:0,still:false};
        for(let t=0;t<=end;t+=40){
          player.skiff.elapsed=t;
          if(JSON.stringify(draw(true))!==plain)throw Error('Active match changed');
          const faces=draw(false);
          if(!faces?.length || faces.some(f=>f.points.some(p=>!p.every(Number.isFinite))))
              throw Error('Nonfinite geometry at '+stage+' '+t);
          samples++;
        }
      }
      return samples;
    }""")
    assert report['poses']==286
    first=render('signal',0,None)
    save('signal',first)
    for name,stage,slot in [('one','missed',0),('three','missed',2),('exposed','exposed',1)]:
        shot=render(stage,6500,slot)
        assert digest(shot)==digest(render(stage,0,slot,True))
        save(name,shot)
    frames=[first]
    durations=[800]
    stages={}
    photos={('answer',240):'flash',('answer',1480):'echo',('home',640):'bow',
            ('home',1800):'sweep',('home',3000):'wake',('home',4560):'dock'}
    for stage,end,pause in [('answer',2400,650),('home',5240,1800)]:
        stages[stage]=len(frames)
        for tick in range(0,end,40):
            shot=render(stage,tick)
            if name:=photos.get((stage,tick)):
                save(name,shot)
            frames.append(shot)
            durations.append(40)
        final=render(stage,end)
        assert digest(final)==digest(render(stage,0,1,True))==digest(render(stage,9000))
        save(stage,final)
        frames.append(final)
        durations.append(pause)
    page.close()
    hashes=[digest(im) for im in frames]
    assert len(set(hashes))>=186,len(set(hashes))
    path=out/'homewake.webp'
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
    return dict(**report,pose=[12,0,-12,0],zoom=2,stageStarts=stages,durationMs=durations,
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
    write(args.folder/'film.json',dict(before=a,after=b))
    print('Matched',len(a['legacy']),'original scenes and',b['uniqueFrames'],'distinct night frames')
