"""Check fourth-stop postcard exports, rotation and saved returns in 24 sectors."""
import argparse
from pathlib import Path

from turnleaf_story import DEFAULT, Entrance, MODES, SCRATCH, SECTORS, STAGES, go, paths, slug

GALLERY=('000-0','002-0','006-1','007-0','016-0','019-2','026-0','029-2','045-1','055-0',
         '063-0','068-0','079-0','084-0','089-0','094-1','098-0','099-0','104-0','107-0',
         '108-0','110-0','113-0','120-1')


def selection():
    jobs={world:next(r for r in runs if r['id'] in GALLERY) for world,runs in paths().items()}
    assert len(jobs)==len(GALLERY)==24
    return jobs


def run(browser,url,folder,world,mode,action):
    t=Entrance(browser,url,world,folder,mode,True)
    t.snap('entry',(568,320))
    t.press('heading','magnify')
    t.snap('origin')
    go(t,action)
    result=t.snap('result')
    label=result['clue'].split(' · ')[0]
    t.save('result',label)
    t.snap('saved')
    t.snap('portrait',(320,568))
    t.snap('return',(568,320))
    t.press('magnify')
    t.snap('zoom')
    t.press('heading')
    t.snap('north')
    t.press('frontline')
    t.snap('home')
    data=t.report()
    issues=[(k,r['overflow'],r['missed'],r['cut'],r['overlap'],r['small'],r['clipped']) for k,r in t.rows.items()
            if any(r['overflow']) or r['missed'] or r['cut'] or r['overlap'] or r['small'] or r['clipped'] or not r['centre']]
    print(mode,t.key,label,issues,flush=True)
    return data


if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('side',choices=STAGES)
    p.add_argument('--mode',choices=MODES,default='webgl')
    p.add_argument('--url')
    p.add_argument('--folder',type=Path,default=SCRATCH)
    p.add_argument('--sectors',choices=SECTORS,nargs='+')
    p.add_argument('--resume',action='store_true')
    args=p.parse_args()
    folder=args.folder/args.side/('cards-'+args.mode)
    folder.mkdir(parents=True,exist_ok=True)
    jobs=selection()
    first=['saffron-tideworks','salt-archive','cinder-library','reedline-conservatory','cloudbell-conservatory','opal-viaduct']
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for key in args.sectors or [*first,*(w for w in jobs if w not in first)]:
            if args.resume and (folder/(slug(SECTORS[key]['name'])+'.json')).exists():
                continue
            run(browser,args.url or DEFAULT[args.side],folder,key,args.mode,jobs[key])
