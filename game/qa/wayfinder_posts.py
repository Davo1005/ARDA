"""Visit both ends of every front line and the crew and machine detours on touch."""
from argparse import ArgumentParser
from pathlib import Path

from bridgeview_touch import (Journal, SCREENS, SECTORS, STAGES, expect, manifest,
                              probe, rotate, same_camera, slug, sync_playwright, write)

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/wayfinder/posts'
SCRATCH=Path('.local-check/wayfinder-posts')
SIZES=SCREENS+[(699,320),(700,320)]
PRIORITY=('harbor','opal-viaduct','montreal','depot','cloudbell-conservatory','saffron-tideworks')
EXAMPLES=('breakwater','opal-viaduct','frostwheel','switchyard','cloudbell-conservatory')
ROUTE="""async()=>{
    const stops=await import('/frontline-tour.js');
    return stops.frontlineStops(arena.world,tugScene).map(s=>s.name);
}"""


def gallery():
    return [dict(name=item['name'],slug=item['slug'],**{
          leg:{side:leg+'/'+item[side] for side in STAGES}
          for leg in ('near','far')}) for item in manifest()]


def detour(t):
    visible=[k for k in ('crew','machine') if t.page.locator('#inspect-'+k).is_visible()]
    assert len(visible)==1,(t.name,visible)
    k=visible[0]
    return k,t.page.locator('#inspect-'+k).get_attribute('title')


def roundtrip(t,leg,caption):
    base=slug(t.name)
    start=None
    for journal in (False,True):
        state='open' if journal else 'closed'
        if journal:
            t.tap('journal-toggle')
            expect(t.page.locator('#journal-filter')).to_have_value('all')
        for size in SIZES:
            rotate(t,size)
            photo=None
            if size[0]==568 and not journal and leg in ('near','far'):
                photo=base+'-'+leg+'.jpg'
            elif base in EXAMPLES and size[0] in (320,568):
                photo=f'{base}-{leg}-{state}-{size[0]}.jpg'
            row=probe(t,leg+'-'+state,photo)
            assert row['filter']==('all' if journal else None)
            if start is None:
                start=row
                assert start['clue'] and not start['pose']['zoom']
                card=t.save(f'{base}-{leg}-1.png',caption)
                assert card['frame']==row['frame']
            assert same_camera(start['pose'],row['pose']) and start['clue']==row['clue']
        rotate(t,SIZES[0])
        t.settle()
    t.tap('journal-toggle')
    restored=probe(t,leg+'-restored')
    assert same_camera(start['pose'],restored['pose']) and start['frame']==restored['frame']
    t.tap('inspect-magnify')
    detail=probe(t,leg+'-zoom')
    assert detail['pose']['zoom'] and detail['clue']==start['clue']
    rotate(t,SIZES[1])
    wide=probe(t,leg+'-rotatedZoom')
    assert same_camera(detail['pose'],wide['pose'])
    card=t.save(f'{base}-{leg}-2.png',caption)
    assert card['frame']==wide['frame']
    rotate(t,SIZES[0])
    t.settle()
    return detail


def visit(browser,url,folder,world,mode):
    t=Journal(browser,url,world,folder,mode)
    first=probe(t,'entrance')
    route=t.page.evaluate(ROUTE)
    assert len(route)==3
    t.tap('inspect-frontline')
    order=[]
    for leg,title in [('near',route[0]),('far',route[2])]:
        saved=roundtrip(t,leg,title)
        k,label=detour(t)
        order.append(k)
        t.tap('inspect-'+k)
        roundtrip(t,k,label)
        t.tap('inspect-district')
        back=probe(t,leg+'-return')
        assert same_camera(saved['pose'],back['pose']) and saved['clue']==back['clue']
        t.tap('inspect-frontline')
        if leg=='near':
            assert probe(t,'crossing')['reverse']
            t.tap('inspect-frontline')
    assert sorted(order)==['crew','machine']
    assert same_camera(first['pose'],probe(t,'end')['pose'])
    data=dict(t.finish(),order=order)
    write(folder/(slug(t.name)+'.json'),data)
    print(mode,slug(t.name),order,len(data['rows']),[(r['step'],r['frame'][1],r['overflow'][1],len(r['tapMiss']))
        for r in data['rows'] if r['size'][0]==568 and r['step'].endswith(('-closed','-open'))],flush=True)


def options(description,batched=False):
    parser=ArgumentParser(description=description)
    parser.add_argument('side',choices=STAGES)
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--sectors',nargs='+',choices=SECTORS)
    if batched:
        parser.add_argument('--mode',choices=('webgl','canvas'),default='webgl')
        parser.add_argument('--batch',type=int,choices=(0,1,2))
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    args.url=args.url or ('http://127.0.0.1:5081' if args.side=='before' else 'http://127.0.0.1:7308')
    return args


if __name__=='__main__':
    args=options(__doc__,True)
    folder=args.folder/args.side/args.mode
    folder.mkdir(exist_ok=True,parents=True)
    keys=args.sectors or [*PRIORITY,*(k for k in SECTORS if k not in PRIORITY)]
    if args.batch is not None:
        keys=keys[args.batch::3]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for key in keys:
            if args.resume and (folder/(slug(SECTORS[key]['name'])+'.json')).exists():
                continue
            visit(browser,args.url,folder,key,args.mode)
