"""Replay Free the case, Deliver case and the return voyage in Saffron Tideworks."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import shutil

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/ripcord/story'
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
    from homewake_tour import run,beacon
    from tideprint_tour_check import check
    folder.mkdir(exist_ok=True,parents=True)
    results=[]
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for width in widths:
            row=check(browser,url,folder,width==320)
            print(width,len(row['visits']),'case stops',flush=True)
            row['boat']=run(browser,url,folder,width,night=beacon)
            results.append(row)
            write(folder/f'visit-{width}.json',row)
    return results

CASE=('clinic locker badge tracker badge cases hold cases winch vane latch vane winch cases winch vane latch clinic '
      'clinic locker badge cases winch vane latch vane winch cases winch vane latch clinic clinic tracker locker').split()
BOAT=('cargo wrong loaded caught clear clinic switches wrong-code answer alarm return').split()


def story_images(row):
    width=row['width']
    files={p['step']:p['file'] for p in row['visits'] if 'file' in p}
    assert set(files)==set(CASE)
    assert len(row['boat']['photos'])==len(BOAT)
    for name in BOAT:
        file=f'webgl-{width}-still-{name}.jpg'
        assert file in row['boat']['photos']
        files['dock' if name=='clinic' else name]=file
    return {f'{stage}-{width}.jpg':file for stage,file in files.items()}


def same_camera(a,b):
    assert a.keys()==b.keys()
    for key,value in a.items():
        if key=='yaw':
            assert abs(value-b[key])<1e-10
        else:
            assert value==b[key]


def compare(a,b):
    width=a['width']
    assert b['width']==width and b['touchEmulation']==a['touchEmulation']==(width==320)
    assert not (a['errors'] or b['errors'] or a['boat']['errors'] or b['boat']['errors'])
    assert [v['step']for v in a['visits']]==[v['step']for v in b['visits']]==CASE
    assert len(a['boat']['visits'])==len(b['boat']['visits'])==59
    assert a['boat']['nightVisits']==b['boat']['nightVisits']==30
    assert all(row['boat']['visits'][-1]['stage']=='home' for row in (a,b))
    for group,other in [(a,b),(a['boat'],b['boat'])]:
        for v,w in zip(group['visits'],other['visits'],strict=True):
            same_camera(v['camera'],w['camera'])
            assert {k:z for k,z in v.items() if k!='camera'}=={k:z for k,z in w.items() if k!='camera'}
    walks=[r['walk'] for r in a['visits'] if 'walk' in r]
    assert len(walks)==13 and all(w['clearance']>.45 and w['metres']>.25 for w in walks)
    if width==320:
        for field,caption in [('postcard','Clinic dock'),('home','Home port')]:
            for trip in (a,b):
                card=trip['boat'][field]
                assert card['exactFrame'] and card['caption']==caption
    assert story_images(a)==story_images(b)
    return dict(width=width,input='touch' if width==320 else 'keyboard',visits=len(CASE),walks=len(walks),
                boat=59,night=30,photos=len(story_images(b)),postcards=2 if width==320 else 0,
                sameCameras=True,sameFrames=True,restored=True)


def seal(folder):
    ROOT.mkdir(exist_ok=True,parents=True)
    builds={}
    photos={}
    cards={}
    for stage in STAGES:
        src=folder/stage
        builds[stage]=[]
        for w in SIZES:
            row=read(src/f'visit-{w}.json')
            builds[stage].append(row)
            for name,file in story_images(row).items():
                image=ROOT/(stage+'-'+name)
                shutil.copyfile(src/file,image)
                photos.setdefault(name,{})[stage]=digest(image)
            if w==320:
                for key in ('postcard','home'):
                    card=row['boat'][key]
                    name=f'{stage}-{key}.png'
                    shutil.copyfile(src/card['file'],ROOT/name)
                    cards[name]=card['sha256']
    matches=[compare(a,b) for a,b in zip(*builds.values(),strict=True)]
    write(ROOT/'tour.json',dict(builds=builds,matches=matches,photos=photos,cards=cards))


def verify():
    data=read(ROOT/'tour.json')
    assert len(data['photos'])==40 and len(data['cards'])==4
    for i,w in enumerate(SIZES):
        a,b=[data['builds'][stage][i]for stage in STAGES]
        assert a['width']==w and compare(a,b)==data['matches'][i]
        for stage,row in zip(STAGES,(a,b)):
            for name,source in story_images(row).items():
                expected=data['photos'][name][stage]
                assert digest(ROOT/(stage+'-'+name))==expected
                if source in row['boat']['photos']:
                    assert expected==row['boat']['photos'][source]
    assert all(digest(ROOT/name)==value for name,value in data['cards'].items())
    print('40 paired views, 35 case stops, 59 delivery and return states per input and four postcards.')


def live(url,touch,folder):
    width=320 if touch else 1120
    actual,=record(url,folder,[width])
    data=read(ROOT/'tour.json')
    i=SIZES.index(width)
    match=compare(data['builds']['after'][i],actual)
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
