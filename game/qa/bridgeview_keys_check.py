"""Compare desktop releases, pack the raw observations and verify offline."""
import argparse
from collections import defaultdict
import gzip
import json
import math
from pathlib import Path
from shutil import copyfile

from bridgeview_keys import ROOT, SCRATCH, STAGES, MODES, SECTORS, SIZES, capture, slug, digest, write
from waystitch_story import read
from seedrise_jar import FILTERS

KEYS=tuple(slug(s['name']) for s in SECTORS.values())
DIRECTIONS=('forward','reverse')
CROSSING=tuple(f'{d}-{w}-{i}' for d in DIRECTIONS for w in SIZES for i in ('one','two','openOne','openTwo'))
EXTRA=tuple(f'{k}-{w}{journal}' for k in ('approach','relay','outpost') for w in SIZES for journal in ('','-journal'))
FIELDS=('controls','clue','help','reverse','journal','renderer','focus','platform')


def match(x,y,zoom=None):
    a,b=x['pose'],y['pose']
    assert dict(a,yaw=b['yaw'],zoom=a['zoom'] if zoom is None else zoom)==b and abs(a['yaw']-b['yaw'])<1e-10,(a,b)


def valid(row,after,reading=True,expanded=False):
    assert not row['keyboard'] and not row['clipped'],row
    if after:
        assert not row['cut'] and not row['missed'] and not row['scroll'],row
        assert row['canvas'] and not any(row['overflow']),row
        assert row['hint']!=expanded and row['readable']==reading,row
    assert 'WASD' in row['help'] and 'Shift' in row['help'] and 'J to jump' in row['help']


def route(raw,after):
    rows=raw['rows']
    for k,r in rows.items():
        valid(r,after,k not in ('start','end'))
        assert r['renderer']==raw['renderer']
    for label in CROSSING:
        direction,width,step=label.split('-')
        r=rows[label]
        assert r['reverse']==('Other side' if direction=='forward' else 'First side')
        assert r['journal']==('all' if step.startswith('open') else None)
        assert r['clue']==rows[direction+'-1120-one']['clue'] and r['readable']
        match(rows[direction+'-1120-one'],r,step.lower().endswith('two'))
        assert set(('inspect-reverse','inspect-frontline','inspect-cover','inspect-district','inspect-magnify',
                    'journal-toggle','inspect-close','inspect-postcard'))<=set(r['controls'])
    for d in DIRECTIONS:
        for state,scale in [('closed','one'),('return','two')]:
            original=rows[f'{d}-1120-{scale}']
            restored=rows[d+'-'+state]
            match(original,restored)
            assert original['clue']==restored['clue'] and original['frame']==restored['frame']
            assert original['controls']==restored['controls']
        assert (d+'-sign' in rows)==bool(rows[d+'-cover']['platform'])
    if raw['world']=='harbor':
        assert rows['forward-sign']['clue'].startswith('Water run')
    a,b=rows['forward-1120-one'],rows['reverse-1120-one']
    assert math.cos(a['pose']['yaw']-b['pose']['yaw'])<-.99 and a['clue']!=b['clue']
    match(rows['start'],rows['end'])


def keys(data,after):
    for k,r in data.items():
        if k in ('motion','postcard'):
            continue
        valid(r,after,k not in ('expanded','filter-walks','filter-landmarks'),k=='expanded')
    for option in FILTERS:
        assert data['filter-'+option]['journal']==option
    for k in ('failed','failedOpen'):
        assert data[k]['statusVisible'] and 'Could not save' in data[k]['postcardStatus']
    assert not data['saved']['postcardStatus'] and data['postcard']['exactFrame']
    assert data['postcard']['caption']=='Raised crossing'
    match(data['initial'],data['zoom'],True)
    match(data['zoom'],data['restored'])
    motion=data['motion']
    assert motion['crouch'] and motion['air']>0 and motion['sprint'] and motion['north']['yaw']==0
    assert motion['stepped']['yaw']!=motion['turned']['yaw']


def stats(items):
    assert items
    return dict(observations=len(items),hint=sum(x['hint'] for x in items),canvas=sum(x['canvas'] for x in items),
                scroll=sum(any(x['overflow']) for x in items),maxScroll=max(x['overflow'][1] for x in items),
                minFrame=min(x['frame'][1] for x in items),maxFrame=max(x['frame'][1] for x in items),
                missed=sum(len(x['missed']) for x in items))


def compare(data,archive):
    scores={}
    landmarks={}
    photos={}
    for stage in STAGES:
        corrected=stage=='after'
        groups=defaultdict(list)
        for renderer in MODES:
            keys(data[stage]['keys'][renderer],corrected)
            for key in KEYS:
                raw=data[stage][renderer][key]
                assert slug(raw['name'])==key and raw['renderer']==renderer
                route(raw,corrected)
                rows=raw['rows']
                if renderer=='webgl':
                    shot=rows['reverse-1120-one']
                    assert digest(archive/(stage+'-'+key+'.jpg'))==shot['photo']
                    photos.setdefault(key,{})[stage]=shot['photo']
                    landmarks.setdefault(key,{})[stage]=dict(frame=shot['frame'],overflow=shot['overflow'],
                                                             hintEdge=shot['hintEdge'],clue=shot['clue'])
                for label in CROSSING:
                    row=rows[label]
                    groups['crossing'].append(row)
                    groups[label.split('-')[1]+('-open' if row['journal'] else '-closed')].append(row)
                for direction in DIRECTIONS:
                    back=rows[direction+'-return']
                    groups['returned'].append(back)
                    if direction+'-sign' in rows:
                        groups['platformReturn'].append(back)
        for key in KEYS:
            rows=data[stage]['adjacent'][key]
            match(rows['cross-1120'],rows['back-1120'])
            for k in EXTRA:
                valid(rows[k],corrected)
                groups['adjacent'].append(rows[k])
                groups[k.split('-')[0]].append(rows[k])
        scores[stage]={key:stats(items) for key,items in groups.items()}
        assert len(groups['crossing'])==1152 and len(groups['platformReturn'])==40 and len(groups['adjacent'])==432
    for renderer in (*MODES,'adjacent'):
        for key in KEYS:
            a,b=(data[stage][renderer][key] for stage in STAGES)
            if renderer!='adjacent':
                assert a['revision']==b['revision']
                a,b=a['rows'],b['rows']
            assert a.keys()==b.keys()
            for k,r in a.items():
                match(r,b[k])
                assert all(r[field]==b[k][field] for field in FIELDS),(renderer,key,k)
    return dict(scores=scores,photos=photos,reverse=landmarks,observations=digest(archive/'observations.json.gz'))


def seal(scratch,out):
    out.mkdir(parents=True,exist_ok=True)
    data={}
    for stage in STAGES:
        folder=scratch/stage
        data[stage]={m:{key:read(folder/m/(key+'.json')) for key in KEYS} for m in (*MODES,'adjacent')}
        data[stage]['keys']={m:read(folder/'adjacent'/(m+'-keys.json')) for m in MODES}
        for key in KEYS:
            copyfile(folder/'webgl'/(key+'.jpg'),out/(stage+'-'+key+'.jpg'))
    packed=gzip.compress(json.dumps(data,separators=(',',':'),ensure_ascii=False).encode(),mtime=0)
    (out/'observations.json.gz').write_bytes(packed)
    write(out/'report.json',compare(data,out))


def verify(out=ROOT):
    data=json.loads(gzip.decompress((out/'observations.json.gz').read_bytes()))
    report=compare(data,out)
    assert read(out/'report.json')==report
    for stage,scores in report['scores'].items():
        print(stage,scores['crossing'],scores['adjacent'])
    return report


def live(url,folder,mode='webgl'):
    """Play Breakwater on an installed build with the desktop keyboard layout."""
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        raw=capture(browser,url,folder,'harbor',mode)
    route(raw,True)
    return stats([raw['rows'][k] for k in CROSSING])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',nargs='?',choices=('archive','verify'),default='verify')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--out',type=Path,default=ROOT)
    args=parser.parse_args()
    if args.command=='archive':
        seal(args.folder,args.out)
    verify(args.out)
