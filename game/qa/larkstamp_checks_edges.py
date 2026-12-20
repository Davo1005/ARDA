"""Render the exact 120 Rosevault yaw controls recorded by Nutfall."""
from copy import deepcopy
from math import asin, atan2, hypot
from pathlib import Path
from sys import argv
from claywing_checks_edges import ACTOR, SOFTWARE, SETUP, OPEN, PAIRS, load, write, sync_playwright

REFERENCE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/nutfall/checks/regression.json'


def capture(page, prefix):
    source = load(REFERENCE)['rosevault']['offCentre']['angles']
    points = sorted({p for pair in PAIRS.values() for p in pair})
    world = page.evaluate(SETUP.replace('montreal', 'yerevan'), points)
    rooms = load(Path(prefix+'-damage.json'))
    centre = load(Path(prefix+'-local.json'))
    assert world['revision'] == rooms['mapRevision'] == centre['revision']
    page.evaluate(SOFTWARE.replace('montreal','yerevan'))
    rows = {}
    for key in source:
        site, idx, team, stance, number = key.split('/')
        n = int(number)
        assert rooms['local'][f'wayfinder/{site}/{idx}/{team[0]}/{stance}'][n]=='*'
        cfg = deepcopy(centre['results'][f'{site}/{idx}/{team}/{stance[0]}']['config'])
        a = cfg['camera']
        b = cfg['targets']['SC'.index(stance[1])]
        cfg['targets'] = [b]
        distance = hypot(b['x'] - a['x'], b['z'] - a['z'])
        offset = rooms['offsets'][n]
        a['yaw'] += atan2(offset,distance) if n<17 else asin(offset/distance)
        web = page.evaluate(ACTOR, cfg)['samples']
        cpu = page.evaluate('c=>frostActor(c)', cfg)
        rows[key] = dict(camera=a, aimIndex=n, lateralM=offset, webgl=web, canvas=cpu)
    assert len(rows)==120
    return dict(revision=world['revision'], rows=rows)


if __name__ == '__main__':
    url, prefix = argv[1:]
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        results=capture(page,prefix)
    write(Path(prefix+'-edges.json'),results)
    print('Measured',len(results['rows']),'Nutfall controls')
