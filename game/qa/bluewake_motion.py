"""Verify both published builds and save lossless details at native sample size."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

from PIL import Image
from playwright.sync_api import sync_playwright

from bluewake_trial import capture, compare, paths, measure

# One constant window for all positions, directions, methods and builds.
BOX=(100,68,260,164)


def export(path,frames):
    x,y,w,h=BOX
    w-=x
    h-=y
    grid=Image.new('RGB',(8*w,8*h))
    for i,image in enumerate(frames):
        grid.paste(image.crop(BOX),(i%8*w,i//8*h))
    grid.save(path,lossless=True,method=2)
    assert grid.tobytes()==Image.open(path).convert('RGB').tobytes()
    return sha256(path.read_bytes()).hexdigest()


def render(before,after,out):
    def source(url):
        return urlopen(url.rstrip('/')+'/assets/worlds/lisbon/fanlight.js').read()
    trials=json.loads((out/'trial.json').read_bytes())
    assert trials['cameras']==paths
    assert sha256(source(before)).hexdigest()==trials['original']
    assert sha256(source(after)).hexdigest()==trials['variants']['12']['source']
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        left,a=capture(browser,before,292)
        right,b=capture(browser,after,298)
    assert left==trials['revision'] and right!=left
    data=compare(a,b)
    assert data==trials['variants']['12']['paths']
    files={}
    for k,series in data.items():
        assert series['minimum']>=5
        for v,w in zip(a[k],b[k],strict=True):
            report=measure(v,w)
            assert report['pixels']==measure(v.crop(BOX),w.crop(BOX))['pixels'],(k,report)
        for name,photos in [('before',a[k]),('after',b[k])]:
            file=out/(k+'-'+name+'.webp')
            files[file.name]=export(file,photos)
    result=dict(before=left,after=right,crop=BOX,files=files,
                counts={k:v['counts'] for k,v in data.items()})
    code='const motion = '+json.dumps(result,separators=(',',':'))+';\n'
    (out/'frames.js').write_bytes(code.encode())


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('before')
    ap.add_argument('after')
    ap.add_argument('output',type=Path)
    args=ap.parse_args()
    render(args.before,args.after,args.output)
