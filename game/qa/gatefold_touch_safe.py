"""Use Chrome's native CSS safe-area environment override on open and closed entries."""
from gatefold_touch import (Journal,PRIORITY,SECTORS,WIDE,args_for,inspect,rotate,
                            same_camera,slug,sync_playwright,write)

CASES=(*PRIORITY,*(k for k in SECTORS if k not in PRIORITY))
SAMPLES=(
    ((568,320),(8,16,12,16)),
    ((667,375),(0,20,16,20)),
    ((844,390),(0,47,21,47)),
    ((390,844),(47,0,34,0)),
    ((320,568),(16,0,12,0)),
    ((700,320),(0,24,12,24)),
)
READ="""()=>{
    const el=document.createElement('div');
    document.body.append(el);
    el.style.padding='env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)';
    const p=getComputedStyle(el);
    const values=[p.paddingTop,p.paddingRight,p.paddingBottom,p.paddingLeft].map(parseFloat);
    el.remove();
    return values;
}"""


def survey(browser,url,key,folder):
    t=Journal(browser,url,key,folder,size=WIDE)
    session=t.page.context.new_cdp_session(t.page)
    start=inspect(t,'initial')
    for state in ('closed','open'):
        if state=='open':
            t.tap('journal-toggle')
        for size,insets in SAMPLES:
            rotate(t,size)
            session.send('Emulation.setSafeAreaInsetsOverride',dict(insets=dict(zip(('top','right','bottom','left'),insets))))
            t.settle()
            assert t.page.evaluate(READ)==list(insets)
            shot=None
            if key in ('opal-viaduct','montreal','cloudbell-conservatory'):
                shot=f'{slug(t.name)}-{state}-{size[0]}.jpg'
            row=inspect(t,state,shot,insets)
            assert same_camera(start['pose'],row['pose'])
            assert bool(row['filter'])==(state=='open')
    session.send('Emulation.setSafeAreaInsetsOverride',dict(insets={}))
    session.detach()
    data=t.finish()
    write(folder/(slug(t.name)+'.json'),data)
    print(t.name,[(r['step'],r['size'][0],r['overflow'],r['unsafe'])for r in t.rows[1:] if
                   any(r['overflow']) or r['unsafe'] or r['overlaps'] or not r['safeHint']],flush=True)


if __name__=='__main__':
    args=args_for(__doc__)
    folder=args.folder/args.side/'safe'
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        keys=args.sectors or CASES
        if args.batch is not None:
            keys=keys[args.batch::3]
        for key in keys:
            if args.resume and (folder/(slug(SECTORS[key]['name'])+'.json')).exists():
                continue
            survey(browser,args.url,key,folder)
