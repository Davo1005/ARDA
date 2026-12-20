"""Compare both Coil Market story loops from touch and keyboard, including wrong choices."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import shutil

OUT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/quilltip/story'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def seal(old,new):
    OUT.mkdir(exist_ok=True)
    before,after=[read(path/'waxwing.json') for path in (old,new)]
    assert before==after
    photos={}
    for row in after:
        for visit in row['visits']:
            if 'file' not in visit:
                continue
            name=visit['file']
            for tag,source in [('before',old),('after',new)]:
                key=tag+'-'+name
                shutil.copyfile(source/name,OUT/key)
                photos[key]=digest(OUT/key)
    (OUT/'tour.json').write_bytes((json.dumps(dict(loops=after,photos=photos),indent=2)+'\n').encode())


def verify():
    data=read(OUT/'tour.json')
    a,b=data['loops']
    assert (a['touchEmulation'],a['width'],b['touchEmulation'],b['width'])==(True,320,False,1120)
    for row in data['loops']:
        assert not row['errors'] and len(row['visits'])==43
        assert len({v['step']for v in row['visits']})==13
        assert {v['still']for v in row['visits'] if v.get('stage')=='send'}=={True,False}
    assert [v['step']for v in a['visits']]==[v['step']for v in b['visits']]
    assert len(data['photos'])==52
    assert all(digest(OUT/name)==checksum for name,checksum in data['photos'].items())
    print('86 paired steps and 52 first-visit photos verified')


def live(url,touch,folder,dest):
    from playwright.sync_api import sync_playwright
    from waxwing_tour_check import check
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        run=check(browser,url,folder,touch)
    reference=read(dest/'tour.json')['loops'][0 if touch else 1]
    assert run==reference
    return dict(width=run['width'],input='touch' if touch else 'keyboard',visits=len(run['visits']),
                restored=True,browserErrors=run['errors'],sameAsPreview=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--before',type=Path)
    ap.add_argument('--after',type=Path)
    args=ap.parse_args()
    if args.before:
        seal(args.before,args.after)
    verify()
