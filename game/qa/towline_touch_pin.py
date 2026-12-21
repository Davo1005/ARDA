"""Confirm a pin is reachable and the Water tug pump is in frame at 1× after the route fork."""
from pathlib import Path
import argparse

from playwright.sync_api import sync_playwright, expect
from towline_touch import SCRATCH, STAGES, Story, write


def probe(browser,url,mode,folder):
    t=Story(browser,url,'harbor',folder,mode)
    p=t.page
    t.tap('inspect-story')
    t.save(mode+'-pin.png','Water tug')
    t.tap('journal-toggle')
    p.locator('#journal-filter').select_option('postcard')
    pin=p.locator('#journal-pin')
    start=p.locator('#field-journal').evaluate('j=>j.scrollTop')
    pin.scroll_into_view_if_needed()
    end=p.locator('#field-journal').evaluate('j=>j.scrollTop')
    t.tap('journal-pin')
    expect(p.locator('#journal-pin-status')).to_have_text('Postcard pinned.')
    t.tap('journal-toggle')
    for other,label in [(True,'Signal tug'),(True,'Fish'),(False,'Tug glass')]:
        button='inspect-story'+('-other' if other else '')
        expect(p.locator('#'+button)).to_have_text(label)
        t.tap(button)
    t.tap('inspect-magnify')
    row=t.sample('pump-1',mode+'-pump-1.jpg',True)
    assert not row['pose']['zoom']
    t.tap('inspect-story')
    assert t.sample('water')['water']
    result=dict(t.finish(),pinScroll=[start,end])
    write(folder/(mode+'-pin.json'),result)
    print(mode,start,end,row['frame'],row['geometry']['parts']['gauge'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=STAGES)
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    args=parser.parse_args()
    url=args.url or ('http://127.0.0.1:5081' if args.action=='before' else 'http://127.0.0.1:7304')
    folder=args.folder/args.action/'pin'
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for mode in ('webgl','canvas'):
            probe(browser,url,mode,folder)
