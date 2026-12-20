"""Preserve six complete Sunbird tile visits, compare the cards, replay on both ports."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json
import shutil

OUT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/reedwax/story'


def read(path):
    return json.loads(path.read_bytes())


def seal(old,new):
    from sunplume_tour import verify
    for folder in (old,new):
        verify(folder)
    OUT.mkdir(exist_ok=True)
    data={}
    for side,folder in [('before',old),('after',new)]:
        data[side]=read(folder/'tour.json')
        for row in data[side]:
            for card in row['cards']:
                shutil.copyfile(folder/card['file'],OUT/(side+'-'+card['file']))
    (OUT/'tour.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())


def check():
    data=read(OUT/'tour.json')
    assert len(data['before'])==len(data['after'])==6
    for a,b in zip(data['before'],data['after'],strict=True):
        assert all(a[k]==b[k]for k in a if k!='photos' or not a['motion'])
        assert len(a['visits'])==30 and not a['errors'] and a['visits'][-1]['tag']=='restored'
        assert [v['tag']for v in a['visits']].count('whole')==4
        for side in data:
            for card in a['cards']:
                assert card['exactFrame'] and card['caption']=='Sunbird tile'
                assert sha256((OUT/(side+'-'+card['file'])).read_bytes()).hexdigest()==card['sha256']
    assert sum(len(a['cards'])for a in data['before'])==3
    print('6 paired visits, 180 matching stops and 3 matching postcards')


def live(url,touch,folder,dest):
    from playwright.sync_api import sync_playwright
    from sunplume_tour import run
    folder.mkdir(exist_ok=True,parents=True)
    index=0 if touch else 1
    ref=read(dest/'tour.json')['after'][index]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        row=run(browser,url,folder,ref['width'],False,ref['motion'])
    assert row['visits']==ref['visits'] and not row['errors']
    card,=row['cards']
    assert card['exactFrame'] and card['caption']=='Sunbird tile'
    assert card['sha256']==sha256((folder/card['file']).read_bytes()).hexdigest()
    return dict(width=row['width'],input='touch' if touch else 'keyboard',visits=len(row['visits']),
                restored=True,browserErrors=row['errors'],card=card,sameAsPreview=card==ref['cards'][0])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--before',type=Path)
    ap.add_argument('--after',type=Path)
    args=ap.parse_args()
    if args.before and args.after:
        seal(args.before,args.after)
    check()
