"""Verify the intentionally cropped skiff canvas with direct contacts on the visible scene."""
import argparse
from pathlib import Path

from turnleaf_story import Entrance, MODES, SCRATCH, write
from plimsoll_controls import PORT, PORT_OBSERVER, SITES

BOUNDS="""()=>{
  const frame=document.querySelector('.inspection-frame'),canvas=document.querySelector('#inspect-view');
  const f=frame.getBoundingClientRect(),c=canvas.getBoundingClientRect();
  return {visible:[f.x,f.y,f.right,f.bottom],canvas:[c.x,c.y,c.right,c.bottom],
          crop:getComputedStyle(frame).overflow};
}"""


def check(browser,url,folder,mode):
    t=Entrance(browser,url,PORT,folder,mode,True)
    p=t.page
    home=t.snap('origin',(568,320))
    p.evaluate(PORT_OBSERVER)
    results=[]
    for w in (512,516,520):
        for zoom in (False,True):
            t.press('thread')
            t.snap('load',(w,320))
            for stage,slot,after in (('cargo',1,'On board'),('signal',1,'Beacon reply'),('answer',0,'Home port')):
                if stage=='signal':
                    t.press('story','story','story-third')
                row=t.snap(stage)
                if row['pose']['zoom']!=zoom:
                    t.press('magnify')
                    row=t.snap(stage)
                observed=p.evaluate(SITES)
                assert observed['stage']==stage and observed['zoom']==zoom
                assert all(site['hit'] for site in observed['centres']),observed
                x=observed['centres'][slot]
                bounds=p.evaluate(BOUNDS)
                p.touchscreen.tap(round(x['x']),round(x['y']))
                hit=t.snap('hit')
                assert hit['clue'].startswith(after+' · '),hit
                results.append(dict(width=w,stage=stage,zoom=zoom,slot=slot,clue=hit['clue'],
                    sites=observed,bounds=bounds))
            t.press('frontline')
            assert t.snap('back')['pose']==home['pose']
    t.finish()
    write(folder/(mode+'.json'),results)
    print(mode,len(results),'contacts',flush=True)


if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--url',default='http://127.0.0.1:7322')
    p.add_argument('--folder',type=Path,default=SCRATCH)
    args=p.parse_args()
    folder=args.folder/'skiff'
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for mode in MODES:
            check(browser,args.url,folder,mode)
