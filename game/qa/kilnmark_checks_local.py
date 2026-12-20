"""Check both postures along the eight archived Glaze Circuit inspection headings."""
from math import atan2
from pathlib import Path
from sys import argv

from playwright.sync_api import sync_playwright
from detent_checks import DEPTH
from frontline_render_check import OPEN, write
from lampline_check import load
from pinion_regression_lane import SETUP

REFERENCE = Path(__file__).resolve().parents[1]/'verification/arda-worlds/fifthnote/glaze/cameras.json'
TARGETS = {
    'paper': [(-2.32,3.21),(-.68,6.29)],
    'corner': [(-12.9,8.8),(-15.9,8.8),(-15.9,7.3)],
    'entry': [(-15.4,5.85),(-17.4,5.85),(-16.35,8.8),(-15.8,3)],
    'kiln': [(-17.62,4.96),(-22.07,1.81)],
    'shelf': [(-18.6,6.93),(-19.04,7.15),(-22.66,8.87)],
    'plinth': [(-19.71,10.02),(-20.66,10.33),(-19,8.8)],
    'rack': [(-13.01,9.61),(-12.05,9.88),(-12.9,7.5)],
    'yard': [(-15.7,6),(-15.7,2),(-15.7,0),(-17.6,4),(-14.6,5.85)],
}


def capture(url,out):
    poses=load(REFERENCE)['shots']
    origins={k:(p['x'],p['z']) for k,p in poses.items()}
    assert origins.keys()==TARGETS.keys()
    points=sorted(set(origins.values()) | {p for targets in TARGETS.values() for p in targets})
    results={}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        setup=page.evaluate(SETUP.replace('yerevan','seoul').replace('Math.abs(y)<.04','Math.abs(y)<.07'), points)
        for place,targets in TARGETS.items():
            result=results[place]=[]
            src=origins[place]
            for dst in targets:
                for team,(x,z),(u,v) in [('cyan',src,dst),('amber',dst,src)]:
                    yaw=poses[place]['yaw'] if team=='cyan' else atan2(u-x,v-z)
                    for low in (False,True):
                        camera=dict(id='observer',x=x,y=0,z=z,yaw=yaw,crouching=low)
                        cfg=dict(camera=camera,targetTeam=team,model='wayfinder',slot=19,
                                 targets=[dict(x=u,z=v,crouching=c) for c in (False,True)])
                        row=page.evaluate(DEPTH,cfg)
                        assert len(row['samples'])==6 and all(s['silhouette']>0 for s in row['samples']), (place,cfg)
                        result.append(dict(team=team,**row))
    write(out,dict(**setup,results=results))


if __name__=='__main__':
    capture(argv[1],Path(argv[2]))
