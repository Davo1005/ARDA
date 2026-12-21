"""Measure the next crossing task on the live game, independently of the atlas return."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright
from chartfold_clue import SECTORS, Tour, write

OUT=Path('.local-check/chartfold-crossings')


def visit(browser,url,folder,world,touch):
    t=Tour(browser,url,world,folder,'webgl',touch)
    t.tap('inspect-frontline')
    t.tap('inspect-frontline')
    t.page.wait_for_timeout(220)
    key='touch' if touch else 'keys'
    shot=key if world=='harbor' else None
    state=t.snap(shot)
    assert state['world']==world
    row={k:state[k] for k in ('revision','frame','overflow','missed','hint','clipped')}
    if shot:
        row['photo']=state['photo']
    t.finish()
    return row


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url',required=True)
    parser.add_argument('--folder',type=Path,default=OUT)
    args=parser.parse_args()
    args.folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        result={}
        for touch,key in [(True,'touch'),(False,'keys')]:
            rows={s['name']:visit(browser,args.url,args.folder,w,touch) for w,s in SECTORS.items()}
            result[key]=rows
            print(key,len(rows),'sectors,',sum(any(r['overflow']) for r in rows.values()),'overflow,',
                  sum(bool(r['missed']) for r in rows.values()),'with missed controls,',
                  min(r['frame'][1] for r in rows.values()),'px minimum image height',flush=True)
    write(args.folder/'survey.json',result)
