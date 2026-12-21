"""Compare the two public routes to the Dyer's Cut jar and its touch journal."""
import argparse
import gzip
import json
from pathlib import Path
from shutil import copyfile

import goldrim_story as tour
from presswell_jar import digest, read, write

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/claylight/jar'
SCRATCH=Path('.local-check/claylight-jar')
STAGES=('before','after')


def story(browser,url,folder,tag,engine,width):
    key=engine,width
    photos=tour.PHOTOS[key]
    tour.PHOTOS[key]=('before-walk','match-1-expanded-wide') if width==320 else ()
    try:
        return tour.run(browser,url,folder,tag,engine,width)
    finally:
        tour.PHOTOS[key]=photos


def record_story(url,folder,tag):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for engine,width in tour.MATRIX:
            row=story(browser,url,folder,tag,engine,width)
            tour.check(row)
            write(folder/f'{tag}-{engine}-{width}.json',row)
            print(tag,engine,width,len(row['frames']),flush=True)


def compare_story(a,b):
    for row in (a,b):
        tour.check(row)
    assert a['frames'].keys()==b['frames'].keys()
    for key in ('geometry','origin','reopened','engine','width'):
        assert a[key]==b[key]
    assert all(a[k]['sha256']==b[k]['sha256'] for k in ('card','extra'))
    touch=b['width']==320
    changes={'inspect-postcard':0,'journal-filter':0}
    for key,frame in b['frames'].items():
        old=a['frames'][key]
        assert all(v==old[k]for k,v in frame.items() if k!='buttons')
        assert not frame['overflow'] and frame['projection']['bottomPx']>=1
        if old['buttons']!=frame['buttons']:
            assert touch and key.endswith('-expanded-wide')
            assert old['buttons']['inspect-postcard'][1]==38
            assert frame['buttons']['inspect-postcard'][1]==44
            assert all(old['buttons'][k]==v for k,v in frame['buttons'].items() if k!='inspect-postcard')
        prior=a['layout'][key]['controls']
        controls=b['layout'][key]['controls']
        assert prior.keys()==controls.keys()
        for name,box in controls.items():
            assert box[-1],(key,name)
            if touch and name!='inspect-hint':
                assert min(box[2:4])>=44
            if prior[name]!=box:
                assert touch and name in changes
                changes[name]+=1
    if touch:
        assert changes['inspect-postcard']==4
        old,new=[r['layout']['before-walk']['controls']['journal-filter']for r in (a,b)]
        assert old[-2:]==[39,False] and new[-2:]==[44,True]
    else:
        assert a['layout']==b['layout']
    return dict(mode=b['engine'],width=b['width'],visits=len(b['frames']),changes=changes,
                restored=True,filters=6,walks=1,downloads=3,identicalCards=2)


def archive(folder=None):
    path=ROOT/'records.json.gz'
    if folder:
        ROOT.mkdir(parents=True,exist_ok=True)
        builds={}
        for stage in STAGES:
            stories=[read(folder/f'{stage}-{engine}-{width}.json')for engine,width in tour.MATRIX]
            builds[stage]=dict(stories=stories,narrow=read(folder/f'{stage}-narrow.json'))
        path.write_bytes(gzip.compress(json.dumps(builds,separators=(',',':')).encode(),mtime=0))
        return builds
    assert digest(path)==read(ROOT/'tour.json')['records']
    return json.loads(gzip.decompress(path.read_bytes()))


def verify(folder=None):
    import claylight_jar_narrow as narrow
    builds=archive(folder)
    matches=[compare_story(a,b)for a,b in zip(*(builds[t]['stories'] for t in STAGES),strict=True)]
    assert sum(m['visits'] for m in matches)==146
    measured=narrow.compare(*(builds[t]['narrow'] for t in STAGES))
    assert measured['pairs']==384 and measured['recovered']==224
    photos={}
    revisions={}
    for tag,build in builds.items():
        filenames={}
        revisions[tag]=build['stories'][0]['revision']
        for row in build['stories']:
            assert row['revision']==revisions[tag] and row['geometry']==build['narrow']['geometry']
            filenames.update(row['photos'])
            prefix=f"{tag}-{row['engine']}-{row['width']}-"
            for suffix,field in [('jar','card'),('jar-2','extra')]:
                filenames[prefix+suffix+'.png']=row[field]['sha256']
        for key in narrow.PHOTOS:
            filenames[f'{tag}-{key}.jpg']=build['narrow']['rows'][key]['photo']
        for filename,sha in filenames.items():
            if folder:
                copyfile(folder/filename,ROOT/filename)
            assert filename.startswith(tag+'-') and digest(ROOT/filename)==sha,filename
            photos.setdefault(filename.removeprefix(tag+'-'),{})[tag]=sha
    assert len(photos)==17 and all(list(v)==list(STAGES)for v in photos.values())
    summary=dict(revisions=revisions,matches=matches,narrow=measured,photos=photos,records=digest(ROOT/'records.json.gz'))
    if folder:
        write(ROOT/'tour.json',summary)
    assert read(ROOT/'tour.json')==summary
    print('146 story pairs and 17 image pairs verified.',measured)


def live(url,touch,folder):
    from playwright.sync_api import sync_playwright
    import claylight_jar_narrow as narrow
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    data=archive()
    width=320 if touch else 1120
    index=tour.MATRIX.index(('webgl',width))
    measured={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        row=story(browser,url.rstrip('/'),folder,'live','webgl',width)
        write(folder/'tour.json',row)
        expected=data['after']['stories'][index]
        assert row['frames']==expected['frames'] and row['revision']==expected['revision']
        checked=compare_story(data['before']['stories'][index],row)
        if touch:
            sweep=narrow.capture(browser,url,folder,'live',(400,))
            measured=narrow.compare(data['before']['narrow'],sweep,(400,))
            for key,view in sweep['rows'].items():
                assert all(data['after']['narrow']['rows'][key][k]==v for k,v in view.items() if k!='photo')
    return dict(**checked,input='touch' if touch else 'keyboard',revision=row['revision'],
                browserErrors=row['errors'],narrow=measured)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=(*STAGES,'seal','verify','live'))
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    args=parser.parse_args()
    url=args.url or ('http://127.0.0.1:7298' if args.action=='after' else 'http://127.0.0.1:5081')
    if args.action in STAGES:
        import claylight_jar_narrow as narrow
        record_story(url.rstrip('/'),args.folder,args.action)
        narrow.record(url.rstrip('/'),args.folder,args.action)
    elif args.action=='live':
        for touch in (True,False):
            print(live(url,touch,args.folder/('touch' if touch else 'keyboard')))
    else:
        verify(args.folder if args.action=='seal' else None)
