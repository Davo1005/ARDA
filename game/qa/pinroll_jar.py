"""Dyer's Cut. Retest both links to the carving at 1x and 2x."""
import argparse
import math
import shutil
from pathlib import Path

import waystitch_jar as wide
from presswell_jar import BUILDS, WIDTHS, TRAIL, read, write, digest

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/pinroll/jar'
NEAR=((900,700),(960,800),(1280,720),(1440,900))


def zoom_proof(browser,url,folder,width,trial=False):
    from playwright.sync_api import expect
    from world_scenic_check import observe
    from place_postcard_check import download
    from platform_tour_check import OBSERVE

    touch=width==320
    height=568 if touch else 790
    p=browser.new_page(viewport=dict(width=width,height=height),is_mobile=touch,
                       has_touch=touch,reduced_motion='reduce')
    p.set_default_timeout(8500)
    errors,photos,cards,checks=[],[],[],{}
    p.on('pageerror',lambda e:errors.append(str(e)))
    if trial:
        def style(route):
            source=route.fetch()
            marker=b'[open][data-jar-frame]:not(.expanded-view):has(#field-journal[hidden])'
            assert source.body().count(marker)==1
            candidate=source.body().replace(marker,b'[open][data-jar-frame]:not(.expanded-view)')
            route.fulfill(response=source,body=candidate)
        p.route('**/yard.css',style)
    p.goto(url.rstrip('/')+'/?world=marrakesh',wait_until='domcontentloaded')

    def press(id,label=None):
        b=p.locator('#'+id)
        if label:
            expect(b).to_have_text(label)
        expect(b).to_be_in_viewport()
        b.tap() if touch else b.press('Enter')

    def settle():
        p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(r))))')

    def sample(key,photo=False):
        settle()
        value=p.evaluate(wide.SAMPLE)
        assert value['camera']['zoom'] and not value['eyeDrop']
        checks[key]=value
        if photo:
            filename=key+'.jpg'
            p.screenshot(path=folder/filename,quality=93)
            photos.append(filename)
        return value

    press('arda-intro-skip')
    observe(p)
    p.evaluate(OBSERVE.replace('window.arena =','window.host=this;window.eyeDrop=p.exploreEyeDrop??0;window.arena ='))
    press('inspect-lobby')
    p.wait_for_function("window.arena?.world==='marrakesh' && window.visit?.zoom===false")
    origin=p.evaluate('visit')
    p.evaluate(wide.TRACE)
    revision=p.evaluate('arena.mapRevision')
    for answer in ('original','match'):
        for label in TRAIL:
            press('inspect-story',label)
        if answer=='original':
            press('inspect-story','Notched')
        else:
            press('inspect-story-other','Smooth')
            press('inspect-story','See original')
        p.wait_for_function("visit.x===8.233 && visit.z===-16.7 && visit.zoom")
        start=sample(f'{answer}-{width}')
        card=download(p,'marrakesh','Jar carving',folder/f'{answer}-{width}.png',lambda:press('inspect-postcard'))
        cards.append(card)
        assert card['frame']==start['size']
        press('inspect-expand')
        expanded=sample(f'{answer}Expanded2-{width}',True)
        assert expanded['expanded'] and expanded['camera']==start['camera']
        press('inspect-expand')
        press('journal-toggle')
        expect(p.locator('#field-journal')).to_be_visible()
        journal=sample(f'{answer}Journal-{width}',not touch)
        if not touch:
            for w,h in wide.DESKTOP[1:]:
                p.set_viewport_size(dict(width=w,height=h))
                sample(f'{answer}Journal-{w}')
            p.set_viewport_size(dict(width=width,height=height))
            settle()
        press('journal-toggle')
        expect(p.locator('#field-journal')).to_be_hidden()
        back=sample(f'{answer}Restored-{width}')
        assert start['camera']==journal['camera']==back['camera'] and start['size']==back['size']
        if answer=='match' and not touch:
            for w,h in NEAR:
                p.set_viewport_size(dict(width=w,height=h))
                sample(f'{answer}-{w}',True)
            p.set_viewport_size(dict(width=width,height=height))
            p.locator('#inspect-view').focus()
            for key,condition in [('Control','visit.crouch'),('ArrowLeft','visit.yaw!==Math.PI'),('w','visit.z!==-16.7')]:
                p.keyboard.down(key)
                p.wait_for_function(condition)
                sample(key)
                p.keyboard.up(key)
                settle()
        press('inspect-frontline','Return to start')
        p.wait_for_function('expected=>Object.keys(expected).every(k=>expected[k]===visit[k])',arg=origin)
        expect(p.locator('#inspect-story')).to_have_text('Find the forgery')
    press('inspect-close')
    p.close()
    assert not errors
    return dict(width=width,revision=revision,photos=photos,cards=cards,checks=checks,errors=errors)


def proof(url,folder,trial=False):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for w in ((1120,) if trial else WIDTHS):
            write(folder/f'zoom-{w}.json',zoom_proof(browser,url,folder,w,trial))
            print('2x',w,'postcards, journal and return passed',flush=True)


def compare(a,b,backend,brief=False):
    w=a['width']
    for key in ('width','geometry','controls','returns','reopened','photos','guards','cards'):
        assert a[key]==b[key],key
    for row in (a,b):
        assert not row['errors'] and len(row['geometry'])==98
        wide.guards(row,True)
        assert len(row['returns'])==2 and len(row['controls'])==3
        assert not any(v['tag'] or v['eyeDrop'] for v in row['returns']+row['controls']+[row['reopened']])
        assert all(v['camera']==row['reopened']['camera'] for v in row['returns'])
        assert len(row['cards'])==2
        for card in row['cards']:
            assert card['exactFrame'] and card['caption']=='Jar carving'
            assert card['frame']==row['poses'][Path(card['file']).stem]['size']
    sizes=wide.SIZES if w==320 else wide.DESKTOP
    if brief:
        sizes=sizes[:1]
    assert a['poses'].keys()==b['poses'].keys() and len(a['poses'])==8*len(sizes)
    assert set(tuple(v['viewport']) for v in b['poses'].values())==set(sizes)
    changes={}
    for key,old in a['poses'].items():
        new=b['poses'][key]
        assert old['tag'] and new['tag'] and old['camera']==new['camera']
        assert old['eyeDrop']==new['eyeDrop'] and new['expanded']==old['expanded']
        assert old['size'][0]==new['size'][0]
        for value in (old,new):
            assert value['ray']['backend']==backend
            assert wide.project(a['geometry'],value)==value['projection']
        assert new['projection']['horizontalDegrees']>=old['projection']['horizontalDegrees']
        assert new['projection']['bottomPx']>0 and not new['projection']['below']
        assert new['overflow']==0 and new['edge']>=0
        assert old['buttons'].keys()==new['buttons'].keys()
        assert all(dx==dy==0 and edge>=0 for x,y,dx,dy,edge in new['buttons'].values())
        if old==new:
            continue
        assert w==1120 and key.startswith('match-') and old['camera']['zoom'] and not old['expanded']
        assert new['size']==b['poses'][key.replace('match-','original-')]['size']
        assert old['overflow']>0 and old['size'][1]>new['size'][1]
        assert old['ray']['eye']==new['ray']['eye'] and math.isclose(new['ray']['eye'],.57)
        changes[key]=dict(before=old['size'],after=new['size'],overflowPx=old['overflow'],
                          edgePx=[old['edge'],new['edge']],bottomPx=new['projection']['bottomPx'])
    assert len(changes)==(0 if w==320 else 1 if brief else 10)
    return dict(width=w,backend=backend,poses=len(a['poses']),changes=changes,restored=True,
                minMarginPx=min(v['projection']['bottomPx'] for v in b['poses'].values()))


def zoom_compare(old,new,before,after):
    for extra,main in ((old,before),(new,after)):
        assert extra['revision']==main['revision'] and not extra['errors']
        w=extra['width']
        checks=extra['checks']
        for key,state in checks.items():
            assert state['camera']['zoom'] and not state['eyeDrop']
            if key in main['poses']:
                assert all(main['poses'][key][k]==v for k,v in state.items())
        for name in ('original','match'):
            start=checks[f'{name}-{w}']
            journal=checks[f'{name}Journal-{w}']
            back=checks[f'{name}Restored-{w}']
            assert start['camera']==journal['camera']==back['camera'] and start['size']==back['size']
        if w==1120:
            assert checks['Control']['camera']['crouch'] and math.isclose(checks['Control']['ray']['eye'],.19)
            assert checks['ArrowLeft']['camera']['yaw']!=math.pi and checks['w']['camera']['z']!=-16.7
            assert checks['w']['ray']['eye']==1.33 and checks['w']['camera']['y']==0
        assert len(extra['cards'])==2
        for card in extra['cards']:
            assert card['exactFrame'] and card['frame']==checks[Path(card['file']).stem]['size']
    assert new['cards'][0]['sha256']==new['cards'][1]['sha256']
    assert old['cards'][0]==new['cards'][0]
    assert old['photos']==new['photos']
    if new['width']==320:
        assert old['checks']==new['checks'] and old['cards']==new['cards']
    for key,v in old['checks'].items():
        if 'Journal' in key:
            assert v==new['checks'][key],key


def journal_trial(after,trial):
    assert after['revision']==trial['revision'] and after['cards']==trial['cards'] and not trial['errors']
    changes={}
    for key,new in trial['checks'].items():
        old=after['checks'][key]
        if key in ('ArrowLeft','w','Control'):
            assert new['size']==old['size'] and new['ray']['eye']==old['ray']['eye']
            continue
        if old==new:
            continue
        assert key.startswith('matchJournal-')
        assert old['camera']==new['camera'] and old['overflow']>0 and not new['overflow']
        assert new['size']==trial['checks'][key.replace('match','original')]['size']
        assert new['size'][0]==old['size'][0] and new['edge']>0
        changes[key]=dict(overflow=old['overflow'],sizeBefore=old['size'],sizeTrial=new['size'])
    assert len(changes)==10
    return changes


def build(source=None):
    if source:
        ROOT.mkdir(exist_ok=True,parents=True)
        data=dict(builds={},canvas={},quill={},legacy={},zoom={},trial={})
        for k in BUILDS:
            folder=source/k
            data['builds'][k]=[read(folder/f'visit-{w}.json') for w in WIDTHS]
            data['canvas'][k]=[read(folder/'canvas'/f'visit-{w}.json') for w in WIDTHS]
            data['legacy'][k]=wide.legacy(folder,data['builds'][k])
            data['quill'][k]=read(folder/'quill'/'quill.json')
            data['zoom'][k]=[read(folder/f'zoom-{w}.json') for w in WIDTHS]
        data['trial']['run']=read(source/'trial'/'zoom-1120.json')
    else:
        data=read(ROOT/'tour.json')
    assert data['quill']['before']==data['quill']['after']
    assert [len(r['visits']) for r in data['quill']['after']]==[18,18]
    assert all(not r['errors'] for r in data['quill']['after'])
    photos={}
    matches=[]
    for engine in ('builds','canvas','zoom'):
        software=engine=='canvas'
        before,after=(data[engine][k] for k in BUILDS)
        if engine=='zoom':
            for a,b,c,d in zip(before,after,data['builds']['before'],data['builds']['after'],strict=True):
                zoom_compare(a,b,c,d)
        else:
            matches.extend(compare(a,b,'canvas' if software else 'webgl',software)
                           for a,b in zip(before,after,strict=True))
        for k,rows in data[engine].items():
            assert [r['width'] for r in rows]==list(WIDTHS)
            assert [r['poses'] for r in data['legacy'][k]]==[8,48]
            assert all(r['revision']==data['builds'][k][0]['revision'] for r in rows)
            for r in rows:
                for card in r['cards']:
                    name=card['file']
                    target=ROOT/(k+('-canvas-' if software else '-')+name)
                    if source:
                        shutil.copyfile((source/k/'canvas' if software else source/k)/name,target)
                    assert digest(target)==card['sha256']
                if not software:
                    for name in r['photos']:
                        target=ROOT/f'{k}-{name}'
                        if source:
                            shutil.copyfile(source/k/name,target)
                        photos.setdefault(name,{})[k]=digest(target)
    assert len(photos)==32 and all(set(v)==set(BUILDS) for v in photos.values())
    trial=data['trial']
    changed=journal_trial(data['zoom']['after'][0],trial['run'])
    illustration=ROOT/'trial-matchJournal-1120.jpg'
    if source:
        shutil.copyfile(source/'trial'/'matchJournal-1120.jpg',illustration)
        trial.update(image=illustration.name,sha256=digest(illustration),changes=changed)
        write(ROOT/'tour.json',dict(data,matches=matches,photos=photos))
    else:
        assert data['matches']==matches and data['photos']==photos
        assert trial['sha256']==digest(illustration) and trial['changes']==changed
    print('Jar carving, 136 WebGL pairs, 16 Canvas pairs, 36 matched Quill stops,',
          '24 postcards and 32 photograph pairs. Separate private journal study at 11 sizes.')


def verify():
    build()


def ring():
    """Independent pixel readings from the terminal ring on the 1120 postcards."""
    from PIL import Image
    samples=[(527,535),(530,539),(527,541),(524,538),(527,538)]
    for prefix in ('','canvas-'):
        for k in BUILDS:
            path=ROOT/f'{k}-{prefix}original1-1120.png'
            with Image.open(path) as im:
                grey=im.convert('L')
                values=[grey.getpixel(p) for p in samples]
            print(path.name,values)
            assert min(values[:4])>=200 and values[4]<30
    # The 2x view has a different focal length after the toolbar fits.
    for k,points in (
            ('before',[(535,422),(541,429),(535,437),(528,429),(535,429)]),
            ('after',[(533,371),(539,377),(533,384),(527,377),(533,377)])):
        path=ROOT/f'{k}-match-1120.png'
        with Image.open(path) as im:
            grey=im.convert('L')
            values=[grey.getpixel(p) for p in points]
        print(path.name,values)
        assert min(values[:4])>=200 and values[4]<30


def live(url,touch,folder):
    w=320 if touch else 1120
    folder=Path(folder)
    wide.record(url,folder,[w],brief=True)
    row=read(folder/f'visit-{w}.json')
    builds=read(ROOT/'tour.json')['builds']
    reference=builds['after'][int(touch)]
    assert row['revision']==reference['revision']
    for key,value in row['poses'].items():
        assert reference['poses'][key]==value,key
    old=builds['before'][int(touch)]
    subset=dict(old,poses={k:old['poses'][k] for k in row['poses']},
                photos=[k for k in old['photos'] if k.endswith(f'-{w}.jpg')])
    match=compare(subset,row,'webgl',brief=True)
    return dict(width=w,input='touch' if touch else 'keyboard',poses=match['poses'],
                photos=len(row['photos']),postcards=len(row['cards']),sameRouteAsPreview=True,
                minMarginPx=match['minMarginPx'],restored=True,browserErrors=row['errors'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',help='URL, seal, verify or ring')
    parser.add_argument('folder',nargs='?',type=Path)
    args=parser.parse_args()
    if args.action=='verify':
        verify()
    elif args.action=='ring':
        ring()
    elif args.folder is None:
        parser.error('recording or sealing requires a scratch folder')
    elif args.action=='seal':
        build(args.folder)
    else:
        wide.record_all(args.action,args.folder)
        proof(args.action,args.folder)
        if args.folder.name=='after':
            proof(args.action,args.folder.parent/'trial',trial=True)
