"""Test the jar eye correction only in visible touch journals, including rotation."""
from argparse import ArgumentParser
import gzip
import json
from math import hypot
from pathlib import Path
from shutil import copyfile
import waystitch_jar as wide
from presswell_jar import SIZES, TRAIL, digest, read, write
from seedrise_jar import FILTERS

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/amberfold/jar'
SCRATCH=Path('.local-check/amberfold-jar')
MATRIX=(('webgl',320),('canvas',320),('webgl',1120))
LANDSCAPES=((568,320),(640,360),(667,375),(844,390))
VARIANTS=('installed','trial')
MARK='finePointer.matches){\n        const aspect=inspectionView.clientWidth'
TEST='(finePointer.matches || (!element("field-journal").hidden && !inspectionPanel.classList.contains("expanded-view")))){\n        const aspect=inspectionView.clientWidth'


def trial(route):
    source=route.fetch()
    text=source.text().replace('\r\n','\n')
    assert text.count(MARK)==1
    route.fulfill(response=source,body=text.replace(MARK,TEST))


def run(browser,url,folder,version,engine,width):
    from playwright.sync_api import expect
    from platform_tour_check import OBSERVE
    from world_scenic_check import observe
    from place_postcard_check import download,download_journal_copy
    from waystitch_story import TourPage,motion
    touch=width==320
    base=SIZES[0] if touch else (1120,790)
    portrait=SIZES if touch and engine=='webgl' else (base,)
    landscape=LANDSCAPES if touch and engine=='webgl' else LANDSCAPES[:1] if touch else ((1280,720),)
    page=browser.new_page(viewport=dict(width=width,height=base[1]),is_mobile=touch,has_touch=touch,
                          reduced_motion='reduce')
    TourPage(page,engine,folder)
    if version=='trial':
        page.route('**/client.js',trial)
    page.set_default_timeout(6500)
    errors,frames,restored,photos=[],{},[],{}
    prefix=f'{version}-{engine}-{width}-'
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url+'/?world=marrakesh',wait_until='domcontentloaded')

    def button(b):
        b.tap() if touch else b.press('Enter')

    def press(key,label=None):
        b=page.locator('#'+key)
        if label:
            expect(b).to_have_text(label)
        button(b)

    def settle():
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(r))))')

    def size(dims):
        page.set_viewport_size(dict(width=dims[0],height=dims[1]))
        settle()

    def read_frame():
        row=page.evaluate(wide.SAMPLE)
        row.update(page.evaluate("""()=>{
          const journal=document.getElementById('field-journal');
          return {visible:!!journal.offsetWidth,hidden:journal.hidden,
            filter:document.getElementById('journal-filter').value,
            entries:document.querySelectorAll('#journal-places li').length,
            viewport:[innerWidth,innerHeight]};
        }"""))
        assert row['ray']['backend']==engine
        return row

    def record(key):
        settle()
        row=read_frame()
        row['projection']=wide.project(geometry,row)
        frames[key]=row
        return row

    def photo(key):
        filename=folder/(prefix+key+'.jpg')
        page.screenshot(path=filename,quality=93)
        photos[filename.name]=digest(filename)

    def select(key):
        page.locator('#journal-filter').select_option(key)
        settle()

    def enter(answer):
        for label in TRAIL:
            press('inspect-story',label)
        if answer=='match':
            press('inspect-story-other','Smooth')
            press('inspect-story','See original')
        else:
            press('inspect-story','Notched')
        page.wait_for_function('visit.x===8.233&&visit.z===-16.7&&visit.zoom')

    def restore():
        press('inspect-frontline','Return to start')
        expect(page.locator('#inspect-story')).to_have_text('Find the forgery')
        settle()
        restored.append(read_frame())

    press('arda-intro-skip')
    observe(page)
    page.evaluate(OBSERVE.replace('window.arena =','window.host=this;window.eyeDrop=p.exploreEyeDrop??0;window.arena ='))
    press('inspect-lobby')
    page.wait_for_function("window.arena?.world==='marrakesh' && window.visit?.zoom===false")
    origin=page.evaluate('visit')
    revision=page.evaluate('arena.mapRevision')
    geometry=page.evaluate(wide.VERTICES)
    page.evaluate(wide.TRACE)
    for answer in ('original','match'):
        enter(answer)
        for zoom in (2,1):
            key=f'{answer}-{zoom}-'
            if zoom==1:
                press('inspect-magnify')
            record(key+'closed')
            press('journal-toggle')
            select('all')
            for w,h in portrait+landscape:
                page.set_viewport_size(dict(width=w,height=h))
                record(key+str(w))
                if engine=='webgl' and answer=='match' and zoom==1 and w in (320,568):
                    photo('open-'+str(w))
            if touch:
                size(landscape[0])
            press('inspect-expand')
            record(key+'expanded-wide')
            size(base)
            record(key+'expanded-home')
            press('inspect-expand')
            record(key+'returned')
            if answer=='match' and zoom==1:
                for name in FILTERS:
                    select(name)
                    record('filter-'+name)
                select('walks')
                size(landscape[0])
                record('rotate-walks')
                size(base)
                record('restore-walks')
                select('all')
                record('saved')
                card=download(page,'marrakesh','Jar carving',folder/(prefix+'jar.png'),lambda:press('inspect-postcard'))
                select('postcard')
                press('journal-postcard-open')
                download_journal_copy(page,card,button)
                press('postcard-preview-close')
                select('all')
            press('journal-toggle')
            record(key+'closed-again')
        restore()
    enter('original')
    press('inspect-magnify')
    press('journal-toggle')
    select('walks')
    record('before-walk')
    page.locator('#inspect-view').focus()
    walk=motion(page,touch)
    walk['end']=read_frame()
    press('journal-toggle')
    restore()
    enter('original')
    press('inspect-magnify')
    press('journal-toggle')
    settle()
    press('inspect-close')
    press('inspect-lobby')
    expect(page.locator('#inspect-story')).to_have_text('Find the forgery')
    settle()
    reopened=page.evaluate('visit')
    page.close()
    assert not errors,errors
    return dict(revision=revision,width=width,engine=engine,frames=frames,errors=errors,restored=restored,
                card=card,origin=origin,reopened=reopened,walk=walk,geometry=geometry,photos=photos)


def capture(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for engine,width in MATRIX:
            for version in VARIANTS:
                result=run(browser,url,folder,version,engine,width)
                write(folder/f'{version}-{engine}-{width}.json',result)
                print(version,engine,width,len(result['frames']),flush=True)


COMPACT="""@media (pointer:coarse) and (orientation:landscape) and (min-width:568px) and (max-width:699px) and (max-height:440px) {
 #inspect-panel[open][data-jar-frame]:not(.expanded-view):has(#field-journal:not([hidden])){
   width:100%; max-width:100%; height:100dvh; max-height:100dvh; padding:4px; margin:0;
   display:grid; grid-template-columns:45% minmax(0,1fr);
   grid-template-rows:auto minmax(64px,1fr); column-gap:6px;
   & .inspect-toolbar, & #inspect-touch, & #inspect-hint, & #journal-status, & #postcard-status {grid-column:1/-1;}
   & .inspect-toolbar {gap:3px 4px; margin:0 0 3px; padding:0 0 3px; justify-content:flex-start;}
   & .inspect-toolbar button {min-height:44px;min-width:44px;padding:2px 5px;}
   & .inspect-destination {flex:1 0 100%;flex-wrap:nowrap;gap:6px;}
   & #inspect-title {font-size:16px;line-height:1.12;flex:0 1 24%;}
   & #inspect-arrival {flex:1;max-width:none;}
   & #inspect-touch, & #inspect-hint {margin-top:3px;}
   & #field-journal {grid-area:2/1; margin:0;max-height:none; min-width:0; padding:4px;}
   & #journal-filter, & #field-journal button {min-height:44px; min-width:44px;}
   & .inspection-frame {grid-area:2/2;height:100%;}
 }
}"""


def compact(url,folder):
    from playwright.sync_api import sync_playwright
    from platform_tour_check import OBSERVE
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=320,height=568),is_mobile=True,has_touch=True,reduced_motion='reduce')
        page.set_default_timeout(5000)
        page.route('**/client.js',trial)
        page.goto(url+'/?world=marrakesh',wait_until='domcontentloaded')
        page.add_style_tag(content=COMPACT)
        page.locator('#arda-intro-skip').tap()
        page.evaluate(OBSERVE.replace('window.arena =','window.host=this;window.eyeDrop=p.exploreEyeDrop??0;window.arena ='))
        page.locator('#inspect-lobby').tap()
        page.wait_for_function("window.arena?.world==='marrakesh'")
        geometry=page.evaluate(wide.VERTICES)
        page.evaluate(wide.TRACE)
        frames={}
        for answer in ('original','match'):
            for _ in TRAIL:
                page.locator('#inspect-story').tap()
            if answer=='match':
                page.locator('#inspect-story-other').tap()
            page.locator('#inspect-story').tap()
            page.wait_for_function('visit.x===8.233&&visit.z===-16.7&&visit.zoom')
            page.locator('#journal-toggle').tap()
            for zoom in (2,1):
                if zoom==1:
                    page.locator('#inspect-magnify').tap()
                for w,h in LANDSCAPES[:3]:
                    page.set_viewport_size(dict(width=w,height=h))
                    page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(r))))')
                    frame=page.evaluate(wide.SAMPLE)
                    frame['projection']=wide.project(geometry,frame)
                    frames[f'{answer}-{zoom}-{w}']=frame
                    print(answer,zoom,w,frame['size'],frame['overflow'],frame['edge'],frame['projection']['bottomPx'],flush=True)
                    if answer=='match' and w==568 and zoom==1:
                        page.screenshot(path=folder/'compact-568.jpg',quality=93)
            page.set_viewport_size(dict(width=320,height=568))
            page.locator('#journal-toggle').tap()
            page.locator('#inspect-frontline').tap()
        write(folder/'compact.json',frames)
        page.close()


def compare(a,b):
    assert a['geometry']==b['geometry'] and len(a['geometry'])==98
    assert a['revision']==b['revision'] and a['frames'].keys()==b['frames'].keys()
    assert a['restored']==b['restored']
    width=a['width']
    assert (a['card']['sha256']==b['card']['sha256'])==(width==1120)
    for row in (a,b):
        assert row['origin']==row['reopened'] and not row['errors']
        assert len(row['restored'])==3
        for stop in row['restored']:
            assert stop['camera']==row['origin'] and not stop['eyeDrop']
        walk=row['walk']
        p,q=walk['start'],walk['settled']
        assert q==walk['stopped'] and hypot(q['x']-p['x'],q['z']-p['z'])>=1
        assert not walk['end']['eyeDrop'] and walk['end']['filter']=='walks'
        assert walk['end']['camera']==q
        assert row['card']['exactFrame'] and row['card']['frame']==row['frames']['saved']['size']
        assert row['card']['caption']=='Jar carving'
        for name,count in zip(FILTERS,[22,24,11,0,0,11],strict=True):
            active=row['frames']['filter-'+name]
            assert active['filter']==name and active['entries']==count
        for key in ('rotate-walks','restore-walks'):
            assert row['frames'][key]['filter']=='walks'
        for answer in ('original','match'):
            for zoom in (1,2):
                prefix=f'{answer}-{zoom}-'
                ref=row['frames'][prefix+'closed']
                for key in ('camera','size','eyeDrop'):
                    assert ref[key]==row['frames'][prefix+'closed-again'][key]
                    assert row['frames'][prefix+'returned'][key]==row['frames'][prefix+str(width)][key]
    changed=[]
    for key,v in b['frames'].items():
        old=a['frames'][key]
        for frame in (old,v):
            assert frame['projection']==wide.project(a['geometry'],frame)
            assert frame['tag'] and frame['ray']['backend']==a['engine']
        if v==old:
            continue
        assert width==320 and v['visible'] and not v['expanded'] and not v['camera']['zoom']
        assert dict(v,eyeDrop=old['eyeDrop'],projection=old['projection'],ray=old['ray'])==old
        assert dict(v['ray'],eye=old['ray']['eye'])==old['ray']
        assert v['eyeDrop']>0 and not old['eyeDrop'] and v['projection']['bottomPx']>0
        changed.append(key)
    affected=[key for key in changed if key.split('-')[-1] in {str(w)for w,h in SIZES}]
    for key in affected:
        old,new=[row['frames'][key]for row in (a,b)]
        assert old['projection']['below']==13 and new['projection']['below']==0
        assert new['projection']['bottomPx']>1 and new['eyeDrop']==.055
        assert not new['overflow'] and new['edge']>=0
    return dict(width=width,engine=b['engine'],pairs=len(a['frames']),changed=changed,portrait=affected,
                margins={key:[row['frames'][key]['projection']['bottomPx']for row in (a,b)]
                         for key in affected})


def verify(folder):
    if folder:
        data={f'{engine}-{width}':[read(folder/f'{stage}-{engine}-{width}.json') for stage in VARIANTS]
              for engine,width in MATRIX}
    else:
        data=json.loads(gzip.decompress((ROOT/'records.json.gz').read_bytes()))
    matches=[compare(*rows)for rows in data.values()]
    assert sum(len(r['portrait']) for r in matches)==14
    assert sum(r['pairs'] for r in matches)==146
    if folder:
        ROOT.mkdir(exist_ok=True,parents=True)
        (ROOT/'records.json.gz').write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))
    photos={}
    for rows in data.values():
        for row in rows:
            files=dict(row['photos'])
            if row['width']==320:
                files[row['card']['file']]=row['card']['sha256']
            for name,sha in files.items():
                if folder:
                    copyfile(folder/name,ROOT/name)
                assert digest(ROOT/name)==sha
                photos[name]=sha
    if folder:
        for file in ('compact.json','compact-568.jpg'):
            copyfile(folder/file,ROOT/file)
    compact_rows=read(ROOT/'compact.json')
    assert len(compact_rows)==12
    landscape={}
    for key,view in compact_rows.items():
        reference=data['webgl-320'][1]
        old=reference['frames'][key]
        assert old['camera']==view['camera']
        assert old['overflow']>0 and not view['overflow'] and view['edge']>=0
        assert all(w>=44 and h>=44 and not dx and not dy and edge>=0
                   for w,h,dx,dy,edge in view['buttons'].values())
        assert view['projection']==wide.project(reference['geometry'],view)
        assert view['projection']['bottomPx']>1
        landscape[key]=[old['overflow'],view['overflow']]
    photos['compact-568.jpg']=digest(ROOT/'compact-568.jpg')
    report=dict(matches=matches,photos=photos,records=digest(ROOT/'records.json.gz'),
                landscape=landscape,compact=digest(ROOT/'compact.json'))
    if folder:
        write(ROOT/'tour.json',report)
    assert read(ROOT/'tour.json')==report
    print(sum(r['pairs']for r in matches),'paired views. 14 touch portrait crops recovered.')


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=('capture','seal','verify'))
    ap.add_argument('--url',default='http://127.0.0.1:7294')
    ap.add_argument('--folder',type=Path,default=SCRATCH)
    args=ap.parse_args()
    if args.action=='capture':
        capture(args.url.rstrip('/'),args.folder)
        compact(args.url.rstrip('/'),args.folder)
    else:
        verify(args.folder if args.action=='seal' else None)
