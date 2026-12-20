"""Exercise the west platform seam in occupied rooms and isolate its actor depth."""
from math import atan2, cos, pi, sin
from pathlib import Path
from sys import argv
from playwright.sync_api import sync_playwright

from claywing_checks_local import PAIRS, SETUP, ACTOR, SOFTWARE, OPEN, write, load

# Endpoints at z=12.95/15.05 leave at least 0.95 m to parked rows at 12 and 16.
# Samples just inside and beyond the x=-1.525 west edge test the blocked turn.
GROUPS={
    'lane': [((x,12.95),(x,15.05)) for x in
             (-2.95,-2.42,-2.025,-2,-1.975,-1.9,-1.63,-1.54,-1.526,-1.524,-1.51,-1.42,-1.15)],
    'cross': [((-2.42,12.95),(x,15.05)) for x in (-1.72,-1.33,-1.11,-1.06,-1,-.82,-.65)],
    'reverse': [((x,12.95),(-2.42,15.05)) for x in (-1.72,-1.33,-1.11,-1.06,-1,-.82,-.65)],
    'near': [((x,13.19),(-2.42,14.81)) for x in (-2.1,-2,-1.9,-1.75,-1.5)]
}
EXTRA={f'{group}/{i}':pair for group,items in GROUPS.items() for i,pair in enumerate(items)}
assert len(EXTRA)==32

SURVEY=Path(__file__).resolve().parents[1]/'verification/arda-worlds/claywing/platform/survey.json'
POSES=load(SURVEY)['after']['shots']
ORIGINAL={}
for name,view in POSES.items():
    if view['crouch']:continue
    x,z,yaw=(view[k] for k in ('x','z','yaw'))
    depth={'inward':3.05,'relay':3.92}.get(name,2.1)
    ORIGINAL[f'survey/{name}']=((x,z),(x+depth*sin(yaw),z+depth*cos(yaw)))
assert len(ORIGINAL)==8
# Check the full length and both sides of all three compasses.
INLAY={f'inlay/{i}': ((x,a),(x,b)) for i,(x,a,b) in enumerate(
    [(x,8.05,z) for x in (-2.64,-2.44,-2.24) for z in (10,10.93,14,17.07,18)]
    +[(-2.44,z,19.85) for z in (10,10.93,14,17.07,18)])}
FLOOR=[(x,round(9.8+step*.1,2)) for step in range(85) for x in (-2.69,-2.62,-2.44,-2.26,-2.19)]
ALL=EXTRA|ORIGINAL|INLAY

def capture(page):
    points=sorted({p for pair in ALL.values() for p in pair}|set(FLOOR))
    rows={}
    result=page.evaluate(SETUP.replace('montreal','yerevan'),points)
    page.evaluate(SOFTWARE.replace('montreal','yerevan'))
    for name,(a,b) in ALL.items():
        for team,source,target in [('amber',a,b),('cyan',b,a)]:
            x,z=source
            u,v=target
            yaw=atan2(u-x,v-z)
            for stance in 'SC':
                camera=dict(id='observer',x=x,y=0,z=z,yaw=yaw,crouching=stance=='C')
                targets=[dict(x=u,z=v,crouching=low) for low in (False,True)]
                config=dict(camera=camera,targets=targets,model='wayfinder',base=0,slot=19,
                            targetTeam=team,amount=0,phase=0,heading=yaw+pi)
                webgl=page.evaluate(ACTOR,config)['samples']
                canvas=page.evaluate('config=>frostActor(config)',config)
                assert len(webgl)==6 and len(canvas)==2
                assert all(0<=s['visible']<=s['silhouette'] and s['silhouette']>0 for s in webgl)
                rows[f'{name}/{team}/{stance}']=dict(config=config,webgl=webgl,canvas=canvas)
    result['results']=rows
    return result


if __name__=='__main__':
    if argv[1]=='fixtures':
        write(Path(argv[2]),PAIRS|EXTRA)
    else:
        with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            page=browser.new_page()
            page.goto(argv[1].rstrip('/')+'/health')
            page.evaluate(OPEN)
            write(Path(argv[2]),capture(page))
