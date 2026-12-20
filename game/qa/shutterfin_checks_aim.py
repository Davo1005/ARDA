"""Aim at the first, median and last offset still reaching the opponent at the east door."""
from math import atan2,asin,hypot
from pathlib import Path
from sys import argv
from goldfold_checks_local import ACTOR,SETUP,SOFTWARE,OPEN,load,write,sync_playwright

def capture(page,views,shots):
    report=page.evaluate(SETUP.replace('montreal','tokyo'),[])
    assert report['revision']==shots['mapRevision']==views['revision']
    page.evaluate(SOFTWARE.replace('montreal','tokyo'))
    rows=report['results']={}
    for key,row in views['results'].items():
        site,i,team,pose=key.split('/')
        if site!='gap': continue
        for j,low in enumerate('SC'):
            target=row['config']['targets'][j]
            camera=row['config']['camera']
            distance=hypot(target['x']-camera['x'],target['z']-camera['z'])
            series=shots['local'][f'wayfinder/{site}/{i}/{team[0]}/{pose}{low}']
            indices=[n for n,c in enumerate(series) if c=='*']
            if not indices:continue
            for n in sorted(set([indices[0],indices[len(indices)//2],indices[-1]])):
                offset=shots['offsets'][n]
                turn=atan2(offset,distance) if n<17 else asin(offset/distance)
                cam=dict(camera,yaw=camera['yaw']+turn)
                config=dict(row['config'],camera=cam,targets=[target])
                web=page.evaluate(ACTOR,config)['samples']
                cpu=page.evaluate('config=>frostActor(config)',config)
                assert len(web)==3 and len(cpu)==1
                rows[f'{key}{low}/{n}']=dict(yaw=cam['yaw'],webgl=web,software=cpu[0])
    return report


if __name__=='__main__':
    root=Path(argv[1])
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for stage,url in zip(['before','after'],argv[2:4],strict=True):
            page=browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            views,shots=(load(root/f'{stage}-{suffix}.json') for suffix in ('side','shots'))
            report=capture(page,views,shots)
            write(root/f'{stage}-aim.json',report)
            page.close()
            print(stage,len(report['results']),'retargeted headings')
