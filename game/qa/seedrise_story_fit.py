"""Explore the older desktop footer overflow with a temporary stylesheet."""
from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile
from seedrise_story import FIT, GOLD, SHARD, ROOT, SCRATCH, digest, read, write

TRIAL = """@media (pointer: fine) {
  #inspect-panel[open]:not(.expanded-view):has(#inspect-repair[data-stage]):has(#inspect-story-other[hidden]) {
    display: flex;
    flex-direction: column;
    & > :not(.inspection-frame) { flex: none; }
    & .inspection-frame { flex: 0 1 auto; min-height: 64px; }
  }
}"""
SIZES = [(900,700),(960,800),(1120,790),(1280,720),(1440,900)]
RECORD = """() => {
  const panel=document.querySelector('#inspect-panel'), c=document.querySelector('#inspect-view');
  const targets=[...panel.querySelectorAll('button,select')].filter(b=>b.getClientRects().length);
  return {pose:visit, frame:[c.width,c.height], overflow:panel.scrollHeight-panel.clientHeight,
    horizontal:panel.scrollWidth-panel.clientWidth,
    offscreen:targets.filter(el=>{
      const r=el.getBoundingClientRect();
      return !el.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
    }).map(el=>el.id)};
}"""


def record(browser,url,folder):
    from playwright.sync_api import expect
    from platform_tour_check import OBSERVE
    from goldleaf_tour_check import STOPS
    page=browser.new_page(viewport=dict(width=1120,height=790),reduced_motion='reduce')
    errors,rows,photos=[],[],{}
    page.set_default_timeout(10000)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url.rstrip('/')+'/?world=seoul',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').press('Enter')
    page.evaluate(OBSERVE)
    page.locator('#inspect-lobby').press('Enter')
    page.wait_for_function("window.arena?.world==='seoul' && window.visit?.zoom===false")
    style=page.add_style_tag(content=TRIAL)

    def measure(step,width,trial):
        style.evaluate("(s,b)=>s.media=b?'all':'not all'",trial)
        page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))")
        data=page.evaluate(RECORD)
        if step=='repair' and width==1120 and data['pose']['zoom']:
            file=folder/('trial-fit.jpg' if trial else 'installed-fit.jpg')
            page.screenshot(path=file,quality=92)
            photos[file.name]=digest(file)
        return data

    def inspect(step):
        for zoom in (True,False):
            for width,height in SIZES:
                page.set_viewport_size(dict(width=width,height=height))
                old=measure(step,width,False)
                test=measure(step,width,True)
                assert old['pose']['zoom']==zoom
                rows.append(dict(step=step,size=[width,height],installed=old,trial=test))
            page.locator('#inspect-magnify').press('Enter')

    for index,(label,step) in enumerate(SHARD+FIT+[('Sow seeds','grow'),('Start again','start')]+GOLD[1:]):
        control=page.locator('#inspect-story-other' if label=='Start again' or step=='paint' else '#inspect-story')
        expect(control).to_have_text(label)
        control.press('Enter')
        expect(page.locator('#inspect-arrival-text')).to_contain_text(STOPS[step][0]+' · ')
        if index!=6:
            inspect(step)
    assert not errors
    revision=page.evaluate('arena.mapRevision')
    page.close()
    return dict(revision=revision,selector=TRIAL,rows=rows,photos=photos,errors=errors)


def verify(folder):
    report=read(folder/'fit.json')
    assert report['selector']==TRIAL and not report['errors']
    assert report['revision']==read(ROOT/'tour.json')['builds']['after'][0]['revision']
    assert set(report['photos'])=={'installed-fit.jpg','trial-fit.jpg'}
    for name,sha in report['photos'].items():
        assert digest(folder/name)==sha
    stops={'start','shard','supplies','stamp','repair','grow','paint','pieces'}
    cases={(r['step'],tuple(r['size']),r['installed']['pose']['zoom']) for r in report['rows']}
    assert len(report['rows'])==80 and cases=={
        (step,size,zoom) for step in stops for size in SIZES for zoom in (True,False)}
    for entry in report['rows']:
        a,b=entry['installed'],entry['trial']
        first,second=a['pose'],b['pose']
        assert dict(first,yaw=second['yaw'])==second and abs(first['yaw']-second['yaw'])<1e-10
        assert a['frame'][0]==b['frame'][0] and b['frame'][1]>=120
        assert not a['horizontal'] and not b['horizontal']
        assert not b['overflow'] and not b['offscreen'],entry
        if entry['step'] in ('start','grow'):
            assert not a['overflow'] and a['frame']==b['frame']
        else:
            assert a['overflow']>0 and a['frame'][1]>b['frame'][1]
    values=[r['installed']['overflow'] for r in report['rows'] if r['installed']['overflow']]
    print(len(values),'of',len(report['rows']),'needed scrolling, range',min(values),max(values))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','seal','verify'))
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    parser.add_argument('--folder',type=Path,default=SCRATCH/'fit')
    args=parser.parse_args()
    if args.action=='capture':
        from playwright.sync_api import sync_playwright
        args.folder.mkdir(parents=True,exist_ok=True)
        with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            write(args.folder/'fit.json',record(browser,args.url,args.folder))
        verify(args.folder)
    else:
        if args.action=='seal':
            verify(args.folder)
            for filename in ('fit.json','installed-fit.jpg','trial-fit.jpg'):
                copyfile(args.folder/filename,ROOT/filename)
        verify(ROOT)
