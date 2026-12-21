"""Follow Cinder Library’s ribbon in the public survey and both stories and verify paired public views."""
from argparse import ArgumentParser
from base64 import b64decode
from copy import deepcopy
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
from PIL import Image, ImageChops

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/hemline/story'
SIZES=((1120,790),(320,568))
STAGES=('before','after')
FRAMES=('crewWide','crewExpandedWide','crew','crewExpanded','manual','manualExpanded','safe')
TOUR=('front','machine','page','machineBack','frontBack','cross','outpost','crew','shelf','crewBack','outpostBack','home')
ROUTE=('index shelf gap shelf bird trap bird key moth page safe page moth key bird key moth page safe index '
       'index shelf bird key moth page safe page moth key bird key moth page safe index '
       'index gap index shelf bird trap shelf').split()
OPTIONS=dict(index=('shelf','gap'),shelf=('bird','gap'),gap=('shelf','index'),bird=('key','trap'),
             trap=('bird','shelf'),key=('moth','bird'),moth=('page','key'),page=('safe','moth'),safe=('index','page'))


def read(file):
    return json.loads(file.read_bytes())


def write(path,data):
    path.write_bytes((json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode())


def pose(cam):
    return dict(cam,yaw=round(cam['yaw'],10))


# Test the south face of frontline-salvage, including the bookmark's two tails.
PIXELS="""async ()=>{
    const canvas=document.querySelector('#inspect-view'),r=canvas.getBoundingClientRect(),
          w=canvas.width,h=canvas.height,ctx=canvas.getContext('2d'),p=window.visit,
          f=Math.min(.77*w,1.25*h)*(p.zoom?2:1),eye=p.y+1.33-(p.crouch?.38:0),
          sn=Math.sin(p.yaw),cs=Math.cos(p.yaw);
    const project=(u,v,d)=>{
      const X=-11+u-p.x,Z=-13.5-d-p.z,depth=X*sn+Z*cs;
      return [w/2+f*(X*cs-Z*sn)/depth,h/2-f*(v-eye)/depth];
    };
    const point=(u,v,d)=>project(-.739+.918*u,1.339+.918*v,.537+d);
    const check=([u,v])=>{
      if(u<0||v<0||u>=w||v>=h)return 'clipped';
      const hit=document.elementFromPoint(r.left+(Math.floor(u)+.5)*r.width/w,r.top+(Math.floor(v)+.5)*r.height/h);
      return hit===canvas?null:hit?.closest('button')?.id??'other';
    };
    const stitch=Array.from({length:9},(_,i)=>point(.264,i*.079-.303,.012)).map(check),
          tails=[.246,.366].map(u=>check(point(u,-.479,.009))),
          knobs=[.124,.33,.742].map(u=>check(project(u,1.169,.471)));
    const pts=[];
    for(const u of [.245,.367])for(const v of [-.479,.388])for(const d of [.009,.012])pts.push(point(u,v,d));
    const X=pts.map(a=>a[0]),Y=pts.map(a=>a[1]);
    const x=Math.max(0,Math.floor(Math.min(...X))-5),y=Math.max(0,Math.floor(Math.min(...Y))-5),
          width=Math.max(0,Math.min(w,Math.ceil(Math.max(...X))+5)-x),height=Math.min(h,Math.ceil(Math.max(...Y))+5)-y;
    let b='';
    if(width){
      const bytes=ctx.getImageData(x,y,width,height).data;
      for(let i=0;i<bytes.length;i+=4096)b+=String.fromCharCode(...bytes.slice(i,i+4096));
    }
    const outside=ctx.getImageData(0,0,w,h).data;
    for(let j=y;j<y+height;j++)outside.fill(0,4*(j*w+x),4*(j*w+x+width));
    const digest=await crypto.subtle.digest("SHA-256",outside);
    const sha=[...new Uint8Array(digest)].map(k=>k.toString(16).padStart(2,'0')).join('');
    return {surface:[w,h],crop:[x,y,width,height],stitch,tails,knobs,rgba:btoa(b),outside:sha};
}"""


def public(browser,url,folder,touch):
    from playwright.sync_api import expect
    from platform_tour_check import OBSERVE,WALK
    w,h=SIZES[int(touch)]
    page=browser.new_page(viewport=dict(width=w,height=h),is_mobile=touch,has_touch=touch,reduced_motion='reduce')
    page.set_default_timeout(10000)
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.goto(url.rstrip('/')+'/?world=cinder-library',wait_until='domcontentloaded')

    def control(name):
        return page.locator('#inspect-'+name)
    def settle():
        page.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
    def press(name,label=None):
        button=control(name)
        if label:
            expect(button).to_have_text(label)
        expect(button).to_be_in_viewport()
        if touch:
            button.tap()
        else:
            button.press('Enter')
        settle()
    def geometry():
        return page.evaluate("""()=>{
            const c=document.querySelector('#inspect-view'),r=c.getBoundingClientRect();
            return {rect:[r.x,r.y,r.width,r.height],expanded:document.querySelector('#inspect-panel').classList.contains('expanded-view'),
                  fits:r.left>=0&&r.right<=innerWidth+.01&&r.top>=0&&r.bottom<=innerHeight+.01&&document.documentElement.scrollWidth<=innerWidth};
        }""")
    clue=control('arrival-text')
    skip=page.locator('#arda-intro-skip')
    skip.tap() if touch else skip.press('Enter')
    page.evaluate(OBSERVE)
    expect(control('lobby')).to_have_attribute('data-world-key','cinder-library',timeout=20000)
    press('lobby')
    page.wait_for_function("window.arena?.world==='cinder-library' && window.visit?.zoom===false")
    revision=page.evaluate('arena.mapRevision')
    compass=control('heading').evaluate("el=>getComputedStyle(el,'::before').content")
    assert compass=='"↑"',compass
    origin=page.evaluate('visit')
    survey,wide=[],[]
    def photograph(photo):
        name=f'{photo}-{w}.jpg'
        page.screenshot(path=folder/name,quality=94)
        return name
    def capture(name):
        info=geometry()
        pixels=page.evaluate(PIXELS)
        row=dict(step=name,camera=page.evaluate('visit'),surface=info,samples=pixels)
        if name!='safe':
            row['file']=photograph(name)
        wide.append(row)
    def restored():
        expect(control('story')).to_have_text('Find book five')
        expect(control('thread')).to_have_text('Fold moth')
        assert pose(page.evaluate('visit'))==pose(origin)
    def turn():
        rect=control('view').bounding_box()
        x,y=[round(rect[k]+rect[d]/2) for k,d in [('x','width'),('y','height')]]
        dx=round(-.2014*2*control('view').evaluate('(c)=>c.clientWidth')/3.14159265)
        if touch:
            session=page.context.new_cdp_session(page)
            for event,points in [('touchStart',[dict(x=x,y=y)]),('touchMove',[dict(x=x+dx,y=y)]),('touchEnd',[])]:
                session.send('Input.dispatchTouchEvent',dict(type=event,touchPoints=points))
            session.detach()
        else:
            page.mouse.move(x,y)
            page.mouse.down()
            page.mouse.move(x+dx,y,steps=3)
            page.mouse.up()
        settle()
        assert abs(page.evaluate('visit.yaw')+.012)<.004,page.evaluate('visit')

    actions=('frontline','machine','platform','platform','district','frontline','frontline',
             'crew','platform','platform','district','frontline')
    for step,action in zip(TOUR,actions,strict=True):
        press(action)
        info=dict(step=step,camera=page.evaluate('visit'),text=clue.inner_text() if clue.is_visible() else '')
        survey.append(info)
        if step=='crew':
            expect(clue).to_contain_text('gold bookmark')
            info['walk']=page.evaluate(WALK)
            capture('crewWide')
            press('expand')
            capture('crewExpandedWide')
            press('expand')
            press('magnify')
            capture('crew')
            press('expand')
            capture('crewExpanded')
            press('expand')
            turn()
            capture('manual')
            press('expand')
            capture('manualExpanded')
            press('expand')
            press('magnify')
            info['unzoom']=page.evaluate('visit')
            assert pose(info['unzoom'])['yaw']==pose(wide[-1]['camera'])['yaw']
    restored()
    for label in ['Find book five','Shelf','Four','Ring','Signal','Window','Send']:
        press('story',label)
    expect(clue).to_contain_text('next frequency')
    capture('safe')
    press('frontline','Return to start')
    restored()
    press('close')
    expect(control('lobby')).to_be_visible()
    page.close()
    assert not errors,errors
    return dict(origin=origin,revision=revision,compass=compass,wide=wide,survey=survey,exited=True,restored=True)


def combine(row,survey,night,folder):
    w=row['width']
    assert night['mode']=='webgl' and night['width']==w and not night['motion'] and not night['errors']
    row.update(survey)
    row['guide']=night['visits']
    for step,photo in [('fold','fold'),('sent','lanterns')]:
        name=f'webgl-{w}-still-{photo}.jpg'
        data=(folder/name).read_bytes()
        assert sha256(data).hexdigest()==night['photos'][name]
        frame=next(r for r in row['guide'] if r['stage']==step)
        frame['file']=f'{step}-{w}.jpg'
        (folder/frame['file']).write_bytes(data)
    return row

def pictures(row):
    return {q['file'] for key in ('visits','wide','guide') for q in row[key] if 'file' in q}


def record(url,folder,touches):
    from playwright.sync_api import sync_playwright
    from vellum_tour_check import check
    from nightfold_tour_check import run
    folder.mkdir(exist_ok=True,parents=True)
    rows=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for touch in touches:
            row=check(browser,url,folder,touch)
            rows.append(combine(row,public(browser,url,folder,touch),run(browser,url,folder,row['width']),folder))
            print(row['width'],row['revision'],len(row['visits']),flush=True)
    return rows


def validate(row):
    w=row['width']
    assert (w,row['height'])==SIZES[int(row['touchEmulation'])]
    assert row['restored'] and row['exited'] and not row['errors'] and row['compass']=='"↑"'
    assert pictures(row)=={f'{s}-{w}.jpg' for s in set(OPTIONS)|set(FRAMES)|{'fold','sent'}}
    assert [v['step'] for v in row['visits']]==ROUTE
    stops={
        'index':(17.669,7.108,'radio schedule'),'shelf':(4,-26.4,'teal books'),
        'gap':(1.443,-14.907,'middle slot'),'bird':(17.12,-5.86,'loop'),
        'trap':(11.15,-20.9,'decoy'),'key':(2.63,-20.9,'round key'),
        'moth':(6.9,-25.36,'flies'),'page':(-1.3,-17,'Book five'),
        'safe':(-10.839,-16.337,'next frequency')
    }
    assert {(ROUTE[i-1],key) for i,key in enumerate(ROUTE) if i not in (0,20,36)}=={
        (key,target) for key,choices in OPTIONS.items() for target in choices}
    for i,r in enumerate(row['visits']):
        x,z,phrase=stops[r['step']]
        assert r['sceneHeight']>=120 and phrase in r['text']
        assert (r['camera']['x'],r['camera']['z'])==(x,z)
        assert r['camera']['zoom']==(not 21<=i<=35)
        assert ('walk' in r)==(r['step'] in ('bird','key','moth','trap'))
        if 'walk' in r:
            assert r['walk']['clearance']>.45 and r['walk']['metres']>.25
    visits=row['survey']
    assert [q['step'] for q in visits]==list(TOUR)
    assert all(not q['camera']['zoom'] for q in visits)
    assert pose(visits[-1]['camera'])==pose(row['origin'])
    for i,j in ((0,4),(1,3),(6,10),(7,9)):
        ref=visits[i]['unzoom' if i==7 else 'camera']
        assert visits[i]['text']==visits[j]['text'] and pose(ref)==pose(visits[j]['camera'])
    crew=visits[7]
    assert 'gold bookmark' in crew['text'] and 'radio schedule' in crew['text']
    assert 'Empty shelf' in visits[8]['text'] and 'Patched window' in visits[2]['text']
    assert crew['walk']['clearance']>2 and abs(crew['walk']['metres']-1)<1e-6
    heading=crew['camera']
    assert heading==dict(x=-10.839,y=0,z=-16.337,yaw=.18940770554364536,crouch=False,zoom=False)
    assert abs(crew['unzoom']['yaw']+.012)<.004
    for visit in row['visits']:
        if visit['step']=='safe':
            zoom=visit['camera']['zoom']
            assert pose(visit['camera'])==pose(dict(heading,crouch=zoom,zoom=zoom))
    assert [q['step'] for q in row['wide']]==list(FRAMES)
    for frame in row['wide']:
        name=frame['step']
        zoom=not name.endswith('Wide')
        expected=crew['unzoom'] if name.startswith('manual') else heading
        assert pose(frame['camera'])==pose(dict(expected,zoom=zoom,crouch=zoom))
        assert frame['surface']['fits'] and frame['surface']['expanded']==('Expanded' in name)
        assert frame['surface']['rect'][3]>=120
        sample=frame['samples']
        assert sample['knobs']==[None]*3 and len(sample['outside'])==64
        count=sample['stitch'].count(None)
        assert count==dict(crewWide=9,crewExpandedWide=9,manual=5,manualExpanded=6 if w==1120 else 9).get(name,0)
        assert sample['tails']==[None if count else 'clipped']*2
    stages=('fold fold wrong0 fold wrong2 fold ready1 caught1 ready1 shield1 sent1 sent1* sent1 sent1 sent1* '
            'fold wrong0 fold wrong2 fold ready1 caught1 shield1 fold fold wrong0 fold wrong2 fold '
            'ready1 shield1 sent1 sent1* sent1').split()
    for i,(r,key) in enumerate(zip(row['guide'],stages,strict=True)):
        stamp=r['stage']+('' if r['slot'] is None else str(r['slot']))+('*' if r['settled'] else '')
        assert stamp==key and r['frame']['height']>=170
        assert r['camera']==dict(x=16,y=0,z=4,yaw=0,crouch=False,zoom=i not in (4,5,6))


def raw(sample):
    if 'rgba' in sample:
        pixels=b64decode(sample['rgba'])
    else:
        pixels=gzip.decompress((ROOT/sample['file']).read_bytes())
        assert sha256(pixels).hexdigest()==sample['sha256']
    x,y,w,h=sample['crop']
    width,height=sample['surface']
    assert x>=0 and y>=0 and x+w<=width and y+h<=height and len(pixels)==w*h*4
    return pixels


def thread(old,new,camera):
    # Project the centres and the intervening wine-coloured fold independently.
    p=camera
    x,y,m,n=old['crop']
    w,h=old['surface']
    eye=p['y']+1.33-.38*p['crouch']
    f=min(.77*w,1.25*h)*(2 if p['zoom'] else 1)
    c,s=math.cos(p['yaw']),math.sin(p['yaw'])
    before,after=raw(old),raw(new)
    def pixel(v,d):
        X=-11-.739+.918*.264-p['x']
        Z=-13.5-.537-d-p['z']
        Y=1.339+.918*v-eye
        depth=X*s+Z*c
        u=math.floor(w/2+f*(X*c-Z*s)/depth)-x
        v=math.floor(h/2-f*Y/depth)-y
        if u<0 or v<0 or u>=m or v>=n:
            return None
        k=4*(v*m+u)
        return before[k:k+3],after[k:k+3]
    for i,overlay in enumerate(new['stitch']):
        q=i*.079-.303
        stitch=pixel(q,.012)
        assert (overlay is None)==bool(stitch)
        if stitch:
            gap=pixel(q-.0395,.011)
            assert gap and stitch[1][2]-stitch[0][2]>=80
            assert stitch[1][1]-gap[1][1]>=90


def delta(old,new):
    assert old['surface']==new['surface'] and old['crop']==new['crop']
    x,y,w,h=old['crop']
    a,b=raw(old),raw(new)
    assert len(bytes.fromhex(old['outside']))==32 and old['outside']==new['outside']
    assert all(old[k]==new[k] for k in ('stitch','tails','knobs'))
    changed=strong=0
    for i in range(0,len(a),4):
        delta=max(abs(a[i+k]-b[i+k]) for k in range(3))
        changed+=int(delta>0)
        strong+=int(delta>=32)
    visible=new['stitch'].count(None)
    assert bool(visible)==bool(strong) and bool(visible)==bool(changed)
    return dict(changed=changed,strong=strong,stitchCentres=visible,
                bothTails=not any(new['tails']),knobs=new['knobs'].count(None),outsideSame=True)


def compare(before,after):
    validate(before)
    validate(after)
    assert before['revision']!=after['revision']
    a,b=deepcopy(before),deepcopy(after)
    w=a['width']
    frames={}
    for old,new in zip(a['wide'],b['wide'],strict=True):
        thread(old['samples'],new['samples'],old['camera'])
        frames[old['step']]=delta(old.pop('samples'),new.pop('samples'))
    for r in (a,b):
        r.pop('revision')
        for key in ('visits','wide','survey','guide'):
            for v in r[key]:
                v['camera']=pose(v['camera'])
                if 'unzoom' in v:
                    v['unzoom']=pose(v['unzoom'])
    assert a==b
    return dict(width=w,input='keyboard' if w==1120 else 'touch',visits=len(a['visits']),choices=18,
                guide=len(a['guide']),survey=len(a['survey']),photos=len(pictures(a)),
                walks=sum('walk' in v for v in a['visits']),wide=len(a['wide']),frames=frames,
                restored=True,replayed=True,exited=True,reducedMotionFrames=True)


def save_rows(frames,prefix):
    for item in frames:
        sample=item['samples']
        if not sample['rgba']:
            continue
        path=ROOT/f"{prefix}-{item['step']}.rgba.gz"
        pixels=b64decode(sample.pop('rgba'))
        path.write_bytes(gzip.compress(pixels,mtime=0))
        sample.update(file=path.name,sha256=sha256(pixels).hexdigest())


def seal(work):
    ROOT.mkdir(exist_ok=True,parents=True)
    photos,builds={},{}
    for stage in STAGES:
        src=work/f'story-{stage}'
        builds[stage]=rows=read(src/'records.json')
        for row in rows:
            save_rows(row['wide'],f"{stage}-{row['width']}")
            for file in sorted(pictures(row)):
                data=(src/file).read_bytes()
                photos.setdefault(file,{})[stage]=sha256(data).hexdigest()
                (ROOT/(stage+'-'+file)).write_bytes(data)
    matches=[compare(x,y) for x,y in zip(*builds.values(),strict=True)]
    write(ROOT/'tour.json',dict(builds=builds,photos=photos,matches=matches))


def verify():
    data=read(ROOT/'tour.json')
    assert len(data['photos'])==34
    for stage in STAGES:
        rows=data['builds'][stage]
        assert [r['width'] for r in rows]==[1120,320] and len({r['revision'] for r in rows})==1
        for row in rows:
            for name in pictures(row):
                path=ROOT/(stage+'-'+name)
                assert sha256(path.read_bytes()).hexdigest()==data['photos'][name][stage]
                with Image.open(path) as img:
                    assert img.size==(row['width'],row['height'])
                    img.verify()

    # Only compare the centre of the displayed scene in story JPEGs.
    # Surrounding menu and touch focus changes are outside these rectangles.
    for w,box in [(1120,(48,246,1072,700)),(320,(24,328,296,455))]:
        for name in (*OPTIONS,'fold','sent'):
            parts=[]
            for stage in STAGES:
                with Image.open(ROOT/f'{stage}-{name}-{w}.jpg') as photo:
                    parts.append(photo.crop(box).convert('RGB'))
            assert ImageChops.difference(*parts).getbbox() is None
    assert data['matches']==[compare(a,b) for a,b in zip(data['builds']['before'],data['builds']['after'],strict=True)]
    print('Verified 34 Cinder Library pairs, 18 book choices, 34 moth states, 14 ribbon comparisons, returns and exit.')


def live(url,touch,folder):
    run,=record(url,Path(folder),[touch])
    data=read(ROOT/'tour.json')
    index=int(touch)
    assert run['revision']==data['builds']['after'][index]['revision']
    result=compare(data['builds']['before'][index],run)
    assert result==data['matches'][index]
    return dict(result,browserErrors=[],sameAsPreview=True,revision=run['revision'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',help='Recording URL, seal, verify or live')
    parser.add_argument('folder',type=Path,nargs='?')
    parser.add_argument('--url')
    parser.add_argument('--touch',action='store_true')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='seal':
        seal(args.folder)
        verify()
    elif args.action=='verify':
        verify()
    elif args.action=='live':
        print(live(args.url,args.touch,args.folder))
    else:
        results=record(args.action,args.folder,[False,True])
        write(args.folder/'records.json',results)
