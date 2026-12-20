"""Use the same eye height, pose, clock and magnification on both sides of the paint change."""
import argparse
import base64
import hashlib
import io
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

from bookcloth_views import FRAME, cameras
from frontline_render_check import OPEN, write
from glint_capture import LOAD

CLOUD = 'cloudbell-conservatory'
HARBOUR = 'saffron-tideworks'


def views():
    # x, z, look-at x, look-at z, zoom. All positions are outside the cabinet.
    for tag,x,z,tx,tz,zoom in [
        ('arch',14.5,3,8,3,1),('bend',8,3,0,0,1),('centre',0,0,8,3,1),
        ('outward',6,2.25,9.875,.875,1),('north',9.875,4.5,9.875,.875,2),
        ('east',13.2,.875,9.875,.875,2),('west',6.55,.875,9.875,.875,2),
        ('inward',12.19,3.02,8,3,1)]:
        yield CLOUD,tag,dict(pose=dict(x=x,z=z,yaw=math.atan2(tx-x,tz-z)),zoom=zoom)
    for key,tag,pose,_ in cameras():
        if key==HARBOUR:
            yield key,tag,pose


def capture(browser, url, out, era, sizes):
    folder=out/era
    folder.mkdir(parents=True,exist_ok=True)
    photos={}
    for width,height in sizes:
        page=browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        load=LOAD.replace('width:640px;height:360px',f'width:{width}px;height:{height}px')
        load=load.replace('view.art.skyline','view.art?.skyline')
        draw=FRAME.replace('width!==960',f'width!=={width}').replace('height!==540',f'height!=={height}')
        world=None
        for key,tag,pose in views():
            if key!=world:
                revision=page.evaluate(load,key)
                world=key
            for software in ([False,True] if width==960 else [False]):
                mode='canvas' if software else 'webgl'
                encoded,clearance=page.evaluate(draw,dict(**pose,software=software))
                data=base64.b64decode(encoded)
                name=f'{tag}-{mode}-{width}.png'
                (folder/name).write_bytes(data)
                photos[name]=dict(world=key,revision=revision,clearance=clearance,
                                  sha256=hashlib.sha256(data).hexdigest(),**pose)
        page.close()
        print(era,width,len(photos),flush=True)
    write(folder/'poses.json',photos)


def compare(out):
    photos={era:json.loads((out/era/'poses.json').read_bytes()) for era in ('before','after')}
    assert photos['before'].keys()==photos['after'].keys()
    differences={}
    for name,first in photos['before'].items():
        second=photos['after'][name]
        assert first['revision']!=second['revision'],name
        for field in ('pose','zoom','world','clearance'):
            assert first[field]==second[field],(name,field)
        rgb=[]
        for era,record in [('before',first),('after',second)]:
            data=(out/era/name).read_bytes()
            assert hashlib.sha256(data).hexdigest()==record['sha256']
            rgb.append(np.asarray(Image.open(io.BytesIO(data)).convert('RGB'),dtype=np.int16))
        diff=np.max(np.abs(rgb[1]-rgb[0]),axis=-1)
        y,x=np.nonzero(diff)
        bounds=[int(x.min()),int(y.min()),int(x.max())+1,int(y.max())+1] if len(y) else None
        differences[name]=dict(pixels=len(y),delta32=int((diff>=32).sum()),bounds=bounds)
    write(out/'compare.json',differences)
    print('Views with no colour changes:',[k for k,v in differences.items() if not v['pixels']])


def archive(out, destination):
    # Lossless WebP retains the inspected pixels. Keep the larger temporary
    # framebuffer exports outside the repository.
    destination.mkdir(exist_ok=True,parents=True)
    changes=json.loads((out/'compare.json').read_bytes())
    for era in ('before','after'):
        folder=destination/era
        folder.mkdir(exist_ok=True)
        poses={}
        for name,row in json.loads((out/era/'poses.json').read_bytes()).items():
            final=folder/Path(name).with_suffix('.webp')
            original=Image.open(out/era/name).convert('RGB')
            original.save(final,lossless=True,method=1)
            assert Image.open(final).convert('RGB').tobytes()==original.tobytes()
            row['framebufferPng']=row['sha256']
            row['sha256']=hashlib.sha256(final.read_bytes()).hexdigest()
            poses[final.name]=row
        write(folder/'poses.json',poses)
    write(destination/'compare.json',{Path(k).with_suffix('.webp').name:v for k,v in changes.items()})


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('url')
    cli.add_argument('out',type=Path)
    cli.add_argument('era',choices=('before','after'))
    cli.add_argument('--preview',action='store_true')
    cli.add_argument('--archive',type=Path)
    args=cli.parse_args()
    sizes=[(960,540)] if args.preview else [(960,540),(640,360),(360,204)]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as browser:
        capture(browser,args.url,args.out,args.era,sizes)
    if args.era=='after' and not args.preview:
        compare(args.out)
        if args.archive:
            archive(args.out,args.archive)
