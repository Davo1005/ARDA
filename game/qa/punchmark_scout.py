"""Keep fixed reference angles for the next Frostwheel workshop inspection."""
from argparse import ArgumentParser
from math import atan2
from pathlib import Path

from playwright.sync_api import sync_playwright

from clasp_views import ART, save
from frontline_render_check import OPEN, write
from prismline_art import LOAD


def capture(page, url, dest):
    page.goto(url.rstrip('/') + '/health')
    page.evaluate(OPEN)
    rev = page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'montreal')
    shots = {}
    for tag,x,z,tx,tz in [('entry',22.65,7.5,20.5,10.35),('turn',22.55,10.5,20.5,10.35),
                         ('bench',22.55,10.5,24.45,11.88),('rear',22.55,13.35,20.5,10.35),
                         ('exit',22.55,13.35,23.62,16.5)]:
        shots[tag]=dict(x=x,z=z,yaw=atan2(tx-x,tz-z),crouch=False,zoom=1)
    dest.mkdir(exist_ok=True,parents=True)
    for key,data in page.evaluate(ART,shots).items():
        save(dest,key,data,shots[key])
    write(dest/'workshop.json',dict(revision=rev,shots=shots))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('dest',type=Path)
    args=parser.parse_args()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        capture(browser.new_page(),args.url,args.dest)
