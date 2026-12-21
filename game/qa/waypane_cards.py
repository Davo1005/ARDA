"""Compare the entrance immediately after two different story returns in every sector."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/waypane'
CARDS=ROOT/'cards'
KEEP={'switchyard','breakwater','glaze-circuit','rosevault'}
TAGS=('before','after')

# Save within the same task as Return. The next animation callback must not
# be allowed to fix a stale pose, wrong camera scale or wrong image height.
SAVE="""()=>{
  const el=id=>document.getElementById(id);
  el('inspect-frontline').click();
  const c=el('inspect-view');
  window.restoredCard={
    pose:scenicFrame.pose, zoom:el('inspect-magnify').getAttribute('aria-pressed'),
    pixels:[c.width,c.height], css:[c.clientWidth,c.clientHeight],
    focused:document.activeElement===c, brief:!!el('inspect-brief')?.offsetWidth
  };
  el('inspect-postcard').click();
}"""


def read(p):
    return json.loads(p.read_bytes())


def write(p,x):
    p.write_bytes((json.dumps(x,indent=2,ensure_ascii=False)+'\n').encode())


def sectors():
    atlas=read(ROOT/'atlas.json')['sectors']
    return [(k,m) for k,m in zip(atlas,read(ROOT/'panels/manifest.json'),strict=True)]


def visit(browser,base,key,item,path,stage):
    from world_scenic_check import observe
    from place_postcard_check import download
    page=browser.new_page(viewport=dict(width=1120,height=790),reduced_motion='reduce')
    page.set_default_timeout(16000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(base.rstrip('/')+'/?world='+key,wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').press('Enter')
    observe(page)
    page.locator('#inspect-lobby').press('Enter')
    page.wait_for_function('w=>window.scenicFrame?.world===w&&!document.getElementById("inspect-postcard").disabled',arg=key)
    page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
    initial=page.evaluate('scenicFrame')
    where=page.evaluate('placeAtCamera()')
    assert not initial['software']
    row={'sector':item['slug'],'pose':initial['pose'],'revision':initial['revision'],'cards':[]}
    if stage=='after':
        row['badge']=page.evaluate("""()=>{
          const brief=document.querySelector('#inspect-brief');
          const svg=brief.querySelector('svg');
          const box=svg.getBoundingClientRect();
          const paths=Array.from(svg.querySelectorAll('path'));
          return {title:brief.querySelector('strong').textContent,line:brief.querySelector('span').textContent,
              color:getComputedStyle(svg).color,size:[box.width,box.height],
              paths:paths.map(p=>p.getAttribute('d')),lengths:paths.map(p=>p.getTotalLength())};
        }""")
        assert row['badge']['title']==item['name'] and min(row['badge']['lengths'])>0
    for zoom in (1,2):
        if zoom==2:
            page.locator('#inspect-magnify').press('Enter')
        page.locator('#inspect-story').press('Enter')
        page.wait_for_function('document.getElementById("inspect-frontline").textContent==="Return to start"')
        assert not page.locator('#inspect-brief').is_visible()
        dest=path/(item['slug']+f'-{zoom}.png')
        card=download(page,key,where,dest,trigger=lambda:page.evaluate(SAVE))
        view=page.evaluate('restoredCard')
        assert view['focused'] and view['brief']==(stage=='after'),view
        assert view['pose']==card['pose']==initial['pose'],(view,initial)
        assert view['pixels']==view['css']==card['frame'],view
        assert view['zoom']==('true' if zoom==2 else 'false')
        row['cards'].append(dict(file=dest.name,frame=card['frame'],sha256=card['sha256']))
    page.locator('#inspect-close').press('Enter')
    assert not errors,errors
    page.close()
    return row


def capture(url,stage,path):
    from playwright.sync_api import sync_playwright
    path.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for key,item in sectors():
            target=path/(item['slug']+'.json')
            if target.exists():
                continue
            row=visit(browser,url,key,item,path,stage)
            write(target,row)
            print(stage,key,row['cards'][0]['frame'],flush=True)


def seal(path):
    CARDS.mkdir(exist_ok=True)
    pairs=[]
    for key,item in sectors():
        pair={tag:read(path/tag/(item['slug']+'.json')) for tag in TAGS}
        if item['slug'] in KEEP:
            for tag,run in pair.items():
                for card in run['cards']:
                    name=card['file']
                    shutil.copyfile(path/tag/name,CARDS/(tag+'-'+name))
        pairs.append(pair)
    write(CARDS/'cards.json',pairs)


def verify():
    pairs=read(CARDS/'cards.json')
    assert len(pairs)==24
    assert len({r['after']['badge']['paths'][0] for r in pairs})==24
    assert len({r['after']['badge']['line'] for r in pairs})==24
    atlas=read(ROOT/'atlas.json')['sectors']
    for pair,(key,item) in zip(pairs,sectors(),strict=True):
        a,b=[pair[tag] for tag in TAGS]
        assert a['pose']==b['pose'] and a['revision']==b['revision']==atlas[key]['after']
        assert a['sector']==b['sector']==item['slug'] and item['name']==b['badge']['title']
        assert b['badge']['size']==[46,46] and min(b['badge']['lengths'])>0
        for tag in TAGS:
            cards=pair[tag]['cards']
            assert len(cards)==2 and cards[0]['sha256']!=cards[1]['sha256']
            if item['slug'] in KEEP:
                for card in cards:
                    assert sha256((CARDS/(tag+'-'+card['file'])).read_bytes()).hexdigest()==card['sha256']
    print('48 same-click return cards on each release and 24 distinct signs verified.')


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=(*TAGS,'seal','verify'))
    ap.add_argument('--scratch',type=Path,default=Path('.local-check/waypane-cards'))
    ap.add_argument('--url')
    args=ap.parse_args()
    if args.action in TAGS:
        capture(args.url,args.action,args.scratch/args.action)
    else:
        if args.action=='seal':
            seal(args.scratch)
        verify()
