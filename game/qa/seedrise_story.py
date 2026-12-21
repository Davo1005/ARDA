"""Test Glaze Circuit's bowl, first arrival frames, controls, movement and return paths."""
from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile
from math import hypot
from PIL import Image, ImageChops
from waystitch_story import MODES, STAGES, DETAIL, TourPage, read, write, digest

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/seedrise/story'
SCRATCH = Path('.local-check/sprout-story')
WORLD = 'seoul'
WIDTHS = (320, 1120)
SHARD = [('Mend the bowl', 'start'), ('Take shard', 'shard'), ('Find gold', 'supplies')]
GOLD = [('Mend the bowl', 'start'), ('Find gold', 'paint'), ('Take shard', 'pieces')]
FIT = [('Check stamp','stamp'), ('Fit leaves','repair')]

# Count faces in the actual inspection scene after drawing, including manual steps.
TRACK = """async () => {
    const {ArenaView} = await import('/arena.js');
    const render = ArenaView.prototype.render;
    window.frames = 0;
    ArenaView.prototype.render = function(...args){
        const result = render.apply(this,args);
        if (this.canvas.id==='inspect-view') {
            window.frames++;
            window.tray = this.scene.meshes.find(m=>m.id==='frontline-salvage').faces.length;
        }
        return result;
    };
}"""

# The delegated handler runs after the public button's own click but before the
# browser can render another frame. Read and save the same first frame.
INSTANT = """() => {
    document.getElementById('inspect-story').addEventListener('click',()=>{
        window.instant = {pose:visit,faces:tray,focused:document.activeElement.id,
          badge:document.getElementById('inspect-repair').dataset.stage};
        document.getElementById('inspect-postcard').click();
    }, {once:true});
}"""


def collect(browser,url,touch,mode,folder):
    from playwright.sync_api import expect
    from platform_tour_check import OBSERVE, WALK
    from world_scenic_check import observe
    from goldleaf_tour_check import STOPS
    from place_postcard_check import download
    from waystitch_story import motion
    width, height = (320,568) if touch else (1120,790)
    page = browser.new_page(viewport=dict(width=width,height=height),
                            is_mobile=touch,has_touch=touch,reduced_motion='reduce')
    page.set_default_timeout(10000)
    TourPage(page,mode,folder)
    errors, visits, cards, photos, paths, returns = [], [], [], {}, [], []
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(url.rstrip('/')+'/?world='+WORLD,wait_until='domcontentloaded')
    prefix = f'{mode}-{width}-'
    folder.mkdir(exist_ok=True,parents=True)

    def press(key):
        button = page.locator('#'+key)
        if touch:
            button.tap()
        else:
            button.press('Enter')

    def shown():
        page.wait_for_function('n=>window.frames>n+1',arg=page.evaluate('frames'))

    def open_view():
        press('inspect-lobby')
        page.wait_for_function("window.arena?.world==='seoul' && window.visit?.zoom===false")
        shown()
        expect(page.locator('#inspect-story')).to_have_text('Mend the bowl')
        expect(page.locator('#inspect-repair')).to_be_hidden()
        return page.evaluate('({pose:visit,faces:tray})')

    def choose(label,step,second=False,immediate=False):
        control = 'inspect-story-other' if second else 'inspect-story'
        expect(page.locator('#'+control)).to_have_text(label)
        name,x,z,phrase,stage = STOPS[step]
        if immediate:
            page.evaluate(INSTANT)
            path = folder/(prefix+step+'-2.png')
            card = download(page,WORLD,name,path,trigger=lambda:press(control))
            cards.append(dict(card,step=step,zoom=2,expanded=False,instant=page.evaluate('instant')))
        else:
            press(control)
        shown()
        data = page.evaluate(DETAIL)
        pose = data['pose']
        assert hypot(pose['x']-x,pose['z']-z)<1e-5 and pose['y']==0
        assert pose['crouch']==(pose['zoom'] and step in ('start','paint','supplies','repair','grow','before'))
        assert data['clue'].startswith(name+' · ') and phrase in data['clue']
        assert data['engine']==mode
        badge = page.locator('#inspect-repair')
        expect(badge).to_have_attribute('data-stage',stage)
        assert badge.locator('.repair-sprout').is_visible()==(step=='grow')
        assert badge.locator('.repair-parts').is_visible()==(stage not in ('joined','grown'))
        expect(page.locator('#inspect-frontline')).to_have_text('Return to start')
        visits.append(dict(step=step,label=label,stage=stage,faces=page.evaluate('tray'),screen=data))

    def show(step):
        photo = folder/(prefix+step+'.jpg')
        page.screenshot(path=photo,quality=92)
        photos[photo.name] = digest(photo)
        for control,zoom,expanded in [('magnify',1,False),('expand',1,True),('magnify',2,True)]:
            press('inspect-'+control)
            shown()
            name = prefix+step+'-'+str(zoom)+('-large' if expanded else '')+'.png'
            assert page.evaluate('visit.zoom')==(zoom==2)
            assert page.evaluate("document.querySelector('#inspect-panel').classList.contains('expanded-view')")==expanded
            card = download(page,WORLD,STOPS[step][0],folder/name,trigger=lambda:press('inspect-postcard'))
            cards.append(dict(card,step=step,zoom=zoom,expanded=expanded,faces=page.evaluate('tray')))
        press('inspect-expand')
        shown()

    def home():
        press('inspect-frontline')
        shown()
        expect(page.locator('#inspect-story')).to_have_text('Mend the bowl')
        expect(page.locator('#inspect-repair')).to_be_hidden()
        returns.append(page.evaluate('({pose:visit,faces:tray})'))

    press('arda-intro-skip')
    observe(page)
    page.evaluate(OBSERVE)
    page.evaluate(TRACK)
    initial = open_view()
    revision = page.evaluate('arena.mapRevision')
    for label,step in SHARD+FIT:
        choose(label,step,immediate=step=='repair')
    show('repair')
    choose('Sow seeds','grow',immediate=True)
    show('grow')
    choose('Before','before')
    choose('After','grow')
    choose('Start again','start',second=True)
    home()
    press('inspect-magnify')
    shown()
    zoomed = page.evaluate('({pose:visit,faces:tray})')
    for label,step in GOLD+FIT:
        choose(label,step,second=step=='paint')
        if step=='stamp':
            press('inspect-magnify')
            shown()
    for step in ('repair','grow'):
        if step=='grow':
            choose('Sow seeds','grow')
            press('inspect-magnify')
            shown()
        walk = page.evaluate(WALK)
        path = motion(page,touch)
        paths.append(dict(path,step=step,probe=walk,faces=page.evaluate('tray')))
    choose('Before','before')
    choose('Start again','start',second=True)
    home()

    # Return while the unsown bowl is on screen. Close and reuse the same
    # inspector with the bowl selected, then verify an ordinary visit.
    for label,step in SHARD+FIT:
        choose(label,step)
    home()
    for label,step in GOLD+FIT:
        choose(label,step,second=step=='paint')
    press('inspect-close')
    reopened = open_view()
    press('inspect-frontline')
    shown()
    expect(page.locator('#inspect-story')).to_be_hidden()
    expect(page.locator('#inspect-arrival-text')).to_contain_text('Glaze Circuit · ')
    ordinary = page.evaluate('({pose:visit,faces:tray})')
    press('inspect-close')
    page.close()
    assert not errors,errors
    return dict(mode=mode,width=width,height=height,touchEmulation=touch,revision=revision,
                initial=initial,zoomed=zoomed,visits=visits,paths=paths,cards=cards,photos=photos,
                restored=returns,reopened=reopened,ordinary=ordinary,errors=errors)


def record(url,folder):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for mode in MODES:
            for w in WIDTHS:
                row = collect(browser,url,w==320,mode,folder)
                write(folder/f'{mode}-{w}.json',row)
                print(mode,w,len(row['visits']),len(row['cards']),flush=True)


ROUTE = ('start shard supplies stamp repair grow before grow start '
         'start paint pieces stamp repair grow before start '
         'start shard supplies stamp repair start paint pieces stamp repair').split()
OPTIONS = dict(start=['Take shard','Find gold'],shard=['Find gold'],supplies=['Check stamp'],
               paint=['Take shard'],pieces=['Check stamp'],stamp=['Fit leaves'],repair=['Sow seeds'],
               grow=['Before','Start again'],before=['After','Start again'])


def check_row(row,candidate):
    def faces(step):
        return 581 if candidate and step=='repair' else 621

    assert (row['width']==320)==row['touchEmulation']
    assert row['initial']==row['reopened'] and row['initial']['faces']==621
    assert row['zoomed']==dict(row['initial'],pose=dict(row['initial']['pose'],zoom=True))
    assert row['restored']==[row['initial'],row['zoomed'],row['zoomed']]
    assert row['ordinary']['faces']==621 and not row['errors']
    assert set(row['photos'])=={
        f"{row['mode']}-{row['width']}-{step}.jpg" for step in ('repair','grow')}
    for step,visit in zip(ROUTE,row['visits'],strict=True):
        assert step==visit['step'] and visit['faces']==faces(step)
        screen=visit['screen']
        assert screen['revision']==row['revision'] and screen['engine']==row['mode']
        assert not screen['overflow'][0] and screen['readable']
        if row['touchEmulation']:
            assert not screen['overflow'][1]
            assert all(min(b['box'][2:])>=44 for b in screen['buttons'])
        assert screen['frame'][3]>=120 and all(b['hit'] for b in screen['buttons'])
        assert [b['name'] for b in screen['buttons']]==OPTIONS[step]
    for step,path in zip(('repair','grow'),row['paths'],strict=True):
        assert path['step']==step and path['faces']==faces(step)
        assert path['stopped']==path['settled']
        a,b=path['start'],path['settled']
        assert a['zoom']==b['zoom']==(step=='grow')
        assert a['y']==b['y']==0 and abs(a['yaw']-b['yaw'])<1e-10
        assert hypot(a['x']-b['x'],a['z']-b['z'])>=1
        assert path['probe']['clearance']>.8 and abs(path['probe']['metres']-1)<1e-5
    assert len(row['cards'])==8
    assert {(c['step'],c['zoom'],c['expanded']) for c in row['cards']}=={
        (step,z,e) for step in ('repair','grow') for z in (1,2) for e in (False,True)}
    for card in row['cards']:
        step=card['step']
        assert card['world']==WORLD and card['exactFrame']
        assert card['caption']==('Seed tray' if step=='repair' else 'Sprouting bowl')
        target = next(v for v in row['visits'] if v['step']==step)
        camera = target['screen']['pose']
        xyz = [camera[k] for k in ('x','y','z','yaw')]
        assert all(abs(m-n)<1e-10 for m,n in zip(xyz,card['pose'],strict=True))
        if card['zoom']==2 and not card['expanded']:
            shot = card['instant']
            assert shot['faces']==faces(step) and shot['focused']=='inspect-view'
            assert shot['badge']==target['stage'] and card['frame']==target['screen']['raw']
            assert shot['pose']['zoom'] and shot['pose']['crouch']
            assert [shot['pose'][k] for k in ('x','y','z','yaw')]==card['pose']
        else:
            assert card['faces']==faces(step)


def compare(old,new):
    check_row(old,False)
    check_row(new,True)
    assert old['revision']!=new['revision']
    for key in ('mode','width','height','initial','zoomed','restored','reopened','ordinary'):
        assert old[key]==new[key]
    for a,b in zip(old['visits'],new['visits'],strict=True):
        x,y = a['screen'],b['screen']
        assert dict(a,screen=y,faces=b['faces'])==b
        assert dict(x,pose=y['pose'],revision=y['revision'])==y
        assert dict(x['pose'],yaw=y['pose']['yaw'])==y['pose']
        assert abs(x['pose']['yaw']-y['pose']['yaw'])<1e-10
    for a,b in zip(old['paths'],new['paths'],strict=True):
        assert a['probe']==b['probe']
    for a,b in zip(old['cards'],new['cards'],strict=True):
        assert a['file']==b['file'] and a['frame']==b['frame']
    return dict(width=new['width'],mode=new['mode'],visits=len(ROUTE),returns=3,restored=True,
                postcards=len(new['cards']),immediate=2,joined=ROUTE.count('repair'),
                walks=len(new['paths']),photos=len(new['photos'])+len(new['cards']))


def pixels(paths,frame):
    old,new = [Image.open(path).convert('RGB') for path in paths]
    assert old.size==new.size and old.width==frame[0] and old.height>frame[1]
    r,g,b = ImageChops.difference(old,new).split()
    delta = ImageChops.lighter(ImageChops.lighter(r,g),b)
    box = delta.getbbox()
    assert not box or box[3]<=frame[1]
    hist = delta.histogram()
    return dict(changed=sum(hist[1:]),strong=sum(hist[32:]),box=list(box) if box else [])


def archive(source=None):
    path=ROOT/'tour.json'
    if source:
        ROOT.mkdir(parents=True,exist_ok=True)
        builds={stage:[read(source/stage/f'{mode}-{width}.json') for mode in MODES for width in WIDTHS]
                for stage in STAGES}
    else:
        builds=read(path)['builds']
    photos,delta,matches={},{},[]
    for stage,rows in builds.items():
        assert len(rows)==4 and len({r['revision'] for r in rows})==1
        for row in rows:
            images={**row['photos'],**{card['file']:card['sha256'] for card in row['cards']}}
            for name,sha in images.items():
                target=ROOT/(stage+'-'+name)
                if source:
                    copyfile(source/stage/name,target)
                assert digest(target)==sha
                photos.setdefault(name,{})[stage]=sha
    for a,b in zip(builds['before'],builds['after'],strict=True):
        matches.append(compare(a,b))
        for card in a['cards']:
            name=card['file']
            values=pixels([ROOT/(stage+'-'+name) for stage in STAGES],card['frame'])
            if card['step']=='repair':
                assert values['strong']>400
            else:
                assert not values['changed']
            delta[name]=values
    assert len(photos)==40 and len(delta)==32
    report=dict(builds=builds,matches=matches,photos=photos,differences=delta)
    if source:
        write(path,report)
    assert read(path)==report
    print(sum(m['visits'] for m in matches),'paired stops,',len(photos),'photo pairs,',
          sum(v['strong']>0 for v in delta.values()),'changed postcards, all before planting.')


def live(url,touch,folder):
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        row=collect(browser,url,touch,'webgl',folder)
    write(folder/'tour.json',row)
    builds=read(ROOT/'tour.json')['builds']
    index=0 if touch else 1
    assert row['revision']==builds['after'][index]['revision']
    match=compare(builds['before'][index],row)
    return dict(match,input='touch' if touch else 'keyboard',revision=row['revision'],browserErrors=row['errors'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=(*STAGES,'seal','verify','live'))
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    args=parser.parse_args()
    if args.action in STAGES:
        record(args.url,args.folder/args.action)
    elif args.action=='live':
        for touch in (True,False):
            print(live(args.url,touch,args.folder/('touch' if touch else 'keyboard')))
    else:
        archive(args.folder if args.action=='seal' else None)
