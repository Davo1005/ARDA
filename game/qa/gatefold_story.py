"""Play every entrance choice and both front-line directions with a saved camera."""
from argparse import ArgumentParser
from pathlib import Path

from wayfinder_cover import Route, CHECK, SECTORS, STAGES, digest, slug, write

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/gatefold/story'
SCRATCH=Path('.local-check/gatefold-story')
LAYOUTS={'desktop':('webgl',False),'touch':('webgl',True),'fallback':('canvas',True)}
FIRST=('opal-viaduct','yerevan','montreal','harbor','rain-gardens','lisbon')
MEASURE=CHECK.replace('return {small:ids(under)',"""
  const brief=by('inspect-brief'), title=brief.querySelector('strong'), sign=brief.querySelector('span');
  const branches=Object.fromEntries([...p.querySelectorAll('.story-actions button')].filter(b=>b.offsetWidth)
       .map(b=>[b.id.replace('inspect-',''),b.innerText]));
  return {entrance:p.hasAttribute('data-entrance'),brief:title.offsetWidth?[title.innerText,sign.innerText]:null,
      sign:!!title.offsetWidth&&full(title)&&full(sign)&&(!brief.offsetWidth||full(by('inspect-title'))),
      title:by('inspect-title').innerText,branches,small:ids(under)""")


class Entrance(Route):
    def snap(self,key,size=None,photo=False):
        p=self.page
        if size:
            p.set_viewport_size(dict(width=size[0],height=size[1]))
        row=self.rows[key]=p.evaluate(MEASURE)
        assert row['renderer']==self.mode
        if photo:
            path=self.folder/(self.key+'.jpg')
            p.screenshot(path=path,quality=84)
            row['photo']=digest(path)
        return row


def trip(browser,url,folder,world,layout):
    mode,touch=LAYOUTS[layout]
    t=Entrance(browser,url,world,folder,mode,touch)
    if touch:
        t.snap('portrait',(320,568))
    entry=t.snap('entry',(568,320) if touch else (1120,720),not touch)
    t.tap('journal-toggle')
    t.snap('journal')
    t.tap('journal-toggle')
    t.snap('closed')
    t.press('heading','magnify')
    saved=t.snap('saved')
    for route in entry['branches']:
        t.press(route)
        opened=t.snap(route)
        if 'story' in opened['branches']:
            t.press('story')
            t.snap(route+'Next')
        t.press('frontline')
        t.snap(route+'Back')
    for direction in ('forward','reverse'):
        t.press('frontline','frontline')
        if direction=='reverse':
            t.press('reverse')
        t.snap(direction)
        t.press('frontline','frontline')
        t.snap(direction+'Back')
    if touch:
        t.snap('upright',(320,568))
        t.snap('large',(844,390))
        t.snap('rotated',(568,320))
    t.press('magnify')
    t.snap('normal')
    result=t.report()
    print(layout,t.key,entry['branches'],entry['frame'],entry['missed'],entry['overlap'],entry['overflow'],flush=True)
    return result


def run(args):
    from playwright.sync_api import sync_playwright
    folder=args.folder/args.side/args.layout
    folder.mkdir(exist_ok=True,parents=True)
    url=args.url or ('http://127.0.0.1:5081' if args.side=='before' else 'http://127.0.0.1:7310')
    worlds=args.sectors or [*FIRST,*(k for k in SECTORS if k not in FIRST)]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for world in worlds:
            if args.resume and (folder/(slug(SECTORS[world]['name'])+'.json')).exists():
                continue
            trip(browser,url,folder,world,args.layout)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('side',choices=STAGES)
    parser.add_argument('--layout',choices=LAYOUTS,default='desktop')
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--sectors',choices=SECTORS,nargs='+')
    parser.add_argument('--resume',action='store_true')
    run(parser.parse_args())
