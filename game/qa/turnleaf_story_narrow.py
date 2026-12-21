"""Rotate the 24 selected scenes across the narrow toolbar breakpoints."""
from argparse import ArgumentParser
from pathlib import Path
from turnleaf_story import DEFAULT, Entrance, SCRATCH, SECTORS, STAGES, digest, go, slug
from turnleaf_story_cards import selection

WIDTHS=(480,500,511,512)


def run(browser,url,folder,world,action):
    t=Entrance(browser,url,world,folder,'webgl',True)
    t.snap('origin',(568,320))
    go(t,action)
    t.snap('fourth')
    for width in WIDTHS:
        row=t.snap(str(width),(width,320))
        if width==480:
            picture=folder/(t.key+'.jpg')
            t.page.screenshot(path=picture,quality=87)
            row['photo']=digest(picture)
    t.snap('wide',(568,320))
    t.press('frontline')
    t.snap('home')
    data=t.report()
    print(t.key,[(w,r['overflow'],r['small'],r['missed'],r['clipped']) for w,r in t.rows.items()
        if w.isnumeric() and (r['small'] or r['missed'] or r['clipped'] or any(r['overflow']))],flush=True)
    return data


if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    p=ArgumentParser(description=__doc__)
    p.add_argument('side',choices=STAGES)
    p.add_argument('--url')
    p.add_argument('--folder',type=Path,default=SCRATCH)
    p.add_argument('--sectors',choices=SECTORS,nargs='+')
    p.add_argument('--resume',action='store_true')
    args=p.parse_args()
    folder=args.folder/args.side/'narrow'
    folder.mkdir(parents=True,exist_ok=True)
    jobs=selection()
    priority=['opal-viaduct','cloudbell-conservatory','seoul','saffron-tideworks','montreal','harbor']
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for key in args.sectors or (*priority,*(k for k in jobs if k not in priority)):
            if args.resume and (folder/(slug(SECTORS[key]['name'])+'.json')).exists():
                continue
            run(browser,args.url or DEFAULT[args.side],folder,key,jobs[key])
