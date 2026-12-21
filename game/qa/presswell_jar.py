"""Check both Dyer's Cut answers, projection of the inlay, saved views and taps."""
import argparse
import json
import math
import shutil
from hashlib import sha256
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/presswell/jar'
BUILDS=('before','after')
WIDTHS=(1120,320)
SIZES=((320,568),(360,640),(375,667),(390,844),(420,660),(421,660))
TRAIL=('Find the forgery','Hidden jars','Dyed screens','Water census','Census lens')


def write(path,data):
    path.write_bytes((json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode())


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


# Transform the actual inlay vertices with the same instance convention as worldTriangles.
VERTICES="""()=>{
    const m=host.scene.meshes.find(m=>m.id==='frontline-screen-0');
    const instance=host.scene.instances.find(i=>i.mesh===m.id);
    const {position,scale,rotationY}=instance;
    if(rotationY!==0)throw Error('screen rotated');
    return m.faces.filter(f=>['flSignal','flLamp'].includes(f.material)).flatMap(f=>
       f.indices.map(i=>m.vertices[i].map((p,j)=>position[j]+p*scale[j])));
}"""
MEASURE="""()=>{
    const c=document.querySelector('#inspect-view'),panel=document.querySelector('#inspect-panel');
    const frame=c.getBoundingClientRect();
    const buttons=Object.fromEntries(Array.from(panel.querySelectorAll('button'))
        .filter(b=>b.offsetWidth && b.id)
        .map(b=>{const r=b.getBoundingClientRect();
          return [b.id,[r.width,r.height,b.scrollWidth-b.clientWidth,b.scrollHeight-b.clientHeight,
            Math.min(r.left,r.top,innerWidth-r.right,innerHeight-r.bottom)]]}));
    return {camera:visit,tag:panel.hasAttribute('data-jar-frame'),expanded:panel.classList.contains('expanded-view'),
             size:[c.width,c.height],buttons,overflow:panel.scrollHeight-panel.clientHeight,
             edge:Math.min(frame.left,frame.top,innerWidth-frame.right,innerHeight-frame.bottom)};
}"""


def project(geometry,r):
    # The camera is due south. The centred projection is in physical canvas pixels.
    p=r['camera']
    assert not p['crouch'] and abs(p['yaw']-math.pi)<1e-6
    w,h=r['size']
    f=min(.77*w,1.25*h)*(2 if p['zoom'] else 1)
    margins=[h/2-f*(p['y']+1.33-y)/(p['z']-z) for x,y,z in geometry]
    return dict(bottomPx=round(min(margins),3),below=sum(v<0 for v in margins))


def run(browser,url,folder,width):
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
    p.evaluate(OBSERVE.replace('window.arena =','window.host=this;window.arena ='))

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
        r=p.evaluate(MEASURE)
        assert r['camera']['zoom']==zoom and r['expanded']==expanded
        assert not r['camera']['crouch'] and r['camera']['y']==(-.76 if zoom else 0)
        r['projection']=project(geometry,r)
        r['viewport']=[w,h]
        label=f'{key}-{w}'
        poses[label]=r
        if w in (320,360,1120) and not key.endswith('Expanded2'):
            file=label+'.jpg'
            p.screenshot(path=folder/file,quality=93)
            photos.append(file)

    press('lobby')
    p.wait_for_function("window.arena?.world==='marrakesh' && window.visit?.zoom===false")
    origin=p.evaluate('visit')
    geometry=p.evaluate(VERTICES)
    assert len(geometry)==98 and all(abs(q[0]-8.233)<.09 for q in geometry)
    revision=p.evaluate('arena.mapRevision')
    sizes=SIZES if touch else ((1120,790),)
    for answer in ('original','match'):
        for label in TRAIL:
            press('story',label)
        settle()
        controls.append(p.evaluate(MEASURE))
        if answer=='original':
            press('story','Notched')
        else:
            press('story-other','Smooth')
            settle()
            controls.append(p.evaluate(MEASURE))
            press('story','See original')
        p.wait_for_function("visit.x===8.233 && visit.z===-16.7 && visit.zoom")
        for w,h in sizes:
            if touch:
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
            if w==320:
                settle()
                card=download(p,'marrakesh','Jar carving',folder/f'{answer}1-{w}.png',lambda:press('postcard'))
                assert card['frame']==poses[f'{answer}1-{w}']['size']
                cards.append(card)
            press('magnify')
        if touch:
            p.set_viewport_size(dict(width=320,height=568))
        press('frontline','Return to start')
        expect(p.locator('#inspect-story')).to_have_text('Find the forgery')
        settle()
        restored=p.evaluate(MEASURE)
        assert restored['camera']==origin and not restored['tag']
        returns.append(restored)
    # Leave directly from the compact 1x drawing as well as via Return to start.
    for label in TRAIL+('Notched',):
        press('story',label)
    press('magnify')
    settle()
    assert p.evaluate(MEASURE)['camera']==poses[f'original1-{width}']['camera']
    press('close')
    press('lobby')
    expect(p.locator('#inspect-story')).to_have_text('Find the forgery')
    settle()
    reopened=p.evaluate(MEASURE)
    assert reopened['camera']==origin and not reopened['tag']
    press('close')
    p.close()
    assert not errors
    return dict(width=width,revision=revision,poses=poses,photos=photos,cards=cards,errors=errors,
                returns=returns,reopened=reopened,controls=controls,geometry=geometry)


def record(url,folder,widths=WIDTHS):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for w in widths:
            row=run(browser,url,folder,w)
            write(folder/f'visit-{w}.json',row)
            print(w,len(row['poses']),row['poses'][f'original1-{w}']['projection'],flush=True)


def compare(a,b):
    w=a['width']
    for key in ('width','revision','geometry','controls','returns','reopened','photos'):
        assert a[key]==b[key],key
    for row in (a,b):
        assert not row['errors'] and len(row['geometry'])==98
        assert not any(v['tag'] for v in row['returns']+row['controls']+[row['reopened']])
        assert len(row['returns'])==2 and len(row['controls'])==3
        assert all(v['camera']==row['reopened']['camera'] for v in row['returns'])
        assert len(row['cards'])==(2 if w==320 else 0)
        if w==320:
            assert row['cards'][0]['sha256']==row['cards'][1]['sha256']
        for card in row['cards']:
            assert card['exactFrame'] and card['caption']=='Jar carving'
            assert card['frame']==row['poses'][Path(card['file']).stem]['size']
    changes={}
    assert a['poses'].keys()==b['poses'].keys() and len(a['poses'])==(48 if w==320 else 8)
    for key,old in a['poses'].items():
        new=b['poses'][key]
        assert not old['tag'] and new['tag'] and old['camera']==new['camera']
        for value in (old,new):
            assert project(a['geometry'],value)==value['projection']
        if dict(old,tag=True)==new:
            continue
        assert not new['expanded'] and not new['camera']['zoom']
        assert new['overflow']==0 and new['edge']>=0 and new['projection']['bottomPx']>0
        assert new['buttons'].keys()==old['buttons'].keys()
        for x,y,dx,dy,edge in new['buttons'].values():
            assert min(x,y)>=44 and dx==dy==0 and edge>=0
        assert old['size'][0]==new['size'][0] and old['size'][1]<new['size'][1]
        changes[key]=[old['projection'],new['projection']]
    if w==320:
        assert set(changes)=={f'{k}1-{s}' for k in ('original','match') for s in (320,360,420)}
        assert changes['original1-320'][0]['below']==13
    else:
        assert not changes
    return dict(width=w,poses=len(a['poses']),changes=changes,restored=True)


def build(source=None):
    if source:
        ROOT.mkdir(exist_ok=True,parents=True)
        data=dict(builds={k:[read(source/k/f'visit-{w}.json') for w in WIDTHS] for k in BUILDS})
    else:
        data=read(ROOT/'tour.json')
    before,after=(data['builds'][k] for k in BUILDS)
    matches=[compare(a,b) for a,b in zip(before,after,strict=True)]
    photos={}
    for k,rows in data['builds'].items():
        assert [r['width'] for r in rows]==list(WIDTHS)
        for r in rows:
            for name in r['photos']+[c['file'] for c in r['cards']]:
                target=ROOT/f'{k}-{name}'
                if source:
                    shutil.copyfile(source/k/name,target)
                if name.endswith('.jpg'):
                    photos.setdefault(name,{})[k]=digest(target)
                else:
                    assert any(c['sha256']==digest(target) and c['file']==name for c in r['cards'])
    assert len(photos)==18 and all(set(v)==set(BUILDS) for v in photos.values())
    if source:
        write(ROOT/'tour.json',dict(data,matches=matches,photos=photos))
    else:
        assert data['matches']==matches and data['photos']==photos
    print('Jar carving, 56 pairs, six taller canvases, four postcards and 18 photograph pairs')


def verify():
    build()


def live(url,touch,folder):
    w=320 if touch else 1120
    folder=Path(folder)
    record(url,folder,[w])
    row=read(folder/f'visit-{w}.json')
    builds=read(ROOT/'tour.json')['builds']
    compare(builds['before'][int(touch)],row)
    assert row['poses']==builds['after'][int(touch)]['poses']
    return dict(width=w,input='touch' if touch else 'keyboard',poses=len(row['poses']),
                photos=len(row['photos']),postcards=len(row['cards']),sameRouteAsPreview=True,
                restored=True,browserErrors=row['errors'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',help='URL, seal or verify')
    parser.add_argument('folder',nargs='?',type=Path)
    args=parser.parse_args()
    if args.action=='verify':
        verify()
    elif args.folder is None:
        parser.error('recording or sealing requires a scratch folder')
    elif args.action=='seal':
        build(args.folder)
    else:
        record(args.action,args.folder)
