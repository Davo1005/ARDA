"""Play each first story choice with a real tap or Enter and capture the first two stops."""
import argparse
from pathlib import Path

from gatefold_story import Entrance, LAYOUTS, SECTORS, STAGES, digest, slug

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/storyglass/story'
SCRATCH=Path('.local-check/storyglass-story')
FIRST=('opal-viaduct','lisbon','cloudbell-conservatory','harbor','seoul','saffron-tideworks',
       'reedline-conservatory','salt-archive','montreal','yerevan')
DEFAULT={'before':'http://127.0.0.1:5081','after':'http://127.0.0.1:7311'}


def run_world(browser,url,folder,world,layout):
    mode,touch=LAYOUTS[layout]
    t=Entrance(browser,url,world,folder,mode,touch)
    entry=t.snap('entry',(568,320) if touch else (1120,720))
    t.press('heading')
    t.snap('saved')

    def record(branch,stage):
        tag=f'{branch}-{stage}'
        # Some routes choose their own lens. Compare the same magnification on both builds.
        if t.page.evaluate('visit.zoom'):
            t.press('magnify')
        row=t.snap(tag)
        assert row['pose']['zoom'] is False
        if layout=='touch':
            path=folder/(t.key+'-'+tag+'.jpg')
            t.page.screenshot(path=path,quality=86)
            row['photo']=digest(path)
        t.press('magnify')
        t.snap(tag+'-two')
        t.press('magnify')
        return row

    for branch in entry['branches']:
        t.press(branch)
        first=record(branch,1)
        t.press('story')
        record(branch,2)
        t.press('frontline')
        t.snap(branch+'-back')
        for choice in first['branches']:
            if choice=='story':
                continue
            key=branch+'-'+choice
            t.press(branch)
            if t.page.evaluate('visit.zoom'):
                t.press('magnify')
            t.snap(key+'-start')
            t.press(choice)
            t.snap(key+'-result')
            t.press('frontline')
            t.snap(key+'-back')
    result=t.report()
    print(layout,t.key,[(step,x['frame'][1],x['overflow'][1],len(x['missed'])) for step,x in t.rows.items()
                        if step.endswith(('-1','-2'))],flush=True)
    return result


def run(args):
    from playwright.sync_api import sync_playwright
    folder=args.folder/args.side/args.layout
    folder.mkdir(parents=True,exist_ok=True)
    worlds=args.sectors or [*FIRST,*(k for k in SECTORS if k not in FIRST)]
    if args.batch is not None:
        worlds=worlds[args.batch::2]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for key in worlds:
            if args.resume and (folder/(slug(SECTORS[key]['name'])+'.json')).exists():
                continue
            run_world(browser,args.url or DEFAULT[args.side],folder,key,args.layout)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('side',choices=STAGES)
    parser.add_argument('--layout',choices=LAYOUTS,default='touch')
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--batch',type=int,choices=[0,1])
    parser.add_argument('--resume',action='store_true')
    parser.add_argument('--sectors',choices=SECTORS,nargs='+')
    run(parser.parse_args())
