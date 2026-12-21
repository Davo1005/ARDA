"""Download, pin, rotate, reopen, re-export and remove first and second story postcards."""
from gatefold_touch_actions import TEXT
from storyglass_touch import (Journal,SECTORS,WIDE,args_for,inspect,rotate,same_camera,
                              slug,sync_playwright,write)

CASES={'harbor':'story','opal-viaduct':'hall','seoul':'story','saffron-tideworks':'thread',
       'cloudbell-conservatory':'thread','reedline-conservatory':'story'}
SIZES=(WIDE,(320,568),(844,390))


def action(t,leg):
    base=slug(t.name)+'-'+leg
    origin=inspect(t,leg)
    caption=origin['clue'].split(' · ')[0]
    pic=t.save(base+'.png',caption)
    assert pic['frame']==origin['frame']
    pin=t.pin(t.show_card(caption))
    checks=[]
    for size in SIZES:
        rotate(t,size)
        shot=None
        if t.world in ('opal-viaduct','cloudbell-conservatory','saffron-tideworks') and size in (WIDE,(320,568)):
            shot=f'{base}-{size[0]}.jpg'
        row=inspect(t,leg+'-pinned',shot)
        assert same_camera(origin['pose'],row['pose'])
        state=t.probe()
        checks.append(dict(size=list(size),text=t.page.evaluate(TEXT),**{
            k:state[k]for k in ('pin','recent','statusBox','atlas','filter','scroll','readable')}))
    rotate(t,WIDE)
    t.export(pic)
    t.remove()
    t.choose('all')
    scroll=t.probe()['scroll']
    t.tap('journal-toggle')
    assert same_camera(origin['pose'],inspect(t,leg+'-restored')['pose'])
    return dict(leg=leg,initial=pin['initial'],ready=pin['ready'],reset=scroll,checks=checks)


def visit(browser,url,key,folder):
    branch=CASES[key]
    t=Journal(browser,url,key,folder,size=WIDE)
    entry=inspect(t,'entry')
    t.tap('inspect-'+branch)
    first=action(t,branch+'-1')
    t.tap('inspect-story')
    second=action(t,branch+'-2')
    t.tap('inspect-frontline')
    assert same_camera(entry['pose'],inspect(t,'return')['pose'])
    write(folder/(slug(t.name)+'.json'),dict(t.finish(),visits=[first,second]))
    print(t.name,[(v['initial']['pin']['edge'],[s['text']for s in v['checks']]) for v in (first,second)],flush=True)


if __name__=='__main__':
    args=args_for(__doc__)
    folder=args.folder/args.side/'actions'
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for key in args.sectors or CASES:
            if args.resume and (folder/(slug(SECTORS[key]['name'])+'.json')).exists():
                continue
            visit(browser,args.url,key,folder)
