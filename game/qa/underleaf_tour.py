"""Follow three marked flowers through the cloth and unlock the hidden bed."""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from place_postcard_check import download
from sunshower_tour_check import nursery


def check_bed(page, output, report, control, choose, pick, count):
    touch = report['width']==320
    motion = report['motion']
    prefix = f"{report['mode']}-{report['width']}-{'motion' if motion else 'still'}"
    steps, images = [], {}

    def photo(tag):
        path=output/f'{prefix}-bed-{tag}.jpg'
        images[path.name]=hashlib.sha256(page.screenshot(path=path,quality=94)).hexdigest()

    def state(stage, amount, order=(4,2,0)):
        page.wait_for_function('([s,k])=>bed?.stage===s && bed.count===k',arg=[stage,amount])
        view=page.evaluate('visit')
        assert abs(view['x']+5.5)<.001 and abs(view['z']-15.2)<.001
        assert page.evaluate('bed.order')==list(order)
        assert page.evaluate('bed.still')!=motion
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        rect=control('view').bounding_box()
        assert rect['height']>=120 and rect['width']>=260,rect
        expect(control('tray')).to_be_hidden()
        steps.append(dict(stage=stage,order=order,amount=amount,zoom=view['zoom'],view=rect))

    def key(i):
        rect=control('view').bounding_box()
        scale=min(.77*rect['width'],1.25*rect['height'])/(15.2-11.66)
        if page.evaluate('visit.zoom'):
            scale*=2
        x=rect['x']+rect['width']/2+(i-2)*.416*scale
        y=rect['y']+rect['height']/2+.164*scale
        page.touchscreen.tap(x,y) if touch else page.mouse.click(x,y)

    photo('tray')
    choose('tray','Lower cloth')
    expect(control('story-third')).to_be_hidden()
    choose('tray','Lift cloth')
    choose('story-third','Bed 9')
    state('lock',0)
    if not page.evaluate('visit.zoom'):
        choose('magnify')
        page.wait_for_function('visit.zoom')
    photo('lock')
    key(0)
    page.wait_for_function('bed.error===0')
    state('lock',0)
    key(4)
    state('lock',1)
    choose('story','Reset')
    state('lock',0)
    for n,i in enumerate([4,2,0]):
        key(i)
        state('open' if n==2 else 'lock',n+1)
    page.wait_for_function('bed.still || bed.elapsed>=4600')
    photo('open')
    saved=None
    if motion or (touch and report['mode']=='webgl'):
        saved=download(page,'rain-gardens','Ninth bed',output/f'{prefix}-ninth.png')
    choose('story','Replay')
    state('open',3)
    choose('story-other','Flowers')
    count(0)
    choose('story','Tray')
    choose('tray','Lift cloth')
    choose('story-third','Flowers')
    count(0)
    for i in [2,0,4]:
        pick(i)
    count(3)
    choose('story','Tray')
    choose('tray','Lift cloth')
    choose('story-third','Bed 9')
    state('lock',0,(2,0,4))
    if page.evaluate('visit.zoom'):
        choose('magnify')
        page.wait_for_function('!visit.zoom')
    page.keyboard.press('Digit3')
    state('lock',1,(2,0,4))
    page.keyboard.press('Numpad1')
    state('lock',2,(2,0,4))
    key(4)
    state('open',3,(2,0,4))
    return dict(steps=steps,images=images,postcard=saved)

CASES=((320,False,False),(1120,False,True),(320,True,False),
       (1120,True,False),(1120,False,False),(320,False,True))


def verify(output):
    report=json.loads((output/'tour.json').read_bytes())
    assert len(report)==len(CASES)
    for row,case in zip(report,CASES,strict=True):
        width,canvas,motion=case
        assert (row['width'],row['mode']=='canvas',row['motion'])==case
        steps=row['bed']['steps']
        assert len(steps)==12 and steps[-1]['stage']=='open' and not steps[-1]['zoom']
        assert {tuple(s['order']) for s in steps}=={(4,2,0),(2,0,4)}
        assert row['unzoomed']==[1,3,2] and row['keys']==[4,2,0]
        assert [s['slot'] for s in row['taps']]==[2,0,4]
        for k,v in {**row['photos'],**row['bed']['images']}.items():
            assert hashlib.sha256((output/k).read_bytes()).hexdigest()==v, k
        shot=row['bed']['postcard']
        if motion or (width==320 and not canvas):
            assert shot['exactFrame'] and shot['caption']=='Ninth bed'
            assert hashlib.sha256((output/shot['file']).read_bytes()).hexdigest()==shot['sha256']
    print('All six trails and three postcards verified')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output',type=Path)
    cli.add_argument('--url')
    args=cli.parse_args()
    if args.url:
        args.output.mkdir(exist_ok=True,parents=True)
        reports=[]
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            for case in CASES:
                slot=args.output/('motion' if case[2] else 'still')
                slot.mkdir(exist_ok=True)
                row=nursery(browser,args.url,slot,*case,underleaf=True)
                for d,k in [(row,'photos'),(row['bed'],'images')]:
                    d[k]={slot.name+'/'+name:sha for name,sha in d[k].items()}
                if row['bed']['postcard']:
                    row['bed']['postcard']['file']=slot.name+'/'+row['bed']['postcard']['file']
                reports.append(row)
                (args.output/'tour.json').write_bytes((json.dumps(reports,indent=2)+'\n').encode())
    verify(args.output)
