"""Private trial of the central flask after Check seals, limited to two browser responses."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from pathlib import Path
import json

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from tuglight_ferry import OBSERVE_FRAMES, STOPS, expect

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/tuglight'
# Preserve the die, net, wax and float. Follow the 0.83 scale of the passage.
PAINT="""  if(player.checkedSeal && progress===1 && camera.z>-72){
    const seal=(color,offset,pts)=>face(color,...pts.map(([u,v])=>[
      1.32+.83*.58*u,.83*(1.088+.58*v),-71+.83*(-1.287+offset)]));
    seal(wax,0,[[0,.83],[.51,.125],[.49,-.222],[.29,-.474],[0,-.56],
      [-.29,-.474],[-.49,-.222],[-.51,.125]]);
    seal(cream,.003,[[.13,-.42],[.33,-.198],[.34,.10],[.195,-.154]]);
  }
"""
CLIENT='view={...view,flaskTravel:detail.ferry==="load" ? 0 : travel};'
STUDY={'client.js':(CLIENT,CLIENT.replace('flaskTravel:', 'checkedSeal:detail.ferry==="safe",flaskTravel:')),
       'assets/worlds/tideglass-works/water-run.js':('  return faces;',PAINT+'  return faces;')}


def amend(route,key,hashes):
    response=route.fetch()
    script=response.text()
    a,b=STUDY[key]
    assert response.ok and script.count(a)==1
    hashes[key]=sha256(response.body()).hexdigest()
    route.fulfill(response=response,body=script.replace(a,b))


def capture(browser,url,width,out):
    mobile=width==320
    page=browser.new_page(viewport={'width':width,'height':568 if mobile else 790},
                          is_mobile=mobile,has_touch=mobile,device_scale_factor=1)
    hashes,errors={},[]
    for file in STUDY:
        page.route('**/'+file+'*',lambda route,request,name=file:amend(route,name,hashes))
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(url.rstrip('/')+'/?world=tideglass-works',wait_until='domcontentloaded')
    def press(name):
        button=page.locator('#'+name)
        if mobile:
            button.tap()
        else:
            button.press('Enter')
    press('arda-intro-skip')
    page.evaluate('window.stills={}')
    page.evaluate(OBSERVE_FRAMES.replace('progress:t,','progress:t,checked:!!p.checkedSeal,'))
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key','tideglass-works')
    press('inspect-lobby')
    page.wait_for_function("window.arena?.world==='tideglass-works' && window.visit?.zoom===false")
    for label,stop in [('Send water','pump'),('Find loop','cord'),('Read gauge','wheel'),
                       ('Track rope','clamp'),('Tow line','gate'),('Three drops','ready'),
                       ('Send pair','sail'),('Check seals','safe')]:
        expect(page.locator('#inspect-story')).to_have_text(label)
        press('inspect-story')
        expect(page.locator('#inspect-ferry')).to_have_attribute('data-stage',STOPS[stop][-1])
        if stop in ('ready','sail','safe'):
            page.wait_for_function("s=>!!window.stills[s]",arg='arrived' if stop=='sail' else stop)
    assert set(hashes)==set(STUDY) and not errors
    frames=page.evaluate('window.stills')
    page.close()
    for name,f in frames.items():
        raw=b64decode(f.pop('image').split(',')[1])
        f['sha256']=sha256(raw).hexdigest()
        if name=='safe':
            (out/f'{width}.png').write_bytes(raw)
    return dict(sources=hashes,frames=frames)


def check(width,trial,out):
    ref=json.loads((ROOT/'ferry/comparison.json').read_bytes())[width]['frames']
    fresh=trial['frames']
    assert set(fresh)==set(ref)
    for key,r in fresh.items():
        assert r['checked']==(key=='safe')
        assert r['pose']==ref[key]['pose']
        if key in ('ready','arrived'):
            assert r['sha256']==ref[key]['sha256']
    path=out/f'{width}.png'
    assert sha256(path.read_bytes()).hexdigest()==fresh['safe']['sha256']
    with Image.open(ROOT/'ferry'/ref['safe']['file']) as before,Image.open(path) as after:
        assert before.size==after.size
        diff=ImageChops.difference(before.convert('RGB'),after.convert('RGB'))
        r,g,b=diff.split()
        hist=ImageChops.lighter(r,ImageChops.lighter(g,b)).histogram()
        assert sum(hist[64:])>0
        return dict(box=list(diff.getbbox()),pixels=sum(hist[1:]),strong=sum(hist[64:]))


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    ap.add_argument('--out',type=Path,default=ROOT/'seal')
    a=ap.parse_args()
    path=a.out/'study.json'
    if a.url:
        a.out.mkdir(parents=True,exist_ok=True)
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            data={str(w):capture(browser,a.url,w,a.out) for w in (1120,320)}
        for w,r in data.items():
            r['delta']=check(w,r,a.out)
        path.write_bytes((json.dumps(data,indent=2)+'\n').encode())
    for w,r in json.loads(path.read_bytes()).items():
        assert r['delta']==check(w,r,a.out)
        print(w,r['delta'])
