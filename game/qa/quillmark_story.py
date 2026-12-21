"""Coalclay. Compare both survey detours and every kiln and tile decision."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/quillmark/story'
SIZES=(1120,320)
STAGES=('before','after')
TILE=('seal','choose','one','two','whole')
CONTROL=('story','story-other','story-third')
# The order is also the order of the public buttons.
OPTIONS={
    'start':(('Light a kiln','jar'),),
    'jar':(('Find key','rack'),),
    'rack':(('Trace power','bank'),('Check jar','jar')),
    'bank':(('Follow reel','reel'),),
    'reel':(('Feather','doors'),('Steel jaws','clamp')),
    'clamp':(('Try again','reel'),),
    'doors':(('Left kiln','left'),('Right kiln','right')),
    'left':(('Compare','doors'),),
    'right':(('Turn key','lit'),('Compare','doors')),
    'lit':(('See all three','yard'),('Close vents','cold'),('Tile','seal')),
    'yard':(('Close vents','cold'),('New firing','jar')),
    'cold':(('Turn key','lit'),('New firing','jar')),
    'seal':(('Open','choose'),('Kiln','lit')),
    'choose':(('Left','one'),('Middle','whole'),('Right','two')),
    'one':(('Retry','choose'),('Jar','jar')),
    'two':(('Retry','choose'),('Jar','jar')),
    'whole':(('Replay','whole'),('Rack','rack'),('Kiln','lit')),
}
RUN='jar rack jar rack bank reel clamp reel doors left doors right doors right lit yard cold lit cold jar'
KEY='rack bank reel doors right lit'
ROUTE=(f'{RUN} {KEY} yard jar {KEY} seal lit seal choose one choose two choose whole whole lit '
       f'seal choose whole rack jar {KEY} seal choose one jar {KEY} seal choose two jar').split()
SHOTS=tuple(OPTIONS)[1:]+('jar1','jarExpanded','front','kiln')


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def write(file,value):
    file.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode())


def read(file):
    return json.loads(file.read_bytes())


def visit(browser,url,folder,width):
    from playwright.sync_api import expect
    from platform_tour_check import OBSERVE,WALK
    from rekindle_tour_check import STOPS
    from world_scenic_check import observe
    from place_postcard_check import download
    touch=width==320
    height=568 if touch else 790
    page=browser.new_page(viewport=dict(width=width,height=height),is_mobile=touch,has_touch=touch,
                          reduced_motion='reduce')
    page.set_default_timeout(6000)
    errors,visits,photos,cards=[],[],{},[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(url.rstrip('/')+'/?world=gyumri',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').tap() if touch else page.locator('#arda-intro-skip').press('Enter')
    observe(page)
    page.evaluate(OBSERVE.replace('window.arena =',
        'window.glaze=p.glaze?.stage??null; window.flame=!!p.kilnFired;window.arena ='))

    def button(name):
        return page.locator('#inspect-'+name)

    def press(name,label=None):
        b=button(name)
        if label:
            expect(b).to_have_text(label)
        expect(b).to_be_in_viewport()
        if touch:
            r=b.bounding_box()
            if name in CONTROL:
                assert min(r['width'],r['height'])>=44,r
            b.tap()
        else:
            b.press('Enter')

    def snap(name):
        if name in photos:
            return
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
        if touch:
            page.wait_for_timeout(210)  # let the tap highlight decay before photographing
        file=f'{name}-{width}.jpg'
        rect=button('view').bounding_box()
        assert rect['x']>=0 and rect['x']+rect['width']<=width and rect['height']>=120,rect
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        photos[name]=dict(file=file,camera=page.evaluate('visit'),frame=rect)
        if name in ('lit','choose','whole','jar'):
            photos[name]['buttons']=page.evaluate('''()=>Object.fromEntries(
              ['scenic','frontline','story','story-other','story-third'].map(id=>[id,document.getElementById('inspect-'+id)])
                .filter(([id,e])=>e.offsetWidth).map(([id,e])=>[id,[e.offsetWidth,e.offsetHeight,e.scrollWidth-e.clientWidth]]))''')
        if name in ('jar','jarExpanded','jar1','front'):
            image=button('view').evaluate('c=>c.toDataURL()')
            (folder/(file+'.png')).write_bytes(b64decode(image.split(',')[1]))
        page.screenshot(path=folder/file,quality=94)

    def card(name,label):
        cards.append(download(page,'gyumri',label,folder/f'{name}-{width}.png',lambda:press('postcard')))

    def pose(x,z,zoom):
        page.wait_for_function('a=>visit.zoom===a[2]&&Math.hypot(visit.x-a[0],visit.z-a[1])<.00001',
                               arg=[x,z,zoom])
        return page.evaluate('visit')

    def step(old,new):
        label,index=next((label,i) for i,(label,to) in enumerate(OPTIONS[old]) if new==to)
        press(CONTROL[index],label)
        zoom=new not in ('doors','yard')
        if new in TILE:
            name=('Fired tile','Lost feather','One stitch','Two stitches','Sunbird tile')[TILE.index(new)]
            x,z,stage,phrase=-25.322,-19.025,'fired',name
        else:
            name,x,z,phrase,stage=STOPS[new]
        expect(clue).to_contain_text(name+' · ')
        expect(clue).to_contain_text(phrase)
        camera=pose(x,z,zoom)
        assert camera['crouch']==(new in ('jar','rack','reel'))
        assert abs(camera['y']-(1.4 if x==16.78 else 0))<.00001
        badge=button('kiln')
        expect(badge).to_have_attribute('data-stage',stage)
        assert badge.locator('.kiln-flame').is_visible()==(stage=='fired')
        page.wait_for_function('a=>glaze===a[0] && flame===a[1]',arg=[new if new in TILE else None,stage=='fired'])
        actions=page.locator('#inspect-story:visible,#inspect-story-other:visible,#inspect-story-third:visible').all_text_contents()
        assert actions==[o[0] for o in OPTIONS[new]],(new,actions)
        v=dict(step=new,fromStep=old,choice=label,camera=camera,stage=stage,clue=clue.inner_text(),actions=actions)
        visits.append(v)
        if new in photos:
            return
        snap(new)
        if new in ('jar','bank'):
            if new=='jar':
                card(new,name)
                press('expand')
                snap('jarExpanded')
                press('expand')
            press('magnify')
            pose(x,z,False)
            v['walk']=page.evaluate(WALK)
            assert v['walk']['clearance']>.45 and v['walk']['metres']>.25
            if new=='jar':
                snap('jar1')
            press('magnify')
            assert pose(x,z,True)==camera
        if new=='whole':
            card(new,name)

    expect(button('lobby')).to_have_attribute('data-world-key','gyumri',timeout=18000)
    press('lobby')
    page.wait_for_function("window.arena?.world==='gyumri' && window.visit?.zoom===false")
    origin=page.evaluate('visit')
    revision=page.evaluate('arena.mapRevision')
    clue=button('arrival-text')
    for old,new in zip(['start']+ROUTE,ROUTE):
        step(old,new)

    def restore():
        press('frontline','Return to start')
        expect(button('story')).to_have_text('Light a kiln')
        expect(button('kiln')).to_be_hidden()
        page.wait_for_function('p=>!glaze && !flame && Object.keys(p).every(k=>visit[k]===p[k])',arg=origin)

    restore()
    survey=[]
    for action,label,x,z,zoom,shot in (
        ('frontline','Coalclay',None,None,False,None),
        ('crew','Mended jar',-24.982,-22.459,False,None),
        ('magnify','Mended jar',-24.982,-22.459,True,'front'),
        ('platform','Drying yard',-24.55,-18.39,False,None),
        ('platform','Mended jar',-24.982,-22.459,True,None),
        ('district','Coalclay',None,None,False,None),
        ('frontline',None,None,None,False,None),
        ('frontline','Charge bank',None,None,False,None),
        ('machine','Power diversion',12.726,7.922,False,None),
        ('platform','Cold kilns',16.78,-23,False,'kiln'),
        ('platform','Power diversion',12.726,7.922,False,None),
        ('district','Charge bank',None,None,False,None)):
        press(action)
        if label:
            expect(clue).to_contain_text(label+' · ')
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
        if shot:
            snap(shot)
        camera=pose(x,z,zoom) if x is not None else page.evaluate('visit')
        survey.append(dict(control=action,camera=camera,clue=clue.inner_text()))
    restore()
    press('close')
    press('lobby')
    expect(button('story')).to_have_text('Light a kiln')
    expect(button('kiln')).to_be_hidden()
    page.close()
    assert not errors,errors
    return dict(width=width,height=height,touchEmulation=touch,revision=revision,origin=origin,
                visits=visits,survey=survey,photos=photos,cards=cards,errors=errors,restored=True)


def record(url,folder,widths=SIZES):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for width in widths:
            row=visit(browser,url,folder,width)
            write(folder/f'visit-{width}.json',row)
            print(width,len(row['visits']),len(row['photos']),flush=True)


def layout(url,folder):
    """Measure each side of the compact grid breakpoint at three story steps."""
    from playwright.sync_api import sync_playwright,expect
    from platform_tour_check import OBSERVE
    rows=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        p=browser.new_page(viewport=dict(width=320,height=568),is_mobile=True,
                           has_touch=True,reduced_motion='reduce')
        p.goto(url.rstrip('/')+'/?world=gyumri',wait_until='domcontentloaded')
        p.locator('#arda-intro-skip').tap()
        p.evaluate(OBSERVE)
        p.locator('#inspect-lobby').tap()
        p.wait_for_function("window.visit?.zoom===false&&window.arena?.world==='gyumri'")
        route='start jar rack bank reel doors right lit seal choose whole'.split()
        for old,new in zip(route,route[1:]):
            index=next(i for i,(_,target) in enumerate(OPTIONS[old]) if new==target)
            choice=p.locator('#inspect-'+CONTROL[index])
            expect(choice).to_have_text(OPTIONS[old][index][0])
            choice.tap()
            if new not in ('lit','choose','whole'):
                continue
            for w,h in ((320,568),(390,844),(420,740),(421,740)):
                p.set_viewport_size(dict(width=w,height=h))
                p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                controls=p.evaluate("""()=>Object.fromEntries(
                  ['scenic','frontline','story','story-other','story-third','view']
                  .map(id=>[id,document.getElementById('inspect-'+id)])
                  .map(([id,e])=>[id,[e.offsetWidth,e.offsetHeight,e.scrollWidth-e.clientWidth]]))""")
                rows.append(dict(width=w,height=h,step=new,controls=controls,camera=p.evaluate('visit')))
            p.set_viewport_size(dict(width=320,height=568))
        version=p.evaluate('arena.mapRevision')
    folder.mkdir(exist_ok=True,parents=True)
    write(folder/'compact.json',dict(revision=version,rows=rows))


def compare_layout(pair):
    a,b=[pair[s]['rows'] for s in STAGES]
    assert len(a)==len(b)==12
    assert [(r['step'],r['width']) for r in a]==[
        (name,w) for name in ('lit','choose','whole') for w in (320,390,420,421)]
    for left,right in zip(a,b,strict=True):
        assert {**left,'controls':right['controls']}==right
        p,q=left['controls'],right['controls']
        assert all(q[k]==p[k] for k in CONTROL)
        assert all(min(box[:2])>=44 and box[2]==0 for box in q.values())
        if left['width']==421:
            assert p==q
        else:
            for k in ('scenic','frontline'):
                assert p[k][0]<44 and q[k]==[(left['width']-34)//2,44,0]
            assert q['view'][0]==p['view'][0] and 5<=q['view'][1]-p['view'][1]<=6

def compare(a,b):
    assert a['revision']!=b['revision']
    assert {k:v for k,v in a.items() if k not in ('revision','cards','photos')}=={
        k:v for k,v in b.items() if k not in ('revision','cards','photos')}
    width=a['width']
    assert a['touchEmulation']==(width==320)
    assert a['restored'] and not a['errors']
    assert set(a['photos'])==set(b['photos'])==set(SHOTS)
    for label,old in a['photos'].items():
        new=b['photos'][label]
        if width==320 and label in ('lit',*TILE):
            assert old['camera']==new['camera'] and old['file']==new['file']
            x,y=old['frame'],new['frame']
            assert (x['x'],x['width'])==(y['x'],y['width'])
            assert 5<=y['height']-x['height']<=6 and x['y']+x['height']==y['y']+y['height']
            if label in ('lit','choose','whole'):
                for control in ('scenic','frontline'):
                    assert old['buttons'][control][0]==31 and old['buttons'][control][2]>0
                    assert new['buttons'][control]==[143,44,0]
                assert all(old['buttons'][k]==new['buttons'][k] for k in CONTROL)
        else:
            assert old==new,(label,old,new)
    visits=a['visits']
    assert [v['step'] for v in visits]==ROUTE
    assert [v['fromStep'] for v in visits]==['start']+ROUTE[:-1]
    edges={(v['fromStep'],v['choice'],v['step']) for v in visits}
    assert edges=={(s,label,to) for s,o in OPTIONS.items() for label,to in o}
    for v in visits:
        assert v['actions']==[label for label,to in OPTIONS[v['step']]]
        assert v['camera']['zoom']==(v['step'] not in ('doors','yard'))
    survey=a['survey']
    assert len(survey)==12
    for i,j in ((0,5),(2,4),(7,11),(8,10)):
        assert survey[i]['camera']==survey[j]['camera'] and survey[i]['clue']==survey[j]['clue']
    assert a['photos']['front']['camera']==a['photos']['jar']['camera']
    walks=[v['walk'] for v in visits if 'walk' in v]
    assert len(walks)==2 and all(w['metres']>.25 and w['clearance']>.45 for w in walks)
    for i,(u,v) in enumerate(zip(a['cards'],b['cards'],strict=True)):
        if width==320 and i==1:
            assert u['frame']==[288,130] and 135<=v['frame'][1]<=136
            assert {**u,'frame':[288,v['frame'][1]],'sha256':v['sha256']}==v
        else:
            assert {**u,'sha256':v['sha256']}==v
        assert u['exactFrame'] and u['caption']==('Mended jar','Sunbird tile')[i]
        assert (u['sha256']==v['sha256'])==(i==1 and width==1120)
    assert len(a['cards'])==2
    return dict(width=width,input='touch' if width==320 else 'keyboard',visits=len(visits),
                edges=len(edges),survey=len(survey),walks=len(walks),photos=len(a['photos']),
                sameRoutes=True,restored=True,cards=2)


def jar_changes(before,after):
    from PIL import Image,ImageChops
    a,b=(Image.open(p).convert('RGB') for p in (before,after))
    assert a.size==b.size
    diff=ImageChops.difference(a,b)
    return dict(bounds=list(diff.getbbox()),pixels=sum(
        n for n,rgb in diff.getcolors(a.width*a.height) if any(rgb)))


def seal(folder):
    ROOT.mkdir(exist_ok=True,parents=True)
    builds={stage:[read(folder/stage/f'visit-{w}.json') for w in SIZES] for stage in STAGES}
    matches=[compare(a,b) for a,b in zip(*builds.values(),strict=True)]
    compact={s:read(folder/s/'compact.json') for s in STAGES}
    compare_layout(compact)
    photos={}
    for stage,rows in builds.items():
        for r in rows:
            for photo in r['photos'].values():
                name=photo['file']
                target=ROOT/(stage+'-'+name)
                shutil.copyfile(folder/stage/name,target)
                photos.setdefault(name,{})[stage]=digest(target)
            for card in r['cards']:
                name=card['file']
                shutil.copyfile(folder/stage/name,ROOT/(stage+'-'+name))
    changes={str(w):jar_changes(*(ROOT/f'{s}-jar-{w}.png' for s in STAGES)) for w in SIZES}
    write(ROOT/'tour.json',dict(builds=builds,matches=matches,photos=photos,jarChanges=changes,compact=compact))


def verify():
    data=read(ROOT/'tour.json')
    assert len(data['photos'])==40
    compare_layout(data['compact'])
    for s in STAGES:
        assert all(row['revision']==data['compact'][s]['revision'] for row in data['builds'][s])
    for i,w in enumerate(SIZES):
        a,b=[data['builds'][stage][i] for stage in STAGES]
        assert a['width']==w and compare(a,b)==data['matches'][i]
        for stage,row in zip(STAGES,(a,b),strict=True):
            for label,photo in row['photos'].items():
                name=photo['file']
                assert name==f'{label}-{w}.jpg'
                assert digest(ROOT/(stage+'-'+name))==data['photos'][name][stage]
            for card in row['cards']:
                assert digest(ROOT/(stage+'-'+card['file']))==card['sha256']
        changed=jar_changes(*(ROOT/f'{stage}-jar-{w}.png' for stage in STAGES))
        assert changed==data['jarChanges'][str(w)] and changed['pixels']>0
        assert changed['bounds'][3]<=a['cards'][0]['frame'][1]
    print('40 pairs, 8 exact postcards, 70 story steps through 32 choices and 12 survey stops per visit.')


def live(url,touch,folder):
    width=320 if touch else 1120
    record(url,folder,[width])
    actual=read(folder/f'visit-{width}.json')
    data=read(ROOT/'tour.json')
    i=SIZES.index(width)
    assert data['builds']['after'][i]==actual
    match=compare(data['builds']['before'][i],actual)
    assert match==data['matches'][i]
    return dict(match,sameAsPreview=True,browserErrors=[])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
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
        layout(args.action,args.folder)
        record(args.action,args.folder)
