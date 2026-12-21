"""Round-trip the first story in each sector through another sector's atlas."""
import argparse
from pathlib import Path

from waypane_panels import SECTORS, slug
from waystitch_story import TourPage, digest, write
from kilnrest_panels import RECORD

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/chartfold/clue'
SCRATCH = Path('.local-check/chartfold-clue')
STAGES = ('before','after')
MODES = ('webgl','canvas')
STATE = """()=>{
  const r=READ(), by=id=>document.getElementById(id), arrival=by('inspect-arrival');
  const text=by('inspect-arrival-text'), range=document.createRange();
  range.selectNodeContents(text);
  const lines=[...range.getClientRects()];
  return {...r, world:arena.world, revision:arena.mapRevision, visible:!arrival.hidden && lines.length>0,
    lines:lines.length, title:by('inspect-title').innerText, focus:document.activeElement.id,
    opening:by('inspect-panel').hasAttribute('data-story-opening'), journal:!by('field-journal').hidden,
    back:!by('journal-city-return').hidden, status:by('journal-status').textContent,
    clipped:lines.some(b=>b.left<0||b.right>innerWidth||b.top<0||b.bottom>innerHeight)};
}""".replace('READ()', '('+RECORD+')()')


class Tour:
    def __init__(self,browser,url,world,folder,mode,touch,reduced=True):
        from platform_tour_check import OBSERVE
        from world_scenic_check import observe
        self.folder,self.mode,self.touch=folder,mode,touch
        self.errors=[]
        w,h=(320,568) if touch else (1120,790)
        self.page=p=browser.new_page(viewport=dict(width=w,height=h),has_touch=touch,is_mobile=touch,
                                     reduced_motion='reduce' if reduced else 'no-preference')
        p.set_default_timeout(8000)
        p.on('pageerror',lambda err:self.errors.append(str(err)))
        TourPage(p,mode,folder)
        p.goto(url.rstrip('/')+'/?world='+world,wait_until='domcontentloaded')
        self.tap('arda-intro-skip')
        observe(p)
        p.evaluate(OBSERVE)
        self.tap('inspect-lobby')
        self.ready(world)
        p.evaluate('document.fonts.ready.then(()=>true)')

    def ready(self,world):
        self.page.wait_for_function("""w=>window.arena?.world===w &&
          !document.querySelector('#inspect-postcard').disabled""",arg=world)
        self.world=world

    def tap(self,key):
        b=self.page.locator('#'+key)
        b.wait_for(state='visible')
        if self.touch:
            b.tap()
        else:
            b.press('Enter')

    def snap(self,photo=None):
        p=self.page
        p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))')
        row=p.evaluate(STATE)
        assert row['renderer']==self.mode and row['world']==self.world
        if photo:
            path=self.folder/(photo+'.jpg')
            p.screenshot(path=path,quality=89)
            row['photo']=digest(path)
        return row

    def journal(self):
        if not self.page.locator('#field-journal').is_visible():
            self.tap('journal-toggle')

    def travel(self,key,angle='front'):
        p=self.page
        self.journal()
        self.tap('journal-atlas-open')
        p.locator('#atlas-world').select_option(key)
        self.tap('atlas-'+angle)
        p.locator('#atlas-new').evaluate('img=>img.decode()')
        self.tap('atlas-visit')
        self.ready(key)

    def back(self,key):
        self.journal()
        self.tap('journal-city-return')
        self.ready(key)

    def finish(self):
        self.tap('inspect-close')
        self.page.locator('#inspect-panel').wait_for(state='hidden')
        focus=self.page.evaluate('document.activeElement.id')
        self.page.close()
        assert not self.errors and focus=='inspect-lobby',(self.errors,focus)


def first(browser,url,folder,world,mode,touch):
    name=SECTORS[world]['name']
    key=slug(name)
    t=Tour(browser,url,world,folder,mode,touch)
    entry=t.snap()
    t.tap('inspect-story')
    original=t.snap()
    target='depot' if world!='depot' else 'harbor'
    t.travel(target)
    abroad=t.snap()
    t.back(world)
    restored=t.snap(key)
    t.tap(original['buttons'][0])
    advanced=t.snap()
    t.tap('inspect-frontline')
    end=t.snap()
    t.finish()
    data=dict(name=name,mode=mode,touch=touch,entry=entry,original=original,
              abroad=abroad,restored=restored,advanced=advanced,end=end)
    write(folder/(key+'.json'),data)
    print(mode,key,original['clue'],restored['clue'],restored['missed'],flush=True)
    return data


def run(args):
    from playwright.sync_api import sync_playwright
    url=args.url or ('http://127.0.0.1:5081' if args.side=='before' else 'http://127.0.0.1:7305')
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for mode in args.modes:
            folder=args.folder/args.side/mode
            folder.mkdir(parents=True,exist_ok=True)
            for world in args.sectors or ['harbor',*(w for w in SECTORS if w!='harbor')]:
                if args.resume and (folder/(slug(SECTORS[world]['name'])+'.json')).exists():
                    continue
                first(browser,url,folder,world,mode,mode=='webgl')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('side',choices=STAGES)
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--sectors',choices=SECTORS,nargs='+')
    parser.add_argument('--modes',choices=MODES,nargs='+',default=MODES)
    parser.add_argument('--resume',action='store_true')
    run(parser.parse_args())
