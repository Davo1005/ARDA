"""Pack and verify the entrance signs, route choices, rotations and camera returns."""
import argparse
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path
from shutil import copyfile

from PIL import Image

from gatefold_story import LAYOUTS, ROOT, SCRATCH, SECTORS, STAGES, digest, slug, trip, write
from gatefold_story_rotate import CASES, SIZES
from wayfinder_cover_check import match, fits, metrics
from waystitch_story import read

KEYS=tuple(slug(v['name']) for v in SECTORS.values())
ROTATE=tuple(slug(SECTORS[w]['name']) for w in CASES)
DIRECTIONS=('forward','reverse')
NEW_ORIGINS={'rime-ferry':(6.5,-4,3.13),'frostwheel':(-8.15,-15.3,.56)}


def stop(row,touch):
    fits(row,touch)
    if touch:
        assert {'inspect-pace','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'}<=set(row['controls'])
    assert {'inspect-postcard','inspect-magnify','inspect-close','inspect-expand'}<=set(row['controls'])


def route(data,layout,after):
    rows=data['rows']
    mode,touch=LAYOUTS[layout]
    name=SECTORS[data['world']]['name']
    entry=rows['entry']
    branches=entry['branches']
    assert 'story' in branches and all(branches.values())
    assert entry['title'].startswith('Explore ') and entry['size']==([568,320] if touch else [1120,720])
    if data['world']=='opal-viaduct':
        assert branches==dict(story='Find the kite',thread='Fly signal',hall='Light span')
    assert rows['saved']['pose']==dict(entry['pose'],zoom=True,yaw=0)
    match(entry,rows['journal'])
    match(entry,rows['closed'])
    match(rows['saved'],rows['normal'],False)
    if touch:
        match(entry,rows['portrait'])
        for step in ('upright','large','rotated'):
            match(rows['saved'],rows[step])
    for branch in branches:
        a,b=rows[branch],rows[branch+'Next']
        assert a['clue']!=b['clue'] and a['branches']['story']
        assert all(x['clue'] and x['readable'] and not x['entrance'] for x in (a,b))
    assert rows['forward']['pose']!=rows['reverse']['pose']
    for d in DIRECTIONS:
        assert rows[d]['readable'] and rows[d]['clue'] and not rows[d]['entrance']
        if after:
            stop(rows[d],touch)
    for label in (*branches,*DIRECTIONS):
        back=rows[label+'Back']
        match(rows['saved'],back)
        assert back['entrance'] and back['controls']==entry['controls']
        if after:
            assert back['frame']==entry['frame']
    for key,row in rows.items():
        assert row['renderer']==mode
        if not row['entrance']:
            continue
        assert row['journal']==('all' if key=='journal' else None)
        if key!='journal':
            assert row['branches']==branches
        if after:
            stop(row,touch)
            if not touch or (row['size'][0]>=560 and key!='journal'):
                assert row['sign'] and row['brief'][0]==name and row['brief'][1],(key,row)
    return list(branches)


def rotation(data,after):
    rows=data['rows']
    for w,h in SIZES:
        for state in ('closed','open'):
            row=rows[state+str(w)]
            assert row['entrance'] and row['size']==[w,h] and row['renderer']=='canvas'
            assert row['journal']==('all' if state=='open' else None)
            match(rows['ordinary'],row)
            if after:
                stop(row,True)
                assert row['frameSafe'] and row['hintSafe'] and not row['cutout'],row
                if state=='closed' and w>h:
                    assert row['sign']
    for step in ('full','enlarged','back'):
        match(rows['ordinary'],rows[step],step!='full')
        assert rows[step]['centre'] and 'inspect-expand' in rows[step]['controls']
        if after:
            assert not rows[step]['small'] and 'inspect-postcard' in rows[step]['controls']
            assert not any(rows[step][k] for k in ('cut','missed','overlap','clipped','keyboard'))
    assert rows['full']['frame'][0]>rows['ordinary']['frame'][0]
    if after:
        for step in ('ordinary','back'):
            stop(rows[step],True)


def sources():
    for layout in LAYOUTS:
        for key in KEYS:
            yield layout,key
    for key in ROTATE:
        yield 'rotate',key


def stats(rows):
    result=metrics(rows)
    result.update(signs=sum(r['sign'] for r in rows),
                  targetCuts=sum(bool(r['cut']) for r in rows),
                  unsafe=sum(bool(r.get('cutout')) for r in rows))
    return result


def check(data,out):
    photos={}
    scores={}
    for side in STAGES:
        groups=defaultdict(list)
        starts=defaultdict(Counter)
        for layout,key in sources():
            raw=data[side][layout][key]
            assert key==slug(SECTORS[raw['world']]['name'])
            rows=raw['rows']
            if layout=='rotate':
                rotation(raw,side=='after')
                groups['safe'].extend(x for x in rows.values() if 'cutout' in x)
                groups['expanded'].extend(rows[k] for k in ('full','enlarged'))
                continue
            choices=route(raw,layout,side=='after')
            starts[layout].update(choices)
            if layout=='desktop':
                path=out/(side+'-'+key+'.jpg')
                photos.setdefault(key,{})[side]=digest(path)
                assert photos[key][side]==rows['entry']['photo']
                with Image.open(path) as photo:
                    assert photo.size==(1120,720) and photo.format=='JPEG'
                    photo.verify()
            for step in ('entry','journal','story','storyNext'):
                groups[layout+'-'+step].append(rows[step])
            groups[layout+'-returns'].extend(rows[name+'Back'] for name in (*choices,*DIRECTIONS))
            groups[layout+'-storyStops'].extend(rows[c+s] for c in choices for s in ('','Next'))
            groups[layout+'-entrances'].extend(x for x in rows.values() if x['entrance'])
        assert all(x==dict(story=24,thread=10,hall=1) for x in starts.values())
        assert len({x['brief'][1] for x in groups['desktop-entry']})==24
        assert all(len(groups[layout+'-returns'])==83 for layout in LAYOUTS)
        scores[side]={k:stats(v) for k,v in groups.items()}
    for layout,key in sources():
        a,b=(data[side][layout][key] for side in STAGES)
        assert a['revision']==b['revision'] and a['rows'].keys()==b['rows'].keys()
        sign=data['before']['desktop'][key]['rows']['entry']['brief']
        for step,x in a['rows'].items():
            y=b['rows'][step]
            if key in NEW_ORIGINS and x['entrance']:
                px,pz,yaw=NEW_ORIGINS[key]
                assert y['pose']==dict(x['pose'],x=px,z=pz,yaw=yaw if x['pose']['yaw'] else 0)
            else:
                match(x,y)
            if y['sign']:
                assert y['brief']==sign
            for field in ('clue','journal','entrance','size','renderer','reverse','title','branches','controls','help'):
                assert x[field]==y[field],(layout,key,step,field,x[field],y[field])
            if not x['entrance'] or layout=='desktop':
                assert x['frame']==y['frame'],(layout,key,step,x['frame'],y['frame'])
            if not x['entrance']:
                for field in ('overflow','hint','missed','cut','small'):
                    assert x[field]==y[field],(layout,key,step,field)
    return dict(scores=scores,photos=photos,observations=digest(out/'observations.json.gz'))


def archive(scratch,out):
    out.mkdir(exist_ok=True,parents=True)
    data={side:defaultdict(dict) for side in STAGES}
    for side in STAGES:
        for layout,key in sources():
            folder=scratch/side/layout
            data[side][layout][key]=read(folder/(key+'.json'))
            if layout=='desktop':
                copyfile(folder/(key+'.jpg'),out/(side+'-'+key+'.jpg'))
    record=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()
    (out/'observations.json.gz').write_bytes(gzip.compress(record,mtime=0))
    write(out/'report.json',check(data,out))


def verify(out=ROOT):
    data=json.loads(gzip.decompress((out/'observations.json.gz').read_bytes()))
    report=check(data,out)
    assert report==read(out/'report.json')
    for side,counts in report['scores'].items():
        print(side,counts['touch-entry'],counts['safe'])
    return report


def live(url,folder,layout='touch'):
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        result=trip(browser,url,folder,'opal-viaduct',layout)
    route(result,layout,True)
    entry=result['rows']['entry']
    return dict(revision=result['revision'],layout=layout,branches=entry['branches'],frame=entry['frame'],
                sign=entry['brief'],returns=5)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('archive','verify'),nargs='?',default='verify')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--out',type=Path,default=ROOT)
    args=parser.parse_args()
    if args.action=='archive':
        archive(args.folder,args.out)
    verify(args.out)
