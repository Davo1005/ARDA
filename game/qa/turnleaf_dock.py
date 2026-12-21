"""Test Clinic dock and Water tug across the small-screen breakpoint."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
from playwright.sync_api import sync_playwright
from turnleaf_story import Entrance,go
from turnleaf_story_cards import selection


def check(browser,url,folder,mode,side,key):
    t=Entrance(browser,url,key,folder,mode,True)
    home=t.snap('home',(568,320))
    if key=='harbor':
        t.press('story')
    else:
        go(t,selection()[key])
    rows=[]
    title='Water tug' if key=='harbor' else 'Clinic dock'
    for width in range(511,561):
        r=t.snap(str(width),(width,320))
        assert r['clue'].startswith(title) and not r['missed'] and not r['small']
        if side=='after':
            assert not any(r['overflow']) and not r['cut'] and not r['clipped'] and not r['overlap'],(width,r)
        rows.append({k:r[k] for k in ('size','frame','view','overflow','cut','pose','clue')})
        if mode=='canvas' and width==512:
            t.page.screenshot(path=folder/(side+'.jpg'),quality=90)
    t.press('frontline')
    assert t.snap('return')['pose']==home['pose']
    t.page.close()
    return rows


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--old',required=True)
    parser.add_argument('--new',required=True)
    parser.add_argument('--folder',type=Path,default=Path('.local-check/turnleaf-dock'))
    parser.add_argument('--world',choices=('harbor','saffron-tideworks'),default='saffron-tideworks')
    args=parser.parse_args()
    folder=args.folder
    folder.mkdir(exist_ok=True,parents=True)
    data={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for mode in ('canvas','webgl'):
            a=check(browser,args.old,folder,mode,'before',args.world)
            b=check(browser,args.new,folder,mode,'after',args.world)
            for original,current in zip(a,b,strict=True):
                assert all(original[k]==current[k] for k in ('size','frame','view','pose','clue'))
            assert a[1]['cut'] and any(a[1]['overflow'])
            data[mode]=dict(before=a,after=b)
            print(mode,'previously cut',sum(bool(r['cut']) for r in a),'now clear',len(b))
    data['photos']={s:sha256((folder/(s+'.jpg')).read_bytes()).hexdigest() for s in ('before','after')}
    (folder/'dock.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
