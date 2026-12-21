"""Visit every front-line viewpoint with a pin, then rotate and return."""
from argparse import ArgumentParser
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from moorleaf_pin import Journal, PROBE
from towline_touch import SECTORS, STAGES, manifest, slug, write, digest

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/chartfold/pin'
SCRATCH=Path('.local-check/chartfold-pin')
SIZES=((320,568),(360,640),(390,844),(420,900))
SCREENS=[size for pair in SIZES for size in (pair,pair[::-1])]
BOUNDARY=[(w,h) for h in (320,360,390) for w in (699,700)]
TOOLBAR="""()=>{
    const by=id=>document.getElementById(id),panel=by('inspect-panel');
    const active=[...panel.querySelectorAll('button,select')].filter(b=>b.offsetWidth&&!b.closest('#field-journal'));
    const box=b=>b.getBoundingClientRect();
    const buttons=active.map(b=>{
        const r=box(b),x=r.x+r.width/2,y=r.y+r.height/2;
        const clipped=b.scrollWidth>b.clientWidth||b.scrollHeight>b.clientHeight;
        return {id:b.id||b.dataset.key,w:r.width,h:r.height,clipped,
          hit:b.contains(document.elementFromPoint(x,y)),x,y};
    });
    return {arrival:panel.hasAttribute('data-atlas-arrival'),title:by('inspect-title').innerText,back:by('journal-city-return').innerText,buttons,
        revision:arena.mapRevision,scroll:[panel.scrollTop,by('field-journal').scrollTop]};
}"""


def same_camera(a,b):
    return dict(a,yaw=b['yaw'])==b and abs(a['yaw']-b['yaw'])<1e-10


def name(key):
    return SECTORS[key]['name']


def start(browser,url,folder,origin,mode='webgl',prefix=''):
    t=Journal(browser,url,origin,folder,mode)
    t.tap('inspect-story')
    scene=t.sample('first')
    caption=scene['clue'].split(' · ')[0]
    card=t.save(prefix+slug(t.name)+'-source.png',caption)
    first=t.pin(t.show_card(caption))
    assert first['initial']['scroll']==first['ready']['scroll']==[0,0]
    return t,card,scene['pose']


def travel(t,target,angle='front'):
    p=t.page
    t.choose('all')
    t.tap('journal-atlas-open')
    p.locator('#atlas-world').select_option(target)
    t.tap('atlas-'+angle)
    expect(p.locator('#atlas-'+angle)).to_have_attribute('aria-pressed','true')
    p.locator('#atlas-new').evaluate('img=>img.decode()')
    t.tap('atlas-visit')
    ready(t,target)
    t.tap('journal-toggle')
    t.choose('postcard')


def ready(t,target):
    t.page.wait_for_function('w=>window.arena?.world===w',arg=target)
    expect(t.page.locator('#inspect-postcard')).to_be_enabled()
    t.name,t.world=name(target),target


def rotate(t,size):
    w,h=size
    p=t.page
    if p.viewport_size!={'width':w,'height':h}:
        p.set_viewport_size({'width':w,'height':h})
        p.wait_for_function('([w,h])=>innerWidth===w && innerHeight===h',arg=[w,h])


def screen(t,key,pic=None):
    scene=t.sample(key)
    probe=t.page.evaluate(PROBE)
    controls=t.page.evaluate(TOOLBAR)
    assert probe['scroll']==controls['scroll']
    if pic:
        t.photo(pic)
    return dict(size=t.rows[-1]['size'],pose=scene['pose'],frame=scene['frame'],clue=scene['clue'],
                readable=scene['readable'],hint=scene['hint'],probe=probe,controls=controls)


def capture(browser,url,folder,origin,targets,screens,check_closed):
    if not targets:
        return
    t,card,pose=start(browser,url,folder,origin)
    for target in targets:
        base=slug(name(target))
        travel(t,target)
        rows=[]
        for w,h in screens:
            rotate(t,(w,h))
            pic=base+'.jpg' if w==320 else None
            if w==568 and base in ('switchyard','kiln-arcade','cloudbell-conservatory','breakwater'):
                pic=base+'-rotated.jpg'
            row=screen(t,'arrived',pic)
            probe=row['probe']
            assert probe['count']==1 and probe['pin']['disabled']
            assert probe['status']=='Postcard pinned.' and probe['label']==name(origin)+' · '+card['caption']
            assert probe['pinned']==[dict(label=probe['label'],art=probe['art'])]
            rows.append(row)
        rotate(t,SIZES[0])
        final=screen(t,'upright')
        if final['probe']['recent']['hit']:
            t.export(card,'#journal-postcard-open',xy=final['probe']['recent']['xy'])
        closed=[]
        if check_closed:
            t.tap('journal-toggle')
            for w,h in screens:
                rotate(t,(w,h))
                scene=t.sample('closed')
                assert not scene['filter']
                controls=t.page.evaluate(TOOLBAR)
                missed=[b['id'] for b in controls['buttons'] if not b['hit'] or b['clipped']]
                if missed or any(scene['overflow']) or not scene['hint'] or not scene['readable']:
                    pic=base+f'-closed-{w}-{h}.jpg'
                    t.photo(pic)
                    print('closed issue',base,w,h,missed,scene['overflow'],scene['hint'],scene['readable'],flush=True)
                closed.append(dict(size=[w,h],pose=scene['pose'],hint=scene['hint'],readable=scene['readable'],
                    overflow=scene['overflow'],frame=scene['frame'],controls=controls))
            rotate(t,SIZES[0])
            t.settle()
        t.tap('journal-city-return')
        ready(t,origin)
        back=t.sample('back')
        assert same_camera(back['pose'],pose),(target,back['pose'],pose)
        assert not t.errors,t.errors
        write(folder/(base+'.json'),dict(name=name(target),origin=name(origin),card=card,rows=rows,
                closed=closed,final=final,back=back['pose'],departureClue=t.rows[0]['clue'],returnClue=back['clue'],
                flagAfterReturn=bool(t.page.locator('#inspect-panel[data-atlas-arrival]').count()),photos={k:s for k,s in t.photos.items() if k.startswith(base+'.') or k==base+'-rotated.jpg'}))
        print(base,[(r['probe']['height'],r['probe']['pin']['edge'],r['probe']['statusBox']['edge'],
              r['probe']['overflow'][1],r['hint']) for r in rows[:4]],flush=True)
        t.tap('journal-toggle')
    t.finish()


def arguments(description,include_boundary=False):
    parser=ArgumentParser(description=description)
    parser.add_argument('side',choices=STAGES)
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--sectors',choices=SECTORS,nargs='+')
    parser.add_argument('--resume',action='store_true')
    if include_boundary:
        parser.add_argument('--boundary',action='store_true',help='Visit each sector at the two sides of 700px')
    args=parser.parse_args()
    args.url=args.url or ('http://127.0.0.1:5081' if args.side=='before' else 'http://127.0.0.1:7305')
    return args


if __name__=='__main__':
    args=arguments(__doc__,include_boundary=True)
    folder=args.folder/args.side
    screens=BOUNDARY if args.boundary else SCREENS
    if args.boundary:
        folder=folder/'edges'
    folder.mkdir(exist_ok=True,parents=True)
    keys=[k for k in args.sectors or SECTORS if not args.resume or not (folder/(slug(name(k))+'.json')).exists()]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        capture(browser,args.url,folder,'harbor',[k for k in keys if k!='harbor'],screens,args.side=='after')
        capture(browser,args.url,folder,'depot',[k for k in keys if k=='harbor'],screens,args.side=='after')
