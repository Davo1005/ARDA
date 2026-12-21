"""Follow the cover panel loops, return to the route and re-enter Water run."""
from argparse import ArgumentParser
from pathlib import Path
from wayfinder_cover import Route, STAGES, SCRATCH, DIRECTIONS, MODES, SECTORS, slug

PLATFORMS=('harbor','depot','marrakesh','lisbon','rio-de-janeiro','montreal','stockholm','seoul','tokyo','yerevan')


def loop(browser,url,folder,world,mode,touch):
    t=Route(browser,url,world,folder,mode,touch)
    width=568 if touch else 1120
    t.record('entrance')
    t.press('frontline','frontline')
    for d in DIRECTIONS:
        if d=='reverse':
            t.press('reverse')
        t.press('magnify')
        t.record(d+'-origin',width)
        t.press('cover')
        first=t.record(d+'-relay')
        for i in range(1,13):
            t.press('platform')
            panel=t.record(d+'-panel-'+str(i))
            if first['clue']==panel['clue']:
                break
        else:
            raise AssertionError((world,d,'platform loop'))
        t.press('district')
        t.record(d+'-back')
        if world=='harbor' and d=='forward':
            for turn in ('first','second'):
                t.press('cover','platform')
                row=t.record(turn+'-water',width,photo=False)
                assert row['clue'].startswith('Water run')
                if turn=='first':
                    t.press('magnify')
                    t.record('water-detail')
                    t.save('water-detail','Water run')
                    t.tap('journal-toggle')
                    t.record('water-journal')
                    if touch:
                        t.record('water-portrait',320)
                        t.record('water-wide',568)
                    t.tap('journal-toggle')
                    t.record('water-restored')
                t.press('district')
                t.record(turn+'-restored')
        t.press('magnify')
    t.press('frontline','frontline')
    t.record('exit')
    result=t.report()
    print(mode,t.key,len(result['rows']),[(k,x['missed']) for k,x in result['rows'].items() if x['missed']][:2],flush=True)
    return result


def main():
    from playwright.sync_api import sync_playwright
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('side',choices=STAGES)
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--resume',action='store_true')
    parser.add_argument('--keys',action='store_true')
    args=parser.parse_args()
    url=args.url or ('http://127.0.0.1:5081' if args.side=='before' else 'http://127.0.0.1:7308')
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as b:
        for mode in MODES:
            folder=args.folder/args.side/('keys' if args.keys else 'loop')/mode
            folder.mkdir(exist_ok=True,parents=True)
            for key in PLATFORMS if mode=='webgl' else ('harbor',):
                if args.resume and (folder/(slug(SECTORS[key]['name'])+'.json')).exists():
                    continue
                loop(b,url,folder,key,mode,not args.keys)


if __name__=='__main__':
    main()
