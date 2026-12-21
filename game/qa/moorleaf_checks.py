"""Verify Towline and Moorleaf in two publications of the same 24 sectors."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from shutil import copyfile

import towline_checks as prior
from towline_checks import (BOTH, HERE, WORLD, benchmark, digest, goldrim, pier, read, save,
                            sync_playwright, tools)

PREVIOUS = HERE.parent / 'verification/arda-worlds/towline'


@contextmanager
def release_names():
    # The original arrival recorder reads these names at capture and verification.
    saved=prior.EDITIONS
    try:
        prior.EDITIONS=('Towline','Moorleaf')
        yield
    finally:
        prior.EDITIONS=saved


def install_update(page,root,url):
    # Keep the browser profile, origin and real IndexedDB database. Only the
    # changed files switch publication on reload. Other assets match bytewise.
    from urllib.parse import urlsplit
    changed={'yard.css','field-journal.js','pinned-postcards.js','rival-motion.js','postcard-marks.js'}
    loaded={}
    def swap(route):
        name=urlsplit(route.request.url).path.removeprefix('/')
        body=(root/'wwwroot'/name).read_bytes()
        loaded[name]=sha256(body).hexdigest()
        route.fulfill(body=body,content_type='text/css' if name.endswith('.css') else 'text/javascript')
    for name in changed:
        page.route(url+'/'+name+'*',swap)
    return loaded


def pin_visit(browser,url,folder,mode,update=None):
    from playwright.sync_api import expect
    from towline_touch import Story

    visit=Story(browser,url,WORLD,folder,mode)
    page=visit.page
    errors=visit.errors
    visit.tap('inspect-story')
    card=visit.save(mode+'-original.png','Water tug')
    expect(page.locator('#journal-pin')).to_be_enabled()
    photos={}

    def photo(name):
        path=folder/(name+'.jpg')
        data=page.screenshot(path=path,quality=90)
        photos[name]=dict(photo=path.name,sha256=sha256(data).hexdigest())

    def album(p):
        p.locator('#journal-toggle').tap()
        p.locator('#journal-filter').select_option('postcard')
        p.locator('#journal-latest').wait_for()
        prior.ready(p)

    def enter(p):
        skip=p.locator('#arda-intro-skip')
        if skip.is_visible():
            skip.tap()
        p.locator('#inspect-lobby').tap()
        p.locator('#inspect-story').wait_for()
        album(p)

    def stored(p):
        return p.evaluate("""async()=>{
            const db=await import('/postcard-store.js');
            return (await db.readPinnedPostcards()).map(c=>[c.world,c.place,c.png.type]);
        }""")

    def empty(p):
        expect(p.locator('#journal-pins-empty')).to_have_text('No pinned postcards yet.')
        expect(p.locator('#journal-pins-empty')).to_be_visible()
        expect(p.locator('#journal-pins li')).to_have_count(0)
        assert not stored(p)

    def reload():
        page.reload(wait_until='domcontentloaded')
        enter(page)

    def pinned():
        expect(page.locator('#journal-pins li')).to_have_count(1)
        assert stored(page)==[[WORLD,'Water tug','image/png']]
        expect(page.locator('#journal-pins li')).to_contain_text('Water tug')

    album(page)
    empty(page)
    pin=page.locator('#journal-pin')
    before=pin.evaluate("""el=>{
        const r=el.getBoundingClientRect(),panel=document.querySelector('#field-journal');
        const centre=el.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
        const corners=[r.left+2,r.right-2].every(x=>[r.top+2,r.bottom-2].every(y=>
            el.contains(document.elementFromPoint(x,y))));
        return {scroll:panel.scrollTop,width:r.width,height:r.height,centre,corners};
    }""")
    if mode=='webgl':
        photo('pin')
    if not before['centre']:
        pin.scroll_into_view_if_needed()
    visit.tap('journal-pin')
    expect(pin).to_be_disabled()
    pinned()
    before['scrollAfter']=page.locator('#field-journal').evaluate('j=>j.scrollTop')
    mounted={}
    if update:
        expect(pin.locator('svg')).to_have_count(0)
        mounted=install_update(page,update,url)
    reload()
    pinned()
    assert page.evaluate('location.origin')==url
    stamp=page.locator('#journal-pins svg').evaluate_all('els=>els.map(e=>[e.dataset.motif,e.getAttribute("aria-hidden")])')
    expect(pin).to_be_hidden()
    link=page.locator('#journal-pins [aria-controls="postcard-preview"]')
    link.scroll_into_view_if_needed()
    if mode=='webgl':
        photo('reopened')
    link.tap()
    expect(page.locator('#postcard-preview-label')).to_contain_text('Water tug')
    with page.expect_download() as pending:
        visit.tap('journal-download-png')
    file=pending.value
    assert file.suggested_filename=='arda-harbor-postcard.png' and file.failure() is None
    assert sha256(file.path().read_bytes()).hexdigest()==card['sha256']
    visit.tap('postcard-preview-close')
    expect(link).to_be_focused()

    isolated=browser.new_page(viewport=dict(width=320,height=568),is_mobile=True,
                              reduced_motion='reduce',has_touch=True)
    isolated.on('pageerror',lambda error:errors.append(str(error)))
    isolated.set_default_timeout(9500)
    isolated.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')
    enter(isolated)
    empty(isolated)
    isolated.close()
    pinned()
    page.locator('#journal-pins button[aria-label^="Remove"]').tap()
    empty(page)
    reload()
    empty(page)
    page.close()
    assert not errors,errors
    return dict(update=mounted,mark=stamp,geometry=before,photos=photos,original=card['sha256'],caption=card['caption'],
                frame=card['frame'],restored=True,downloadIdentical=True,otherContextEmpty=True,
                previewFocus=True,removedAfterReload=True)


def pins(root,tag,url,update=None):
    folder=root/(tag+'-pins')
    folder.mkdir(exist_ok=True)
    result={}
    with sync_playwright() as pw:
        for mode in ('webgl','canvas'):
            args=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
            with pw.chromium.launch(channel='chrome',args=args) as browser:
                result[mode]=pin_visit(browser,url,folder,mode,update)
                print(mode,result[mode]['geometry'],flush=True)
    save(root/(tag+'-pins.json'),result)


def method_report(root,folders,hashes):
    from reedwax_rooms import build
    binary=build(root/'methods',folders[0],[HERE/'moorleaf_checks_methods.cs'])
    path=root/'methods.json'
    tools.invoke('dotnet',binary,*(f/'PrismYard.Server.dll' for f in folders),path)
    samples=read(path)
    assert [row.pop('assembly') for row in samples]==hashes
    versions={tag:row.pop('version') for tag,row in zip(BOTH,samples,strict=True)}
    assert samples[0]==samples[1] and samples[0]['bodies']>0
    return dict(versions=versions,**samples[0])


def browser(root,folder,tag,url):
    prior.resources(root,folder,tag,url)
    pier.browser(root,folder,tag,url)
    prior.mobile(root,tag,url)
    prior.silent_entry(root,tag,url)
    pins(root,tag,url)


def served(root,folder,tag,url):
    from urllib.request import urlopen
    values=read(root/(tag+'-resources.json'))
    for key in ('pinned-postcards.js','field-journal.js','postcard-store.js','explore-postcard.js',
                'journal-photo-viewer.js','postcard-marks.js'):
        path=folder/'wwwroot'/key
        if key=='postcard-marks.js' and tag=='before':
            assert not path.exists()
            continue
        with urlopen(url+'/'+key,timeout=12) as response:
            body=response.read()
        assert body==path.read_bytes()
        values[key]=sha256(body).hexdigest()
    save(root/(tag+'-resources.json'),values)


def verify_delivery(load,folders):
    def catalog(tag,folder):
        data=load(tag+'-catalog')
        served=data.pop('served')|load(tag+'-resources')
        public=folder/'wwwroot'
        files={path.relative_to(public).as_posix():sha256(path.read_bytes()).hexdigest()
               for path in public.rglob('*') if path.is_file()}
        assert all(files[k]==v for k,v in served.items())
        return data,served,files

    old,before,left=catalog('before',folders[0])
    new,after,right=catalog('after',folders[1])
    assert old==new
    expected={'yard.css','rival-motion.js','pinned-postcards.js','field-journal.js'}
    assert set(before)<set(after) and after.keys()-before.keys()=={'postcard-marks.js'}
    assert {k for k in before if before[k]!=after[k]}==expected
    changed=sorted(k for k in left if left[k]!=right[k])
    assert set(changed)=={name+suffix for name in expected for suffix in ('','.br','.gz')}
    added=sorted(right.keys()-left.keys())
    assert added==['postcard-marks.js','postcard-marks.js.br','postcard-marks.js.gz']
    return new,dict(files=len(right),changed=changed,added=added),dict(before=before,after=after)


def verify_wire(load,hashes,baseline):
    old,new=[load(tag+'-wire') for tag in BOTH]
    assert [old.pop('assembly'),new.pop('assembly')]==hashes and old==new
    assert new['probe']==baseline['respawn']
    for row in new['samples']:
        assert row.pop('fields')==row['projected']==4*row['frames']
        assert row.pop('marked')==row['eligible']
    assert digest(new['samples'])==baseline['matches']
    return dict(baseline,unchangedFields=len(baseline['priorFields'])+1)


def verify_mobile(root,load,baseline,served):
    views={}
    gallery={}
    for tag in BOTH:
        modes=load(tag+'-mobile')
        pins=gallery[tag]=load(tag+'-pins')
        rows=views[tag]={}
        assert set(pins)==set(modes)=={'canvas','webgl'}
        for mode,visits in modes.items():
            assert [v['zoom'] for v in visits]==[False,True]
            for v in visits:
                key=f"{mode}-{1+int(v['zoom'])}"
                tug=v['tug']
                assert min(v['entryStep'],v['tugStep'])>.12
                assert tug['choices']==['Transfer hose','Signal tug'] and tug['readable']
                assert v['entry']['pose']==v['returned']['pose']
                assert v['story']['pose']['zoom']!=v['magnified']['pose']['zoom']
                for name in ('entry','story','magnified','returned','tug'):
                    s=v[name]
                    assert s['renderer']==mode and s['hint'] and not s['missed']
                    assert not s['scroll'] and s['overflow']==[0,0]
                    assert len(s['touch'])==5 and all(min(w,h)>=44 for _,w,h in s['touch'])
                row=dict(entry=v['entry']['frame'],tug=tug['frame'],pose=tug['pose'],buttons=tug['touch'])
                assert all(baseline[key][k]==value for k,value in row.items())
                rows[key]=dict(row,stepMetres=[v['entryStep'],v['tugStep']])
            card=pins[mode]
            assert card['frame']==rows[key]['tug'] and card['caption']=='Water tug'
            assert all(card[k] for k in ('downloadIdentical','otherContextEmpty','restored','previewFocus','removedAfterReload'))
            panel=card['geometry']
            assert panel['centre']==(tag=='after')
            if tag=='after':
                assert panel['height']>=44 and panel['width']>=44 and panel['corners']
                assert panel['scroll']==panel['scrollAfter']==0
            else:
                assert panel['scrollAfter']>panel['scroll']
            assert card['mark']==([['Sand timer','true']] if tag=='after' else [])
            folder=root/(tag+'-pins')
            assert sha256((folder/(mode+'-original.png')).read_bytes()).hexdigest()==card['original']
            for item in card['photos'].values():
                source=folder/item['photo']
                assert sha256(source.read_bytes()).hexdigest()==item['sha256']
                item['photo']=tag+'-'+source.name
                copyfile(source,root/'verified'/item['photo'])
    upgraded=load('upgrade-pins')
    changes=set(served['after'])-set(served['before'])
    changes.update(k for k,v in served['before'].items() if v!=served['after'][k])
    assert len(changes)==5 and set(upgraded)=={'webgl','canvas'}
    for mode,record in upgraded.items():
        assert record['update']=={k:served['after'][k] for k in changes}
        for key in ('geometry','frame','original','caption'):
            assert record[key]==gallery['before'][mode][key]
        for key in ('mark','restored','downloadIdentical','otherContextEmpty','previewFocus','removedAfterReload','original'):
            assert record[key]==gallery['after'][mode][key]
        for name,item in record['photos'].items():
            source=root/'upgrade-pins'/item['photo']
            assert sha256(source.read_bytes()).hexdigest()==item['sha256']
            if name=='pin':
                assert item['sha256']==gallery['before'][mode]['photos']['pin']['sha256']
                item['photo']='before-pin.jpg'
            else:
                item['photo']='upgrade-reopened.jpg'
                copyfile(source,root/'verified'/item['photo'])
    return dict(views=views,pins=gallery,upgrade=upgraded,movements=8,cancellations=4,releases=4,returns=4,reopens=4)


def verify(root,folders):
    def load(name):
        return read(root/(name+'.json'))

    previous=read(PREVIOUS/'checks/regression.json')
    data,assets,served_files=verify_delivery(load,folders)
    versions=data['versions']
    assert versions==read(PREVIOUS/'release.json')['worlds']
    revisions={k:[v,v] for k,v in versions.items()}
    hashes=[sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest() for folder in folders]
    assert hashes[0]==previous['assemblies']['after']
    assert digest(data['layout'])==previous['layout']
    meshes=data['meshes']
    for sector in meshes.values():
        sector.pop('details')
    assert meshes==previous['geometry']['unchanged']
    baseline=dict(previous,motion={'after':previous['motion']},chase={'after':previous['chase']})
    result=goldrim.gameplay(root,load,revisions,hashes,baseline)
    for key in ('sightSha256','openingsSha256','moving','worlds','starts','cover','openings'):
        assert result[key]==previous[key],key
    result.update(assets=assets,served=served_files,assemblies=dict(zip(BOTH,hashes)),revisions=revisions,
                  layout=previous['layout'],geometry=previous['geometry'])
    paths=load('paths')
    assert len(paths)==286 and sum(r['matchingFrames'] for r in paths)==196788
    assert load('progress')['total']==98
    for name in ('walks','exit'):
        a,b=[(root/f'{tag}-{name}.txt').read_bytes() for tag in BOTH]
        assert a==b and (name!='walks' or b'22 walks, 76 stops, 9002 matching camera frames' in a)
    fixed=load('static')['sectors']
    lights=load('lighting')['worlds']
    assert len(fixed)==len(lights)==24
    assert {s['revision'] for s in fixed}==set(versions.values())
    assert {s['world']:s['revision'] for s in lights}==versions
    assert all(s['differences']==0 and s['candidate']==s['reference'] for s in fixed)
    assert all(h['culledPixelDifferences']==h['cachedPixelDifferences']==0 for s in lights for h in s['headings'])
    result.update(light=sum(len(r['headings']) for r in lights),static=sum(r['frames'] for r in fixed),
                  floorChecks=sum(r['floorSamples'] for r in fixed),guidedWalks=22,stops=76,guidedFrames=9002,
                  directedPaths=286,pairedFrames=196788,walkProgress=98)
    totals={k:sum(s['candidate'][k] for s in fixed) for k in ('draws','ranges','vertices')}
    result['rendering']=dict(submissions=totals,breakwater=next(s for s in fixed if s['revision']==revisions[WORLD][1]),
                             lighting=next(s for s in lights if s['world']==WORLD))
    result.update(pier.controls(load,revisions[WORLD]))
    assert all(r['waitingRoom']['profileStatus']==200 and r['waitingRoom']['roomAfterClosingExplore']=='silent'
               for r in result['audio'].values())
    with release_names():
        result['breakwater']=prior.local_report(load,folders,hashes,revisions[WORLD])
    (root/'verified').mkdir(exist_ok=True)
    result['mobile']=verify_mobile(root,load,previous['mobile']['views']['after'],served_files)
    result['server']=method_report(root,folders,hashes)
    result['wire']=verify_wire(load,hashes,previous['wire'])
    result['breakwater']['entrySound']={tag:load(tag+'-silent') for tag in BOTH}
    for tag,rows in result['breakwater']['entrySound'].items():
        assert [(item['bed'],item['steps']) for item in rows]==[(False,False),(True,False),(False,True),(True,True)]
        for item in rows:
            assert item['context']==(item['bed'] or item['steps'])
            assert (item['ambient']>0)==item['bed'] and item['requestMs']>=0
    result['rendering']['alternating']=prior.benchmark_report(load)
    assert result['rendering']['submissions']==previous['rendering']['submissions']
    save(root/'verified/regression.json',result)
    print('Passed',result['moving'],result['breakwater']['silhouettes'])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('before','after','scratch'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--old',default='http://127.0.0.1:5081')
    parser.add_argument('--new',default='http://127.0.0.1:7304')
    parser.add_argument('--suite',choices=('all','native','benchmark','browser','verify'),default='all')
    args=parser.parse_args()
    root=args.scratch.resolve()
    root.mkdir(parents=True,exist_ok=True)
    folders=[args.before.resolve(),args.after.resolve()]
    if args.suite in ('all','native'):
        with release_names():
            for i in range(2):
                prior.captures(root,folders,i)
    if args.suite in ('all','benchmark'):
        benchmark(root,folders)
    if args.suite in ('all','browser'):
        for tag,folder,url in zip(BOTH,folders,[args.old,args.new]):
            browser(root,folder,tag,url)
            served(root,folder,tag,url)
        pins(root,'upgrade',args.old,folders[1])
        tools.run('frontline_static_check',args.new,args.old,root/'static.json')
        tools.run('frontline_lighting_check',args.new,'--output',root/'lighting.json')
    if args.suite in ('all','verify'):
        verify(root,folders)
