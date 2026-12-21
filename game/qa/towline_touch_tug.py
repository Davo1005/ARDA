"""Rotate Water tug, compare saved views and play both wrong and correct flag choices."""
import argparse
from math import hypot
from towline_touch import SCRATCH, SIZES, STAGES, Story, write
from sounding_tour_check import STOPS
from pathlib import Path

ROUTE=[
    ('Signal tug',1,'locker'),('Hook',0,'snare'),('Check locker',0,'locker'),
    ('Fish',1,'hoist'),('Tank glass',1,'trap'),('Tug glass',1,'pump'),
    ('Raise flag',0,'water'),('Lower flag',0,'clear'),('Replay',0,'locker'),
    ('Fish',1,'hoist'),('Tug glass',0,'pump'),('Raise flag',0,'water'),('Lower flag',0,'clear')
]


def tug(browser,url,folder,size,mode):
    from playwright.sync_api import expect
    from place_postcard_check import download_journal_copy
    width,height=size
    prefix=f'{mode}-{width}'
    t=Story(browser,url,'harbor',folder,mode,size)
    page=t.page

    def view(step,save=False,glass=True):
        pic=prefix+'-'+step+'.jpg' if save else None
        return t.sample(step,pic,glass)

    def choose(index,text):
        control='inspect-story'+('-other' if index else '')
        expect(page.locator('#'+control)).to_have_text(text)
        t.tap(control)

    def rotate(turn):
        w,h=(height,width) if turn else (width,height)
        page.set_viewport_size(dict(width=w,height=h))
        page.wait_for_function('([w,h])=>innerWidth===w && innerHeight===h',arg=[w,h])

    initial=view('entry',glass=False)
    choose(0,'Follow the sand')
    examples=mode=='webgl'
    for zoom in (2,1):
        if zoom==1:
            t.tap('inspect-magnify')
        regular=view(f'portrait-{zoom}',examples or width==320)
        assert regular['pose']['zoom']==(zoom==2)
        assert regular['clue'].startswith('Water tug · ')
        rotate(True)
        sideways=view(f'landscape-{zoom}',examples or width==320)
        rotate(False)
        back=view(f'returned-{zoom}')
        assert back['pose']==sideways['pose']==regular['pose']
        assert back['frame']==regular['frame']
        card=t.save(prefix+f'-portrait-{zoom}.png','Water tug')
        assert card['frame']==regular['frame']
        t.tap('inspect-expand')
        large=view(f'expanded-{zoom}',examples and width==320)
        assert large['expanded']
        rotate(True)
        wide=view(f'wide-{zoom}',examples and width==320)
        assert wide['pose']==large['pose']==regular['pose']
        card=t.save(prefix+f'-wide-{zoom}.png','Water tug')
        assert card['frame']==wide['frame']
        rotate(False)
        t.tap('inspect-expand')
        t.tap('journal-toggle')
        for value in ('all','walks','postcard'):
            page.locator('#journal-filter').select_option(value)
            view(f'{value}-{zoom}',examples and width==320 and value=='walks',glass=False)
            if value=='walks':
                rotate(True)
                view(f'rotated-walks-{zoom}',examples and width==320,glass=False)
                rotate(False)
        expect(page.locator('#journal-postcard-label')).to_have_text('Breakwater · Water tug')
        t.tap('journal-postcard-open')
        download_journal_copy(page,card,lambda button:button.tap())
        t.tap('postcard-preview-close')
        page.locator('#journal-filter').select_option('all')
        t.tap('journal-toggle')
        restored=view(f'unfolded-{zoom}')
        assert restored['pose']==regular['pose']
    t.tap('inspect-magnify')
    for i,(label,index,step) in enumerate(ROUTE):
        choose(index,label)
        name,x,z,clue,phase=STOPS[step]
        row=view(f'{step}-{i}',examples and width==320 and i in (5,6),step=='pump')
        assert row['badge']==phase and row['water']==(step=='water'),(step,row)
        assert row['clue'].startswith(name+' · ') and clue in row['clue']
        assert hypot(row['pose']['x']-x,row['pose']['z']-z)<1e-5
    t.tap('inspect-frontline')
    returned=view('exit',glass=False)
    assert returned['pose']==initial['pose']
    data=t.finish()
    write(folder/(prefix+'.json'),data)
    print(prefix,len(data['rows']),len(data['cards']),[(r['step'],r['frame'],r['overflow'],r['tapMiss'])
          for r in t.rows if r['step'] in ('portrait-2','landscape-2','walks-2','rotated-walks-2')],flush=True)


if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=STAGES)
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--mode',choices=('webgl','canvas'))
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    url=args.url or ('http://127.0.0.1:5081' if args.action=='before' else 'http://127.0.0.1:7304')
    folder=args.folder/args.action/'tug'
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for mode in (args.mode,) if args.mode else ('webgl','canvas'):
            for size in SIZES:
                if args.resume and (folder/f'{mode}-{size[0]}.json').exists():
                    continue
                tug(browser,url,folder,size,mode)
