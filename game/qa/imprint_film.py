"""Record the Ink Junction hand press and compare original world cameras."""
import argparse
import base64
import hashlib
import io
import math
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
from skiff_film import OPEN, LOAD, RENDER, write
from sunplume_film import digest

BENCH = dict(x=4.35,y=0,z=12.25,yaw=-math.pi/2)
VIEWS = dict(bench=BENCH, mark=dict(BENCH,y=-.36),
             south=dict(x=-.25,y=-.26,z=9.35,yaw=math.atan2(-.523,2.5375)),
             north=dict(x=-.25,y=-.26,z=15.15,yaw=math.atan2(-.523,-2.5375)),
             tower=dict(x=3,y=0,z=17.65,yaw=0),
             lane=dict(x=-2.75,y=0,z=-23.75,yaw=-.25))
CHECK = """player=>{
  const draw=active=>view.scene.viewFaces(player,1.33,{player,active,now:4500,yaw:player.yaw,players:[]});
  if(draw(false)||draw(true))throw Error('Decorated outside story');
  const counts=[];
  for(const [stage,end] of [['choose',0],['mint',720],['red',720],['ready',0],['print',4200],['proof',0]]){
    for(let t=0;t<=end;t+=20){
      player.imprint={stage,elapsed:t,still:false};
      if(draw(true))throw Error('Press visible in active match');
      const faces=draw(false);
      if(!faces?.length||faces.some(f=>f.points.length<3||
            f.points.some(p=>p.length!==3||!p.every(Number.isFinite))))throw Error('Bad press geometry');
      counts.push(faces.length);
    }
  }
  return {poses:counts.length,min:Math.min(...counts),max:Math.max(...counts),
          duration:view.scene.imprintDuration};
}"""


def record(browser,url,out,edition):
    page=browser.new_page()
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    rev=page.evaluate(LOAD.replace('width:640px;height:360px','width:960px;height:540px')
                      .replace('view.art.skyline','view.art?.skyline'),'melbourne')
    report=dict(revision=rev,files={},legacy={})
    js=RENDER.replace('x:12,y:0,z:-12,yaw:0,skiff','...skiff').replace(
        'player,[],0,4500','player,[],player.yaw,4500').replace('Missing skiff render','Bad print frame')

    def render(stage=None,elapsed=0,still=False,pose=BENCH):
        camera=dict(pose)
        if stage:
            camera['imprint']=dict(stage=stage,elapsed=elapsed,still=still)
        encoded=page.evaluate(js,camera)
        return Image.open(io.BytesIO(base64.b64decode(encoded))).convert('RGB')

    def save(name,frame):
        path=out/(name+'.webp')
        frame.save(path,lossless=True,method=2)
        assert digest(frame)==digest(Image.open(path).convert('RGB'))
        report['files'][path.name]=hashlib.sha256(path.read_bytes()).hexdigest()

    for name,pose in VIEWS.items():
        shot=render(pose=pose)
        report['legacy'][name]=digest(shot)
        save(edition+'-'+name,shot)
    if edition=='before':
        page.close()
        return report
    report['geometry']=page.evaluate(CHECK,BENCH)
    assert report['geometry']['duration']==4200
    for name in ('mint','red','choose','ready','proof'):
        shot=render(name,4600)
        assert digest(shot)==digest(render(name,0,True)),name
        save(name,shot)
    frames=[render('ready')]
    durations=[580]
    for tick in range(0,4200,40):
        shot=render('print',tick)
        moment={760:'press',1320:'left',2000:'roller',2760:'release',3360:'lift',3880:'glint'}.get(tick)
        if moment:
            save(moment,shot)
        frames.append(shot)
        durations.append(40)
    final=render('print',4200)
    assert digest(final)==digest(render('proof'))==digest(render('print',0,True))
    frames.append(final)
    durations.append(2150)
    assert digest(render())==report['legacy']['bench']
    page.close()
    path=out/'imprint.webp'
    frames[0].save(path,save_all=True,append_images=frames[1:],lossless=True,
                   method=2,duration=durations,loop=0)
    report['files'][path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    hashes=[digest(im) for im in frames]
    with Image.open(path) as film:
        actual=[]
        for i in range(film.n_frames):
            film.seek(i)
            actual.append(digest(film.convert('RGB')))
    def distinct(v):
        return [s for i,s in enumerate(v) if i==0 or v[i-1]!=s]
    assert distinct(actual)==distinct(hashes) and len(set(hashes))>=92
    return dict(**report,pose=BENCH,zoom=2,durationMs=durations,sampledRgb=hashes,
                decodedFrames=len(actual),uniqueFrames=len(set(hashes)),stillMatches=True)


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
    print('Matched',len(a['legacy']),'original scenes and',b['uniqueFrames'],'distinct print frames')
