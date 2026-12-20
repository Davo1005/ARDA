"""Compare retained-depth and empty-depth actor masks at the three workshop turns."""
import math
from pathlib import Path
from sys import argv

from playwright.sync_api import sync_playwright

from detent_checks import DEPTH
from frontline_render_check import OPEN, write
from pinion_regression_lane import SETUP

WORLD = 'rio-de-janeiro'
LANES = {
    'score gate': [((-23.54,-.6),(-27.1,z)) for z in (-2,-1.6,-1.5,-1.4,-.15,1.8,2,2.1,2.2,2.8)],
    'workshop': [((-22.55,5.65),(-27.1,z)) for z in (2.2,3,3.15,3.3,4,5.2,6.5,6.75,7,7.5)],
    'bench': [((-22.55,5.65),(-23.54,-.6)),
              ((-24.6,5.15),(-20.6,4.5)),((-24.6,4.5),(-20.6,5.15))],
    'exit': [((-21.14,5.4),(x,10)) for x in (-24,-23.6,-23.4,-23.2,-22,-21.14,-20.1,-19,-18.8,-18.6)],
}


def capture(url, path):
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page = browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        points = sorted({pt for lane in LANES.values() for pair in lane for pt in pair})
        setup = page.evaluate(SETUP.replace('yerevan', WORLD), points)
        heights = {(p['x'],p['z']):p['y'] for p in setup['floor']}
        results = {}
        for name, pairs in LANES.items():
            samples = results[name] = []
            for a,b in pairs:
                for team,(x,z),(u,v) in [('cyan',a,b),('amber',b,a)]:
                    for low in (False,True):
                        camera = dict(id='observer',x=x,y=heights[x,z],z=z,crouching=low,yaw=math.atan2(u-x,v-z))
                        rig = dict(camera=camera,targetTeam=team,model='wayfinder',slot=19,
                                   targets=[dict(x=u,z=v,crouching=c) for c in (False,True)])
                        result = page.evaluate(DEPTH, rig)
                        assert len(result['samples']) == 6 and all(
                            0 <= r['visible'] <= r['silhouette'] and r['silhouette'] > 0 for r in result['samples'])
                        samples.append(dict(team=team, **result))
            print(name,len(samples)*6,'masks',flush=True)
    write(path,dict(**setup,results=results))


if __name__ == '__main__':
    capture(argv[1],Path(argv[2]))
