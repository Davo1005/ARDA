"""Compare a bindery stitch on the existing field case in two private browser pages."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from urllib.request import urlopen

from PIL import Image, ImageChops

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/rivetmark'
OUT=ROOT/'ribbon'
WORLD='cinder-library'
ART='assets/worlds/cinder-library/bookmark.js'
ANCHOR='  schedule(p,-.739,1.339,.537,.918);'
SEAM="""
  // The binders folded the side of the ribbon back and sewed it in place.
  const ribbon=(u,v,d)=>[-.739+u*.918,1.339+v*.918,.537+d];
  const fold=(mat,d,pts)=>p.patch(mat,pts.map(([u,v])=>ribbon(u,v,d)));
  fold("clOchre",.010,[[.246,-.359],[.284,-.359],[.284,.361],[.246,.354]]);
  fold(wine,.011,[[.250,-.354],[.277,-.354],[.277,.355],[.250,.349]]);
  for(let i=0;i<9;i++){
    const v=i*.079-.327;
    fold(paper,.012,[[.256,v],[.268,v+.005],[.272,v+.043],[.260,v+.038]]);
  }
  fold(paper,.010,[[.346,-.312],[.355,-.334],[.355,.368],[.346,.362]]);
"""
MODES={'webgl':(800,450),'narrow':(360,204),'canvas':(640,360)}
KEEP={('webgl','case',2),('webgl','back',1),('narrow','stamp',1),('canvas','stamp',2),('webgl','centre',2),('webgl','step',2)}


def cameras():
    return dict(case=(-11.46,-15.9,0),back=(-11.46,-11.1,3.141592653589793),
                stamp=(-10.839,-16.337,.18940770554364536),
                centre=(-10.839,-16.337,-.012),step=(-10.839,-16.927,-.012),
                relay=(8.486,5.189,.959931))


def capture(url):
    from playwright.sync_api import sync_playwright
    from airwave_views import OPEN,LOAD_800,SNAP
    old=urlopen(url+'/'+ART,timeout=12).read()
    assert old.count(ANCHOR.encode())==1
    modified=old.replace(ANCHOR.encode(),(ANCHOR+SEAM).encode())
    version=json.loads((ROOT/'release.json').read_bytes())['worlds'][WORLD]
    built={}
    files={}
    OUT.mkdir(parents=True,exist_ok=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for stage in ('before','trial'):
            page=browser.new_page()
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            if stage=='trial':
                page.route('**/bookmark.js*',lambda r:r.fulfill(body=modified,content_type='text/javascript'))
            page.goto(url+'/health')
            page.evaluate(OPEN)
            assert page.evaluate(LOAD_800,WORLD)==version
            for mode,(w,h)in MODES.items():
                for name,(x,z,yaw)in cameras().items():
                    for zoom in (1,2):
                        key=f'{name}-{mode}-{zoom}'
                        actor=dict(x=x,y=0,z=z,yaw=yaw,crouching=False,id='reader')
                        raw=b64decode(page.evaluate(SNAP,dict(actor=actor,zoom=zoom,mode=mode,w=w,h=h)))
                        image=Image.open(BytesIO(raw)).convert('RGB')
                        if (mode,name,zoom) in KEEP:
                            path=OUT/(stage+'-'+key+'.webp')
                            image.save(path,lossless=True,method=3)
                            files[path.name]=sha256(path.read_bytes()).hexdigest()
                        if stage=='before':
                            built[key]=image
                        else:
                            built[key]=compare(built[key],image)
            page.close()
            assert not errors,errors
    report=dict(revision=version,source=sha256(old).hexdigest(),trial=sha256(modified).hexdigest(),
                samples=built,files=files)
    (OUT/'trial.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


def compare(a,b):
    diff=ImageChops.difference(a,b)
    r,g,b=diff.split()
    hist=ImageChops.lighter(ImageChops.lighter(r,g),b).histogram()
    return dict(pixels=sum(hist[1:]),strong=sum(hist[32:]),bounds=list(diff.getbbox()or []))


def verify():
    report=json.loads((OUT/'trial.json').read_bytes())
    release=json.loads((ROOT/'release.json').read_bytes())
    assert report['revision']==release['worlds'][WORLD]
    assert ART not in release['changedFiles']and report['source']!=report['trial']
    assert len(report['samples'])==36 and len(report['files'])==12
    for key,row in report['samples'].items():
        name,mode,zoom=key.split('-')
        assert name in cameras()and mode in MODES and zoom in ('1','2')
        if name=='relay' or (name=='stamp' and zoom=='2'):
            assert not row['pixels']
        else:
            assert row['strong']>0,key
        if (mode,name,int(zoom))in KEEP:
            pair=[]
            for tag in ('before','trial'):
                path=OUT/(tag+'-'+key+'.webp')
                assert sha256(path.read_bytes()).hexdigest()==report['files'][path.name]
                with Image.open(path)as im:
                    assert im.size==MODES[mode]
                    pair.append(im.convert('RGB'))
            assert compare(*pair)==row
    print('36 private ribbon comparisons and six photo pairs checked.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('verify','capture'))
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    options=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if options.action=='capture':
        capture(options.url.rstrip('/'))
    verify()
