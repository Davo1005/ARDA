"""Coordinate taps, zoom, postcard pinning, export, deletion and return at both ends."""
from bridgeview_touch_actions import CASES, MODES, TARGET
from place_postcard_check import download
from seedrise_jar import FILTERS
from wayfinder_posts import (Journal, ROUTE, SECTORS, SIZES, expect, options, probe, rotate,
                             same_camera, slug, sync_playwright, write)
from waypane_panels import move


def action(browser,url,key,mode,folder):
    t=Journal(browser,url,key,folder,mode)
    p=t.page
    base=mode+'-'+slug(t.name)
    route=t.page.evaluate(ROUTE)
    targets=[]
    visits=[]

    def activate(id):
        t.settle()
        initial=p.evaluate(TARGET,id)
        current=initial
        if not initial['hit']:
            p.locator('#'+id).scroll_into_view_if_needed()
            t.settle()
            current=p.evaluate(TARGET,id)
        assert current['hit'],(base,current)
        p.touchscreen.tap(current['x'],current['y'])
        targets.append(initial)

    t.tap('inspect-frontline')
    rotate(t,SIZES[1])
    for leg,caption in [('near',route[0]),('far',route[2])]:
        initial=probe(t,leg)
        activate('inspect-magnify')
        detail=probe(t,leg+'-2x')
        assert same_camera(detail['pose'],dict(initial['pose'],zoom=True))
        pic=download(p,key,caption,folder/(base+'-'+leg+'.png'),trigger=lambda:activate('inspect-postcard'))
        assert pic['frame']==detail['frame']
        t.cards.append(pic)
        activate('journal-toggle')
        activate('journal-atlas-open')
        expect(p.locator('#atlas-world')).to_have_value(key)
        t.tap('atlas-close')
        filters={}
        for f in FILTERS:
            t.choose(f)
            state=probe(t,leg+'-'+f)
            filters[f]=dict(list=state['list'],overflow=state['overflow'],hint=state['hint'])
        t.choose('postcard')
        expect(p.locator('#journal-postcard-label')).to_have_text(t.name+' · '+caption)
        landscape=t.probe()
        if key in ('harbor','opal-viaduct') and mode=='webgl':
            t.photo(base+'-'+leg+'-wide.jpg')
        rotate(t,SIZES[0])
        portrait=t.probe()
        if leg=='near':
            rotate(t,SIZES[1])
        pin=t.pin(t.probe())
        t.export(pic)
        offsets=[t.probe()['scroll'][1]]
        t.remove()
        offsets.append(t.probe()['scroll'][1])
        t.choose('all')
        offsets.append(t.probe()['scroll'][1])
        activate('journal-toggle')
        restored=probe(t,leg+'-restored')
        assert same_camera(restored['pose'],detail['pose'])
        activate('inspect-magnify')
        assert same_camera(probe(t,leg+'-normal')['pose'],initial['pose'])
        rotate(t,SIZES[1])
        forward=p.locator('button[data-key=ArrowUp]')
        t.settle()
        direct=forward.evaluate('b=>{const r=b.getBoundingClientRect();return b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}')
        if not direct:
            forward.scroll_into_view_if_needed()
            t.settle()
        trip=dict(move(p,True),direct=direct)
        assert trip['stopped'] and trip['distance']>0,(base,leg,trip)
        visits.append(dict(leg=leg,offsets=offsets,landscape=landscape,portrait=portrait,filters=filters,pin=pin,trip=trip))
        activate('inspect-frontline')
        if leg=='near':
            assert probe(t,'middle')['reverse']
            activate('inspect-frontline')
    data=dict(t.finish(),targets=targets,visits=visits)
    write(folder/(base+'.json'),data)
    print(base,'misses',[r['id'] for r in targets if not r['hit']],
          'pins',[(v['landscape']['pin']['edge'],v['portrait']['pin']['edge'],
          v['pin']['done']['statusBox']['edge']) for v in visits],flush=True)


if __name__=='__main__':
    args=options(__doc__)
    folder=args.folder/args.side/'actions'
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for mode in MODES:
            for key in args.sectors or CASES:
                if args.resume and (folder/(mode+'-'+slug(SECTORS[key]['name'])+'.json')).exists():
                    continue
                action(browser,args.url,key,mode,folder)
