"""Atlas return details with live motion, detours and transient progress."""
import argparse
from pathlib import Path
from chartfold_clue import Tour, MODES, STAGES, SCRATCH
from waypane_panels import move
from waystitch_story import write

STORY=['story','story-other','story-third']
SLOTS={'T':'thread',**{str(i):slot for i,slot in enumerate(STORY)}}
HARBOR='harbor'


class Checks(Tour):
    def __init__(self,browser,url,folder,mode,touch,world,case):
        super().__init__(browser,url,world,folder,mode,touch,reduced=False)
        self.rows={}
        self.case=case
        self.prefix=case+('-touch' if touch else '-keys')

    def record(self,key,photo=False):
        if self.case=='platform':
            self.page.wait_for_timeout(220)
        row=self.snap(self.prefix+'-'+key if photo else None)
        row.update(self.page.evaluate("""()=>{
            const read=id=>{const b=document.getElementById('inspect-'+id);return b.offsetWidth?b.innerText:null};
            return {platform:read('platform'),tray:read('tray'),scenic:read('scenic-return')};
        }"""))
        self.rows[key]=row
        print(self.mode,self.prefix,key,row['clue'],row['choices'],row['platform'],row['tray'],row['missed'],flush=True)
        return row

    def visit(self,*stops):
        for stop in stops:
            self.tap('inspect-'+stop)

    def sequence(self,seq):
        for code in seq:
            self.visit(SLOTS[code])

    def loop(self,key,angle='front',photo=False):
        origin=self.world
        self.record(key+'Out')
        self.travel('depot',angle)
        self.back(origin)
        return self.record(key+'Back',photo)

    def complete(self):
        self.finish()
        write(self.folder/(self.prefix+'.json'),self.rows)
        return self.rows


def detour(t):
    t.visit('frontline','frontline','cover','platform')
    record=t.loop('platform',photo=True)
    if record['platform']:
        t.visit('platform')
        t.record('next')
    t.visit('district')
    t.record('crossing')
    t.visit('reverse','cover','platform','platform')
    reverse=t.loop('reverse')
    if reverse['platform']:
        t.visit('platform')
        t.record('previous')


def garden(t):
    # Divert rain, Cross, Right, Water, Pink.
    t.sequence('T1100')
    def type_key(k):
        t.page.locator('#inspect-view').press(k)
    type_key('1')
    type_key('3')
    t.loop('partial','crew',True)
    type_key('5')
    t.record('pollinated')
    t.visit('story','tray')
    row=t.loop('lifted',photo=True)
    if row['tray']=='Lift cloth':
        t.visit('tray')
    t.visit('story-third')
    type_key('1')
    t.loop('lock')
    type_key('3')
    type_key('5')
    t.record('bed')


def landing(t):
    press=t.world=='melbourne'
    # South face to Pull, or two short-long-short signals to Winch in.
    t.sequence('000010220' if press else '00000010020100')
    t.record('rolling')
    t.travel('depot')
    # Leave the story while moving, return when its native clock has elapsed.
    t.page.wait_for_timeout(4300 if press else 6200)
    t.back('melbourne' if press else 'kestrel-cableway')
    t.record('landed',True)
    t.visit('story')
    t.record('replay')


def water(t):
    t.record('entry')
    t.visit('story','magnify')
    t.loop('wide','machine',True)
    t.visit('frontline','story','arrival-dismiss')
    t.loop('dismissed')
    t.visit('story')
    t.record('hose')
    t.visit('frontline','story')
    t.record('tug')
    t.travel(HARBOR,'crew')
    t.record('local')
    t.visit('scenic-return')
    t.record('localBack')
    t.visit('frontline','scenic','arrival-dismiss')
    t.loop('scenic')
    t.visit('scenic')
    t.record('landmark')
    t.page.locator('#inspect-view').focus()
    t.rows['walk']=move(t.page,t.touch)
    if t.rows['walk']['distance']<=1.25:
        t.rows['walk']['extra']=move(t.page,t.touch)
    t.loop('walk')
    t.visit('story')
    t.record('chainStart')
    t.travel('depot','crew')
    t.visit('story')
    t.record('chainMiddle')
    t.travel('observatory','machine')
    t.record('chainEnd')
    t.back('depot')
    t.record('chainBack')
    t.visit('frontline')
    t.record('chainExit')


CASES={'platform':(HARBOR,detour),'garden':('rain-gardens',garden),
       'press':('melbourne',landing),'winch':('kestrel-cableway',landing),'water':(HARBOR,water)}


def run_extra(args):
    from playwright.sync_api import sync_playwright
    url=args.url or ('http://127.0.0.1:5081' if args.side=='before' else 'http://127.0.0.1:7305')
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for mode in args.modes:
            folder=args.folder/args.side/mode
            folder.mkdir(parents=True,exist_ok=True)
            for name in args.cases:
                world,action=CASES[name]
                touch=mode=='canvas'
                t=Checks(browser,url,folder,mode,touch,world,name)
                action(t)
                t.complete()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('side',choices=STAGES)
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--cases',choices=CASES,nargs='+',default=CASES)
    parser.add_argument('--modes',choices=MODES,nargs='+',default=MODES)
    run_extra(parser.parse_args())
