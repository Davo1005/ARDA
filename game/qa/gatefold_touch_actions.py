"""Pin actual entry photos, export and remove them, then repeat across Frostwheel."""
from place_postcard_check import download_journal_copy
from wayfinder_posts import ROUTE,expect
from gatefold_touch import (Journal,PRIORITY,SECTORS,WIDE,args_for,inspect,
                            rotate,same_camera,slug,sync_playwright,write)

CASES=(*PRIORITY,*(k for k in SECTORS if k not in PRIORITY))
ROTATIONS=(WIDE,(320,568),(640,360),(844,390),(512,320))
TEXT="""()=>{
    const j=document.getElementById('field-journal'), s=document.getElementById('journal-pin-status');
    const r=document.createRange();r.selectNodeContents(s);
    const box=j.getBoundingClientRect(),right=box.left+j.clientLeft+j.clientWidth,
          bottom=box.top+j.clientTop+j.clientHeight;
    return Math.min(...[...r.getClientRects()].map(b=>Math.min(b.left-box.left-j.clientLeft,
        b.top-box.top-j.clientTop,right-b.right,bottom-b.bottom)));
}"""


def exercise(t,leg,caption):
    base=slug(t.name)+'-'+leg
    scale=(512,320) if leg in ('near','far') else WIDE
    rotate(t,scale)
    row=inspect(t,leg)
    card=t.save(base+'.png',caption)
    assert card['frame']==row['frame']
    label=row['heading'].removeprefix('Explore ')+(' · '+caption if caption else '')
    t.tap('journal-toggle')
    t.choose('postcard')
    expect(t.page.locator('#journal-postcard-label')).to_have_text(label)
    status=t.pin(t.probe())
    checks=[]
    for size in ROTATIONS:
        rotate(t,size)
        shot=None
        if t.name=='Frostwheel' and size==(512,320) or t.name=='Opal Viaduct' and size==WIDE:
            shot=base+'-pinned.jpg'
        elif t.name in ('Frostwheel','Opal Viaduct') and size==(320,568):
            shot=base+'-tall.jpg'
        record=inspect(t,leg+'-pinned',shot)
        assert same_camera(row['pose'],record['pose'])
        pin=t.probe()
        state={k:pin[k] for k in ('scroll','readable','pin','recent','filter','atlas','statusBox')}
        state.update(size=list(size),text=t.page.evaluate(TEXT))
        checks.append(state)
    rotate(t,scale)
    p=t.page
    opened=p.locator('#journal-pins li:first-child button:first-child')
    opened.tap()
    expect(p.locator('#postcard-preview-label')).to_have_text(label)
    p.locator('#postcard-preview-image').evaluate('img=>img.decode()')
    download_journal_copy(p,card,lambda b:b.tap())
    t.tap('postcard-preview-close')
    expect(opened).to_be_focused()
    t.remove()
    t.choose('all')
    scroll=t.probe()['scroll']
    t.tap('journal-toggle')
    back=inspect(t,leg+'-restored')
    assert same_camera(row['pose'],back['pose'])
    return dict(leg=leg,initial=status['initial'],ready=status['ready'],checks=checks,reset=scroll)


def capture(browser,url,key,folder):
    t=Journal(browser,url,key,folder,size=WIDE)
    visits=[exercise(t,'entry',None)]
    if t.name=='Frostwheel':
        route=t.page.evaluate(ROUTE)
        t.tap('inspect-frontline')
        visits.append(exercise(t,'near',route[0]))
        t.tap('inspect-frontline')
        t.tap('inspect-frontline')
        visits.append(exercise(t,'far',route[2]))
        t.tap('inspect-frontline')
        assert same_camera(t.rows[0]['pose'],inspect(t,'return')['pose'])
    data=dict(t.finish(),visits=visits)
    write(folder/(slug(t.name)+'.json'),data)
    print(t.name,[(v['leg'],v['initial']['pin']['edge'],v['checks'][-1]['text']) for v in visits],flush=True)


if __name__=='__main__':
    args=args_for(__doc__)
    folder=args.folder/args.side/'actions'
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        keys=args.sectors or CASES
        if args.batch is not None:
            keys=keys[args.batch::3]
        for key in keys:
            if args.resume and (folder/(slug(SECTORS[key]['name'])+'.json')).exists():
                continue
            capture(browser,args.url,key,folder)
