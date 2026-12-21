"""Replay Dyer's Cut with the journal visible, rotated, expanded and closed."""
from argparse import ArgumentParser
import gzip
import json
from math import hypot
from pathlib import Path
from shutil import copyfile
from amberfold_jar import MATRIX, LANDSCAPES
import waystitch_jar as wide
from presswell_jar import SIZES, TRAIL, digest, read, write
from seedrise_jar import FILTERS

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/goldrim/story'
SCRATCH=Path('.local-check/goldrim-story')
STAGES=('before','after')

PHOTOS={
    ('webgl',320):('match-1-320','match-2-320','match-1-568','match-2-568','match-1-expanded-wide',
                   'match-1-closed','match-1-640','match-1-667','match-1-844','rotate-walks','filter-walks'),
    ('canvas',320):('match-1-320','match-1-568','match-1-expanded-wide'),
    ('webgl',1120):('match-1-1120','match-2-1120')
}

CONTROLS="""()=>{
  const panel=document.getElementById('inspect-panel');
  const ids=['inspect-magnify','inspect-expand','inspect-postcard','journal-toggle','inspect-close',
    'inspect-frontline','inspect-story','journal-filter','inspect-hint','inspect-pace'];
  const controls=ids.map(k=>document.getElementById(k)).concat([...document.querySelectorAll('#inspect-touch button')]);
  return {sideways:panel.scrollWidth-panel.clientWidth,scroll:panel.scrollTop,
    controls:Object.fromEntries(controls.filter(c=>c.offsetWidth).map(c=>{
      const r=c.getBoundingClientRect();
      return [c.id||c.dataset.key,[r.x,r.y,r.width,r.height,c.contains(document.elementFromPoint(
        r.x+r.width/2,r.y+r.height/2))]];
    }))};
}"""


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
    page.set_default_timeout(12000)
    layout={}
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
        layout[key]=page.evaluate(CONTROLS)
        if key in PHOTOS[engine,width]:
            photo(key)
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
    press('inspect-magnify')
    settle()
    extra=download(page,'marrakesh','Jar carving',folder/(prefix+'jar-2.png'),lambda:press('inspect-postcard'))
    press('inspect-close')
    press('inspect-lobby')
    expect(page.locator('#inspect-story')).to_have_text('Find the forgery')
    settle()
    reopened=page.evaluate('visit')
    page.close()
    assert not errors,errors
    return dict(revision=revision,width=width,engine=engine,frames=frames,errors=errors,restored=restored,
                card=card,extra=extra,layout=layout,origin=origin,reopened=reopened,walk=walk,geometry=geometry,photos=photos)


def capture(url,folder,version):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for engine,width in MATRIX:
            result=run(browser,url,folder,version,engine,width)
            write(folder/f'{version}-{engine}-{width}.json',result)
            print(version,engine,width,len(result['frames']),flush=True)


def short_view(frame):
    p=frame['projection']
    return dict(buffer=frame['size'],bottomPx=p['bottomPx'],below=p['below'],eyeDrop=frame['eyeDrop'],
                overflow=frame['overflow'],edge=frame['edge'],horizontalDegrees=p['horizontalDegrees'])


def check(row):
    assert len(row['geometry'])==98 and not row['errors']
    assert row['origin']==row['reopened'] and len(row['restored'])==3
    width=row['width']
    assert set(row['layout'])==row['frames'].keys()
    assert len(row['frames'])==(70 if (row['engine'],width)==('webgl',320) else 38)
    for key,v in row['frames'].items():
        assert v['projection']==wide.project(row['geometry'],v) and v['tag']
        ray=v['ray']
        for x,y,z in row['geometry']:
            scale=ray['focal']/(ray['z']-z)
            assert v['size'][0]/2>abs(scale*(x-ray['x']))
            assert v['size'][1]/2+scale*(ray['eye']-y)>0
        assert v['visible']==(not v['expanded'] and not v['hidden'])
        assert v['ray']['backend']==row['engine'] and v['camera']['x']==8.233 and v['camera']['z']==-16.7
        assert not row['layout'][key]['sideways']
    for answer in ('original','match'):
        for zoom in (1,2):
            frames=row['frames']
            stem=f'{answer}-{zoom}-'
            at=frames[stem+str(width)]
            assert at['camera']['zoom']==(zoom==2)
            for field in ('camera','size','projection','eyeDrop'):
                assert frames[stem+'returned'][field]==at[field]
                assert frames[stem+'closed'][field]==frames[stem+'closed-again'][field]
            for field in ('expanded-wide','expanded-home'):
                assert frames[stem+field]['expanded']
    for kind,count in zip(FILTERS,[22,24,11,0,0,11],strict=True):
        frame=row['frames']['filter-'+kind]
        assert frame['filter']==kind and frame['entries']==count
    for key in ('rotate-walks','restore-walks','before-walk'):
        assert row['frames'][key]['filter']=='walks' and row['frames'][key]['entries']==22
    for returned in row['restored']:
        assert returned['camera']==row['origin'] and not returned['eyeDrop'] and not returned['tag']
    assert [v['filter'] for v in row['restored']]==['all','all','walks']
    walk=row['walk']
    p,q=walk['start'],walk['settled']
    assert walk['end']['filter']=='walks' and not walk['end']['eyeDrop']
    assert q==walk['end']['camera']==walk['stopped'] and p==row['frames']['before-walk']['camera']
    assert hypot(p['x']-q['x'],p['z']-q['z'])>=1
    # The 2x postcard is made after the walk, with the Walks filter still active.
    for info,frame,pose in ((row['card'],'saved','saved'),(row['extra'],'before-walk',f'original-2-{width}')):
        ref=row['frames'][pose]
        assert info['world']=='marrakesh' and info['caption']=='Jar carving' and info['exactFrame']
        assert info['frame']==row['frames'][frame]['size']
        assert info['pose']==[ref['camera'][k] for k in ('x','y','z','yaw')]


def compare(old,new):
    for row in old,new:
        check(row)
    for key in ('width','engine','revision','geometry','origin','reopened'):
        assert old[key]==new[key]
    assert old['frames'].keys()==new['frames'].keys()
    width,engine=new['width'],new['engine']
    portraits,landscapes,missed={}, {}, {}
    changed=[]
    for name,v in new['frames'].items():
        prior=old['frames'][name]
        for k in ('camera','expanded','hidden','visible','viewport','filter','entries','tag'):
            assert v[k]==prior[k],(name,k)
        if v!=prior:
            changed.append(name)
        w,h=v['viewport']
        zoom=v['camera']['zoom']
        assert not v['overflow'] and v['edge']>=0
        assert not v['projection']['below'] and v['projection']['bottomPx']>=1
        if width==320 and w>h:
            landscapes[name]=dict(before=short_view(prior),after=short_view(v))
            if not v['expanded']:
                for key,(_,_,bw,bh,hit) in new['layout'][name]['controls'].items():
                    assert hit and (key=='inspect-hint' or min(bw,bh)>=44)
        if width==320 and name.endswith(tuple(f'-1-{size}' for size,_ in SIZES)):
            assert prior['projection']['below']==13 and prior['projection']['bottomPx']<0
            assert v['projection']['below']==0 and v['projection']['bottomPx']>1
            assert v['eyeDrop']==.055 and not prior['eyeDrop']
            assert v['size']==prior['size'] and v['buttons']==prior['buttons']
            assert v['projection']['horizontalDegrees']==prior['projection']['horizontalDegrees']
            portraits[name]=[prior['projection']['bottomPx'],v['projection']['bottomPx']]
        if width==1120 or v['hidden'] or (zoom and w<h):
            assert v==prior,name
        missed_buttons=[key for key,bounds in new['layout'][name]['controls'].items() if not bounds[-1]]
        if missed_buttons:
            # On reopening Walks after preview, the filter can be outside
            # the journal's own scroll window. No newly obscured controls.
            assert name=='before-walk' and missed_buttons==['journal-filter']
            missed[name]=missed_buttons
    assert len(portraits)==(0 if width==1120 else 12 if engine=='webgl' else 2)
    assert old['extra']['sha256']==new['extra']['sha256']
    assert (old['card']['sha256']==new['card']['sha256'])==(width==1120)
    return dict(width=width,mode=engine,visits=len(new['frames']),returns=3,restored=True,walks=1,filters=6,
                postcards=2,downloads=3,photos=len(new['photos'])+2,changed=changed,portrait=portraits,
                recovered=len(portraits),landscape=landscapes,offCentre=missed)


def load_builds():
    path=ROOT/'records.json.gz'
    assert digest(path)==read(ROOT/'tour.json')['records']
    return json.loads(gzip.decompress(path.read_bytes()))


def verify(folder=None):
    import goldrim_story_orient as orient
    path=ROOT/'records.json.gz'
    sweep=ROOT/'rotation.json.gz'
    if folder:
        ROOT.mkdir(exist_ok=True,parents=True)
        builds={stage:[read(folder/f'{stage}-{engine}-{width}.json')for engine,width in MATRIX]
                for stage in STAGES}
        path.write_bytes(gzip.compress(json.dumps(builds,separators=(',',':')).encode(),mtime=0))
        turns={stage:read(folder/f'{stage}-orient.json')for stage in STAGES}
        sweep.write_bytes(gzip.compress(json.dumps(turns,separators=(',',':')).encode(),mtime=0))
    else:
        builds=load_builds()
        turns=json.loads(gzip.decompress(sweep.read_bytes()))
    rotation=orient.compare(turns)
    assert all(turns[k]['revision']==builds[k][0]['revision'] for k in STAGES)
    previous=ROOT.parents[1]/'amberfold/jar/records.json.gz'
    assert digest(previous)==read(previous.parent/'tour.json')['records']
    prior=json.loads(gzip.decompress(previous.read_bytes()))
    matches,photos=[],{}
    for i,(engine,width) in enumerate(MATRIX):
        a,b=[builds[tag][i]for tag in STAGES]
        original=prior[f'{engine}-{width}'][0]
        assert a['frames']==original['frames']
        assert a['revision']==original['revision']
        matches.append(compare(a,b))
        for stage,row in zip(STAGES,(a,b)):
            files={**row['photos'],**{row[k]['file']:row[k]['sha256'] for k in ('card','extra')}}
            assert len(files)==len(PHOTOS[engine,width])+2
            for filename,sha in files.items():
                assert filename.startswith(f'{stage}-{engine}-{width}-')
                key=filename.removeprefix(stage+'-')
                if folder:
                    copyfile(folder/filename,ROOT/filename)
                assert digest(ROOT/filename)==sha
                photos.setdefault(key,{})[stage]=sha
    assert all(set(v)==set(STAGES) for v in photos.values())
    assert sum(m['visits'] for m in matches)==146 and sum(m['recovered']for m in matches)==14
    assert sum(v['projection']['below']>0 for r in builds['before'] for v in r['frames'].values())==52
    assert sum(v['overflow']>0 for r in builds['before'] for v in r['frames'].values())==18
    result=dict(matches=matches,photos=photos,records=digest(path),rotation=rotation,sweep=digest(sweep))
    if folder:
        write(ROOT/'tour.json',result)
    assert read(ROOT/'tour.json')==result
    print('146 public views compared, 14 portrait crops recovered,',len(photos),'photo pairs.')
    print(rotation['pairs'],'additional rotation pairs,',rotation['cropped'],'inlay crops recovered.')


def live(url,touch,folder):
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        row=run(browser,url.rstrip('/'),folder,'live','webgl',320 if touch else 1120)
    write(folder/'tour.json',row)
    builds=load_builds()
    index=0 if touch else 2
    baseline=builds['after'][index]
    assert row['frames']==baseline['frames'] and row['revision']==baseline['revision']
    result=compare(builds['before'][index],row)
    return dict(width=row['width'],input='touch' if touch else 'keyboard',visits=result['visits'],
                recovered=result['recovered'],restored=True,filters=6,downloads=3,
                revision=row['revision'],browserErrors=row['errors'])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=(*STAGES,'seal','verify','live'))
    ap.add_argument('--url')
    ap.add_argument('--folder',default=SCRATCH,type=Path)
    args=ap.parse_args()
    url=args.url or ('http://127.0.0.1:7296' if args.action=='after' else 'http://127.0.0.1:5081')
    if args.action in STAGES:
        capture(url.rstrip('/'),args.folder,args.action)
    elif args.action=='live':
        for touch in (True,False):
            print(live(url,touch,args.folder/('touch' if touch else 'keyboard')))
    else:
        verify(args.folder if args.action=='seal' else None)
