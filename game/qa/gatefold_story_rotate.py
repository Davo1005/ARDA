"""Check safe areas while rotating with the journal open and with the camera enlarged."""
from argparse import ArgumentParser
from pathlib import Path
from gatefold_story import Entrance, SCRATCH, STAGES, FIRST

CASES=(*FIRST,'depot','cloudbell-conservatory')
SIZES=((390,844),(568,320),(640,360),(699,320),(700,320),(812,375),(844,390))
CLIP="""([left,right,top,bottom])=>{
  const get=id=>document.getElementById(id),panel=get('inspect-panel');
  const targets=[...panel.querySelectorAll('button,select')].filter(b=>b.offsetWidth&&!b.closest('#journal-places'));
  const check=e=>{
    const r=e.getBoundingClientRect();
    return r.left>=left-.5&&r.right<=innerWidth-right+.5&&r.top>=top-.5&&r.bottom<=innerHeight-bottom+.5;
  };
  return {cutout:targets.filter(b=>!check(b)).map(b=>b.id||b.dataset.key),
    frameSafe:check(get('inspect-view')),hintSafe:check(get('inspect-hint'))};
}"""


def rotate(browser,url,folder,world):
    t=Entrance(browser,url,world,folder,'canvas',True)
    p=t.page
    cdp=p.context.new_cdp_session(p)
    for opened in [False,True]:
        if opened:
            t.tap('journal-toggle')
        for w,h in SIZES:
            sides=(44,44,0,21) if w>h else (0,0,44,21)
            cdp.send('Emulation.setSafeAreaInsetsOverride',dict(insets=dict(zip(('left','right','top','bottom'),sides))))
            key=('open' if opened else 'closed')+str(w)
            scene=t.snap(key,(w,h))
            scene.update(p.evaluate(CLIP,sides))
    cdp.send('Emulation.setSafeAreaInsetsOverride',dict(insets={}))
    cdp.detach()
    t.tap('journal-toggle')
    t.snap('ordinary',(568,320))
    t.press('expand')
    t.snap('full')
    t.press('magnify')
    t.snap('enlarged',(320,568))
    t.press('expand')
    t.snap('back',(568,320))
    result=t.report()
    print(t.key,[(k,r['overflow'],r['cutout']) for k,r in result['rows'].items()
                 if 'cutout' in r and (any(r['overflow']) or r['cutout'] or not r['hint'])][:2],flush=True)


if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('side',choices=STAGES)
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--sectors',choices=CASES,nargs='+')
    args=parser.parse_args()
    folder=args.folder/args.side/'rotate'
    folder.mkdir(exist_ok=True,parents=True)
    url=args.url or ('http://127.0.0.1:5081' if args.side=='before' else 'http://127.0.0.1:7310')
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as b:
        for key in args.sectors or CASES:
            rotate(b,url,folder,key)
