"""Keyboard route, camera, footer and journal checks on raised crossings."""
import argparse
from pathlib import Path
from chartfold_clue import Tour, SECTORS, slug, digest, write, STAGES, MODES

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/bridgeview/keys'
SCRATCH=Path('.local-check/bridgeview-keys')
SIZES={1120:790,900:640,800:500}
READ="""async()=>{
  await new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)));
  const by=id=>document.getElementById(id),p=by('inspect-panel'),frame=by('inspect-view'),j=by('field-journal');
  const box=e=>e.getBoundingClientRect(),r=box(p),f=box(frame);
  const left=r.x+p.clientLeft,top=r.y+p.clientTop,right=left+p.clientWidth,bottom=top+p.clientHeight;
  const inside=b=>b.x>=left-.5&&b.right<=right+.5&&b.top>=top-.5&&b.bottom<=bottom+.5;
  const center=(e,b)=>e.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2));
  const lines=e=>{const range=document.createRange();range.selectNodeContents(e);return [...range.getClientRects()]};
  const full=e=>{const text=lines(e);return text.length>0&&text.every(b=>inside(b)&&center(e,b))};
  const active=[...p.querySelectorAll('button,select')].filter(b=>b.offsetWidth&&!b.closest('#journal-places'));
  const ids=fn=>active.filter(fn).map(b=>b.id);
  const hint=by('inspect-hint'),clue=by('inspect-arrival-text');
  return {pose:visit,frame:[frame.width,frame.height],view:[Math.round(f.width),Math.round(f.height)],
      canvas:inside(f),height:Math.round(bottom-f.bottom),hint:full(hint),hintEdge:Math.round(bottom-box(hint).bottom),
      readable:full(clue),clue:clue.textContent,help:hint.textContent,scroll:p.scrollTop,
      overflow:[p.scrollWidth-p.clientWidth,p.scrollHeight-p.clientHeight],
      controls:active.map(b=>b.id),missed:ids(b=>!center(b,box(b))),cut:ids(b=>!inside(box(b))),
      clipped:ids(b=>b.scrollWidth>b.clientWidth+1||b.scrollHeight>b.clientHeight+1),
      keyboard:ids(b=>b.tabIndex<0||b.disabled||!(b.innerText.trim()||b.getAttribute('aria-label')||b.title)),
      journal:j.hidden?null:by('journal-filter').value,journalHeight:j.offsetHeight,
      focus:document.activeElement.id,reverse:by('inspect-reverse').innerText,
      platform:by('inspect-platform').offsetWidth?by('inspect-platform').innerText:null,
      renderer:scenicFrame.software?'canvas':'webgl'};
}"""


def capture(browser,url,folder,world,mode):
    name=SECTORS[world]['name']
    key=slug(name)
    t=Tour(browser,url,world,folder,mode,False,reduced=mode=='canvas')
    p=t.page
    rows={}
    revision=p.evaluate('arena.mapRevision')

    def press(s):
        t.tap('inspect-'+s)

    def snap(label,photo=False):
        row=rows[label]=p.evaluate(READ)
        assert row['renderer']==mode,(label,row)
        if photo:
            path=folder/(key+'.jpg')
            p.screenshot(path=path,quality=84)
            row['photo']=digest(path)
        return row

    def resize(w):
        if p.viewport_size['width']!=w:
            p.set_viewport_size(dict(width=w,height=SIZES[w]))

    snap('start')
    press('frontline')
    press('frontline')
    for direction in ('forward','reverse'):
        if direction=='reverse':
            press('reverse')
        for w in SIZES:
            resize(w)
            tag=f'{direction}-{w}-'
            snap(tag+'one',mode=='webgl' and w==1120 and direction=='reverse')
            press('magnify')
            snap(tag+'two')
            t.tap('journal-toggle')
            snap(tag+'openTwo')
            press('magnify')
            snap(tag+'openOne')
            t.tap('journal-toggle')
        resize(1120)
        snap(direction+'-closed')
        press('magnify')
        press('cover')
        relay=snap(direction+'-cover')
        if relay['platform']:
            press('platform')
            snap(direction+'-sign')
        press('district')
        snap(direction+'-return')
        press('magnify')
    press('frontline')
    snap('far')
    press('frontline')
    snap('end')
    t.finish()
    result=dict(world=world,name=name,revision=revision,renderer=mode,rows=rows)
    write(folder/(key+'.json'),result)
    print(mode,key,[(label,row['overflow'][1],row['hintEdge'],row['frame'][1],row['missed']) for label,row in rows.items() if label.startswith('reverse-') and label.endswith(('one','openOne'))],flush=True)
    return result


def run(args):
    from playwright.sync_api import sync_playwright
    url=args.url or ('http://127.0.0.1:5081' if args.side=='before' else 'http://127.0.0.1:7306')
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for mode in args.modes:
            folder=args.folder/args.side/mode
            folder.mkdir(parents=True,exist_ok=True)
            for world in args.sectors or ['harbor',*(w for w in SECTORS if w!='harbor')]:
                if args.resume and (folder/(slug(SECTORS[world]['name'])+'.json')).exists():
                    continue
                capture(browser,url,folder,world,mode)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('side',choices=STAGES)
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--sectors',choices=SECTORS,nargs='+')
    parser.add_argument('--modes',choices=MODES,nargs='+',default=MODES)
    parser.add_argument('--resume',action='store_true')
    run(parser.parse_args())
