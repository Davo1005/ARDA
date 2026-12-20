"""Occupied side shots and paired isolated visibility at the kitchen counter."""
from pathlib import Path
from sys import argv
from goldfold_checks_local import PAIRS, load, write, sync_playwright, OPEN, capture
import goldfold_checks_local as base


# West side has a bench and a 255 mm gap, east side has a 235 mm gap.
GROUPS={
    'east': [((51.55,z),(51.55,-8.09)) for z in (-5.39,-5.05,-4,-3,-2.15)]
          + [((x,-2.15),(51.55,-8.09)) for x in (51.1,51.25,51.4,51.45,51.5)]
          + [((51.55,-2.15),(x,-8.09)) for x in (51.25,51.35,51.45,51.50)],
    'gap': [((x,-3.66),(51.55,-8.09)) for x in (51.73,51.86,51.95,52,52.01,52.04,52.08,52.15,52.3,52.6,53.075,52.085,52.09,52.095,52.1,52.105,52.11)],
    'west': [((x,z),(45.93,-8.09)) for x in (47.62,48.12) for z in (-5.95,-5.05,-4,-2.15)],
    'parallel': [((47.7,z),(51.55,z)) for z in (-5.05,-5.25,-7.98,-8.09,-8.25)],
}
PROBES={f'{site}/{n}':pair for site,group in GROUPS.items() for n,pair in enumerate(group)}


if __name__=='__main__':
    if argv[1]=='fixtures':
        write(Path(argv[2]),PROBES)
    else:
        base.PAIRS=PROBES
        base.TICKS=()
        with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as chrome:
            page=chrome.new_page()
            page.goto(argv[1].rstrip('/')+'/health')
            page.evaluate(OPEN)
            write(Path(argv[2]),capture(page,Path(argv[3]),argv[4]))
