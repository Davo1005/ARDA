"""Recheck a pinned postcard at both ends as the touch viewport rotates."""
from bridgeview_touch_edges import CASES, SAMPLES
from bridgeview_touch_report import check
from wayfinder_posts import (Journal, ROUTE, SIZES, SECTORS, options, probe, rotate, same_camera,
                             slug, sync_playwright, write)

PORTS=tuple(dict.fromkeys([*SIZES,*SAMPLES]))

def crop(state):
    return {k:state[k] for k in ('scroll','readable','pin','recent','filter','atlas','statusBox')}


def survey(browser,url,key,folder):
    t=Journal(browser,url,key,folder)
    base=slug(t.name)
    t.tap('inspect-frontline')
    route=t.page.evaluate(ROUTE)
    issues=[]
    controls=[]
    scrolls=[]
    for leg,caption in [('near',route[0]),('far',route[2])]:
        pic=t.save(base+'-'+leg+'.png',caption)
        t.show_card(caption)
        rotate(t,SIZES[1])
        t.pin(t.probe())
        origin=None
        for size in PORTS:
            rotate(t,size)
            row=probe(t,leg+'-pinned')
            state=crop(t.probe())
            state['statusTextEdge']=t.page.evaluate("""()=>{
                const j=document.getElementById('field-journal'), el=document.getElementById('journal-pin-status');
                const r=document.createRange(); r.selectNodeContents(el);
                const box=j.getBoundingClientRect();
                const right=box.left+j.clientLeft+j.clientWidth, bottom=box.top+j.clientTop+j.clientHeight;
                return Math.min(...[...r.getClientRects()].map(b=>Math.min(b.left-box.left-j.clientLeft,
                    b.top-box.top-j.clientTop,right-b.right,bottom-b.bottom)));
            }""")
            controls.append(state)
            assert row['filter']=='postcard'
            if origin is None:
                origin=row['pose']
            assert same_camera(origin,row['pose'])
            problems=[k for k in ('pin','recent','filter','atlas','statusBox') if
                      state[k]['edge']<-.5 or state[k]['visible']!=9 or not state[k]['fit']]
            # Pinned-list rows have no ID. Like the places list, they scroll inside the journal.
            visible=dict(row)
            for keyname in ('tapMiss','outside'):
                visible[keyname]=[x for x in row[keyname] if x is not None]
            flags=[k for k,v in check(visible).items() if v]
            if flags or problems or not state['readable']:
                issues.append([size,leg,flags,problems,state['readable']])
                if len(issues)<=3:
                    t.photo(f'{base}-{leg}-{size[0]}-miss.jpg')
            elif key=='opal-viaduct' and leg=='far' and size[0] in (320,568):
                t.photo(f'{base}-{leg}-{size[0]}.jpg')
        rotate(t,SIZES[0])
        t.export(pic)
        t.remove()
        t.choose('all')
        assert t.probe()['scroll']==[0,0]
        t.tap('journal-toggle')
        t.tap('journal-toggle')
        assert t.probe()['scroll']==[0,0]
        journal=t.page.locator('#field-journal')
        journal.evaluate('e=>e.scrollBy(0,47)')
        start=t.probe()['scroll'][1]
        t.tap('journal-toggle')
        t.tap('journal-toggle')
        end=t.probe()['scroll'][1]
        scrolls.append([start,end])
        t.choose('postcard')
        t.choose('all')
        assert t.probe()['scroll']==[0,0]
        t.tap('journal-toggle')
        t.tap('inspect-frontline')
        if leg=='near':
            t.tap('inspect-frontline')
    write(folder/(base+'.json'),dict(t.finish(),controls=controls,issues=issues,scrolls=scrolls))
    print(base,len(issues),scrolls,issues[:4],flush=True)


if __name__=='__main__':
    args=options(__doc__)
    folder=args.folder/args.side/'edges'
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for key in args.sectors or CASES:
            if args.resume and (folder/(slug(SECTORS[key]['name'])+'.json')).exists():
                continue
            survey(browser,args.url,key,folder)
