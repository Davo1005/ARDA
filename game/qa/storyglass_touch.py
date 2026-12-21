"""Touch every Storyglass opening and rotate with its journal open."""
from argparse import ArgumentParser
from pathlib import Path

from gatefold_touch import (Journal,SECTORS,STAGES,WIDE,inspect,manifest,rotate,
                            same_camera,slug,sync_playwright,write)
from gatefold_touch_safe import READ
from gatefold_story import FIRST

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/storyglass/touch'
SCRATCH=Path('.local-check/storyglass-touch')
PORTS=(WIDE,(320,568),(844,390),(640,360),(699,320),(700,320),(512,320))
INSETS=(((568,320),(8,16,12,16)),((390,844),(47,0,34,0)),((844,390),(0,47,21,47)))
EXAMPLES=('opal-viaduct','harbor','seoul','cloudbell-conservatory','saffron-tideworks','salt-archive')
BRANCHES="""()=>Object.fromEntries([...document.querySelectorAll('.story-actions button')].filter(b=>b.offsetWidth)
    .map(b=>[b.id.replace('inspect-',''),b.innerText]))"""


def set_insets(t,session,values=None):
    fields=dict(zip(('top','right','bottom','left'),values or ()))
    session.send('Emulation.setSafeAreaInsetsOverride',dict(insets=fields))
    assert t.page.evaluate(READ)==list(values or (0,0,0,0))


def examine(t,session,branch,index):
    base=slug(t.name)
    panel=branch+'-'+str(index)
    origin=inspect(t,panel+'-start')
    assert origin['clue']
    t.tap('journal-toggle')
    for changed in (False,True):
        zoom=bool(origin['pose']['zoom'])!=changed
        if changed:
            t.tap('inspect-magnify')
        level=None
        label=panel+('-2x' if zoom else '-1x')
        for size,insets in [*((s,None) for s in PORTS),*INSETS]:
            rotate(t,size)
            if insets:
                set_insets(t,session,insets)
            photo=None
            if size==WIDE and panel=='story-1' and not changed and not insets:
                photo=base+'.jpg'
            elif t.world in EXAMPLES and not changed and (size==(320,568) or size==WIDE):
                photo=f'{base}-{label}-{size[0]}'+('-safe' if insets else '')+'.jpg'
            row=inspect(t,label+('-safe' if insets else ''),photo,insets or (0,0,0,0))
            assert row['filter']=='all',(t.name,panel,row['filter'])
            if level is None:
                level=row['pose']
            assert level['zoom']==zoom and same_camera(level,row['pose'])
            if not changed:
                assert same_camera(origin['pose'],row['pose']),(origin['pose'],row['pose'])
            assert row['clue']==origin['clue']
        set_insets(t,session)
        rotate(t,WIDE)
        t.settle()
    t.tap('inspect-magnify')
    t.tap('journal-toggle')
    restored=inspect(t,panel+'-restored')
    assert same_camera(origin['pose'],restored['pose'])
    assert origin['clue']==restored['clue'] and origin['choices']==restored['choices']


def run(browser,url,key,folder):
    t=Journal(browser,url,key,folder,size=WIDE)
    session=t.page.context.new_cdp_session(t.page)
    base=slug(t.name)
    start=inspect(t,'entry')
    branches=t.page.evaluate(BRANCHES)
    assert 'story' in branches
    for branch in branches:
        t.tap('inspect-'+branch)
        examine(t,session,branch,1)
        t.tap('inspect-story')
        examine(t,session,branch,2)
        t.tap('inspect-frontline')
        home=inspect(t,branch+'-return')
        assert same_camera(start['pose'],home['pose'])
        assert branches==t.page.evaluate(BRANCHES)
    session.detach()
    data=dict(t.finish(),branches=branches)
    write(folder/(base+'.json'),data)
    print(base,len(branches),[(r['step'],r['frame'][1],r['overflow'][1],len(r['tapMiss']))
        for r in data['rows'] if r['size']==list(WIDE) and r['step'].endswith('-1x')],flush=True)


def args_for(description):
    p=ArgumentParser(description=description)
    p.add_argument('side',choices=STAGES)
    p.add_argument('--url')
    p.add_argument('--folder',type=Path,default=SCRATCH)
    p.add_argument('--sectors',nargs='+',choices=SECTORS)
    p.add_argument('--batch',type=int,choices=(0,1,2))
    p.add_argument('--resume',action='store_true')
    args=p.parse_args()
    args.url=args.url or ('http://127.0.0.1:5081' if args.side=='before' else 'http://127.0.0.1:7312')
    return args


if __name__=='__main__':
    args=args_for(__doc__)
    folder=args.folder/args.side/'webgl'
    folder.mkdir(exist_ok=True,parents=True)
    keys=args.sectors or [*FIRST,*(k for k in SECTORS if k not in FIRST)]
    if args.batch is not None:
        keys=keys[args.batch::3]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for key in keys:
            if args.resume and (folder/(slug(SECTORS[key]['name'])+'.json')).exists():
                continue
            run(browser,args.url,key,folder)
