"""Use real screen coordinates at both orientations, including postcard and journal actions."""
from argparse import ArgumentParser
from pathlib import Path
from bridgeview_touch import (CAPTIONS,Journal,SCRATCH,SIZES,STAGES,expect,probe,rotate,
                              same_camera,slug,sync_playwright,write)
from chartfold_pin import name
from place_postcard_check import download
from waypane_panels import move
from seedrise_jar import FILTERS

CASES=('harbor','opal-viaduct','depot')
MODES=('webgl','canvas')
TARGET="""id=>{
    const b=document.getElementById(id),r=b.getBoundingClientRect();
    const x=r.x+r.width/2,y=r.y+r.height/2;
    return {id,x,y,w:r.width,h:r.height,hit:b.contains(document.elementFromPoint(x,y)),
       offset:document.getElementById('inspect-panel').scrollTop};
}"""


def action(browser,url,key,mode,folder):
    t=Journal(browser,url,key,folder,mode)
    p=t.page
    base=mode+'-'+slug(t.name)
    targets=[]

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
    t.tap('inspect-frontline')
    initial=probe(t,'first')
    rotate(t,SIZES[0][::-1])
    activate('inspect-reverse')
    reverse=probe(t,'reverse')
    assert reverse['clue']!=initial['clue']
    activate('inspect-magnify')
    detail=probe(t,'close')
    assert same_camera(detail['pose'],dict(reverse['pose'],zoom=True))
    pic=download(p,key,CAPTIONS[1],folder/(base+'.png'),trigger=lambda:activate('inspect-postcard'))
    t.cards.append(pic)
    activate('journal-toggle')
    activate('journal-atlas-open')
    expect(p.locator('#atlas-world')).to_have_value(key)
    t.tap('atlas-close')
    filters={}
    for f in FILTERS:
        t.choose(f)
        state=probe(t,f)
        filters[f]=dict(list=state['list'],overflow=state['overflow'],hint=state['hint'])
    t.choose('postcard')
    landscape=t.probe()
    if key=='harbor' and mode=='webgl':
        t.photo(base+'-wide.jpg')
    rotate(t,SIZES[0])
    portrait=t.probe()
    if key=='harbor' and mode=='webgl':
        t.photo(base+'-tall.jpg')
    pin=t.pin(portrait)
    t.export(pic)
    t.remove()
    t.choose('all')
    activate('journal-toggle')
    restored=probe(t,'restored')
    assert same_camera(restored['pose'],detail['pose'])
    activate('inspect-magnify')
    assert same_camera(probe(t,'normal')['pose'],reverse['pose'])
    trip=move(p,True)
    assert trip['stopped'] and trip['distance']>0
    activate('inspect-reverse')
    assert same_camera(probe(t,'origin')['pose'],initial['pose'])
    data=dict(t.finish(),targets=targets,landscape=landscape,portrait=portrait,filters=filters,pin=pin,trip=trip)
    write(folder/(base+'.json'),data)
    print(base,'misses',[r['id'] for r in targets if not r['hit']],
          'pins',landscape['pin']['edge'],portrait['pin']['edge'],pin['done']['statusBox']['edge'],trip,flush=True)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('side',choices=STAGES)
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    folder=args.folder/args.side/'actions'
    folder.mkdir(exist_ok=True,parents=True)
    url=args.url or ('http://127.0.0.1:5081' if args.side=='before' else 'http://127.0.0.1:7306')
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for mode in MODES:
            for key in CASES:
                if args.resume and (folder/(mode+'-'+slug(name(key))+'.json')).exists():
                    continue
                action(browser,url,key,mode,folder)
