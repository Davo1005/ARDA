"""At blocked centre lines with no actor mask, retarget to first, middle and last accepted offsets."""
from copy import deepcopy
from math import atan2, asin, hypot
from pathlib import Path
from sys import argv
from playwright.sync_api import sync_playwright
from claywing_checks_local import load, OPEN, SETUP, SOFTWARE, ACTOR, write, PAIRS


def measure(page,rooms,original):
    points=sorted({p for pair in PAIRS.values() for p in pair})
    world=page.evaluate(SETUP.replace('montreal','yerevan'),points)
    assert world['revision']==rooms['mapRevision']==original['revision']
    page.evaluate(SOFTWARE.replace('montreal','yerevan'))
    rows={}
    for key,row in original['results'].items():
        site,index,team,stance=key.split('/')
        if site in ('c1-a7','c5-a7'):
            continue
        first=deepcopy(row['config'])
        a=first['camera']
        b=first['targets'][0]
        distance=hypot(b['x']-a['x'],b['z']-a['z'])
        for i,low in enumerate('SC'):
            native=rooms['local'][f'wayfinder/{site}/{index}/{team[0]}/{stance}{low}']
            accepted=[n for n,v in enumerate(native) if v=='*']
            if not accepted or row['webgl'][3*i]['visible']:
                continue
            assert native[8]=='.'
            for n in sorted({accepted[0],accepted[len(accepted)//2],accepted[-1]}):
                cfg=deepcopy(first)
                width=rooms['offsets'][n]
                cfg['camera']['yaw']+=atan2(width,distance) if n<17 else asin(width/distance)
                cfg['targets']=cfg['targets'][i:i+1]
                web=page.evaluate(ACTOR,cfg)['samples']
                cpu=page.evaluate('c=>frostActor(c)',cfg)
                rows[f'{key}{low}/{n}']=dict(camera=cfg['camera'],aimIndex=n,lateralM=width,webgl=web,canvas=cpu)
    return dict(revision=world['revision'],rows=rows)


if __name__=='__main__':
    prefix=argv[2]
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        page.goto(argv[1].rstrip('/')+'/health')
        page.evaluate(OPEN)
        result=measure(page,load(Path(prefix+'-damage.json')),load(Path(prefix+'-local.json')))
    write(Path(prefix+'-edges.json'),result)
    print('Retargeted',len(result['rows']),'accepted off-centre shots')
