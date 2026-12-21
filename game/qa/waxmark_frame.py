"""Verify the delivered desktop layout against Waxmark's layout and art captures."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from copy import deepcopy
import math
import json
import gzip

import waxmark_layout as layout
import waxmark_tour as tour

BASE=layout.ROOT.parent
ROOT=BASE/'fit'
WEB=Path(__file__).resolve().parents[1]/'work/full-game/PrismYard.Server/wwwroot'


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def upper_pixels(sample):
    # Count light samples at least two rows above the slit centre.
    raw=tour.buffer(sample)
    x,y,w,h=sample['bounds']
    counts=[]
    for poly,slot in zip(sample['wax'],sample['slits'],strict=True):
        count=0
        top=max(y,math.floor(min(v for u,v in poly)))
        left=max(x,math.floor(min(u for u,v in poly)))
        right=min(x+w,math.ceil(max(u for u,v in poly)))
        for v in range(top,min(y+h,slot['v']-2)):
            for u in range(left,right):
                if not tour.inside(poly,u+.5,v+.5,0):
                    continue
                offset=4*((v-y)*w+u-x)
                r,g,b=raw[offset:offset+3]
                if r>=158 and g>=145 and b>109:
                    count+=1
        counts.append(count)
    return counts


def check_tour(run,reference):
    tour.validate(run)
    assert run['revision']==reference['revision']
    frames={}
    for a,b in zip(run['wide'],reference['wide'],strict=True):
        assert a['surface']['fits']
        step=a['step']
        sample=a['samples']
        sha=sha256(tour.buffer(sample)).hexdigest()
        resized=run['width']==1120 and not a['surface']['expanded']
        if resized:
            assert a['surface']['height']<b['surface']['height']
            assert all(r['rgb'][0]>180 and r['rgb'][1]>170 and r['rgb'][2]>140 for r in sample['slits'])
        else:
            assert a['surface']==b['surface']
            assert sha==b['samples']['sha256']
        frames[step]=dict(height=a['surface']['height'],resized=resized,sha256=sha)
        if resized:
            frames[step]['upperPixels']=upper_pixels(sample)
            if a['camera']['zoom']:
                assert min(frames[step]['upperPixels'])>=2
                assert any(p['rgb'][1]>130 for p in sample['splice'])
    for key in ('visits','wide','survey','ferry'):
        def normalized(rows):
            out=deepcopy(rows)
            for row in out:
                if 'camera'in row:
                    row['camera']=tour.pose(row['camera'])
                for prop in ('sceneHeight','surface','samples'):
                    row.pop(prop,None)
            return out
        assert normalized(run[key])==normalized(reference[key]),key
    return dict(width=run['width'],visits=len(run['visits']),choices=16,survey=len(run['survey']),
                frames=frames,revision=run['revision'])


def check_layout(runs):
    trial=read(layout.ROOT/'report.json')['runs']['trial']
    for actual,expected in zip(runs,trial,strict=True):
        assert actual['stylesheet']==digest(WEB/'yard.css')
        row=deepcopy(actual)
        for step in row['rows']:
            if 'photo'in step:
                assert digest(ROOT/step['photo'])==step['sha256']
                step['photo']=step['photo'].replace('live-','trial-')
        assert row==expected
    return [r['screen']for r in runs]


def check(data):
    screens=check_layout(data['screens'])
    story=read(tour.ROOT/'tour.json')['builds']['after']
    result=[check_tour(r,ref)for r,ref in zip(data['story'],story,strict=True)]
    for actual,reference,expected in zip(data['live'],story,result,strict=True):
        assert check_tour(actual,reference)==expected
    return dict(screens=screens,story=result,ports=[5080,5081],css=digest(WEB/'yard.css'))


def seal(scratch):
    data=dict(screens=[read(scratch/f'measured-{w}.json') for w,h in layout.SIZES],
              story=read(scratch/'actual/records.json'),
              live=[read(scratch/f'again-{port}/final.json')for port in (5080,5081)])
    report=check(data)
    # Store each raw pixel rectangle just once after confirming the replay matches.
    raw={}
    for row in data['story']+data['live']:
        for frame in row['wide']:
            sample=frame['samples']
            key=sha256(tour.buffer(sample)).hexdigest()
            raw[key]=sample.pop('rgba')
            sample['key']=key
    data['pixels']=raw
    blob=gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0)
    (ROOT/'runs.json.gz').write_bytes(blob)
    report['archive']=sha256(blob).hexdigest()
    (ROOT/'verification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


def verify():
    report=read(ROOT/'verification.json')
    assert digest(ROOT/'runs.json.gz')==report.pop('archive')
    data=json.loads(gzip.decompress((ROOT/'runs.json.gz').read_bytes()))
    for row in data['story']+data['live']:
        for frame in row['wide']:
            sample=frame['samples']
            key=sample.pop('key')
            sample['rgba']=data['pixels'][key]
            assert sha256(tour.buffer(sample)).hexdigest()==key
    assert check(data)==report
    print('Verified five viewports, 35 states, 16 framing checks and both live ferry trips.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('verify','seal','capture'))
    parser.add_argument('--scratch',type=Path)
    parser.add_argument('--preview')
    parser.add_argument('--ship',default='http://127.0.0.1')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='capture':
        from playwright.sync_api import sync_playwright
        folder=args.scratch
        folder.mkdir(parents=True,exist_ok=True)
        with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
            for size in layout.SIZES:
                record=layout.run(browser,args.preview,ROOT,size,None)
                tour.write(folder/f'measured-{size[0]}.json',record)
        dest=folder/'actual'
        tour.write(dest/'records.json',tour.record(args.preview,dest,[False,True]))
        for port in (5080,5081):
            dest=folder/f'again-{port}'
            record,=tour.record(f'{args.ship}:{port}',dest,[port==5081])
            tour.write(dest/'final.json',record)
    else:
        if args.action=='seal':
            seal(args.scratch)
        verify()
