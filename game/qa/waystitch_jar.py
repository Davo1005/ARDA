"""Check the feather, full street view, player controls and both Dyer's Cut routes."""
import argparse
import math
import shutil
from pathlib import Path

from presswell_jar import BUILDS, WIDTHS, SIZES, TRAIL, VERTICES, MEASURE, read, write, digest

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/waystitch/jar'
DESKTOP=((1120,790),(900,700),(960,800),(1024,768),(1152,864),(1200,800),
         (1280,720),(1366,768),(1440,900),(1920,1080),(2560,1440))

# Observe the lens used by the actual draw call independently of the player's pose.
TRACE="""()=>{
    const backend=host.depot||host.software,draw=backend.draw;
    backend.draw=function(ctx,camera,players,yaw,now,focal,eye,...args){
        window.ray={focal,eye,yaw,x:camera.x,y:camera.y,z:camera.z,backend:host.depot?'webgl':'canvas'};
        return draw.call(this,ctx,camera,players,yaw,now,focal,eye,...args);
    };
}"""
SAMPLE=MEASURE.replace('camera:visit,','camera:visit,ray:window.ray,eyeDrop:window.eyeDrop,')
GUARD="""()=>{
    const sealed=[];
    for(const [active,zoom,drop] of [[true,false,0],[true,false,.055],[false,true,.055],[false,false,.055]]){
        const p={id:'postcard',x:8.233,z:-16.7,y:0,yaw:Math.PI,crouching:false,team:'cyan',
                 modelId:'fitter',activeSlot:19,exploreEyeDrop:drop};
        host.exploreMagnified=zoom;
        host.render(p,[],Math.PI,4500,active,[],[],[],null);
        sealed.push({active,zoom,drop,ray:window.ray});
    }
    host.exploreMagnified=false;
    return sealed;
}"""


def project(geometry,r):
    p=r['camera']
    ray=r['ray']
    assert not p['crouch'] and abs(p['yaw']-math.pi)<1e-6
    w,h=r['size']
    f=min(.77*w,1.25*h)*(2 if p['zoom'] else 1)
    assert f==ray['focal'] and all(p[k]==ray[k] for k in ('x','y','z','yaw'))
    assert abs(p['y']+1.33-r['eyeDrop']-ray['eye'])<1e-6
    margins=[h/2-f*(ray['eye']-y)/(p['z']-z) for x,y,z in geometry]
    return dict(bottomPx=round(min(margins),3),below=sum(v<0 for v in margins),
                horizontalDegrees=round(math.degrees(2*math.atan(w/(2*f))),5))


def run(browser,url,folder,width,brief=False):
    from playwright.sync_api import expect
    from world_scenic_check import observe
    from place_postcard_check import download
    from platform_tour_check import OBSERVE
    touch=width==320
    p=browser.new_page(viewport=dict(width=width,height=568 if touch else 790),
                       is_mobile=touch,has_touch=touch,reduced_motion='reduce')
    p.set_default_timeout(8500)
    errors,poses,photos,cards,returns,controls=[],{},[],[],[],[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(url.rstrip('/')+'/?world=marrakesh',wait_until='domcontentloaded')
    intro=p.locator('#arda-intro-skip')
    intro.tap() if touch else intro.press('Enter')
    observe(p)
    p.evaluate(OBSERVE.replace('window.arena =','window.host=this;window.eyeDrop=p.exploreEyeDrop??0;window.arena ='))

    def press(name,label=None):
        b=p.locator('#inspect-'+name)
        if label:
            expect(b).to_have_text(label)
        expect(b).to_be_in_viewport()
        b.tap() if touch else b.press('Enter')

    def settle():
        p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(r))))')

    def capture(key,w,h,zoom,expanded=False):
        settle()
        r=p.evaluate(SAMPLE)
        assert r['camera']['zoom']==zoom and r['expanded']==expanded
        assert not r['camera']['crouch'] and r['camera']['y']==(-.76 if zoom else 0)
        r['projection']=project(geometry,r)
        r['viewport']=[w,h]
        label=f'{key}-{w}'
        poses[label]=r
        if (w in (320,360,1120) and not key.endswith('Expanded2')) or (w in (1280,1440) and key.endswith('1')):
            file=label+'.jpg'
            p.screenshot(path=folder/file,quality=93)
            photos.append(file)

    press('lobby')
    p.wait_for_function("window.arena?.world==='marrakesh' && window.visit?.zoom===false")
    origin=p.evaluate('visit')
    geometry=p.evaluate(VERTICES)
    assert len(geometry)==98 and all(abs(q[0]-8.233)<.09 for q in geometry)
    revision=p.evaluate('arena.mapRevision')
    p.evaluate(TRACE)
    sizes=SIZES if touch else DESKTOP
    if brief:
        sizes=sizes[:1]
    for answer in ('original','match'):
        for label in TRAIL:
            press('story',label)
        settle()
        controls.append(p.evaluate(SAMPLE))
        if answer=='original':
            press('story','Notched')
        else:
            press('story-other','Smooth')
            settle()
            controls.append(p.evaluate(SAMPLE))
            press('story','See original')
        p.wait_for_function("visit.x===8.233 && visit.z===-16.7 && visit.zoom")
        for w,h in sizes:
            p.set_viewport_size(dict(width=w,height=h))
            capture(answer,w,h,True)
            press('expand')
            capture(answer+'Expanded2',w,h,True,True)
            press('expand')
            press('magnify')
            capture(answer+'1',w,h,False)
            press('expand')
            capture(answer+'Expanded',w,h,False,True)
            press('expand')
            if w==width:
                settle()
                card=download(p,'marrakesh','Jar carving',folder/f'{answer}1-{w}.png',lambda:press('postcard'))
                assert card['frame']==poses[f'{answer}1-{w}']['size']
                cards.append(card)
            press('magnify')
        p.set_viewport_size(dict(width=width,height=568 if touch else 790))
        press('frontline','Return to start')
        expect(p.locator('#inspect-story')).to_have_text('Find the forgery')
        settle()
        restored=p.evaluate(SAMPLE)
        assert restored['camera']==origin and not restored['tag']
        returns.append(restored)
    # Check keyboard handoff and an independent direct close.
    free={}
    if not touch:
        for label in TRAIL+('Notched',):
            press('story',label)
        press('magnify')
        p.locator('#inspect-view').focus()
        for key,condition in [('Control','visit.crouch'),('ArrowLeft','visit.yaw!==Math.PI'),('w','visit.z!==-16.7')]:
            p.keyboard.down(key)
            p.wait_for_function(condition)
            free[key]=p.evaluate(SAMPLE)
            p.keyboard.up(key)
            assert not free[key]['eyeDrop']
            settle()
        press('frontline','Return to start')
    for label in TRAIL+('Notched',):
        press('story',label)
    press('magnify')
    settle()
    assert p.evaluate(SAMPLE)['camera']==poses[f'original1-{width}']['camera']
    press('close')
    press('lobby')
    expect(p.locator('#inspect-story')).to_have_text('Find the forgery')
    settle()
    reopened=p.evaluate(SAMPLE)
    assert reopened['camera']==origin and not reopened['tag']
    guards=p.evaluate(GUARD)
    press('close')
    p.close()
    assert not errors
    return dict(width=width,revision=revision,poses=poses,photos=photos,cards=cards,errors=errors,guards=guards,free=free,
                returns=returns,reopened=reopened,controls=controls,geometry=geometry)


def record(url,folder,widths=WIDTHS,brief=False,software=False):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']+(['--disable-webgl'] if software else [])) as browser:
        for w in widths:
            row=run(browser,url,folder,w,brief)
            write(folder/f'visit-{w}.json',row)
            print(w,len(row['poses']),row['poses'][f'original1-{w}']['projection'],flush=True)


def record_all(url,folder):
    import presswell_jar
    from playwright.sync_api import sync_playwright
    from quill_tour_check import check
    record(url,folder)
    record(url,folder/'canvas',brief=True,software=True)
    presswell_jar.record(url,folder/'legacy')
    out=folder/'quill'
    out.mkdir(exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        rows=[check(browser,url,out,touch) for touch in (False,True)]
    write(out/'quill.json',rows)


def guards(row,after):
    tests=row['guards']
    assert [(t['active'],t['zoom'],t['drop']) for t in tests]==[
        (True,False,0),(True,False,.055),(False,True,.055),(False,False,.055)]
    assert tests[0]['ray']==tests[1]['ray']
    for i,t in enumerate(tests):
        assert math.isclose(t['ray']['eye'],1.275 if after and i==3 else 1.33)
    if row['width']==320:
        assert row['free']=={}
        return
    free=row['free']
    assert free['Control']['camera']['crouch'] and math.isclose(free['Control']['ray']['eye'],.95)
    assert free['ArrowLeft']['camera']['yaw']!=math.pi and free['w']['camera']['z']!=-16.7
    assert all(free[k]['ray']['eye']==1.33 for k in ('ArrowLeft','w'))
    assert all(not v['eyeDrop'] for v in free.values())


def compare(a,b,backend,brief=False):
    w=a['width']
    for key in ('width','geometry','controls','returns','reopened','photos'):
        assert a[key]==b[key],key
    for after,row in enumerate((a,b)):
        assert not row['errors'] and len(row['geometry'])==98
        guards(row,after)
        assert len(row['returns'])==2 and len(row['controls'])==3
        assert not any(v['tag'] or v['eyeDrop'] for v in row['returns']+row['controls']+[row['reopened']])
        assert all(v['camera']==row['reopened']['camera'] for v in row['returns'])
        assert len(row['cards'])==2
        for card in row['cards']:
            assert card['exactFrame'] and card['caption']=='Jar carving'
            assert card['frame']==row['poses'][Path(card['file']).stem]['size']
    assert b['cards'][0]['sha256']==b['cards'][1]['sha256']
    if w==320:
        assert a['cards']==b['cards']
    sizes=SIZES if w==320 else DESKTOP
    if brief:
        sizes=sizes[:1]
    assert a['poses'].keys()==b['poses'].keys() and len(a['poses'])==8*len(sizes)
    assert set(tuple(v['viewport']) for v in b['poses'].values())==set(sizes)
    clipped=[]
    overflow=[]
    changes={}
    for key,old in a['poses'].items():
        new=b['poses'][key]
        assert old['tag'] and new['tag'] and old['camera']==new['camera']
        assert not old['eyeDrop'] and new['expanded']==old['expanded']
        assert old['size'][0]==new['size'][0]
        for value in (old,new):
            assert value['ray']['backend']==backend
            assert project(a['geometry'],value)==value['projection']
        assert new['projection']['horizontalDegrees']>=old['projection']['horizontalDegrees']
        assert new['projection']['bottomPx']>0 and not new['projection']['below']
        if w==320 or new['camera']['zoom']:
            assert old==new,key
            continue
        if old['projection']['below']:
            clipped.append(key)
        if old['overflow']:
            overflow.append(key)
        assert new['overflow']==0 and new['edge']>=0
        assert old['buttons'].keys()==new['buttons'].keys()
        assert all(dx==dy==0 and edge>=0 for x,y,dx,dy,edge in new['buttons'].values())
        aspect=new['size'][0]/new['size'][1]
        expected=max(0,min(.055,(aspect-1.53)*.7))
        assert math.isclose(new['eyeDrop'],expected)
        if old!=new:
            changes[key]=[old['projection'],new['projection']]
    if w==1120:
        assert len(clipped)==(3 if brief else 30) and len(overflow)==(1 if brief else 10)
        assert all(b['poses'][name+'1-1120']['projection']['bottomPx']==9.386 for name in ('match','original'))
    return dict(width=w,backend=backend,poses=len(a['poses']),changes=changes,restored=True,
                formerlyClipped=clipped,formerlyOverflowing1x=overflow,
                minMarginPx=min(v['projection']['bottomPx'] for v in b['poses'].values()))


def legacy(source,rows):
    # The old projection formula only reads player.y. Verify its route, frame, tools
    # and downloads here, then use the measured draw ray for the new projection.
    counts=[]
    for row in rows:
        w=row['width']
        old=read(source/'legacy'/f'visit-{w}.json')
        assert not old['errors'] and old['revision']==row['revision']
        assert len(old['poses'])==(48 if w==320 else 8)
        for key,r in old['poses'].items():
            assert all(row['poses'][key][k]==v for k,v in r.items() if k!='projection')
        if w==320:
            assert old['cards']==row['cards']
        counts.append(dict(width=w,poses=len(old['poses']),fileSha256=digest(source/'legacy'/f'visit-{w}.json')))
    return counts


def build(source=None):
    if source:
        ROOT.mkdir(exist_ok=True,parents=True)
        data=dict(builds={},canvas={},quill={},legacy={})
        for k in BUILDS:
            folder=source/k
            data['builds'][k]=[read(folder/f'visit-{w}.json') for w in WIDTHS]
            data['canvas'][k]=[read(folder/'canvas'/f'visit-{w}.json') for w in WIDTHS]
            data['legacy'][k]=legacy(folder,data['builds'][k])
            data['quill'][k]=read(folder/'quill'/'quill.json')
    else:
        data=read(ROOT/'tour.json')
    assert data['quill']['before']==data['quill']['after']
    assert [len(r['visits']) for r in data['quill']['after']]==[18,18]
    assert all(not r['errors'] for r in data['quill']['after'])
    photos={}
    matches=[]
    for engine in ('builds','canvas'):
        software=engine=='canvas'
        before,after=(data[engine][k] for k in BUILDS)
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
    assert len(photos)==22 and all(set(v)==set(BUILDS) for v in photos.values())
    if source:
        write(ROOT/'tour.json',dict(data,matches=matches,photos=photos))
    else:
        assert data['matches']==matches and data['photos']==photos
    print('Jar carving, 136 WebGL pairs and 16 Canvas pairs,',
          sum(len(m['formerlyClipped']) for m in matches),'formerly clipped, zero now.',
          '36 matched Quill stops, 16 postcards, 22 photo pairs.')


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
            assert (min(values[:4])>=200 and values[4]<30)==(k=='after')


def live(url,touch,folder):
    w=320 if touch else 1120
    folder=Path(folder)
    record(url,folder,[w],brief=True)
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
        record_all(args.action,args.folder)
