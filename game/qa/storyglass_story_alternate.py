"""Re-enter the 31 alternate first choices for their 1× result photographs."""
import argparse
from pathlib import Path
from storyglass_story import DEFAULT, Entrance, SCRATCH, SECTORS, STAGES, digest, slug
from waystitch_story import read

# The 1× gallery walker uses the same default branch ordering as the full route check.
def capture(browser,url,folder,run):
    world=run['world']
    actions={branch:list(run['rows'][branch+'-1']['branches'])[1:]
             for branch in run['rows']['entry']['branches']}
    if not any(actions.values()):
        return
    t=Entrance(browser,url,world,folder,'webgl',True)
    t.snap('entry',(568,320))
    t.press('heading')
    t.snap('saved')
    for branch,buttons in actions.items():
        for i,choice in enumerate(buttons,1):
            key=f'{branch}-2-alt{i}'
            t.press(branch)
            if t.page.evaluate('visit.zoom'):
                t.press('magnify')
            t.snap(key+'-opening')
            t.press(choice)
            if t.page.evaluate('visit.zoom'):
                t.press('magnify')
            row=t.snap(key)
            assert not row['pose']['zoom']
            path=folder/(t.key+'-'+key+'.jpg')
            t.page.screenshot(path=path,quality=86)
            row['photo']=digest(path)
            t.press('frontline')
            t.snap(key+'-back')
    data=t.report()
    print(t.key,[(tag,r['frame'],r['missed']) for tag,r in data['rows'].items() if 'photo' in r],flush=True)


if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('side',choices=STAGES)
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    out=args.folder/args.side/'alternate'
    out.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        order=('opal-viaduct','lisbon','cloudbell-conservatory','reedline-conservatory')
        for world in (*order,*(k for k in SECTORS if k not in order)):
            name=slug(SECTORS[world]['name'])+'.json'
            if args.resume and (out/name).exists():
                continue
            run=read(args.folder/'before'/'touch'/name)
            capture(browser,args.url or DEFAULT[args.side],out,run)
