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
    revision = page.evaluate(load.replace('view.art.skyline','view.art?.skyline'), 'salt-archive')

    def render(stage, slot=None, t=0, still=False):
        survey = dict(stage=stage, slot=slot, elapsed=t, still=still) if stage else None
        data = base64.b64decode(page.evaluate(RENDER, survey))
        return Image.open(io.BytesIO(data)).convert('RGB')

    report = dict(revision=revision, files={}, legacy={})

    def save(name, im):
        path = out / (name+'.webp')
        im.save(path, lossless=True, method=3)
        with Image.open(path) as saved:
            assert digest(saved.convert('RGB')) == digest(im)
        report['files'][path.name] = hashlib.sha256(path.read_bytes()).hexdigest()

    for name, stage, slot in [('room',None,None),('map','map',None),('left','wrong',0),
                              ('middle','wrong',1),('well','water',2)]:
        im = render(stage,slot,still=True)
        report['legacy'][name] = digest(im)
        if name in ('room','well'):
            save(edition+'-'+name,im)
    for t in (0, 760, 1680, 2400, 3520):
        report['legacy'][str(t)] = digest(render('water',2,t))
    if edition == 'before':
        page.close()
        return report

    report['geometry'] = page.evaluate("""()=>{
        const canvas={}, player={}, counts=[];
        const render=active=>view.scene.viewFaces(null,null,{canvas,player,active});
        const normal=[JSON.stringify(render(true)),JSON.stringify(render(false))];
        for(const [stage,slot,ticks] of [['packets',null,1],['sealed',0,11],['sealed',2,11],
                                         ['wheel',1,1],['harvest',1,121]]){
            for(let i=0;i<ticks;i++){
                player.survey={stage,slot,elapsed:40*i,still:false};
                const faces=render(false);
                if(!faces.length || faces.some(f=>f.points.some(p=>!p.every(Number.isFinite))))
                    throw Error('Invalid face '+stage+i);
                counts.push(faces.length);
            }
            if(JSON.stringify(render(true))!==normal[0])throw Error('Active match contains relief');
            delete player.survey;
            if(JSON.stringify(render(false))!==normal[1])throw Error('Sheet still visible on exit');
        }
        return {tested:counts.length,min:Math.min(...counts),max:Math.max(...counts)};
    }""")
    for name,stage,slot in [('packets','packets',None),('pear','sealed',0),
                            ('plum','sealed',2),('wheel','wheel',1)]:
        im = render(stage,slot,still=True)
        assert digest(im)==digest(render(stage,slot,800))
        save(name,im)
    frames = [render('harvest',1,40*i) for i in range(121)]
    hashes = [digest(frame) for frame in frames]
    assert len(set(hashes)) >= 110
    assert hashes[0]==digest(render('wheel',1))
    assert hashes[-1]==digest(render('harvest',1,0,True))==digest(render('harvest',1,9900))
    save('first-water',frames[27])
    save('canopy',frames[72])
    save('harvest',frames[-1])
    page.close()
    path = out/'orchard.webp'
    frames[0].save(path,save_all=True,append_images=frames[1:],duration=[900]+[40]*119+[2100],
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
    report.update(zoom=2,pose=[6.6,0,19.25,0],sampleMs=40,sampledRgb=hashes,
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
    print('Matched',len(a['legacy']),'original scenes and',b['uniqueFrames'],'distinct orchard frames')
