"""Compare actual Explore framebuffers along the Tideglass water delivery."""
from argparse import ArgumentParser
import base64
import json
from pathlib import Path

import hashlib
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright,expect
from ferryman_tour_check import OBSERVE,STOPS

OBSERVE_FRAMES = OBSERVE.replace("window.arena = this.layout;", """window.arena = this.layout;
    const t=p.flaskTravel;
    if(Number.isFinite(t)){
        const stage=document.querySelector("#inspect-ferry").dataset.stage;
        const take=(stage==="load"&&t===0)?"ready":(stage==="safe"&&t===1)?"safe":
                   (stage==="tow"&&t>0.45&&t<0.8)?"sail":(stage==="tow"&&t===1)?"arrived":null;
        if(take&&!window.stills[take]){
            window.stills[take]={progress:t,pose:window.visit,width:this.canvas.width,height:this.canvas.height,
                image:this.canvas.toDataURL("image/png")};
        }
    }""")


def capture(browser,url,out,width):
    small = width==320
    page=browser.new_page(viewport={'width':width,'height':568 if small else 790},is_mobile=small,has_touch=small)
    page.set_default_timeout(12000)
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.goto(url.rstrip('/')+'/?world=tideglass-works',wait_until='domcontentloaded')
    def press(selector):
        button=page.locator('#'+selector)
        if small:
            button.tap()
        else:
            button.press('Enter')
    press('arda-intro-skip')
    page.evaluate("window.stills={}")
    page.evaluate(OBSERVE_FRAMES)
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key','tideglass-works',timeout=18000)
    press('inspect-lobby')
    page.wait_for_function("window.arena?.world==='tideglass-works' && window.visit?.zoom===false")
    for label,stop in [('Send water','pump'),('Find loop','cord'),('Read gauge','wheel'),
                       ('Track rope','clamp'),('Tow line','gate'),('Three drops','ready'),
                       ('Send pair','sail'),('Check seals','safe')]:
        expect(page.locator('#inspect-story')).to_have_text(label)
        press('inspect-story')
        expect(page.locator('#inspect-ferry')).to_have_attribute('data-stage',STOPS[stop][-1])
        if stop in ('ready','sail','safe'):
            page.wait_for_function("s=>!!window.stills[s]",arg=stop)
        if stop=='sail':
            page.wait_for_function("!!window.stills.arrived")
    frames=page.evaluate("window.stills")
    assert not errors,errors
    for name,row in frames.items():
        file=f'{width}-{name}.png'
        (out/file).write_bytes(base64.b64decode(row.pop('image').split(',')[1]))
        row['file']=file
    page.close()
    return frames


def run(url,out):
    out.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as browser:
        for width in (1120,320):
            frames=capture(browser,url,out,width)
            print(width,frames,flush=True)
            (out/f'{width}.json').write_text(json.dumps(frames,indent=2))



def measure(out):
    result={}
    for width in (1120,320):
        frames=json.loads((out/f'{width}.json').read_text())
        images={}
        for name in ('ready','sail','arrived','safe'):
            row=frames[name]
            assert row['pose']==frames['ready']['pose']
            path=out/row['file']
            with Image.open(path) as png:
                images[name]=png.convert('RGB')
            assert images[name].size==(row['width'],row['height'])
            row['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
        assert frames['ready']['progress']==0 and .45<frames['sail']['progress']<.8
        assert frames['safe']['progress']==frames['arrived']['progress']==1
        diffs={}
        for a,b in [('ready','sail'),('sail','safe'),('ready','safe'),('arrived','safe')]:
            change=ImageChops.difference(images[a],images[b])
            box=change.getbbox()
            assert bool(box)==(a!='arrived')
            rgb=change.split()
            maximum=ImageChops.lighter(ImageChops.lighter(rgb[0],rgb[1]),rgb[2])
            count=sum(maximum.histogram()[1:])
            diffs[a+'-'+b]=dict(pixels=count,box=list(box) if box else None)
        result[str(width)]=dict(frames=frames,differences=diffs)
    return result


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('capture','seal','verify'))
    p.add_argument('out',type=Path)
    p.add_argument('--url')
    args=p.parse_args()
    if not __debug__:
        p.error('Enable assertions')
    if args.action=='capture':
        if not args.url:
            p.error('Provide the URL of the publication')
        run(args.url,args.out)
    if args.action=='verify':
        assert json.loads((args.out/'comparison.json').read_text())==measure(args.out)
        print('Verified desktop and touch Explore frames.')
    else:
        (args.out/'comparison.json').write_bytes((json.dumps(measure(args.out),indent=2)+'\n').encode())
