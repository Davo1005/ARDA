"""Match the two workshop entrances and the print bench with the occupied Coil Market room."""
from pathlib import Path
import sys

import goldfold_checks_local as local


GROUPS = {
    'crossing': [((42.45,z),(53.075,z)) for z in (8.4,8.62,9.2,10,10.8,11.38,11.6)],
    'entrance': [((x,10),(48,z)) for x in (42.45,53.075) for z in (6.9,10,11.68)],
    'press': [((45.32,z),(50.68,z)) for z in (11.6,12.65,13.26)]
             + [((48,7.08),(x,11.69)) for x in (46.14,47.07,48,48.93,49.86)],
    'window': [((48,4.52),(x,8.31)) for x in (45.25,48,50.75)]
}
PAIRS = {f'{site}/{i}':pair for site,group in GROUPS.items() for i,pair in enumerate(group)}


if __name__=='__main__':
    if sys.argv[1]=='fixtures':
        local.write(Path(sys.argv[2]),PAIRS)
    else:
        local.PAIRS=PAIRS
        local.TICKS=()
        with local.sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            page=browser.new_page()
            page.goto(sys.argv[1].rstrip('/')+'/health')
            page.evaluate(local.OPEN)
            local.write(Path(sys.argv[2]),local.capture(page,Path(sys.argv[3]),sys.argv[4]))
