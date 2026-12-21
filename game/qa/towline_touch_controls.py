"""Check the touch arrows, pace selector, filter reachability and atlas outside the photo run."""
import argparse
from math import sin,cos
from pathlib import Path
from towline_touch import SCRATCH, STAGES, Story, write

CHECK="""()=>{
    const p=document.getElementById('field-journal'), box=p.getBoundingClientRect();
    const get=id=>{
        const b=document.getElementById(id),r=b.getBoundingClientRect();
        return {height:r.height,hit:b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))};
    };
    return {height:box.height,top:p.scrollTop,filter:get('journal-filter'),atlas:get('journal-atlas-open')};
}"""


def reach(browser,url,folder,world):
    t=Story(browser,url,world,folder)
    p=t.page
    origin=t.sample('entry')
    t.tap('inspect-story')
    opening=t.sample('story')
    t.tap('journal-toggle')
    t.sample('journal')
    initial=p.evaluate(CHECK)
    # Scroll only the journal. Check that a tap actually opens the atlas.
    p.locator('#journal-atlas-open').scroll_into_view_if_needed()
    ready=p.evaluate(CHECK)
    t.tap('journal-atlas-open')
    p.locator('#sector-atlas').wait_for()
    t.tap('atlas-close')
    p.locator('#sector-atlas').wait_for(state='hidden')
    selector=p.locator('#journal-filter')
    selector.scroll_into_view_if_needed()
    scrolled=p.evaluate(CHECK)
    selector.select_option('walks')
    walking=t.sample('walks')
    assert walking['filter']=='walks'
    t.tap('journal-toggle')
    restored=t.sample('restored')
    a,b=opening['pose'],restored['pose']
    assert opening['frame']==restored['frame']
    assert dict(a,yaw=b['yaw'])==b and abs(a['yaw']-b['yaw'])<1e-10
    t.tap('inspect-frontline')
    assert t.sample('exit')['pose']==origin['pose']
    t.finish()
    return dict(sector=t.name,initial=initial,ready=ready,scrolled=scrolled)


def arrows(browser,url,folder,mode):
    t=Story(browser,url,'harbor',folder,mode)
    p=t.page
    origin=t.sample('entry')
    moves=[]
    for pace,direction in [('walk','Left'),('walk','Right'),('walk','Down'),('walk','Up'),
                           ('run','Down'),('crouch','Down')]:
        t.tap('inspect-story')
        t.tap('inspect-magnify')
        p.locator('#inspect-pace').select_option(pace)
        before=t.sample('start')['pose']
        button=p.locator('button[data-key=Arrow'+direction+']')
        button.tap()
        p.wait_for_timeout(240)
        after=p.evaluate('visit')
        p.wait_for_timeout(100)
        assert after==p.evaluate('visit')
        dx=after['x']-before['x']
        dz=after['z']-before['z']
        dt=after['yaw']-before['yaw']
        forward=dx*sin(before['yaw'])+dz*cos(before['yaw'])
        moves.append(dict(direction=direction,pace=pace,metres=round(forward,4),
                          turn=round(dt,4),crouched=after['crouch']))
        p.locator('#inspect-pace').select_option('walk')
        t.tap('inspect-frontline')
        assert t.sample('exit')['pose']==origin['pose']
    t.finish()
    return moves


if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=STAGES)
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    args=parser.parse_args()
    url=args.url or ('http://127.0.0.1:5081' if args.action=='before' else 'http://127.0.0.1:7304')
    folder=args.folder/args.action/'tug'
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        journal=[reach(browser,url,folder,w) for w in ('opal-viaduct','montreal','harbor')]
        print(journal,flush=True)
        inputs={m:arrows(browser,url,folder,m) for m in ('webgl','canvas')}
        print(inputs,flush=True)
    write(folder/'controls.json',dict(journal=journal,inputs=inputs))
