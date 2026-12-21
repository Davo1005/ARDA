"""Replay the pressure puzzle and bellows in Cloudbell Conservatory."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import shutil

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/plimsoll/story'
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
    from fernspring_tour_check import run
    from petal_tour_check import check
    folder.mkdir(exist_ok=True,parents=True)
    results=[]
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for width in widths:
            row=check(browser,url,folder,width==320)
            print(width,len(row['visits']),'vent stops',flush=True)
            row['pump']=run(browser,url,folder,width)
            results.append(row)
            write(folder/f'visit-{width}.json',row)
    return results

VENT=('spike trace portal one portal gauges panel red panel hand wheel pair wheel stay wing stay wing spike '
      'spike trace portal gauges panel hand wheel stay wing stay wing spike spike portal one trace spike '
      'portal gauges portal gauges panel red gauges panel hand gauges panel hand wheel pair hand wheel stay wheel').split()
PUMP='idle wide over gold bloom'.split()


def story_images(row):
    width=row['width']
    files={p['step']:p['file'] for p in row['visits'] if 'file' in p}
    assert set(files)==set(VENT)
    assert len(row['pump']['photos'])==len(PUMP)
    for name in PUMP:
        file=f'webgl-{width}-still-{name}.jpg'
        assert file in row['pump']['photos']
        files[name]=file
    return {f'{stage}-{width}.jpg':file for stage,file in files.items()}


def same_camera(a,b):
    assert a.keys()==b.keys()
    for key,value in a.items():
        if key=='yaw':
            assert abs(value-b[key])<1e-10
        else:
            assert value==b[key]


def compare(a,b,live=False):
    width=a['width']
    assert b['width']==width and b['touchEmulation']==a['touchEmulation']==(width==320)
    assert not (a['errors'] or b['errors'] or a['pump']['errors'] or b['pump']['errors'])
    assert [v['step']for v in a['visits']]==[v['step']for v in b['visits']]==VENT
    assert len(a['pump']['visits'])==len(b['pump']['visits'])==25
    assert a['pump']['rapidStrokes']==b['pump']['rapidStrokes']==[
        ['pump',1,0],['pump',2,1],['pump',3,2],['bloom',3,3]]
    assert all(row['pump']['visits'][-1]['stage']=='bloom' for row in (a,b))
    for group,other in [(a,b),(a['pump'],b['pump'])]:
        for v,w in zip(group['visits'],other['visits'],strict=True):
            camera=v['camera']
            if not live and v.get('step')=='pair' and camera['zoom']:
                assert camera['y']==0 and camera['crouch']
                camera=dict(camera,y=.22,crouch=False)
            same_camera(camera,w['camera'])
            assert {k:z for k,z in v.items() if k!='camera'}=={k:z for k,z in w.items() if k!='camera'}
    walks=[r['walk'] for r in a['visits'] if 'walk' in r]
    assert len(walks)==34 and all(w['clearance']>.45 and w['metres']>.25 for w in walks)
    if width==320:
        for trip in (a,b):
            card=trip['pump']['postcard']
            assert card['exactFrame'] and card['caption']=='Fresh air'
    assert story_images(a)==story_images(b)
    return dict(width=width,input='touch' if width==320 else 'keyboard',visits=len(VENT),walks=len(walks),
                pump=25,rapid=4,photos=len(story_images(b)),postcards=1 if width==320 else 0,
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
            if w==320:
                card=row['pump']['postcard']
                name=f'{stage}-postcard.png'
                shutil.copyfile(src/card['file'],ROOT/name)
                cards[name]=card['sha256']
    matches=[compare(a,b) for a,b in zip(*builds.values(),strict=True)]
    write(ROOT/'tour.json',dict(builds=builds,matches=matches,photos=photos,cards=cards))


def verify():
    data=read(ROOT/'tour.json')
    assert len(data['photos'])==34 and len(data['cards'])==2
    for i,w in enumerate(SIZES):
        a,b=[data['builds'][stage][i]for stage in STAGES]
        assert a['width']==w and compare(a,b)==data['matches'][i]
        for stage,row in zip(STAGES,(a,b)):
            for name,source in story_images(row).items():
                expected=data['photos'][name][stage]
                assert digest(ROOT/(stage+'-'+name))==expected
                if source in row['pump']['photos']:
                    assert expected==row['pump']['photos'][source]
    assert all(digest(ROOT/name)==value for name,value in data['cards'].items())
    print('34 paired views, 53 vent stops, 25 bellows states per input, and two postcards.')


def live(url,touch,folder):
    width=320 if touch else 1120
    actual,=record(url,folder,[width])
    data=read(ROOT/'tour.json')
    i=SIZES.index(width)
    match=compare(data['builds']['after'][i],actual,live=True)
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
