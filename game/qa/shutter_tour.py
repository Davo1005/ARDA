"""Replay the passenger’s signal and winch in Kestrel Cableway."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import shutil

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/shutter/story'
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
    from haulback_tour_check import run
    from highbeam_tour_check import check
    folder.mkdir(exist_ok=True,parents=True)
    results=[]
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for width in widths:
            row=check(browser,url,folder,width==320)
            print(width,len(row['visits']),'signal steps',flush=True)
            row['winch']=run(browser,url,folder,width)
            results.append(row)
            write(folder/f'visit-{width}.json',row)
    return results


SIGNAL=('radio watch watch cases lens scanner cases lens start s ss sss start s ss ssl start s sl sll '
        'start l ls lss start l ls lsl start l ll lls start l ll lll start s sl sls safe start l ls '
        'lss watch radio watch cases lens start s sl sls safe radio').split()
WINCH='watch ready alarm wide clear home'.split()


def story_images(row):
    width=row['width']
    files={p['step']:p['file']for p in row['visits']if 'file' in p}
    assert set(files)==set(SIGNAL)
    assert len(row['winch']['photos'])==len(WINCH)
    for name in WINCH:
        file=f'webgl-{width}-still-{name}.jpg'
        assert file in row['winch']['photos']
        files['winch-'+name]=file
    return {f'{stage}-{width}.jpg':file for stage,file in files.items()}


def compare(a,b):
    width=a['width']
    assert b['width']==width and b['touchEmulation']==a['touchEmulation']==(width==320)
    assert not (a['errors'] or b['errors'] or a['winch']['errors'] or b['winch']['errors'])
    assert [v['step']for v in a['visits']]==[v['step']for v in b['visits']]==SIGNAL
    assert a['visits']==b['visits']
    assert a['winch']['visits']==b['winch']['visits'] and len(a['winch']['visits'])==33
    steps=[action[0] for action in a['winch']['visits']]
    assert steps.count('Winch in')==2 and 'Replay' in steps and steps[-1]=='New watch'
    walks=[r['walk'] for r in a['visits'] if 'walk' in r]
    assert len(walks)==4 and all(w['clearance']>.45 and w['metres']>.25 for w in walks)
    for trip in (a,b):
        card=trip['winch']['postcard']
        assert card['exactFrame'] and card['caption']=='Safe landing'
    assert story_images(a)==story_images(b)
    return dict(width=width,input='touch' if width==320 else 'keyboard',visits=len(SIGNAL),walks=len(walks),
                winch=33,replies=8,photos=len(story_images(b)),postcards=1,
                sameRoutes=True,sameFrames=True,restored=True)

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
            card=row['winch']['postcard']
            name=f'{stage}-postcard-{w}.png'
            shutil.copyfile(src/card['file'],ROOT/name)
            cards[name]=card['sha256']
    matches=[compare(a,b) for a,b in zip(*builds.values(),strict=True)]
    write(ROOT/'tour.json',dict(builds=builds,matches=matches,photos=photos,cards=cards))


def verify():
    data=read(ROOT/'tour.json')
    assert len(data['photos'])==54 and len(data['cards'])==4
    for i,w in enumerate(SIZES):
        a,b=[data['builds'][stage][i]for stage in STAGES]
        assert a['width']==w and compare(a,b)==data['matches'][i]
        for stage,row in zip(STAGES,(a,b)):
            for name,source in story_images(row).items():
                expected=data['photos'][name][stage]
                assert digest(ROOT/(stage+'-'+name))==expected
                if source in row['winch']['photos']:
                    assert expected==row['winch']['photos'][source]
    assert all(digest(ROOT/name)==value for name,value in data['cards'].items())
    print('54 paired views, 56 signal stops, 33 winch states per input and four postcards.')


def live(url,touch,folder):
    width=320 if touch else 1120
    record(url,folder,[width])
    # Pointer coordinates are tuples in memory and lists in the saved tours.
    actual=read(folder/f'visit-{width}.json')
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
