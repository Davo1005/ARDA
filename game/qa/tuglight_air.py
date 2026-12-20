"""Measure the exposed hose with the authored weather running at several Explore times."""
from argparse import ArgumentParser
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from tuglight_routes_angles import OPEN, LOAD, READ, player, OUT

SAMPLE=READ.replace('({p,active,photo})','({p,active,photo,time,zoom})').replace(
    'view.exploreMagnified=!active;', 'view.environmentDetail=1;view.exploreMagnified=zoom;'
).replace('p.yaw,4500','p.yaw,time').replace('(active?1:2)','(zoom?2:1)').replace(
    'return {pixels,drift,outside,','return {weather:view.scene.atmosphere.weather,sheltered:view.sheltered,pixels,drift,outside,')
TIMES=(0,450,1250,2600,4500,8060,11300,17200)
PROOF=OUT.parent/'water/air.json'


def record(browser,url):
    page=browser.new_page(viewport=dict(width=640,height=360),reduced_motion='no-preference')
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'harbor')
    pose=player('c1',(-9.1,0,-5,-2.95),False)
    modes={}
    for renderer in ('webgl','canvas'):
        if renderer=='canvas':
            page.evaluate('view.depot=null')
        for z in (1,2):
            key=f'{renderer}-{z}'
            rows=modes[key]=[]
            for t in TIMES:
                row=page.evaluate(SAMPLE,dict(p=pose,active=False,photo=False,time=t,zoom=z==2))
                del row['png']
                rows.append(dict(ms=t,**row))
    page.close()
    return dict(revision=revision,modes=modes)


def check(data):
    for key,rows in data['modes'].items():
        assert tuple(row['ms'] for row in rows)==TIMES
        assert all(r['pixels'] and not (r['drift'] or r['outside']) for r in rows)
        print(key,rows[0]['weather'],rows[0]['sheltered'],len({r['clean'] for r in rows}),
              min(r['pixels'] for r in rows),max(r['pixels'] for r in rows))
    assert len(data['modes'])==4


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    ap.add_argument('--out',type=Path,default=PROOF)
    args=ap.parse_args()
    if args.url:
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            data=record(browser,args.url)
        args.out.write_bytes((json.dumps(data,indent=2)+'\n').encode())
    check(json.loads(args.out.read_bytes()))
