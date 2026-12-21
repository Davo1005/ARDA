"""Repeat Find book five and Fold moth on the two publications and player ports."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from nightfold_tour_check import run

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/airwave'
OUTPUT=ROOT/'story'


def record(url,folder,cases):
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        result=[run(browser,url,folder,*case)for case in cases]
    (folder/'runs.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    return result


def seal(before,after):
    OUTPUT.mkdir(exist_ok=True)
    result={'runs':[], 'photos':{}}
    for stage,folder in [('before',before),('after',after)]:
        trials=json.loads((folder/'runs.json').read_bytes())
        assert len(trials)==5
        for i,trial in enumerate(trials):
            photos=trial.pop('photos')
            assert len(trial['visits'])==34 and not trial['errors']
            if stage=='before':
                result['runs'].append(trial)
            else:
                assert trial==result['runs'][i]
            if 'postcard' in trial:
                card=trial['postcard']
                assert card['exactFrame']
                assert sha256((folder/card['file']).read_bytes()).hexdigest()==card['sha256']
            for name,digest in photos.items():
                data=(folder/name).read_bytes()
                assert sha256(data).hexdigest()==digest
                result['photos'].setdefault(name,{})[stage]=digest
                (OUTPUT/(stage+'-'+name)).write_bytes(data)
    assert len(result['photos'])==32
    assert all(set(p)=={'before','after'}for p in result['photos'].values())
    (OUTPUT/'tour.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())


def live(url,touch,folder):
    variant=0 if touch else 1
    trial=record(url,folder,[(320,)] if touch else [(1120,False,True)])[0]
    reference=json.loads((OUTPUT/'tour.json').read_bytes())['runs'][variant]
    del trial['photos']
    assert trial==reference
    return dict(input='touch' if touch else 'keyboard',browserErrors=trial['errors'],
                visits=len(trial['visits']),sameAsPreview=True,restored=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('url')
    ap.add_argument('folder',type=Path)
    args=ap.parse_args()
    if args.url=='seal':
        seal(args.folder/'story-before',args.folder/'story-after')
    else:
        record(args.url,args.folder,[(320,),(1120,False,True),(320,True),(1120,True),(1120,)])
