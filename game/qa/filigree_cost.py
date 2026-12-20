"""Measure the lamp upright alongside an independent copy of the unchanged player."""
from argparse import ArgumentParser
from itertools import permutations
from pathlib import Path

from playwright.sync_api import sync_playwright

from bluewire_views import WORLD, LOAD, OPEN, pictures, write
from wellmark_timings import TIME, paired

# Every page draws first, middle and last twice per pose, zoom and tier.
ORDERS=list(permutations(('before','after','control')))
VIEWS={k:v for k,v in pictures().items() if v['y']==0}


def capture(browser, before, after, reverse):
    pages, editions, rows = {}, {}, []
    load = LOAD.replace('view.art.skyline','view.art?.skyline').replace('640px;height:360px','800px;height:450px')
    for tag in ORDERS[-1 if reverse else 0]:
        page = pages[tag] = browser.new_page()
        changed = tag=='after'
        page.goto((after if changed else before).rstrip('/')+'/health')
        page.evaluate(OPEN)
        editions[tag] = page.evaluate(load, WORLD)
        faces=page.evaluate('view.scene.meshes.find(m=>m.id==="fanlight-frame").faces.length')
        assert faces==(304 if changed else 298)
    assert editions['before']==editions['control']!=editions['after']
    for i,(name,view) in enumerate(VIEWS.items()):
        for page in pages.values():
            assert page.evaluate("""p=>(view.floorAt.heightAt.supportAt(p.x,p.z)??0)===0 &&
                !view.layout.blocks.some(b=>Math.abs(p.x-b.x)<.45+b.w/2 &&
                Math.abs(p.z-b.z)<.45+b.d/2)""",view)
        for tier in (1,.5,0):
            for zoom in (1,2):
                args=dict(pose=view,zoom=zoom,tier=tier,swing=False)
                for page in pages.values():
                    page.evaluate(TIME,dict(args,first=-4,count=4))
                for block in range(6):
                    order=ORDERS[(block+i+zoom)%6]
                    if reverse:
                        order=order[::-1]
                    row=dict(view=name,zoom=zoom,order=order,tier=tier,reverse=reverse,first=block*6)
                    for tag in order:
                        row[tag]=pages[tag].evaluate(TIME,dict(args,first=row['first'],count=6))
                    rows.append(row)
        print(name,reverse,flush=True)
    return editions,rows


def summarize(rows):
    return dict(game=paired(rows),control=paired([dict(r,after=r['control']) for r in rows]))


def report(args):
    samples=[]
    with sync_playwright() as pw:
        for reverse in (False,True):
            with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                revisions,rows=capture(browser,args.before,args.after,reverse)
                if samples:
                    assert revisions==original
                else:
                    original=revisions
                samples.extend(rows)
                version=browser.version
    summary=summarize(samples)
    print(summary,flush=True)
    return dict(browser=version,revisions=revisions,views=VIEWS,size=[800,450],summary=summary,
                byView={k:summarize([r for r in samples if r['view']==k]) for k in VIEWS},samples=samples)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output',type=Path)
    write_args=parser.parse_args()
    write(write_args.output,report(write_args))
