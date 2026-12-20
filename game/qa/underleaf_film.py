"""Record the actual Explore scene and compare the retained survey in two builds."""
import argparse
import base64
import hashlib
import io
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from glint_capture import LOAD
from wellmark_film import RENDER


def digest(im):
    return hashlib.sha256(im.tobytes()).hexdigest()


def record(browser, url, out, edition):
    page = browser.new_page()
    page.goto(url.rstrip('/') + '/health')
    page.evaluate(OPEN)
    load = LOAD.replace('width:640px;height:360px','width:960px;height:540px')
    revision = page.evaluate(load.replace('view.art.skyline','view.art?.skyline'), 'rain-gardens')

    def render(stage, count=0, elapsed=0, still=False, order=(2,0,4), error=None):
        content = dict(stage=stage,count=count,error=error,elapsed=elapsed,still=still,order=order)
        js = RENDER.replace('x:6.6,y:0,z:19.25,yaw:0,survey',
            'x:-5.5,y:0,z:15.2,yaw:Math.PI,underleaf:survey').replace('player,[],0,4500','player,[],Math.PI,4500')
        if stage=='pocket':
            js=js.replace('y:0,z:15.2','y:-.778,z:15.2')
        data = base64.b64decode(page.evaluate(js,content if stage in ('lock','open') else None))
        return Image.open(io.BytesIO(data)).convert('RGB')

    report = dict(revision=revision, files={}, legacy={})

    def save(name, im):
        path = out / (name+'.webp')
        im.save(path, lossless=True, method=3)
        with Image.open(path) as saved:
            assert digest(saved.convert('RGB')) == digest(im)
        report['files'][path.name] = hashlib.sha256(path.read_bytes()).hexdigest()

    for tag in ['rack','pocket']:
        shot=render(tag)
        report['legacy'][tag]=digest(shot)
        save(edition+'-'+tag,shot)
    if edition=='before':
        page.close()
        return report
    report['poses']=page.evaluate("""()=>{
        const canvas={},player={};
        const render=active=>view.scene.viewFaces(null,null,{canvas,player,active});
        const normal=JSON.stringify(render(true));
        let checks=0;
        for(let a=0;a<5;a++)for(let b=0;b<5;b++)for(let c=0;c<5;c++){
            if(new Set([a,b,c]).size!==3)continue;
            const order=[a,b,c];
            for(const [stage,count] of [['lock',0],['lock',1],['lock',2],['open',3]]){
                player.underleaf={stage,count,error:null,elapsed:0,order,still:true};
                const faces=render(false);
                if(!faces.length||faces.some(f=>f.points.some(p=>!p.every(Number.isFinite))))
                    throw Error('Nonfinite projection');
                if(JSON.stringify(render(true))!==normal)throw Error('Live game changed');
                checks++;
            }
        }
        return checks;
    }""")
    assert report['poses']==240
    for stage, count in [('lock',0),('lock',1),('lock',2)]:
        save(stage+str(count),render(stage,count))
    save('wrong',render('lock',error=1))
    save('other',render('open',3,still=True,order=(4,2,0)))
    frames=[render('open',3,i*40) for i in range(116)]
    hashes=[digest(im) for im in frames]
    assert hashes[-1]==digest(render('open',3,still=True))==digest(render('open',3,9000))
    assert len(set(hashes))>=105,len(set(hashes))
    for name,index in [('shutters',11),('buds',43),('landing',84),('bed',115)]:
        save(name,frames[index])
    page.close()
    path = out/'underleaf.webp'
    frames[0].save(path,save_all=True,append_images=frames[1:],duration=[900]+[40]*114+[2100],
                   loop=0,lossless=True,method=3)
    with Image.open(path) as film:
        actual = []
        for i in range(film.n_frames):
            film.seek(i)
            actual.append(digest(film.convert('RGB')))
    def distinct(values):
        return [item for i,item in enumerate(values) if not i or values[i-1]!=item]
    assert distinct(actual)==distinct(hashes)
    report['files'][path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    report.update(zoom=2,pose=[-5.5,0,15.2,3.141592653589793],keys=[3,1,5],sampleMs=40,sampledRgb=hashes,
                  uniqueFrames=len(set(hashes)),decodedFrames=len(actual),stillMatches=True)
    return report


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('old')
    cli.add_argument('new')
    cli.add_argument('folder',type=Path)
    args = cli.parse_args()
    args.folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as browser:
        a = record(browser,args.old,args.folder,'before')
        b = record(browser,args.new,args.folder,'after')
    assert a['legacy']==b['legacy'] and a['revision']!=b['revision']
    write(args.folder/'film.json',dict(before=a,after=b))
    print('Matched',len(a['legacy']),'original scenes and',b['uniqueFrames'],'distinct underleaf frames')
