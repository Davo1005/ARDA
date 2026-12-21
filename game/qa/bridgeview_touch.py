"""Test both sides of the raised crossing at phone sizes and save the actual postcards."""
from argparse import ArgumentParser
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from chartfold_pin import rotate,same_camera
from moorleaf_pin import Journal
from towline_touch import SECTORS,STAGES,manifest,slug,write

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/bridgeview/touch'
SCRATCH=Path('.local-check/bridgeview-touch')
SIZES=((320,568),(360,640),(390,844),(420,900))
SCREENS=[s for size in SIZES for s in (size,size[::-1])]
CAPTIONS=('Raised crossing','Return crossing')
EXAMPLE=('breakwater','opal-viaduct','switchyard','cloudbell-conservatory','frostwheel')

FIT="""()=>{
    const get=id=>document.getElementById(id), panel=get('inspect-panel'), frame=get('inspect-view');
    const r=frame.getBoundingClientRect();
    const box=e=>e.getBoundingClientRect(), visible=e=>{
        const p=box(e);
        return p.left>=-.5 && p.right<=innerWidth+.5 && p.top>=-.5 && p.bottom<=innerHeight+.5;
    };
    const buttons=[...panel.querySelectorAll('button,select')].filter(b=>b.offsetWidth&&!b.closest('#journal-places'));
    const undersize=buttons.filter(b=>Math.min(box(b).width,box(b).height)<43.5);
    return {css:[r.width,r.height],viewVisible:visible(frame),
        centre:frame.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)),
        outside:buttons.filter(b=>!visible(b)).map(b=>b.id||b.dataset.key),
        small:undersize.map(b=>b.id||b.dataset.key),journalScroll:get('field-journal').scrollTop,
        reverse:!get('inspect-reverse').hidden,heading:get('inspect-title').innerText};
}"""


def probe(t,step,photo=None):
    record=t.sample(step)
    record.update(t.page.evaluate(FIT))
    t.rows[-1].update(record)
    if photo:
        t.photo(photo)
    return record


def capture(browser,url,key,mode,folder):
    t=Journal(browser,url,key,folder,mode)
    base=slug(t.name)
    t.tap('inspect-frontline')
    t.tap('inspect-frontline')
    expect(t.page.locator('#inspect-reverse')).to_be_visible()
    views=[]
    for index,place in enumerate(CAPTIONS):
        direction=('forward','reverse')[index]
        if index:
            t.tap('inspect-reverse')
        for journal in (False,True):
            if journal:
                t.tap('journal-toggle')
                expect(t.page.locator('#journal-filter')).to_have_value('all')
            for w,h in SCREENS:
                rotate(t,(w,h))
                photo=None
                if w==320 and not journal and not index:
                    photo=base+'.jpg'
                elif base in EXAMPLE and w in (320,568):
                    photo=f'{base}-{direction}-{w}-'+('journal' if journal else 'closed')+'.jpg'
                screen=probe(t,'open' if journal else 'closed',photo)
                if not journal and w==320:
                    views.append(screen)
                    assert screen['clue'].startswith('Walk straight over the ') and not screen['pose']['zoom']
                    card=t.save(base+'-'+direction+'-1.png',place)
                    assert card['frame']==screen['frame']
                assert screen['reverse'] and same_camera(views[index]['pose'],screen['pose'])
                assert screen['clue']==views[index]['clue'] and bool(screen['filter'])==journal
            rotate(t,SIZES[0])
            t.settle()
        t.tap('journal-toggle')
        restored=probe(t,'restored')
        assert same_camera(views[index]['pose'],restored['pose'])
        assert restored['frame']==views[index]['frame']
        t.tap('inspect-magnify')
        detail=probe(t,'zoom')
        assert same_camera(dict(restored['pose'],zoom=True),detail['pose'])
        card=t.save(base+'-'+direction+'-2.png',place)
        assert card['frame']==detail['frame']
        rotate(t,SIZES[0][::-1])
        assert same_camera(detail['pose'],probe(t,'rotatedZoom')['pose'])
        rotate(t,SIZES[0])
        t.tap('inspect-magnify')
        assert same_camera(views[index]['pose'],probe(t,'normal')['pose'])
    t.tap('inspect-reverse')
    back=probe(t,'back')
    assert same_camera(back['pose'],views[0]['pose']) and back['clue']==views[0]['clue']
    t.tap('inspect-frontline')
    assert not probe(t,'next')['reverse']
    result=t.finish()
    write(folder/(base+'.json'),result)
    print(mode,base,len(result['rows']),[(r['step'],r['frame'][1],r['overflow'][1],r['hint'],len(r['small']))
        for r in result['rows'][:16] if r['size'][0] in (320,568)],flush=True)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('side',choices=STAGES)
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--sectors',nargs='+',choices=SECTORS)
    parser.add_argument('--mode',choices=('webgl','canvas'),default='webgl')
    parser.add_argument('--batch',type=int,choices=(0,1))
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    url=args.url or ('http://127.0.0.1:5081' if args.side=='before' else 'http://127.0.0.1:7306')
    folder=args.folder/args.side/args.mode
    folder.mkdir(exist_ok=True,parents=True)
    order=['harbor','opal-viaduct','depot','montreal']
    keys=args.sectors or [*order,*(k for k in SECTORS if k not in order)]
    if args.batch is not None:
        keys=keys[args.batch::2]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for key in keys:
            if args.resume and (folder/(slug(SECTORS[key]['name'])+'.json')).exists():
                continue
            capture(browser,url,key,args.mode,folder)
