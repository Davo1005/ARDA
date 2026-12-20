"""Verify the two-lamp reply and the skiff's night crossing from both entries."""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from place_postcard_check import download
from skiff_tour_check import run


def beacon(page, report, output, control, press, snap, state, pick):
    touch=report['width']==320
    motion=report['motion']
    prefix=f"{report['mode']}-{report['width']}-{'motion' if motion else 'still'}"
    start=len(report['visits'])

    def settled(t):
        page.wait_for_function('t=>crate.still || crate.elapsed>=t',arg=t)

    def lamp():
        box=control('view').bounding_box()
        scale=min(.77*box['width'],1.25*box['height']) / 2.434
        if page.evaluate('visit.zoom'):
            scale*=2
        x=box['x']+box['width']/2+.358*scale
        y=box['y']+box['height']/2-.037*scale
        page.touchscreen.tap(x,y) if touch else page.mouse.click(x,y)

    def arrival():
        settled(5390)
        assert page.evaluate('crate.stage==="home"')

    press('story-third','Signal')
    state('signal')
    snap('switches')
    pick(0)
    state('missed',0)
    press('story','Retry')
    state('signal')
    press('magnify')
    page.wait_for_function('!visit.zoom')
    pick(2)
    state('missed',2)
    snap('wrong-code')
    press('story','Retry')
    state('signal')
    pick(1)
    state('answer',1)
    press('magnify')
    page.wait_for_function('visit.zoom')
    settled(2450)
    snap('answer')
    press('story-other','Sail')
    state('exposed',1)
    settled(1550)
    snap('alarm')
    press('story','Retry')
    state('answer',1)
    lamp()
    state('home',1)
    if motion:
        settled(690)
        snap('bow')
        settled(3200)
        snap('wake')
    arrival()
    snap('return')
    if motion or touch and report['mode']=='webgl':
        report['home']=download(page,'saffron-tideworks','Home port',output/f'{prefix}-home.png')
    press('story','Replay')
    state('home',1)
    if motion:
        assert page.evaluate("crate.elapsed<3000")
    press('story-other','Signal')
    state('signal')
    for digit,slot in [('Digit1',0),('Numpad3',2)]:
        page.keyboard.press(digit)
        state('missed',slot)
        press('story','Retry')
        state('signal')
    page.keyboard.press('Numpad2')
    state('answer',1)
    page.keyboard.press('Digit1')
    state('home',1)
    press('story-other','Signal')
    state('signal')
    press('story-other','Two')
    state('answer',1)
    press('story-other','Sail')
    state('exposed',1)
    press('story-other','Signal')
    state('signal')
    page.keyboard.press('Digit2')
    state('answer',1)
    press('magnify')
    page.wait_for_function('!visit.zoom')
    lamp()
    state('home',1)
    press('story-third','Again')
    state('cargo')
    press('story-other','Middle')
    state('loaded',1)
    press('story','Shutter')
    state('screen',1)
    press('story','Sail')
    state('delivered',1)
    press('story-third','Signal')
    state('signal')
    press('story-other','Two')
    state('answer',1)
    press('story','Go dark')
    state('home',1)
    report['nightVisits']=len(report['visits'])-start


CASES=((320,False,False),(1120,False,True),(320,True,False),
       (1120,True,False),(1120,False,False),(320,False,True))


def verify(output):
    reports=json.loads((output/'tour.json').read_bytes())
    assert len(reports)==len(CASES)
    for row,case in zip(reports,CASES,strict=True):
        width,canvas,motion=case
        assert (row['width'],row['mode']=='canvas',row['motion'])==case and not row['errors']
        assert row['nightVisits']==30 and row['visits'][-1]['stage']=='home'
        for name,digest in row['photos'].items():
            assert hashlib.sha256((output/name).read_bytes()).hexdigest()==digest
        for field,caption in [('postcard','Clinic dock'),('home','Home port')]:
            if motion or (width==320 and not canvas):
                card=row[field]
                assert card['exactFrame'] and card['caption']==caption
                assert hashlib.sha256((output/card['file']).read_bytes()).hexdigest()==card['sha256']
    print('Six delivery and return routes and six downloaded postcards verified')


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
                row=run(browser,args.url,args.output,*case,night=beacon)
                print(row['nightVisits'],'night visits',flush=True)
                reports.append(row)
                (args.output/'tour.json').write_bytes((json.dumps(reports,indent=2)+'\n').encode())
    verify(args.output)
