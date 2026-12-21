"""Replay the sailmakers’ passage and tug in Spindle Quay."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import shutil

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/bowline/story'
SIZES=(1120,320)
STAGES=('before','after')


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def write(file,value):
    file.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode())


def read(file):
    return json.loads(file.read_bytes())


def record(url,folder,widths=SIZES):
    from playwright.sync_api import sync_playwright
    from breakline_tour_check import check as rescue
    from tidemark_tour_check import check
    folder.mkdir(exist_ok=True,parents=True)
    results=[]
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for width in widths:
            row=check(browser,url,folder,width==320)
            print(width,len(row['visits']),'sail steps',flush=True)
            row['rescue']=rescue(browser,url,folder,width)
            results.append(row)
            write(folder/f'visit-{width}.json',row)
    return results


def story_images(row):
    names=[v['file'] for trip in (row,row['rescue']) for v in trip['visits'] if 'file' in v]
    assert len(set(names))==len(names)==26
    return names


def compare(a,b):
    import copy
    width=a['width']
    assert b['touchEmulation']==a['touchEmulation']==(width==320)
    assert not (a['errors'] or a['rescue']['errors'])
    assert len(a['visits'])==61 and len(a['rescue']['visits'])==42 and a['rescue']['edges']==20
    expected=copy.deepcopy(a)
    raised=0
    for v in expected['visits']:
        if v['step']=='load' and v['camera']['zoom']:
            assert v['camera']['crouch']
            v['camera']['crouch']=False
            raised+=1
    assert expected==b and raised==7
    walks=[v['walk'] for trip in (b,b['rescue']) for v in trip['visits'] if 'walk' in v]
    assert len(walks)==45 and min(w['clearance']for w in walks)>.45
    return dict(width=width,input='touch' if width==320 else 'keyboard',visits=61,walks=len(walks),
                rescue=42,edges=20,photos=len(story_images(b)),raised=raised,
                sameRoutes=True,restored=True)


def seal(folder):
    ROOT.mkdir(exist_ok=True,parents=True)
    builds={}
    photos={}
    for stage in STAGES:
        src=folder/('final' if stage=='after' else stage)
        builds[stage]=[]
        for w in SIZES:
            row=read(src/f'visit-{w}.json')
            builds[stage].append(row)
            for name in story_images(row):
                image=ROOT/(stage+'-'+name)
                shutil.copyfile(src/name,image)
                photos.setdefault(name,{})[stage]=digest(image)
    trial=ROOT/'trial-load-320.jpg'
    shutil.copyfile(folder/'after/load-320.jpg',trial)
    matches=[compare(a,b) for a,b in zip(*builds.values(),strict=True)]
    write(ROOT/'tour.json',dict(builds=builds,matches=matches,photos=photos,trial=digest(trial)))


def verify():
    data=read(ROOT/'tour.json')
    assert len(data['photos'])==52 and digest(ROOT/'trial-load-320.jpg')==data['trial']
    for i,w in enumerate(SIZES):
        a,b=[data['builds'][stage][i]for stage in STAGES]
        assert a['width']==w and compare(a,b)==data['matches'][i]
        for stage,row in zip(STAGES,(a,b)):
            for name in story_images(row):
                assert digest(ROOT/(stage+'-'+name))==data['photos'][name][stage]
    print('52 photo pairs, 61 sail visits, 42 tug visits and 45 short walks per input.')


def live(url,touch,folder):
    width=320 if touch else 1120
    record(url,folder,[width])
    actual=read(folder/f'visit-{width}.json')
    data=read(ROOT/'tour.json')
    i=SIZES.index(width)
    assert data['builds']['after'][i]==actual
    match=compare(data['builds']['before'][i],actual)
    assert match==data['matches'][i]
    return dict(match,sameAsPreview=True,browserErrors=[])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',help='Recording URL, seal or verify')
    parser.add_argument('folder',type=Path,nargs='?')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='verify':
        verify()
    elif args.action=='seal':
        seal(args.folder)
        verify()
    else:
        record(args.action,args.folder)
