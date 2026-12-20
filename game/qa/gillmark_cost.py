"""Compare warm draw times in the same rooms with the same visible actors."""
from argparse import ArgumentParser
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import write
from gillmark_views import WORLD as MARKET, pictures, LOAD, OPEN
from wellmark_timings import TIME, paired

# Reuse the synchronised drawing and readback probe with actual remote players.
assert TIME.count('frame,[],yaw') == 1
DRAW = TIME.replace('frame,[],yaw', 'frame,window.cast,yaw')
# Keep the same positions and cast. Keep the eye height fixed at both zoom levels.
VANTAGES = {key: dict(camera=pose, actors=[])
            for key,pose in pictures().items() if key in ('west','east','south')}
# The recorded return at tick 32, level stance in the workshop.
VANTAGES['return'] = dict(
    camera=dict(x=49.05806598128993,y=0,z=-11.177524348865608,yaw=-1.8850898409627794,low=False),
    actors=[dict(id='c1',x=44.71,y=0,z=-12.98,team='cyan',yaw=1.189436707568772,
                 crouching=False,grounded=True,modelId='wayfinder',walkPhase=0,
                 walkAmount=0,activeSlot=19,activeSkinId='m4a4-base')])
DRAW = DRAW.replace('crouching:zoom===2', 'crouching:pose.low')


def capture(browser, urls, reverse):
    pages, editions, rows = {}, {}, []
    load = LOAD.replace('view.art.skyline','view.art?.skyline').replace('640px;height:360px','800px;height:450px')
    for n in (reverse, 1-reverse):
        page = pages[n] = browser.new_page()
        page.goto(urls[n].rstrip('/')+'/health')
        page.evaluate(OPEN)
        editions[n] = page.evaluate(load, MARKET)
        assert page.evaluate('!!view.depot.mechanics.crewOutfit')
    for i,(name, view) in enumerate(VANTAGES.items()):
        for p in pages.values():
            p.evaluate("""players=>{
              for(const p of players){
                if(view.layout.blocks.some(b=>Math.abs(p.x-b.x)<b.w/2+.45 && Math.abs(p.z-b.z)<b.d/2+.45))
                  throw Error('Blocked '+p.id);
              }
              window.cast=players;
            }""",view['actors'])
        for tier in (1,.5,0):
            for zoom in (1,2):
                args=dict(pose=view['camera'],zoom=zoom,tier=tier,swing=False)
                for p in pages.values():
                    p.evaluate(DRAW,dict(args,first=-4,count=4))
                for block in range(6):
                    start=(block+i+reverse+zoom)%2
                    row=dict(view=name,zoom=zoom,lead=start,tier=tier,loadedFirst=reverse,first=block*6)
                    for n in (start,1-start):
                        row[('before','after')[n]]=pages[n].evaluate(DRAW,dict(args,first=row['first'],count=6))
                    rows.append(row)
    return [editions[0],editions[1]],rows


def report(args):
    samples=[]
    with sync_playwright() as pw:
        for reverse in (0,1):
            with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                versions, rows = capture(browser, [args.before,args.after], reverse)
                if reverse:
                    assert versions==original
                else:
                    original=versions
                samples.extend(rows)
                print(reverse,paired(rows),flush=True)
                version=browser.version
    by_view={}
    for name in VANTAGES:
        sub=[s for s in samples if s['view']==name]
        stats=by_view[name]=paired(sub)
        assert stats['blocks']==72
        for k in ('lead','loadedFirst'):
            stats[k]={str(v):paired([s for s in sub if s[k]==v]) for v in (0,1)}
    return dict(browser=version,revisions=versions,views=VANTAGES,size=[800,450],summary=paired(samples),
                byView=by_view,samples=samples)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output',type=Path)
    options=parser.parse_args()
    write(options.output,report(options))
