"""Visit the 24 shelter cameras through the public route and rotate the phone."""
import argparse
from pathlib import Path
from bridgeview_keys import READ, Tour, SECTORS, STAGES, MODES, digest, slug, write

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/wayfinder/cover'
SCRATCH=Path('.local-check/wayfinder-cover')
HEIGHT={320:568,568:320,640:360,844:390,900:420}
STEPS=('one','openOne','openTwo','two')
DIRECTIONS=('forward','reverse')
CHECK=READ.replace('map(b=>b.id)','map(b=>b.id||b.dataset.key)').replace('return {pose:visit',"""
  const under=b=>Math.min(box(b).width,box(b).height)<43.5;
  const nearest=active.filter(b=>!b.closest('#field-journal'));
  const entry=by('inspect-district');
  const overlap=[];
  for(const [i,b] of nearest.entries())for(const a of nearest.slice(i+1)){
      const r=box(b),q=box(a);
      const x=Math.min(r.right,q.right)-Math.max(r.left,q.left),y=Math.min(r.bottom,q.bottom)-Math.max(r.top,q.top);
      if(x>.5&&y>.5)overlap.push([b.id||b.dataset.key,a.id||a.dataset.key,x,y]);
  }
  return {small:ids(under),size:[innerWidth,innerHeight],journalScroll:j.scrollTop,overlap,
      centre:center(frame,f),returnLabel:entry.innerText,amount:nearest.length,
      pose:visit""")


class Route(Tour):
    def __init__(self,browser,url,world,folder,mode,touch=True):
        super().__init__(browser,url,world,folder,mode,touch,reduced=mode=='canvas')
        self.rows={}
        self.cards={}
        self.key=slug(SECTORS[world]['name'])
        self.revision=self.page.evaluate('arena.mapRevision')

    def press(self,*labels):
        for key in labels:
            self.tap('inspect-'+key)

    def record(self,stage,w=None,photo=False):
        p=self.page
        if w and p.viewport_size['width']!=w:
            p.set_viewport_size(dict(width=w,height=HEIGHT[w]))
        row=self.rows[stage]=p.evaluate(CHECK)
        assert row['renderer']==self.mode
        if photo:
            path=self.folder/(self.key+'.jpg')
            p.screenshot(path=path,quality=87)
            row['photo']=digest(path)
        return row

    def save(self,tag,caption):
        from place_postcard_check import download
        file=self.folder/(self.key+'-'+tag+'.png')
        card=self.cards[tag]=download(self.page,self.world,caption,file,trigger=lambda:self.press('postcard'))
        return card

    def report(self):
        self.finish()
        data=dict(world=self.world,mode=self.mode,revision=self.revision,rows=self.rows,cards=self.cards)
        write(self.folder/(self.key+'.json'),data)
        return data


def capture(browser,url,folder,world,mode):
    t=Route(browser,url,world,folder,mode)
    t.record('start')
    t.press('frontline','frontline')
    for d in DIRECTIONS:
        if d=='reverse':
            t.press('reverse')
        t.record(d+'-crossing',320)
        caption=t.page.locator('#inspect-cover').get_attribute('title')
        t.press('cover')
        for step,widths in (('one',(320,568,640,844,900)),('openOne',(900,844,640,568,320)),
                            ('openTwo',(320,568,640,844,900)),('two',(900,844,640,320,568))):
            if step=='openTwo':
                t.press('magnify')
            elif step in ('openOne','two'):
                t.tap('journal-toggle')
            for w in widths:
                tag=f'{d}-{w}-{step}'
                row=t.record(tag,w,photo=tag=='forward-568-one')
                if w==568 and step in ('one','two'):
                    t.save(tag,caption)
        t.record(d+'-upright',320)
        t.press('magnify')
        relay=t.record(d+'-reset')
        if relay['platform']:
            t.press('platform')
            t.record(d+'-sign',568)
            t.record(d+'-panel',320)
        t.press('district')
        t.record(d+'-returned')
    t.press('frontline','frontline')
    t.record('end')
    data=t.report()
    print(mode,t.key,[(step,r['frame'][1],r['overflow'],r['missed'],r['small']) for step in STEPS
                        if (r:=t.rows['forward-568-'+step])],flush=True)
    return data


def run(args):
    from playwright.sync_api import sync_playwright
    url=args.url or ('http://127.0.0.1:5081' if args.side=='before' else 'http://127.0.0.1:7308')
    folder=args.folder/args.side/args.mode
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        order=('harbor','cloudbell-conservatory','depot','seoul')
        worlds=args.sectors or [*order,*(k for k in SECTORS if k not in order)]
        for world in worlds if args.batch is None else worlds[args.batch::2]:
            if args.resume and (folder/(slug(SECTORS[world]['name'])+'.json')).exists():
                continue
            capture(browser,url,folder,world,args.mode)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('side',choices=STAGES)
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--sectors',choices=SECTORS,nargs='+')
    parser.add_argument('--mode',choices=MODES,default='webgl')
    parser.add_argument('--batch',type=int,choices=(0,1))
    parser.add_argument('--resume',action='store_true')
    run(parser.parse_args())
