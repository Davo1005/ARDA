"""Capture the short enamel upright and repeat the established Bluewire controls."""
import argparse
from math import atan2
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from bluewire_views import capture, pictures, write


def views():
    poses=pictures()
    x,z=6.72,-18.05
    poses['wall']=dict(x=x,y=0,z=z,yaw=atan2(6.55-x,-20.1-z),zoom=1)
    poses['tie']=dict(x=6.387,y=.55,z=-21.62,yaw=0,zoom=2)
    poses['end']=dict(x=6.55,y=.55,z=-22.09,yaw=0,zoom=2)
    return poses


def run(before,after,output):
    poses=views()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        one,a=capture(browser,before,output/'before',poses)
        two,b=capture(browser,after,output/'after',poses)
    different={k:[a['found'].get(k),b['found'].get(k)] for k in a['found'].keys()|b['found'].keys()
               if a['found'].get(k)!=b['found'].get(k)}
    print('New or revised meshes',different,flush=True)
    assert set(different)=={'fanlight-frame'}
    assert [v[0] for v in different['fanlight-frame']]==[580,592]
    assert a['faces']==298 and b['faces']==304 and a['bounds']==b['bounds']
    summary={}
    for mode in ('canvas','webgl'):
        for name,v in poses.items():
            filename=f'{name}-{mode}.webp'
            left,right=(Image.open(output/edition/filename).convert('RGB') for edition in ('before','after'))
            delta=ImageChops.difference(left,right)
            r1,g1,b1=delta.split()
            counts=ImageChops.lighter(ImageChops.lighter(r1,g1),b1).histogram()
            strong=sum(counts[32:])
            summary[filename]=dict(bounds=delta.getbbox(),contrast32=strong)
            print(name,mode,strong,delta.getbbox())
            if name in ('fan','signal','half-lit','porters'):
                assert delta.getbbox() is None,filename
            if name in ('tie','end','northbound','wall'):
                assert strong>10,filename
        assert two['files']['signal-'+mode+'.webp']!=two['files']['half-lit-'+mode+'.webp']
    write(output/'comparison.json',dict(poses=poses,editions=dict(before=one,after=two),crops=summary,
          changed=different,bounds=b['bounds'],faces=b['faces'],meshes=len(b['found'])))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    run(args.before,args.after,args.output)
