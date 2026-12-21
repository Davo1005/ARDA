"""Exercise the lobby, stories and the return to each of the 24 entrances."""
import argparse
from collections import Counter
from math import hypot
from pathlib import Path
from shutil import copyfile

from waystitch_story import digest, read, write
from kilnrest_panels import RECORD
from seedrise_jar import FILTERS

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/waypane/panels'
SCRATCH = Path('.local-check/waypane-panels')
SECTORS = read(ROOT.parents[1]/'kilnrest/atlas.json')['sectors']
STAGES = ('before','after')
SIZES = {1120:790,900:700,320:568}
SAMPLE = """() => {
    const state=READ(), by=id=>document.getElementById(id),journal=by('field-journal');
    const controls=Array.from(by('inspect-touch').querySelectorAll('button,select')).filter(b=>b.offsetWidth);
    const sign=by('inspect-brief'), panel=by('inspect-panel');
    const brief=sign?.offsetWidth ? (()=>{
      const title=sign.querySelector('strong'), words=sign.querySelector('span'),svg=sign.querySelector('svg');
      const readable=el=>{
        const range=document.createRange();
        range.selectNodeContents(el);
        const lines=[...range.getClientRects()];
        return lines.length>0 && lines.every(r=>r.top>=0 && r.left>=0 && r.right<=innerWidth &&
          r.bottom<=innerHeight && el.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)));
      };
      const art=[...svg.querySelectorAll('path')].map(el=>{
        const box=el.getBBox();
        return [el.getAttribute('d'),el.getTotalLength(),box.x,box.y,box.x+box.width,box.y+box.height];
      });
      const rect=svg.getBoundingClientRect();
      return {title:title.textContent, text:words.textContent, art,
        visible:readable(title)&&readable(words)&&readable(by('inspect-title'))&&
          svg.contains(document.elementFromPoint(rect.x+rect.width/2,rect.y+rect.height/2))};
    })():null;
    return {...state, brief,entrance:panel.hasAttribute('data-entrance'), focus:document.activeElement.id,scroll:by('inspect-panel').scrollTop,
        filter:journal.hidden? null:by('journal-filter').value,
        touch:controls.map(b=>[b.dataset.key||b.id,b.offsetWidth,b.offsetHeight]),
        list:journal.hidden?null:by('journal-places').children.length};
}""".replace('READ()', '(' + RECORD + ')()')


def slug(name):
    return name.lower().replace("’","").replace("'","").replace(" ","-")


def move(page,touch):
    start=page.evaluate('visit')
    if touch:
        session=page.context.new_cdp_session(page)
        b=page.locator('button[data-key=ArrowUp]').bounding_box()
        point=dict(x=b['x']+b['width']/2,y=b['y']+b['height']/2)
        session.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[point]))
    else:
        page.keyboard.down('w')
    try:
        page.wait_for_timeout(250)
    finally:
        if touch:
            session.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
            session.detach()
        else:
            page.keyboard.up('w')
    page.wait_for_timeout(110)
    point=page.evaluate('visit')
    page.wait_for_timeout(110)
    end=page.evaluate('visit')
    return dict(distance=round(hypot(point['x']-start['x'],point['z']-start['z']),4),stopped=point==end)


def collect(browser,url,world,width,folder):
    from platform_tour_check import OBSERVE
    from world_scenic_check import observe
    from place_postcard_check import download
    touch=width==320
    page=browser.new_page(viewport=dict(width=width,height=SIZES[width]),reduced_motion='reduce',
                          is_mobile=touch,has_touch=touch)
    page.set_default_timeout(8500)
    errors,rows=[],[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    name=SECTORS[world]['name']
    key=slug(name)
    page.goto(url.rstrip('/')+'/?world='+world,wait_until='domcontentloaded')

    def press(key):
        button=page.locator('#'+key)
        if touch:
            button.tap()
        else:
            button.press('Enter')

    def snap(kind):
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))')
        sample=page.evaluate(SAMPLE)
        rows.append(dict(kind=kind,**sample))
        return sample

    press('arda-intro-skip')
    observe(page)
    page.evaluate(OBSERVE)
    press('inspect-lobby')
    page.wait_for_function("w=>window.arena?.world===w && window.visit?.zoom===false",arg=world)
    revision=page.evaluate('arena.mapRevision')
    photo=None
    for zoom in (False,True):
        if zoom:
            press('inspect-magnify')
        initial=snap('entry')
        assert initial['pose']['zoom']==zoom
        if width==1120 and not zoom:
            image=folder/(key+'.jpg')
            page.screenshot(path=image,quality=84)
            photo=digest(image)
        press('inspect-story')
        snap('story')
        if touch and world=='harbor' and not zoom:
            page.screenshot(path=folder/'water-tug-320.jpg',quality=86)
        press('inspect-magnify')
        snap('story')
        press('inspect-frontline')
        restored=snap('return')
        assert restored['pose']==initial['pose'],(name,width,restored['pose'],initial['pose'])
        if not touch:
            press('journal-toggle')
            for value in FILTERS:
                page.locator('#journal-filter').select_option(value)
                result=snap('journal')
                assert result['filter']==value
            press('journal-toggle')
            snap('restored')
    card=None
    if width==1120:
        where=page.evaluate('placeAtCamera()')
        path=folder/(key+'.png')
        card=download(page,world,where,path,trigger=lambda:press('inspect-postcard'))
    page.locator('#inspect-view').focus()
    travel=move(page,touch)
    if touch:
        press('inspect-close')
    else:
        page.keyboard.press('Escape')
    page.locator('#inspect-panel').wait_for(state='hidden')
    assert not page.locator('#inspect-panel[data-entrance]').count()
    focus=page.evaluate('document.activeElement.id')
    page.close()
    summary=dict(name=name,width=width,revision=revision,rows=rows,travel=travel,
                 photo=photo,card=card,exitFocus=focus,errors=errors)
    write(folder/f'{key}-{width}.json',summary)
    print(name,width,travel,focus,dict(Counter((r['kind'],r['overflow'][1],r['hint']) for r in rows)),
          [r['missed'] for r in rows if any(r['missed'])],errors,flush=True)


def manifest():
    records=[]
    for sector in SECTORS.values():
        name=sector['name']
        key=slug(name)
        records.append(dict(name=name,slug=key,before='before-'+key+'.jpg',after='after-'+key+'.jpg'))
    return records


def fresh(browser,url,world,width,mode,early=False):
    from platform_tour_check import OBSERVE
    from world_scenic_check import observe
    from waystitch_story import TourPage
    touch=width==320
    page=browser.new_page(viewport=dict(width=width,height=SIZES[width]),reduced_motion='reduce',
                          is_mobile=touch,has_touch=touch)
    TourPage(page,mode,None)
    errors=[]
    page.set_default_timeout(9000)
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(url.rstrip('/')+'/?world='+world,wait_until='domcontentloaded')

    def press(key):
        button=page.locator('#'+key)
        button.tap() if touch else button.press('Enter')

    press('arda-intro-skip')
    observe(page)
    page.evaluate(OBSERVE)
    press('inspect-lobby')
    page.wait_for_function("w=>window.arena?.world===w && window.visit?.zoom===false",arg=world)
    # The first render may precede the story controls and the web font.
    # Sample their settled dimensions before sending the first user input.
    if not early:
        page.locator('#inspect-story').wait_for()
        page.evaluate('async()=>{await document.fonts.ready;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))}')
    entry=page.evaluate(SAMPLE)
    assert entry['focus']=='inspect-view' and entry['renderer']==mode
    # The first input after loading is W or the actual forward touch control.
    travel=move(page,touch)
    press('inspect-close') if touch else page.keyboard.press('Escape')
    page.locator('#inspect-panel').wait_for(state='hidden')
    assert not page.locator('#inspect-panel[data-entrance]').count()
    assert page.evaluate('document.activeElement.id')=='inspect-lobby' and not errors
    page.close()
    return dict(name=SECTORS[world]['name'],width=width,mode=mode,visible=entry['hint'],
                overflow=entry['overflow'][1],frame=entry['frame'],**travel)


def first_actions(browser,url,folder,early=False):
    records=[]
    for world in SECTORS:
        cases=[(900,'webgl')]
        if world in ('harbor','seoul','cinder-library'):
            cases.extend([(320,'webgl'),(900,'canvas'),(320,'canvas')])
        for width,mode in cases:
            item=fresh(browser,url,world,width,mode,early)
            records.append(item)
            print(item,flush=True)
    write(folder/('early.json' if early else 'first.json'),records)


BOUNDARY=('cloudbell-conservatory','reedline-conservatory','opal-viaduct',
          'saffron-tideworks','cinder-library','seoul','kestrel-cableway','montreal')


def boundaries(browser,url,folder):
    from platform_tour_check import OBSERVE
    from world_scenic_check import observe
    records=[]
    for world in BOUNDARY:
        page=browser.new_page(viewport={'width':850,'height':600},reduced_motion='reduce')
        page.set_default_timeout(10000)
        errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.goto(url.rstrip('/')+'/?world='+world,wait_until='domcontentloaded')

        def press(key):
            page.locator('#'+key).press('Enter')

        def snap(kind):
            page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))')
            sample=page.evaluate(SAMPLE)
            name=SECTORS[world]['name']
            sign=sample['brief']
            visible=bool(sign and sign['visible'] and sign['title']==name)
            row=dict(name=name,width=page.viewport_size['width'],height=page.viewport_size['height'],
                     view=kind,zoom=2 if sample['pose']['zoom'] else 1,frame=sample['frame'],
                     badge=visible,present=sign is not None,hint=sample['hint'],overflow=sample['overflow'],
                     hit=not any(sample['missed']))
            records.append(row)
            print(row,flush=True)
            if any(row['overflow']) or not row['hit'] or (sign and not visible):
                image=folder/(slug(name)+'-'+str(row['width'])+'-'+kind+'.jpg')
                page.screenshot(path=image,quality=84)

        press('arda-intro-skip')
        observe(page)
        page.evaluate(OBSERVE)
        press('inspect-lobby')
        page.wait_for_function("w=>window.arena?.world===w && window.visit?.zoom===false",arg=world)
        for width,height in [(850,600),(849,600),(850,599)]:
            page.set_viewport_size(dict(width=width,height=height))
            snap('entry')
            press('inspect-expand')
            snap('expanded')
            press('inspect-magnify')
            snap('expanded')
            press('inspect-expand')
            snap('restore')
            press('journal-toggle')
            page.locator('#journal-filter').select_option('walks')
            snap('walks')
            press('journal-toggle')
            press('inspect-magnify')
        page.keyboard.press('Escape')
        page.locator('#inspect-panel').wait_for(state='hidden')
        assert not errors and page.evaluate("document.activeElement.id==='inspect-lobby'")
        page.close()
    write(folder/'boundary.json',records)


def run(args):
    from playwright.sync_api import sync_playwright
    folder=args.folder/args.action
    folder.mkdir(parents=True,exist_ok=True)
    url=args.url or ('http://127.0.0.1:5081' if args.action=='before' else 'http://127.0.0.1:7304')
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        if args.boundary:
            return boundaries(browser,url,folder)
        if args.first or args.early:
            return first_actions(browser,url,folder,args.early)
        for world in args.sectors or SECTORS:
            for width in args.widths or SIZES:
                path=folder/f"{slug(SECTORS[world]['name'])}-{width}.json"
                if args.resume and path.exists():
                    continue
                collect(browser,url,world,width,folder)


def validate(page,after):
    width=page['width']
    label=(page['name'],width)
    assert page['exitFocus']=='inspect-lobby' and not page['errors'],label
    assert page['travel']['stopped'] and page['travel']['distance']>=1,label
    sequence=['entry','story','story','return']
    if width!=320:
        sequence+=['journal']*len(FILTERS)+['restored']
    rows=page['rows']
    assert [r['kind'] for r in rows]==sequence*2,label
    for n in (0,1):
        group=rows[n*len(sequence):(n+1)*len(sequence)]
        reference=group[0]
        assert reference['pose']['zoom']==bool(n)
        assert {group[1]['pose']['zoom'],group[2]['pose']['zoom']}=={True,False}
        assert [r['filter'] for r in group if r['kind']=='journal']==(list(FILTERS) if width!=320 else [])
        for r in group:
            kind=r['kind']
            key=(*label,kind,r['filter'],n)
            assert r['renderer']=='webgl' and not r['scroll'] and not r['overflow'][0],key
            assert not r['expanded'] and min(r['frame'])>0,key
            # A journal's scrollable list can have offscreen anonymous rows.
            # Named controls and touch buttons must always pass centre hit tests.
            assert not r['missed'] or (kind=='journal' and not any(r['missed'])),key
            focus={'journal':'field-journal','restored':'journal-toggle'}.get(kind,'inspect-view')
            assert r['focus']==focus,key
            if width==320:
                assert len(r['touch'])==5 and all(min(w,h)>=44 for _,w,h in r['touch']),key
            else:
                assert not r['touch'],key
            if after:
                assert r['entrance']==(kind!='story'),key
                if width!=320 and kind!='story':
                    sign=r['brief']
                    assert sign and sign['visible'] and sign['title']==page['name'] and sign['text'],(key,sign)
                    assert len(sign['art'])==2 and all(a[1]>0 for a in sign['art'])
                    # Account for the wider 2.2-unit SVG stroke on both paths.
                    assert all(min(a[2:4])>=1.1 and max(a[4:])<=42.9 for a in sign['art']),key
                    assert sign==rows[0]['brief']
                else:
                    assert not r['brief'],key
            if kind=='story':
                assert r['readable'] and r['clue'] and r['buttons'],key
            else:
                assert r['pose']==reference['pose'] and not r['single'],key
                if kind!='journal':
                    assert r['frame']==reference['frame'] and r['buttons']==reference['buttons'],key
            if after or width==320 or kind=='story':
                assert r['hint'] and r['overflow']==[0,0],(key,r['overflow'],r['hint'])
            else:
                assert r['hint']==(r['overflow'][1]==0),key
    if width==1120:
        card=page['card']
        pose=rows[-1]['pose']
        assert card['exactFrame'] and card['frame']==rows[-1]['frame'] and pose['zoom']
        assert card['pose']==[pose[k] for k in ('x','y','z','yaw')]
    else:
        assert not page['card'] and not page['photo']


def compare(old,new):
    validate(old,False)
    validate(new,True)
    assert old['name']==new['name'] and old['width']==new['width']
    for a,b in zip(old['rows'],new['rows'],strict=True):
        label=(old['name'],old['width'],a['kind'],a['filter'])
        for field in ('kind','single','clue','readable','choices','buttons','filter','touch','list','focus'):
            assert a[field]==b[field],(label,field,a[field],b[field])
        assert dict(a['pose'],yaw=b['pose']['yaw'])==b['pose'],label
        assert abs(a['pose']['yaw']-b['pose']['yaw'])<1e-10,label
        assert a['frame'][0]==b['frame'][0],label
        if old['width']==320 or a['kind']=='story':
            assert a['frame']==b['frame'],label
    if old['card']:
        x,y=old['card'],new['card']
        assert dict(x,sha256=y['sha256'],frame=y['frame'])==y,old['name']
    return dict(name=old['name'],width=old['width'],examples=len(old['rows']),
                entryFrames=[p['rows'][0]['frame'] for p in (old,new)],
                entryOverflow=[p['rows'][0]['overflow'][1] for p in (old,new)],
                storyFrames=[r['frame'] for r in old['rows'][1:3]],
                journal=[(a['filter'],a['overflow'][1],b['overflow'][1],b['frame'][1])
                         for a,b in zip(old['rows'],new['rows'],strict=True)
                         if a['kind']=='journal' and not a['pose']['zoom']],
                clipped=[sum(not r['hint'] for r in p['rows']) for p in (old,new)],
                movedMetres=[p['travel']['distance'] for p in (old,new)])


def compare_fresh(folder):
    records=[]
    before,after=(read(folder/stage/'first.json') for stage in STAGES)
    for a,b in zip(before,after,strict=True):
        assert all(a[k]==b[k] for k in ('name','width','mode'))
        assert a['stopped'] and b['stopped'] and min(a['distance'],b['distance'])>=1
        assert b['visible'] and b['overflow']==0 and a['frame'][0]==b['frame'][0]
        if a['width']==320:
            assert a['frame']==b['frame'] and a['visible']
        records.append(dict(name=a['name'],width=a['width'],mode=a['mode'],
                            movedMetres=[a['distance'],b['distance']],overflow=[a['overflow'],b['overflow']]))
    return records


def report(folder):
    pairs=[]
    photos={}
    cards={}
    signs={}
    revisions={}
    for world,item in zip(SECTORS,manifest(),strict=True):
        for width in SIZES:
            key=item['slug']
            pages=[read(folder/s/f'{key}-{width}.json') for s in STAGES]
            assert all(page['name']==item['name'] and page['width']==width for page in pages)
            assert pages[0]['revision']==SECTORS[world]['after']
            versions=[page['revision'] for page in pages]
            assert revisions.setdefault(key,versions)==versions
            pairs.append(compare(*pages))
            if width!=320:
                sign=pages[1]['rows'][0]['brief']
                entry=dict(title=sign['title'],text=sign['text'],paths=[a[0] for a in sign['art']])
                assert signs.setdefault(key,entry)==entry
            if width!=1120:
                continue
            cards[key]=[]
            for stage,page in zip(STAGES,pages,strict=True):
                path=folder/stage/(key+'.jpg')
                assert page['photo']==digest(path)
                photos[item[stage]]=page['photo']
                assert digest(folder/stage/(key+'.png'))==page['card']['sha256']
                cards[key].append(page['card']['sha256'])
    return dict(builds=['Kilnrest','Waypane'],pairs=pairs,photos=photos,postcards=cards,
                revisions=revisions,first=compare_fresh(folder),signs=signs,
                boundary=read(folder/'after/boundary.json'))


def verify(data):
    from PIL import Image
    items=manifest()
    assert read(ROOT/'manifest.json')==items and len(items)==24
    names={item['name'] for item in items}
    pairs=data['pairs']
    assert len(pairs)==72 and {(p['name'],p['width']) for p in pairs}=={
        (name,width) for name in names for width in SIZES}
    assert sum(p['examples'] for p in pairs)==1248
    assert sum(p['clipped'][0] for p in pairs)==686
    assert sum(p['clipped'][1] for p in pairs)==0
    assert sum(len(p['journal']) for p in pairs)==288
    for p in pairs:
        assert p['examples']==(8 if p['width']==320 else 22)
        assert min(p['movedMetres'])>=1 and p['entryOverflow'][1]==0
        assert len(p['storyFrames'])==2
        if p['width']==320:
            assert not p['journal'] and p['entryFrames'][0]==p['entryFrames'][1]
        else:
            assert p['entryOverflow'][0]>0 and tuple(j[0] for j in p['journal'])==FILTERS
            assert all(j[2]==0 and j[3]>0 for j in p['journal'])
    first=data['first']
    assert len(first)==33 and {p['name'] for p in first if p['width']==900 and p['mode']=='webgl'}==names
    assert all(min(p['movedMetres'])>=1 and p['overflow'][1]==0 for p in first)
    boundary=data['boundary']
    assert len(boundary)==120 and {r['name'] for r in boundary}=={SECTORS[w]['name'] for w in BOUNDARY}
    sizes={(850,600),(849,600),(850,599)}
    assert len({(r['name'],r['width'],r['height'],r['view'],r['zoom']) for r in boundary})==120
    for r in boundary:
        size=(r['width'],r['height'])
        assert size in sizes and r['hit'] and r['overflow']==[0,0] and min(r['frame'])>0
        assert (r['view'],r['zoom']) in {('entry',1),('expanded',1),('expanded',2),('restore',2),('walks',2)}
        assert r['hint']==(None if r['view']=='expanded' else True)
        assert r['badge']==r['present']==(size==(850,600) and r['view']!='expanded')
    assert len(data['postcards'])==24 and len(data['photos'])==48
    signs=data['signs']
    assert len(set(s['text'] for s in signs.values()))==24
    assert len(set(tuple(s['paths']) for s in signs.values()))==24
    for item in items:
        key=item['slug']
        assert signs[key]['title']==item['name']
        assert len(data['postcards'][key])==2 and len(data['revisions'][key])==2
        for stage in STAGES:
            image=ROOT/item[stage]
            assert digest(image)==data['photos'][image.name]
            with Image.open(image) as picture:
                assert picture.format=='JPEG' and picture.size==(1120,790)
                picture.verify()
    print('24 sectors, 1,248 paired layouts, 33 additional first moves, 120 boundary cases, 48 JPEGs and 24 PNG pairs.')


def archive(folder=None):
    if folder:
        data=report(folder)
        ROOT.mkdir(parents=True,exist_ok=True)
        write(ROOT/'manifest.json',manifest())
        for item in manifest():
            for stage in STAGES:
                copyfile(folder/stage/(item['slug']+'.jpg'),ROOT/item[stage])
        verify(data)
        write(ROOT/'measurements.json',data)
    verify(read(ROOT/'measurements.json'))
    # The early frame can vary across runs. Keep the original observation.
    early=read(ROOT/'early.json')
    for stage in STAGES:
        assert len(early[stage])==33
        assert all(row['stopped'] and row['distance']>=1 for row in early[stage])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=(*STAGES,'seal','verify'))
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--widths',type=int,nargs='+',choices=SIZES)
    parser.add_argument('--sectors',nargs='+',choices=SECTORS)
    parser.add_argument('--resume',action='store_true')
    parser.add_argument('--first',action='store_true')
    parser.add_argument('--early',action='store_true',help='Capture a separate observation before the settled layout check')
    parser.add_argument('--boundary',action='store_true')
    args=parser.parse_args()
    if args.action in STAGES:
        run(args)
    else:
        archive(args.folder if args.action=='seal' else None)
