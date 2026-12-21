"""Check the enlarged postcard control in both orientations, then return to entry."""
from gatefold_touch import (Journal,PRIORITY,WIDE,args_for,inspect,rotate,same_camera,
                            slug,sync_playwright,write)

CASES=(*PRIORITY,'stockholm')


def check(browser,url,key,folder):
    t=Journal(browser,url,key,folder,size=WIDE)
    base=slug(t.name)
    initial=inspect(t,'entry')
    t.tap('inspect-expand')
    for size in (WIDE,(320,568)):
        rotate(t,size)
        row=inspect(t,'expanded')
        assert row['expanded'] and same_camera(initial['pose'],row['pose'])
        button=next(b for b in row['buttons'] if b[0]=='inspect-postcard')
        assert button[1]>=44 and button[2]>=44
        assert not row['tapMiss'] and not row['overlaps'] and not row['clipped']
        pic=t.save(f'{base}-{size[0]}.png',None)
        assert pic['frame']==row['frame']
    rotate(t,WIDE)
    t.tap('inspect-expand')
    back=inspect(t,'restored')
    assert same_camera(initial['pose'],back['pose']) and initial['frame']==back['frame']
    write(folder/(base+'.json'),t.finish())
    print(base,button,flush=True)


if __name__=='__main__':
    args=args_for(__doc__)
    folder=args.folder/args.side/'expanded'
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for key in args.sectors or CASES:
            check(browser,args.url,key,folder)
