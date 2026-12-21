"""Replay both Glaze Circuit orders, walks, exits, screenshots and instant postcards."""
from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile
from seedrise_story import (check_row, collect, digest, MODES, pixels, read, record,
                            ROUTE, STAGES, WIDTHS, write)
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/claylight/story'
SCRATCH=Path('.local-check/claylight-final/gallery')


def compare(old,new):
    for row in (old,new):
        check_row(row,True)
    for key in ('mode','width','height','initial','zoomed','restored','reopened','ordinary'):
        assert old[key]==new[key]
    for a,b in zip(old['visits'],new['visits'],strict=True):
        x,y=a['screen'],b['screen']
        assert dict(a,screen=y)==b
        assert dict(x,pose=y['pose'],revision=y['revision'])==y
        assert dict(x['pose'],yaw=y['pose']['yaw'])==y['pose']
        assert abs(x['pose']['yaw']-y['pose']['yaw'])<1e-10
    for a,b in zip(old['paths'],new['paths'],strict=True):
        assert a['probe']==b['probe']
    for a,b in zip(old['cards'],new['cards'],strict=True):
        assert a['file']==b['file'] and a['frame']==b['frame']
        assert a['sha256']==b['sha256'],a['file']
    assert old['photos'].keys()==new['photos'].keys()
    return dict(width=new['width'],mode=new['mode'],visits=len(ROUTE),returns=3,restored=True,
                postcards=len(new['cards']),immediate=2,joined=ROUTE.count('repair'),
                walks=len(new['paths']),photos=len(new['photos'])+len(new['cards']))


def archive(source=None):
    path=ROOT/'tour.json'
    if source:
        ROOT.mkdir(parents=True,exist_ok=True)
        builds={stage:[read(source/stage/f'{mode}-{width}.json') for mode in MODES for width in WIDTHS]
                for stage in STAGES}
    else:
        builds=read(path)['builds']
    photos,matches={},[]
    sector=read(ROOT.parent/'atlas.json')['sectors']['seoul']
    for stage,rows in builds.items():
        assert len(rows)==4 and all(r['revision']==sector[stage] for r in rows)
        for row in rows:
            images={**row['photos'],**{card['file']:card['sha256'] for card in row['cards']}}
            for name,sha in images.items():
                target=ROOT/(stage+'-'+name)
                if source:
                    copyfile(source/stage/name,target)
                assert digest(target)==sha
                photos.setdefault(name,{})[stage]=sha
    for a,b in zip(builds['before'],builds['after'],strict=True):
        matches.append(compare(a,b))
        for card in a['cards']:
            name=card['file']
            assert pixels([ROOT/(stage+'-'+name) for stage in STAGES],card['frame'])['changed']==0
    # Full JPEG screens include the animated lobby behind the dialog and
    # focus highlights. Compare the scene interior as well as the exact PNGs.
    from PIL import Image, ImageChops
    for row in builds['after']:
        for name in row['photos']:
            im1,im2=(Image.open(ROOT/(stage+'-'+name)) for stage in STAGES)
            assert im1.size==im2.size
            step=name.split('-')[-1].split('.')[0]
            visit=next(v for v in row['visits'] if v['step']==step)
            x,y,w,h=visit['screen']['frame']
            area=(int(x+18),int(y+18),int(x+w-18),int(y+h-18))
            assert area[0]<area[2] and area[1]<area[3]
            assert not ImageChops.difference(im1,im2).crop(area).getbbox(),name
    assert len(photos)==40
    report=dict(builds=builds,matches=matches,photos=photos)
    if source:
        write(path,report)
    assert read(path)==report
    print(sum(m['visits'] for m in matches),'paired stops,',len(photos),'photo pairs including 32 identical PNGs')


def live(url,touch,folder):
    folder=Path(folder)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        row=collect(browser,url.rstrip('/'),touch,'webgl',folder)
    write(folder/'tour.json',row)
    builds=read(ROOT/'tour.json')['builds']
    index=0 if touch else 1
    assert row['revision']==builds['after'][index]['revision']
    match=compare(builds['before'][index],row)
    return dict(match,input='touch' if touch else 'keyboard',revision=row['revision'],browserErrors=row['errors'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=(*STAGES,'seal','verify','live'))
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--url')
    args=parser.parse_args()
    url=args.url or ('http://127.0.0.1:7298' if args.action=='after' else 'http://127.0.0.1:5081')
    if args.action in STAGES:
        record(url,args.folder/args.action)
    elif args.action=='live':
        for touch in (True,False):
            print(live(url,touch,args.folder/('touch' if touch else 'keyboard')))
    else:
        archive(args.folder if args.action=='seal' else None)
