"""Pack and check the Wayfinder cover-view comparisons."""
import argparse
import gzip
import json
from collections import defaultdict
from pathlib import Path
from shutil import copyfile

from wayfinder_cover import ROOT, SCRATCH, SECTORS, STAGES, HEIGHT, STEPS, DIRECTIONS, MODES, slug, digest, write
from wayfinder_cover_panels import PLATFORMS, loop
from waystitch_story import read

KEYS=tuple(slug(v['name']) for v in SECTORS.values())
SHELTERS=tuple(f'{d}-{w}-{s}' for d in DIRECTIONS for w in HEIGHT for s in STEPS)
SIGNS=tuple(slug(SECTORS[k]['name']) for k in PLATFORMS)


def match(a,b,zoom=None):
    x,y=a['pose'],b['pose']
    assert dict(x,yaw=y['yaw'],zoom=x['zoom'] if zoom is None else zoom)==y and abs(x['yaw']-y['yaw'])<1e-10,(x,y)
    assert a['clue']==b['clue']


def fits(row,touch=True):
    assert not any(row['overflow']) and not row['scroll'] and row['centre'] and row['canvas'],row
    assert row['hint'] and (not row['clue'] or row['readable']),row
    assert not any(row[k] for k in ('missed','clipped','overlap','cut','keyboard')),row
    if touch:
        assert not row['small'],row


def tour(data,after):
    rows=data['rows']
    assert len(data['cards'])==4
    for tag in SHELTERS:
        d,width,step=tag.split('-')
        r=rows[tag]
        assert r['renderer']==data['mode'] and r['size']==[int(width),HEIGHT[int(width)]]
        assert r['journal']==('all' if step.startswith('open') else None)
        assert r['readable'] and r['clue'] and not r['clipped']
        assert {'inspect-pace','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','inspect-postcard','inspect-magnify'}<=set(r['controls'])
        match(rows['forward-320-one'],r,step.lower().endswith('two'))
        if after:
            fits(r)
    for d in DIRECTIONS:
        a,b=rows[d+'-crossing'],rows[d+'-returned']
        match(a,b)
        assert a['controls']==b['controls'] and a['frame']==b['frame']
        if after:
            fits(a)
            fits(b)
        match(rows[d+'-320-one'],rows[d+'-reset'])
        match(rows[d+'-320-two'],rows[d+'-upright'])
        if d+'-sign' in rows:
            match(rows[d+'-sign'],rows[d+'-panel'])
            if after:fits(rows[d+'-sign'])
    match(rows['start'],rows['end'])


def panel(data,touch,after):
    rows=data['rows']
    for d in DIRECTIONS:
        match(rows[d+'-origin'],rows[d+'-back'])
        sequence=[r for k,r in rows.items() if k.startswith(d+'-panel-')]
        assert len(sequence)>1 and sequence[0]['clue']!=sequence[-1]['clue']
        match(rows[d+'-relay'],sequence[-1])
    if data['world']=='harbor':
        match(rows['first-water'],rows['second-water'])
        match(rows['water-detail'],rows['water-restored'])
        for suffix in ('first','second'):
            match(rows['forward-origin'],rows[suffix+'-restored'])
    if after:
        for name,row in rows.items():
            if name not in ('entrance','exit'):
                fits(row,touch)
    match(rows['entrance'],rows['exit'])


def metrics(rows):
    return dict(count=len(rows),hints=sum(r['hint'] for r in rows),centres=sum(r['centre'] for r in rows),
                missed=sum(bool(r['missed']) for r in rows),small=sum(bool(r['small']) for r in rows),
                overlaps=sum(bool(r['overlap']) for r in rows) if all('overlap' in r for r in rows) else None,
                overflow=sum(any(r['overflow']) for r in rows),maxScroll=max(r['overflow'][1] for r in rows),
                minHeight=min(r['frame'][1] for r in rows),maxHeight=max(r['frame'][1] for r in rows))


def sources():
    for mode in MODES:
        for key in KEYS:
            yield mode,key
        for group in ('loop','keys'):
            for key in SIGNS if mode=='webgl' else ('breakwater',):
                yield group+'/'+mode,key


def check(data,out):
    photos={}
    scores={}
    for stage in STAGES:
        groups=defaultdict(list)
        cards=0
        for group,key in sources():
            raw=data[stage][group][key]
            assert key==slug(SECTORS[raw['world']]['name'])
            rows=raw['rows']
            if group in MODES:
                tour(raw,stage=='after')
                for label in SHELTERS:
                    d,w,s=label.split('-')
                    groups['shelter'].append(rows[label])
                    groups[w+('-journal' if s.startswith('open') else '-closed')].append(rows[label])
                if group=='webgl':
                    image=out/(stage+'-'+key+'.jpg')
                    photos.setdefault(key,{})[stage]=digest(image)
                    assert photos[key][stage]==rows['forward-568-one']['photo']
            else:
                panel(raw,group.startswith('loop'),stage=='after')
                if group=='loop/webgl':
                    groups['entranceAfterExit'].append(rows['exit'])
                for k,r in rows.items():
                    if '-panel-' in k:groups[group].append(r)
            for label,card in raw['cards'].items():
                row=rows[label]
                assert card['exactFrame'] and card['frame']==row['frame']
                assert card['world']==raw['world'] and row['clue'].startswith(card['caption']+' · ')
                cards+=1
        assert cards==196 and len(groups['shelter'])==1920
        scores[stage]={k:metrics(rows) for k,rows in groups.items()}
        scores[stage]['exports']=cards
    for group,key in sources():
        a,b=(data[s][group][key] for s in STAGES)
        assert a['revision']==b['revision'] and a['rows'].keys()==b['rows'].keys()
        for k,x in a['rows'].items():
            y=b['rows'][k]
            match(x,y)
            for field in ['controls','journal','platform','reverse','size','renderer','returnLabel','help']:
                assert x[field]==y[field],(group,key,k,field,x[field],y[field])
            if group.startswith('keys') or k=='exit':
                assert x['frame']==y['frame']
            if k=='exit':
                assert x['overflow']==y['overflow'] and x['missed']==y['missed']
    return dict(scores=scores,photos=photos,observations=digest(out/'observations.json.gz'))


def archive(scratch,out):
    out.mkdir(exist_ok=True,parents=True)
    data={s:defaultdict(dict) for s in STAGES}
    for stage in STAGES:
        for group,key in sources():
            folder=scratch/stage/group
            raw=data[stage][group][key]=read(folder/(key+'.json'))
            for card in raw['cards'].values():
                assert digest(folder/card['file'])==card['sha256']
            if group=='webgl':
                copyfile(folder/(key+'.jpg'),out/(stage+'-'+key+'.jpg'))
    record=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()
    (out/'observations.json.gz').write_bytes(gzip.compress(record,mtime=0))
    write(out/'report.json',check(data,out))


def verify(out=ROOT):
    data=json.loads(gzip.decompress((out/'observations.json.gz').read_bytes()))
    report=check(data,out)
    assert report==read(out/'report.json')
    for stage,counts in report['scores'].items():
        print(stage,counts['shelter'],counts['exports'],'pixel-matched exports')
    return report


def live(url,folder,mode='webgl',touch=True):
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        result=loop(browser,url,folder,'harbor',mode,touch)
    panel(result,touch,True)
    return result['cards']['water-detail']


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('archive','verify'),nargs='?',default='verify')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--out',type=Path,default=ROOT)
    args=parser.parse_args()
    if args.action=='archive':
        archive(args.folder,args.out)
    verify(args.out)
