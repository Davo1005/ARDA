"""Compare public compact story stops and Water tug at both camera scales."""
import argparse
from pathlib import Path

from waypane_panels import SAMPLE, STAGES, manifest, slug, move, SECTORS
from waystitch_story import TourPage, read, write, digest

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/towline/touch'
SCRATCH=Path('.local-check/towline-touch')
SIZES=((320,568),(360,640),(390,844))
EXTRA="""()=>{
    const screen=READ(),get=id=>document.getElementById(id),panel=get('inspect-panel');
    const active=[...panel.querySelectorAll('button,select')].filter(b=>b.offsetWidth && !b.closest('#journal-places'));
    const rect=b=>b.getBoundingClientRect(), visible=b=>{
        const r=rect(b);
        return b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
    };
    const buttons=active.map(b=>[b.id||b.dataset.key,Math.round(rect(b).width),Math.round(rect(b).height)]);
    const clipped=active.filter(b=>b.scrollWidth>b.clientWidth || b.scrollHeight>b.clientHeight);
    return {...screen,buttons,opening:panel.hasAttribute('data-story-opening'),
        tug:panel.hasAttribute('data-tug'),tapMiss:active.filter(b=>!visible(b)).map(b=>b.id||b.dataset.key),
        clipped:clipped.map(b=>b.id||b.dataset.key), badge:get('inspect-signal').dataset.stage||null,
        water:get('inspect-signal').querySelector('.pilot-water').getClientRects().length>0,
        status:get('postcard-status').innerText,filterHit:screen.filter?visible(get('journal-filter')):null};
}""".replace('READ()', '('+SAMPLE+')()')


class Story:
    def __init__(self,browser,url,world,folder,mode='webgl',size=SIZES[0]):
        from platform_tour_check import OBSERVE
        from world_scenic_check import observe
        self.name=SECTORS[world]['name']
        self.world=world
        self.mode=mode
        self.folder=folder
        self.rows=[]
        self.photos={}
        self.cards=[]
        self.errors=[]
        page=self.page=browser.new_page(viewport=dict(width=size[0],height=size[1]),reduced_motion='reduce',
                                        has_touch=True,is_mobile=True)
        page.set_default_timeout(8500)
        page.on('pageerror',lambda e:self.errors.append(str(e)))
        TourPage(page,mode,folder)
        page.goto(url.rstrip('/')+'/?world='+world,wait_until='domcontentloaded')
        self.tap('arda-intro-skip')
        observe(page)
        page.evaluate(OBSERVE.replace('window.arena =','window.tugScene=this.scene;window.arena ='))
        self.tap('inspect-lobby')
        page.wait_for_function('w=>window.arena?.world===w && window.visit?.zoom===false',arg=world)
        page.locator('#inspect-story').wait_for()
        page.evaluate('document.fonts.ready.then(()=>true)')
        self.revision=page.evaluate('arena.mapRevision')

    def tap(self,key):
        self.page.locator('#'+key).tap()

    def sample(self,step,image=None,glass=False):
        self.page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))')
        data=self.page.evaluate(EXTRA)
        assert data['renderer']==self.mode
        if glass:
            from brineglass_frames import BOUNDS
            data['geometry']=self.page.evaluate(BOUNDS)
        if image:
            path=self.folder/image
            self.page.screenshot(path=path,quality=89)
            self.photos[image]=digest(path)
        self.rows.append(dict(step=step,size=list(self.page.viewport_size.values()),**data))
        return data

    def save(self,name,place):
        from place_postcard_check import download
        card=download(self.page,self.world,place,self.folder/name,trigger=lambda:self.tap('inspect-postcard'))
        self.cards.append(card)
        return card

    def finish(self):
        self.tap('inspect-close')
        self.page.locator('#inspect-panel').wait_for(state='hidden')
        focus=self.page.evaluate('document.activeElement.id')
        assert not self.page.locator('#inspect-panel:is([data-story-opening],[data-tug])').count()
        self.page.close()
        assert not self.errors and focus=='inspect-lobby',(self.name,self.errors,focus)
        return dict(name=self.name,revision=self.revision,renderer=self.mode,rows=self.rows,
                    photos=self.photos,cards=self.cards,exitFocus=focus,errors=self.errors)


def tour(browser,url,folder,world):
    t=Story(browser,url,world,folder)
    base=slug(t.name)
    for zoom in (False,True):
        if zoom:
            t.tap('inspect-magnify')
        entry=t.sample('entry')
        assert entry['pose']['zoom']==zoom
        t.tap('inspect-story')
        if not zoom:
            first=t.sample('story',base+'.jpg',world=='harbor')
            label=first['clue'].split(' · ')[0]
        else:
            t.tap('inspect-magnify')
            t.sample('story',glass=world=='harbor')
        t.tap('journal-toggle')
        t.sample('journal')
        t.tap('journal-toggle')
        t.sample('restored')
        t.tap('inspect-frontline')
        home=t.sample('return')
        assert entry['pose']==home['pose']
    travel=move(t.page,True)
    t.tap('inspect-story')
    t.sample('reopened')
    t.save(base+'.png',label)
    t.sample('saved')
    data=dict(t.finish(),travel=travel)
    write(folder/(base+'.json'),data)
    print(t.name,travel,[(r['step'],r['frame'][1],r['overflow'][1],r['hint'],r['tapMiss'])
          for r in t.rows if r['step'] in ('story','journal','saved')],flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=STAGES)
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--sectors',choices=SECTORS,nargs='+')
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    from playwright.sync_api import sync_playwright
    url=args.url or ('http://127.0.0.1:5081' if args.action=='before' else 'http://127.0.0.1:7304')
    folder=args.folder/args.action
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for world in args.sectors or ['harbor',*(k for k in SECTORS if k!='harbor')]:
            if args.resume and (folder/(slug(SECTORS[world]['name'])+'.json')).exists():
                continue
            tour(browser,url,folder,world)


if __name__=='__main__':
    main()
