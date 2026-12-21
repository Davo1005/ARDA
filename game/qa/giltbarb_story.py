"""Follow both answers in Dyer's Cut and preserve the public jar and seal photographs."""
import argparse
import json
import shutil
from hashlib import sha256
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/giltbarb/story'
WIDTHS=(1120,320)
BUILDS=('before','after')
ROUTE='seal jars seal jars cloth meter lens original seal jars cloth meter lens original lens copy match copy'.split()
DETAIL=('seal','jars','original','copy','match')
SHOTS=DETAIL+('cloth','meter','lens','exit')+tuple(s+tail for s in DETAIL for tail in ('1','Expanded'))
TRAIL=(('Find the forgery','seal'),('Hidden jars','jars'),('Dyed screens','cloth'),
       ('Water census','meter'),('Census lens','lens'))


def write(file,data):
    file.write_bytes((json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode())


def read(file):
    return json.loads(file.read_bytes())


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def quill(browser,url,folder,widths):
    from quill_tour_check import check
    rows=[]
    for w in widths:
        result=check(browser,url,folder,w==320)
        assert [v['step'] for v in result['visits']]==ROUTE and not result['errors']
        rows.append(result)
    write(folder/'quill.json',rows)
    return rows


def photograph(browser,url,folder,row):
    from playwright.sync_api import expect
    from platform_tour_check import OBSERVE
    from quill_tour_check import STOPS
    from world_scenic_check import observe
    from place_postcard_check import download
    w,h,touch=row['width'],row['height'],row['touchEmulation']
    p=browser.new_page(viewport=dict(width=w,height=h),is_mobile=touch,has_touch=touch,
                       reduced_motion='reduce')
    photos,cards,errors,turns,stops={},{},[],[],[]
    p.set_default_timeout(11000)
    p.on('pageerror',lambda error:errors.append(str(error)))
    p.goto(url.rstrip('/')+'/?world=marrakesh',wait_until='domcontentloaded')
    intro=p.locator('#arda-intro-skip')
    intro.tap() if touch else intro.press('Enter')
    observe(p)
    p.evaluate(OBSERVE)

    def ctl(name):
        return p.locator('#inspect-'+name)

    def settle():
        p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')

    def press(name,label=None):
        b=ctl(name)
        if label:
            expect(b).to_have_text(label)
        expect(b).to_be_in_viewport()
        if touch:
            if name in ('story','story-other','frontline','expand','magnify'):
                r=b.bounding_box()
                assert min(r['width'],r['height'])>=44,(name,r)
            b.tap()
        else:
            b.press('Enter')

    def snap(key):
        settle()
        rect=ctl('view').bounding_box()
        assert rect['height']>=64 and rect['x']>=0 and rect['x']+rect['width']<=w
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        expanded=ctl('panel').evaluate("c=>c.classList.contains('expanded-view')")
        assert expanded==key.endswith('Expanded')
        file=f'{key}-{w}.jpg'
        photos[key]=dict(file=file,frame=rect,camera=p.evaluate('visit'),expanded=expanded)
        p.screenshot(path=folder/file,quality=94)

    def save(key,name):
        cards[key]=download(p,'marrakesh',name,folder/f'{key}-{w}.png',lambda:press('postcard'))

    def choose(label,step,*,second=False):
        press('story-other' if second else 'story',label)
        name,x,z,phrase=STOPS[step]
        expect(clue).to_contain_text(name+' · ')
        expect(clue).to_contain_text(phrase)
        p.wait_for_function('v=>visit.zoom&&Math.hypot(visit.x-v[0],visit.z-v[1])<1e-5',arg=[x,z])
        pose=p.evaluate('visit')
        ref=next(v for v in row['visits'] if v['step']==step and v['camera']['zoom'])
        assert pose==ref['camera'] and clue.inner_text()==ref['text']
        turns.append(dict(choice=label,step=step,camera=pose))
        if step in photos:
            return
        snap(step)
        if step in DETAIL:
            if touch or step in ('original','match','seal'):
                save(step,name)
            press('expand')
            snap(step+'Expanded')
            if touch and step in ('original','jars'):
                save(step+'Expanded',name)
            press('expand')
            press('magnify')
            p.wait_for_function('!visit.zoom && visit.y===0')
            snap(step+'1')
            if touch and step in ('original','jars','seal'):
                save(step+'1',name)
            press('magnify')
            p.wait_for_function('visit.zoom')
            assert p.evaluate('visit')==pose

    def restore():
        press('frontline','Return to start')
        expect(ctl('story')).to_have_text('Find the forgery')
        expect(ctl('story-other')).to_be_hidden()
        p.wait_for_function('q=>Object.keys(q).every(k=>visit[k]===q[k])',arg=origin)

    expect(ctl('lobby')).to_have_attribute('data-world-key','marrakesh',timeout=17000)
    press('lobby')
    p.wait_for_function("window.arena?.world==='marrakesh' && window.visit?.zoom===false")
    origin=p.evaluate('visit')
    revision=p.evaluate('arena.mapRevision')
    clue=ctl('arrival-text')
    for label,step in TRAIL:
        choose(label,step)
    choose('Notched','original')
    restore()
    for label,step in TRAIL:
        choose(label,step)
    choose('Smooth','copy',second=True)
    choose('See original','match')
    restore()
    snap('exit')

    # Visit both ends from the ordinary survey as well as the puzzle.
    for key,name in (('frontline','Dyer’s Cut'),('crew','Heron seal'),('platform','Hidden jars'),
                     ('platform','Heron seal'),('district','Dyer’s Cut'),('frontline',None),
                     ('frontline',None),('machine','Water census'),('platform','Census lens'),
                     ('platform','Water census'),('district',None)):
        press(key)
        if name:
            expect(clue).to_contain_text(name+' · ')
        settle()
        expect(ctl('story')).to_be_hidden()
        stops.append(dict(button=key,text=clue.inner_text(),camera=p.evaluate('visit')))
    restore()
    press('close')
    p.close()
    assert not errors,errors
    return dict(**row,revision=revision,photos=photos,cards=cards,turns=turns,
                survey=stops,origin=origin,restored=True,photoErrors=errors)


def record(url,folder,widths=WIDTHS,*,resume=False):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        rows=read(folder/'quill.json') if resume else quill(browser,url,folder,widths)
        print('Quill checks ready',flush=True)
        for row in rows:
            if row['width'] not in widths:
                continue
            result=photograph(browser,url,folder,row)
            write(folder/f"visit-{row['width']}.json",result)
            print(row['width'],len(result['photos']),len(result['cards']),flush=True)


def compare(a,b):
    width=a['width']
    assert a['revision']!=b['revision']
    assert {k:v for k,v in a.items() if k not in ('cards','revision')}=={
        k:v for k,v in b.items() if k not in ('cards','revision')}
    assert a['touchEmulation']==(width==320)
    assert not a['errors'] and not a['photoErrors'] and a['restored']
    assert [v['step'] for v in a['visits']]==ROUTE
    walks=[v['walk'] for v in a['visits'] if 'walk' in v]
    assert len(walks)==5 and all(w['clearance']>.45 and abs(w['metres']-1)<1e-5 for w in walks)
    assert all(abs(w['rise'])<1e-5 for w in walks)
    expected=TRAIL+(('Notched','original'),)+TRAIL+(('Smooth','copy'),('See original','match'))
    assert [(v['choice'],v['step']) for v in a['turns']]==list(expected)
    survey=a['survey']
    assert len(survey)==11
    for i,j in ((0,4),(1,3),(6,10),(7,9)):
        assert survey[i]['camera']==survey[j]['camera'] and survey[i]['text']==survey[j]['text']
    photos=a['photos']
    assert set(photos)==set(SHOTS)
    assert photos['exit']['camera']==a['origin']
    for tag in DETAIL:
        c=photos[tag]['camera']
        assert c==photos[tag+'Expanded']['camera']
        assert c['zoom'] and photos[tag+'Expanded']['expanded']
        assert not photos[tag]['expanded']
        assert photos[tag+'1']['camera']==dict(c,zoom=False,crouch=False,y=0)
    assert photos['original']['camera']==photos['match']['camera']
    assert photos['original']['camera']['y']==-.76
    assert set(a['cards'])==set(b['cards'])
    assert len(a['cards'])==(10 if width==320 else 3)
    for key,card in a['cards'].items():
        other=b['cards'][key]
        assert {**card,'sha256':other['sha256']}==other
        assert card['world']=='marrakesh' and card['exactFrame']
        assert card['file']==f'{key}-{width}.png'
        pose=photos[key]['camera']
        assert card['pose']==[pose[k] for k in ('x','y','z','yaw')]
    return dict(width=width,input='touch' if width==320 else 'keyboard',visits=len(ROUTE),
                walks=len(walks),photos=len(SHOTS),postcards=len(a['cards']),survey=len(survey),
                turns=len(expected),sameRoutes=True,restored=True)


def notch(path):
    """Compare fixed points chosen from the Slingpost 288 by 137 scene."""
    from PIL import Image
    grey=Image.open(path).convert('L')
    assert grey.width==288
    xs=range(137,141)
    upper=[max(grey.getpixel((x,y)) for y in range(58,64)) for x in xs]
    lower=[max(grey.getpixel((x,y)) for y in range(67,74)) for x in xs]
    centre=[grey.getpixel((x,y)) for y in range(64,67) for x in xs]
    return dict(upper=upper,lower=lower,centre=centre,
                upperMean=sum(upper)/4,lowerMean=sum(lower)/4,centreMean=sum(centre)/12)


def change(before,after,size):
    from PIL import Image,ImageChops
    a,b=(Image.open(path).convert('RGB') for path in (before,after))
    assert a.size==b.size and a.width==size[0] and a.height>size[1]
    d=ImageChops.difference(a,b)
    bounds=d.getbbox()
    assert not bounds or bounds[3]<=size[1]
    n=sum(n for n,rgb in d.getcolors(a.width*a.height) if any(rgb))
    old=a.convert('L')
    new=b.convert('L')
    lighter=ImageChops.subtract(new,old).histogram()
    darker=ImageChops.subtract(old,new).histogram()
    return dict(bounds=list(bounds) if bounds else None,pixels=n,
                brighter=sum(lighter[1:]),darker=sum(darker[1:]),
                gain=sum(k*v for k,v in enumerate(lighter)),loss=sum(k*v for k,v in enumerate(darker)))


def seal(folder):
    ROOT.mkdir(exist_ok=True,parents=True)
    builds={stage:[read(folder/stage/f'visit-{w}.json') for w in WIDTHS] for stage in BUILDS}
    matches=[compare(a,b) for a,b in zip(*builds.values(),strict=True)]
    photos={}
    for stage,rows in builds.items():
        for r in rows:
            for photo in r['photos'].values():
                name=photo['file']
                target=ROOT/(stage+'-'+name)
                shutil.copyfile(folder/stage/name,target)
                photos.setdefault(name,{})[stage]=digest(target)
            for card in r['cards'].values():
                name=card['file']
                shutil.copyfile(folder/stage/name,ROOT/(stage+'-'+name))
    changes={}
    for r in builds['after']:
        for card in r['cards'].values():
            name=card['file']
            changes[name]=change(ROOT/('before-'+name),ROOT/('after-'+name),card['frame'])
    profiles={stage:{key:notch(ROOT/f'{stage}-{key}-320.png') for key in ('original','match')}
              for stage in BUILDS}
    write(ROOT/'tour.json',dict(builds=builds,matches=matches,photos=photos,cardChanges=changes,notch=profiles))


def verify():
    data=read(ROOT/'tour.json')
    assert len(data['photos'])==38 and len(data['cardChanges'])==13
    for i,w in enumerate(WIDTHS):
        a,b=[data['builds'][stage][i] for stage in BUILDS]
        assert a['width']==w and compare(a,b)==data['matches'][i]
        for stage,row in zip(BUILDS,(a,b),strict=True):
            for label,photo in row['photos'].items():
                name=photo['file']
                assert name==f'{label}-{w}.jpg'
                assert digest(ROOT/(stage+'-'+name))==data['photos'][name][stage]
            for card in row['cards'].values():
                name=card['file']
                assert digest(ROOT/(stage+'-'+name))==card['sha256']
        for card in b['cards'].values():
            name=card['file']
            diff=change(ROOT/('before-'+name),ROOT/('after-'+name),card['frame'])
            assert data['cardChanges'][name]==diff
    for name in ('original','match'):
        a,b=[notch(ROOT/f'{s}-{name}-320.png') for s in BUILDS]
        assert [a,b]==[data['notch'][s][name] for s in BUILDS]
        assert min(b['upper']+b['lower'])>max(a['upper']+a['lower'])
        assert sum(x==y for x,y in zip(a['centre'],b['centre'],strict=True))>=11
        assert max(b['centre'])<min(b['upper']+b['lower'])
    for name,summary in data['cardChanges'].items():
        if name.startswith(('seal','copy')):
            assert summary['pixels']==0
        else:
            assert summary['pixels']>0 and summary['gain']>summary['loss']
    for stage in BUILDS:
        cards=data['builds'][stage][1]['cards']
        assert cards['original']['sha256']==cards['match']['sha256']
    print('38 pairs, 26 exact postcards, 18 visits, 13 review steps and 11 survey stops per input.')


def live(url,touch,folder):
    width=320 if touch else 1120
    record(url,folder,[width])
    actual=read(folder/f'visit-{width}.json')
    data=read(ROOT/'tour.json')
    i=WIDTHS.index(width)
    preview=data['builds']['after'][i]
    match=compare(data['builds']['before'][i],actual)
    assert match==data['matches'][i]
    assert preview==actual
    return dict(match,sameRouteAsPreview=True,browserErrors=[])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',help='Recording URL, seal or verify')
    parser.add_argument('folder',type=Path,nargs='?')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='verify':
        verify()
    elif args.action=='seal':
        seal(args.folder)
        verify()
    else:
        record(args.action,args.folder)
