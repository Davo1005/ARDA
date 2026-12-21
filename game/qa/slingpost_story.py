"""Carry supplies in Cerulean Lift, from the locked drum to handover."""
import argparse
import json
import shutil
from hashlib import sha256
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/slingpost/story'
WIDTHS=(1120,320)
BUILDS=('before','after')
ROUTE=('pack brake pack brake drum pack steps stairs hook half top half hook half top sent brake '
       'steps stairs hook half top sent pack brake drum steps').split()
PORTAGE=('hook','half','top','sent')
TRIP=('hook','half','top','half','hook','half','top','sent')
LEVEL={'low':0,'half':1,'top':2,'delivered':2}
STAGE=dict(zip(PORTAGE,LEVEL,strict=True))
CUES=('Hook sling','Pull rope','Pull rope','Lower','Lower','Pull rope','Pull rope','Hand over')
ACTIONS=('pack','brake','drum','steps','stairs')
SHOTS=ACTIONS+tuple(f'{step}{kind}' for kind in ('','1','Expanded') for step in PORTAGE)+('exit',)


def write(path,value):
    path.write_bytes((json.dumps(value,indent=2,ensure_ascii=False)+'\n').encode())


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def handline(browser,url,folder,widths):
    from handline_tour_check import check
    rows=[]
    for w in widths:
        row=check(browser,url,folder,w==320)
        assert [v['step'] for v in row['visits']]==ROUTE and not row['errors']
        rows.append(row)
    write(folder/'handline.json',rows)
    return rows


# Observe the pose supplied by the public client. Count faces from the original call only.
HOOK="""()=>{
    window.framesOfLoad=[];
    const scene=inspection.scene, draw=scene.viewFaces;
    scene.viewFaces=function(camera,eye,ctx) {
        const faces=draw.call(this,camera,eye,ctx);
        if(ctx.canvas.id==='inspect-view') {
            const load=ctx.player.clinicLoad;
            const sample={load:load?.stage??null,level:load?.level??null,faces:faces?.length??0};
            if(load) {
                // The public scene uses RGB enamel for hlParcel and hoistRed.
                const pack=faces.filter(f=>String(f.color)==='243,189,112');
                const ys=pack.flatMap(f=>f.points.map(p=>p[1]));
                sample.parcelFaces=pack.length;
                sample.redFaces=faces.filter(f=>String(f.color)==='204,46,31').length;
                sample.centreY=ys.length ? (Math.min(...ys)+Math.max(...ys))/2 : null;
            }
            window.clinic=sample;
            if(window.framesOfLoad.length<400)window.framesOfLoad.push(sample);
        }
        return faces;
    };
    document.addEventListener('click',e=>{
        if(e.target.closest('button'))window.framesOfLoad=[];
    },true);
}"""


def carry(browser,url,folder,route):
    from playwright.sync_api import expect
    from platform_tour_check import OBSERVE
    from world_scenic_check import observe
    from place_postcard_check import download
    from quillmark_lift import PIXELS

    width,height,touch=route['width'],route['height'],route['touchEmulation']
    page=browser.new_page(viewport=dict(width=width,height=height),is_mobile=touch,has_touch=touch,
                          reduced_motion='reduce')
    errors,shots,cards,samples=[],{},[],[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_default_timeout(11000)
    page.goto(url.rstrip('/')+'/?world=lisbon',wait_until='domcontentloaded')
    intro=page.locator('#arda-intro-skip')
    intro.tap() if touch else intro.press('Enter')
    observe(page)
    page.evaluate(OBSERVE.replace('window.visit =','window.inspection=this; window.visit ='))

    def control(key):
        return page.locator('#inspect-'+key)

    def press(key,label=None):
        button=control(key)
        if label:
            expect(button).to_have_text(label)
        expect(button).to_be_in_viewport()
        if touch:
            if key.startswith('story') or key=='frontline':
                rect=button.bounding_box()
                assert min(rect['width'],rect['height'])>=44,rect
            button.tap()
        else:
            button.press('Enter')

    def settle():
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')

    def snap(name):
        settle()
        rect=control('view').bounding_box()
        assert rect['height']>=120 and rect['x']>=0 and rect['x']+rect['width']<=width
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        filename=f'{name}-{width}.jpg'
        shots[name]=dict(file=filename,camera=page.evaluate('visit'),frame=rect,scene=page.evaluate('clinic'))
        page.screenshot(path=folder/filename,quality=94)

    def restore():
        press('frontline','Return to start')
        expect(control('haul')).to_be_hidden()
        expect(control('story')).to_have_text('Carry supplies')
        page.wait_for_function('p=>Object.keys(p).every(k=>visit[k]===p[k]) && clinic.load===null',arg=origin)
        settle()
        assert page.evaluate('clinic.load===null')

    def begin():
        for key,label in (('story','Carry supplies'),('story-other','Take stairs'),('story','Follow tiles')):
            press(key,label)
            settle()
            assert page.evaluate('clinic.load===null')

    def rope(label,step):
        press('story-other' if label=='Lower' else 'story',label)
        expect(control('haul')).to_have_attribute('data-stage',STAGE[step])
        settle()
        assert page.evaluate('visit.zoom && visit.x===21.75 && visit.z===-30 && visit.y===4.45')

    press('lobby')
    page.wait_for_function("window.arena?.world==='lisbon' && window.visit?.zoom===false")
    revision=page.evaluate('arena.mapRevision')
    origin=page.evaluate('visit')
    page.evaluate(HOOK)
    page.wait_for_function('window.clinic!=null')
    assert page.evaluate('clinic.load===null')
    for name in ACTIONS:
        v=next(x for x in route['visits'] if x['step']==name and 'file' in x)
        file=f'{name}-{width}.jpg'
        shutil.copyfile(folder/v['file'],folder/file)
        shots[name]=dict(file=file,camera=v['camera'],sceneHeight=v['sceneHeight'])
    begin()
    for step,label in zip(TRIP,CUES,strict=True):
        rope(label,step)
        reading=page.evaluate(PIXELS)
        scene=page.evaluate('clinic')
        frames=page.evaluate('framesOfLoad')
        assert frames and all(f==scene for f in frames),frames
        samples.append(dict(step=step,label=label,camera=page.evaluate('visit'),scene=scene,
                            still=page.evaluate('matchMedia("(prefers-reduced-motion:reduce)").matches'),
                            first=frames[0],**reading))
        if step in shots:
            continue
        snap(step)
        if touch or step in ('half','sent'):
            cards.append(download(page,'lisbon','Clinic pulleys',folder/f'{step}-{width}.png',
                                  lambda:press('postcard')))
        press('expand')
        snap(step+'Expanded')
        press('expand')
        press('magnify')
        page.wait_for_function('!visit.zoom && visit.y===0')
        snap(step+'1')
        press('magnify')
        page.wait_for_function('visit.zoom && visit.y===4.45')
    restore()
    snap('exit')

    # With normal motion, allow complete strokes and check the two lowering steps.
    page.emulate_media(reduced_motion='no-preference')
    begin()
    travel=[]
    for step,label in zip(TRIP,CUES,strict=True):
        rope(label,step)
        if step not in ('sent','hook') or label=='Lower':
            page.wait_for_timeout(710)
        settle()
        frames=page.evaluate('framesOfLoad')
        assert frames
        travel.append(dict(step=step,label=label,camera=page.evaluate('visit'),frames=frames))
    restore()
    begin()
    rope('Hook sling','hook')
    interrupted=[]
    for label,step in (('Pull rope','half'),('Lower','hook'),('Pull rope','half')):
        rope(label,step)
        page.wait_for_timeout(160)
        interrupted.append(dict(step=step,label=label,frames=page.evaluate('framesOfLoad')))
    restore()
    press('frontline')
    expect(control('arrival-text')).to_contain_text('Cerulean Lift')
    expect(control('haul')).to_be_hidden()
    settle()
    assert page.evaluate('clinic.load===null')
    press('close')
    press('lobby')
    expect(control('story')).to_have_text('Carry supplies')
    expect(control('haul')).to_be_hidden()
    page.close()
    assert not errors
    return dict(**route,revision=revision,origin=origin,restored=True,photos=shots,
                samples=samples,travel=travel,interrupted=interrupted,cards=cards,probeErrors=errors)


def record(url,folder,widths=WIDTHS,*,resume=False):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        rows=read(folder/'handline.json') if resume else handline(browser,url,folder,widths)
        print('Handline ready',flush=True)
        for route in rows:
            if route['width'] not in widths:
                continue
            result=carry(browser,url,folder,route)
            write(folder/f"visit-{route['width']}.json",result)
            print(route['width'],[s['scene'] for s in result['samples']],flush=True)


def check_pose(step,scene,*,moving=False):
    stage=STAGE[step]
    assert scene['load']==stage and scene['faces']==(127 if step=='sent' else 253)
    if not moving:
        assert scene['level']==LEVEL[stage]
    if step=='sent':
        assert scene['parcelFaces']==scene['redFaces']==0 and scene['centreY'] is None
    else:
        assert scene['parcelFaces']==6 and scene['redFaces']==4
        assert abs(scene['centreY']-(3.152+1.54*scene['level']))<1e-6


def check_travel(rows,after,*,interrupted=False):
    expected=('half','hook','half') if interrupted else TRIP
    for i,(r,step) in enumerate(zip(rows,expected,strict=True)):
        assert r['step']==step and r['frames']
        if not after:
            assert all(s==dict(load=None,level=None,faces=0) for s in r['frames'])
            continue
        for frame in r['frames']:
            check_pose(step,frame,moving=True)
        levels=[s['level'] for s in r['frames']]
        if not interrupted:
            assert levels[-1]==LEVEL[STAGE[step]]
            if i in (0,7):
                assert len(set(levels))==1
                continue
        up=r['label']=='Pull rope'
        assert levels==sorted(levels,reverse=not up) and levels[0]!=levels[-1]
        if interrupted:
            assert 0<=min(levels)<max(levels)<1
            if i:
                assert levels[0]>0  # reversal at an intermediate height
        else:
            start=LEVEL[STAGE[expected[i-1]]]
            assert all(min(start,levels[-1])<=n<=max(start,levels[-1]) for n in levels)
            assert any(0<abs(start-n)<1 for n in levels)


def compare(a,b):
    width=a['width']
    assert a['revision']!=b['revision']
    for k in ('width','height','touchEmulation','visits','origin','restored','errors','probeErrors'):
        assert a[k]==b[k],k
    assert a['restored'] and not a['errors'] and not a['probeErrors']
    assert [v['step'] for v in a['visits']]==ROUTE
    walks=[v['walk'] for v in a['visits'] if 'walk' in v]
    assert walks and all(w['clearance']>.45 and w['metres']>.25 for w in walks)
    assert set(a['photos'])==set(b['photos'])==set(SHOTS)
    for name,p in a['photos'].items():
        q=b['photos'][name]
        if name in ACTIONS or name=='exit':
            assert p==q
            continue
        assert p['scene']==dict(load=None,level=None,faces=0)
        assert {**p,'scene':q['scene']}==q
        step=next(k for k in PORTAGE if name.startswith(k))
        check_pose(step,q['scene'])
        zoom=not name.endswith('1')
        pose=q['camera']
        assert pose['zoom']==zoom and pose['y']==(4.45 if zoom else 0)
    assert a['photos']['exit']['camera']==a['origin']
    for step,label,u,v in zip(TRIP,CUES,a['samples'],b['samples'],strict=True):
        assert u['step']==step and u['label']==label
        assert u['still'] and u['first']==u['scene']==dict(load=None,level=None,faces=0)
        assert v['first']==v['scene']
        check_pose(step,v['scene'])
        assert {**u,'first':v['first'],'scene':v['scene'],'digest':v['digest']}==v
        assert v['camera']==b['photos']['hook']['camera']
        assert len(u['digest'])==len(v['digest'])==64
        level=LEVEL[STAGE[step]]
        assert v['load']==f'matrix(1, 0, 0, 1, 0, {-10*level})'
        assert v['grip']==f'matrix(1, 0, 0, 1, 0, {10*level})'
    for r,after in ((a,False),(b,True)):
        check_travel(r['travel'],after)
        check_travel(r['interrupted'],after,interrupted=True)
        for step,label,s in zip(TRIP,CUES,r['travel'],strict=True):
            assert s['label']==label and s['camera']==r['photos']['hook']['camera']
            index=TRIP.index(step)
            assert s['frames'][-1]==r['samples'][index]['scene']
    card_steps=PORTAGE if width==320 else ('half','sent')
    for name,u,v in zip(card_steps,a['cards'],b['cards'],strict=True):
        assert u['exactFrame'] and u['caption']=='Clinic pulleys' and u['file']==f'{name}-{width}.png'
        assert {**u,'sha256':v['sha256']}==v and u['sha256']!=v['sha256']
    return dict(width=width,input='touch' if width==320 else 'keyboard',visits=len(ROUTE),walks=len(walks),
                photos=len(SHOTS),postcards=len(card_steps),reduced=len(TRIP),moving=len(TRIP),
                interrupted=3,sameRoutes=True,restored=True)


def card_changes(before,after,size):
    from PIL import Image,ImageChops
    a,b=(Image.open(path).convert('RGB') for path in (before,after))
    assert a.size==b.size and a.width==size[0] and a.height>size[1]
    diff=ImageChops.difference(a,b)
    bounds=diff.getbbox()
    assert bounds and bounds[3]<=size[1]
    def enamel(rgb):
        r,g,blue=ImageChops.difference(rgb,Image.new('RGB',rgb.size,(204,46,31))).split()
        return ImageChops.lighter(ImageChops.lighter(r,g),blue).point(lambda n:255 if n==0 else 0)
    assert enamel(a).getbbox() is None
    red=enamel(b)
    box=red.getbbox()
    assert bool(box)==('sent-' not in after.name)
    assert not box or box[3]<=size[1]
    return dict(bounds=list(bounds),pixels=sum(n for n,rgb in diff.getcolors(a.width*a.height) if any(rgb)),
                redPixels=red.histogram()[255],redBounds=list(box) if box else None)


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
            for card in r['cards']:
                name=card['file']
                shutil.copyfile(folder/stage/name,ROOT/(stage+'-'+name))
    changes={}
    for r in builds['after']:
        for card in r['cards']:
            name=card['file']
            changes[name]=card_changes(ROOT/('before-'+name),ROOT/('after-'+name),card['frame'])
    write(ROOT/'tour.json',dict(builds=builds,matches=matches,photos=photos,cardChanges=changes))


def verify():
    data=read(ROOT/'tour.json')
    assert len(data['photos'])==36 and len(data['cardChanges'])==6
    for i,w in enumerate(WIDTHS):
        a,b=[data['builds'][stage][i] for stage in BUILDS]
        assert a['width']==w and compare(a,b)==data['matches'][i]
        for stage,row in zip(BUILDS,(a,b),strict=True):
            for label,photo in row['photos'].items():
                name=photo['file']
                assert name==f'{label}-{w}.jpg'
                assert digest(ROOT/(stage+'-'+name))==data['photos'][name][stage]
            for card in row['cards']:
                name=card['file']
                assert digest(ROOT/(stage+'-'+name))==card['sha256']
        for card in b['cards']:
            name=card['file']
            diff=card_changes(ROOT/('before-'+name),ROOT/('after-'+name),card['frame'])
            assert data['cardChanges'][name]==diff
    markers=[data['cardChanges'][f'{step}-320.png'] for step in PORTAGE]
    assert min(m['redPixels'] for m in markers[:3])>=20 and markers[-1]['redPixels']==0
    assert markers[2]['redBounds'][3]<markers[1]['redBounds'][1]<markers[1]['redBounds'][3]<markers[0]['redBounds'][1]
    print('36 pairs, 12 exact postcards, 27 visits plus still, moving and interrupted pulls on both inputs.')


def live(url,touch,folder):
    width=320 if touch else 1120
    record(url,folder,[width])
    actual=read(folder/f'visit-{width}.json')
    data=read(ROOT/'tour.json')
    i=WIDTHS.index(width)
    preview=data['builds']['after'][i]
    match=compare(data['builds']['before'][i],actual)
    assert match==data['matches'][i]
    for key in ('revision','photos','origin','visits'):
        assert preview[key]==actual[key]
    for card in actual['cards']:
        name=card['file']
        pixels=card_changes(ROOT/('before-'+name),folder/name,card['frame'])
        reference=data['cardChanges'][name]
        assert all(pixels[k]==reference[k] for k in ('redPixels','redBounds'))
    return dict(match,sameRouteAsPreview=True,sameRedSeal=True,browserErrors=[])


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
