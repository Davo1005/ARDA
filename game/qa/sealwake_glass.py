"""Measure the middle seal on the actual camera before and after Check seals."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from pathlib import Path
import json

from PIL import Image
from playwright.sync_api import expect, sync_playwright
from ferryman_tour_check import OBSERVE, STOPS

ARCHIVE=Path(__file__).resolve().parents[1]/'verification/arda-worlds/sealwake'
PROBE=Path(__file__).with_suffix('.js').read_text(encoding='utf8')
SIZES=((320,568),(1120,790),(1920,1200))
HOOK=OBSERVE.replace('window.arena =',"""
    window.sealView=this;
    window.sealChecked=!!p.checkedSeal;
    window.progress=p.flaskTravel;
    window.redraw=(checkedSeal,software)=>{
      const gpu=this.depot;
      if(software)this.depot=null;
      try{draw.call(this,{...p,checkedSeal},...args)}
      finally{this.depot=gpu}
    };
    window.arena =""")


def capture(browser,url,out,stage,w,h):
    touch=w==320
    page=browser.new_page(viewport=dict(width=w,height=h),is_mobile=touch,has_touch=touch)
    page.set_default_timeout(18000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url.rstrip('/')+'/?world=tideglass-works',wait_until='domcontentloaded')
    def press(name):
        button=page.locator('#'+name)
        expect(button).to_be_in_viewport()
        if touch:
            button.tap()
        else:
            button.press('Enter')

    def choose(label,stop):
        expect(page.locator('#inspect-story')).to_have_text(label)
        press('inspect-story')
        expect(page.locator('#inspect-ferry')).to_have_attribute('data-stage',STOPS[stop][-1])
        page.wait_for_function('flag=>window.sealChecked===flag',arg=stage=='after' and stop=='safe')

    press('arda-intro-skip')
    page.evaluate(HOOK)
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key','tideglass-works')
    press('inspect-lobby')
    page.wait_for_function("window.arena?.world==='tideglass-works' && window.visit?.zoom===false")
    revision=page.evaluate('arena.mapRevision')
    for label,stop in [('Send water','pump'),('Find loop','cord'),('Read gauge','wheel'),
                       ('Track rope','clamp'),('Tow line','gate'),('Three drops','ready')]:
        choose(label,stop)
    frames=[]
    for zoom in (2,1):
        if zoom==1:
            page.emulate_media(reduced_motion='reduce')
            choose('Replay','ready')
            press('inspect-magnify')
        page.wait_for_function('z=>progress===0 && visit.zoom===z',arg=zoom==2)
        choose('Send pair','sail')
        if zoom==2:
            page.wait_for_function('progress>0 && progress<1')
        else:
            assert page.evaluate('progress===1')
        page.wait_for_function('progress===1')
        assert not page.evaluate('sealChecked')
        dock=page.evaluate('sealView.canvas.toDataURL()')
        choose('Check seals','safe')
        page.wait_for_function("window.progress===1 && !!sealView.depot?.gl")
        page.evaluate('document.fonts.ready.then(()=>true)')
        page.wait_for_timeout(300)
        shot=page.evaluate('sealView.canvas.toDataURL()')
        raw=b64decode(shot.split(',')[1])
        filename=f'{stage}-{w}-{zoom}.png'
        (out/filename).write_bytes(raw)
        web=page.evaluate(PROBE,False)
        soft=page.evaluate(PROBE,True)
        assert web['pose']['zoom']==(zoom==2)
        with page.expect_download() as saved:
            press('inspect-postcard')
        with Image.open(saved.value.path()) as card, Image.open(out/filename) as photo:
            assert card.width==photo.width and card.height>photo.height
            pixels=photo.convert('RGBA').tobytes()
            assert card.convert('RGBA').tobytes()[:len(pixels)]==pixels
            postcard=sha256(pixels).hexdigest()
        frames.append(dict(zoom=zoom,reduced=zoom==1,webgl=web,canvas=soft,file=filename,
            sha256=sha256(raw).hexdigest(),postcard=postcard,docked=sha256(b64decode(dock.split(',')[1])).hexdigest()))
        print(stage,w,zoom,web['pixels'],soft['pixels'],web['outside'],soft['outside'],flush=True)
    press('inspect-frontline')
    page.wait_for_function('!sealChecked&&!Number.isFinite(progress)')
    assert not errors,errors
    page.close()
    return dict(width=w,height=h,version=revision,frames=frames,returned=True)


def verify(summary,out):
    for size,old,new in zip(SIZES,summary['before'],summary['after'],strict=True):
        assert (old['width'],old['height'])==(new['width'],new['height'])==size
        assert old['version']!=new['version'] and old['returned'] and new['returned']
        for z,a,b in zip((2,1),old['frames'],new['frames'],strict=True):
            for f in (a,b):
                assert f['zoom']==z and f['reduced']==(z==1)
                assert f['sha256']==sha256((out/f['file']).read_bytes()).hexdigest()
                assert f['postcard']==f['webgl']['shot']
            assert a['docked']==b['docked']
            for engine in ('webgl','canvas'):
                x,y=a[engine],b[engine]
                assert all(x[k]==y[k] for k in ('width','height','base','trip','pose'))
                assert x['faces']==x['pixels']==x['drift']==0
                assert y['faces']==2 and y['pixels']>=y['strong']>0
                assert not (y['drift'] or y['outside'])
                if engine=='webgl':
                    assert x['shot']==x['base'] and y['shot']==y['pair']
            if z==2 and size[0] in (320,1120):
                base=ARCHIVE.parent/'tuglight'
                assert a['sha256']==sha256((base/f'ferry/{size[0]}-safe.png').read_bytes()).hexdigest()
                assert b['sha256']==sha256((base/f'seal/{size[0]}.png').read_bytes()).hexdigest()
    print('Both zooms, all six docked comparisons, both renderers and twelve postcards passed.')


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=('capture','verify'))
    ap.add_argument('--before')
    ap.add_argument('--after')
    ap.add_argument('--out',type=Path,default=ARCHIVE/'glass')
    args=ap.parse_args()
    path=args.out/'comparison.json'
    if args.action=='capture':
        args.out.mkdir(parents=True,exist_ok=True)
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            batches=dict(chrome=browser.version)
            for stage,url in [('before',args.before),('after',args.after)]:
                batches[stage]=[capture(browser,url,args.out,stage,w,h) for w,h in SIZES]
                path.write_bytes((json.dumps(batches,indent=2)+'\n').encode())
    verify(json.loads(path.read_bytes()),args.out)
