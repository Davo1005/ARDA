"""Inspect the market windbreak and the unchanged quay at the same cameras."""
from argparse import ArgumentParser
from math import atan2, isclose
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from tideguard_views import capture, cameras, write

MARKET='quay-tide-guards'


def run(before,after,output):
    poses=cameras()
    for name in ('east','street','market','back'):
        p=poses[name]
        # Centre the print. Lower the uphill inspection lens to show both rims.
        y=.03 if name=='back' else p['y']
        poses[name+'-detail']=dict(p,zoom=2,y=y,yaw=atan2(-15-p['x'],-7.86-p['z']))
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        one,a=capture(browser,before,output/'before',poses)
        two,b=capture(browser,after,output/'after',poses)
    assert one['mapRevision']!=two['mapRevision']
    assert a['found'].keys()==b['found'].keys()
    assert [k for k,v in a['found'].items() if b['found'][k]!=v]==[MARKET]
    assert a['found'][MARKET][0]==b['found'][MARKET][0]
    assert a['parts']['quay-tide-gauge']==b['parts']['quay-tide-gauge']
    first,second=(v['parts'][MARKET] for v in (a,b))
    assert first['faces']==second['faces'] and first['palette']==second['palette']
    cuts=[]
    for v,w in zip(first['vertices'],second['vertices'],strict=True):
        if v==w:
            continue
        x,y,z=v
        assert x==w[0] and z==w[2] and -15.801<x<-14.199 and -7.921<z<-7.799
        change=1000*(y-w[1])
        assert any(isclose(change,mm,abs_tol=.000001) for mm in (0,27.5,55)),change
        cuts.append(round(change,2))
    assert max(cuts)==55
    crops={}
    for name in one['files']:
        first,second=(Image.open(output/f/name).convert('RGB') for f in ('before','after'))
        delta=ImageChops.difference(first,second)
        r,g,blue=delta.split()
        hist=ImageChops.lighter(r,ImageChops.lighter(g,blue)).histogram()
        crops[name]=dict(bounds=delta.getbbox(),pixels=sum(hist[1:]),contrast32=sum(hist[32:]))
        if hist[0]!=960*540:
            print(name,crops[name]['contrast32'],crops[name]['bounds'])
    write(output/'comparison.json',dict(poses=poses,editions=dict(before=one,after=two),crops=crops,
          unchanged=len(a['found'])-1,guard=[a['found'][MARKET],b['found'][MARKET]],
          verticalChangeMm={str(k):cuts.count(k) for k in sorted(set(cuts))}))
    for key in ('port','quay','low','beacon','lantern','stern','west'):
        for mode in ('webgl','canvas'):
            assert not crops[f'{key}-{mode}.webp']['pixels'],key
    for key in ('street','east','market','back'):
        for mode in ('webgl','canvas'):
            assert crops[f'{key}-{mode}.webp']['contrast32']>5,key


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    run(args.before,args.after,args.output)
