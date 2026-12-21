"""Check the choices on the second story screen in a 568 by 320 touch viewport."""
from argparse import ArgumentParser
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from storyglass_story import Entrance,ROOT


def paths():
    records=[]
    for name in ('manifest','alternates'):
        records.extend(json.loads((ROOT/(name+'.json')).read_bytes()))
    routes={}
    for item in records:
        if item['stage']==2:
            routes.setdefault(item['world'],[]).append(item)
    assert len(routes)==24
    assert sum(len(d['choices']) for rr in routes.values() for d in rr)==124
    return routes


def trial(browser,url,mode,folder):
    rows=[]
    for world,records in paths().items():
        t=Entrance(browser,url,world,folder,mode,True)
        p=t.page
        home=t.snap('initial',(568,320))
        for record in records:
            branch=record['branch']
            idx=record.get('choiceIndex',0)
            for n,label in enumerate(record['choices']):
                t.press(branch)
                start=t.snap('start')
                t.press(list(start['branches'])[idx])
                second=t.snap('second')
                assert list(second['branches'].values())==record['choices']
                t.press(list(second['branches'])[n])
                third=t.snap('third')
                keys=('clue','branches','overflow','missed','small','frame','overlap',
                      'hint','centre','clipped','cut','pose')
                row=dict(world=world,branch=branch,first=list(start['branches'].values())[idx],
                         second=label,**{k:third[k] for k in keys})
                rows.append(row)
                if any(third['overflow']) or third['missed'] or third['small'] or third['overlap']:
                    p.screenshot(path=folder/f'{mode}-{world}-{branch}-{idx}-{n}.jpg')
                t.press('frontline')
                assert t.snap('home')['pose']==home['pose']
        p.close()
        print(mode,world,len(rows),flush=True)
        (folder/(mode+'.json')).write_bytes((json.dumps(rows,indent=2)+'\n').encode())


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    parser.add_argument('--folder',type=Path,default=Path('.local-check/storyglass-depth'))
    parser.add_argument('--mode',choices=('webgl','canvas'),required=True)
    args=parser.parse_args()
    args.folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        trial(browser,args.url.rstrip('/'),args.mode,args.folder)
