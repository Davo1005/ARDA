"""Play Cinder Library's Send and check the automatic 2× view and the first metre of travel."""
from argparse import ArgumentParser
from base64 import b64decode
import math
from pathlib import Path
from PIL import Image
import hemline_tour as story
from hemline_bearing import DEFAULT, TRIAL, GEOMETRY, SIZES, assess, digest, project

ROOT=story.ROOT.parent.parent/'ripcord/send'
SAMPLES=('send','expand','unzoom','again','direct','revisit')
# Run the normal camera code. Fix only the input interval for the few measured
# frames. Record both the foot position and the angle passed to ArenaView.
OBSERVER="""async ()=>{
    const {SoloCamera}=await import('/solo-camera.js'),step=SoloCamera.prototype.step;
    const {ArenaView}=await import('/arena.js'),render=ArenaView.prototype.render;
    const canvas=document.querySelector('#inspect-view');
    function key(code,type){canvas.dispatchEvent(new KeyboardEvent(type,{bubbles:true,cancelable:true,code}))}
    window.startInput=([code,frames])=>{
        canvas.focus({preventScroll:true});
        window.tape={code,frames,rows:[]};
        key(code,'keydown');
    };
    SoloCamera.prototype.step=function(t,...args){
        const active=window.tape?.frames>0 && t>0;
        const p=step.call(this,active?1/60:t,...args);
        window.physical={...p};
        if(active){
            tape.pending=true;
            if(--tape.frames===0)key(tape.code,'keyup');
        }
        return p;
    };
    ArenaView.prototype.render=function(p,players,yaw,...args){
        const frame=render.call(this,p,players,yaw,...args);
        if(this.canvas===canvas){
            window.arena=this.layout;
            window.visit={x:p.x,y:p.y,z:p.z,yaw:p.yaw,crouch:!!p.crouching,zoom:this.exploreMagnified};
            if(yaw!==p.yaw)throw Error('Rendering and camera angles disagree');
            if(window.tape?.pending){
                tape.rows.push({physical,visit});
                tape.pending=false;
            }
        }
        return frame;
    };
}"""


def project_digest(page):
    raw=page.evaluate(story.PIXELS)
    raw['inside']=digest(b64decode(raw['rgba']))
    return project(raw,page.evaluate('visit'))


def run(browser,url,touch,folder,mode='main',style=None):
    from playwright.sync_api import expect
    from place_postcard_check import install_postcard_observer,download
    sizes=SIZES[1:] if touch else SIZES[:1]
    if mode=='controls':sizes=sizes[:1]
    if mode=='style':sizes=SIZES[3:]
    page=browser.new_page(viewport=dict(zip(('width','height'),sizes[0])),is_mobile=touch,has_touch=touch,
                          reduced_motion='reduce')
    page.set_default_timeout(14000)
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    if style:
        page.route('**/yard.css*',lambda route:route.fulfill(body=style,content_type='text/css'))
    page.goto(url.rstrip('/')+'/?world=cinder-library',wait_until='domcontentloaded')
    def wait():
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
    def press(name,label=None):
        button=page.locator('#'+name)
        if label:
            expect(button).to_have_text(label)
        expect(button).to_be_in_viewport()
        button.tap() if touch else button.press('Enter')
        wait()
    def camera():
        return page.evaluate('visit')
    def input_frames(code,frames):
        page.evaluate('startInput',arg=[code,frames])
        page.wait_for_function('n=>tape.rows.length===n',arg=frames)
        wait()
        return page.evaluate('tape.rows')
    def back():
        press('inspect-story-other','Book')
        expect(page.locator('#inspect-arrival-text')).to_contain_text('Book five is open')
    def send():
        press('inspect-story','Send')
        expect(page.locator('#inspect-arrival-text')).to_contain_text('next frequency')
    def drag():
        c=page.locator('#inspect-view')
        rect=c.bounding_box()
        x,y=[round(rect[k]+rect[d]/2) for k,d in [('x','width'),('y','height')]]
        width=c.evaluate('(c)=>c.clientWidth')
        delta=round(width*.058)
        if touch:
            session=page.context.new_cdp_session(page)
            for event,points in [('touchStart',[dict(x=x,y=y)]),('touchMove',[dict(x=x+delta,y=y)]),('touchEnd',[])]:
                session.send('Input.dispatchTouchEvent',dict(type=event,touchPoints=points))
            session.detach()
        else:
            page.mouse.move(x,y)
            page.mouse.down()
            page.mouse.move(x+delta,y,steps=4)
            page.mouse.up()
        wait()
        return dict(camera=camera(),width=width,drag=delta)
    press('arda-intro-skip')
    page.evaluate(OBSERVER)
    install_postcard_observer(page)
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key','cinder-library',timeout=20000)
    press('inspect-lobby')
    page.wait_for_function("window.arena?.world==='cinder-library'&&window.visit?.zoom===false")
    origin=camera()
    revision=page.evaluate('arena.mapRevision')
    rows=[]
    for w,h in sizes:
        page.set_viewport_size(dict(width=w,height=h))
        wait()
        row=dict(size=[w,h],samples=[],origin=origin)
        def capture(step):
            pose=camera()
            sample=project_digest(page)
            frame=dict(step=step,camera=pose,physical=page.evaluate('physical'),
                       view=page.evaluate(GEOMETRY),sample=sample)
            if step=='send' or (step=='unzoom' and w in (1120,320)):
                name=f'{w}.jpg' if step=='send' else f'1x-{w}.jpg'
                frame.update(file=name,sha256=digest(page.screenshot(path=folder/name,quality=93)))
            row['samples'].append(frame)
        for label in ('Find book five','Shelf','Four','Ring','Signal','Window'):
            press('inspect-story',label)
        row['book']=camera()
        send()
        if mode=='style':
            press('inspect-magnify')
            row['sample']=project_digest(page)
            row['camera']=camera()
            press('inspect-frontline','Return to start')
            rows.append(row)
            continue
        if mode=='controls':
            actions=[]
            for zoom in (False,True):
                for method in ('key','drag'):
                    if zoom:press('inspect-magnify')
                    before=camera()
                    if method=='key':
                        page.evaluate("""()=>{
                            document.querySelector('#inspect-magnify').click();
                            window.startInput(['ArrowLeft',1]);
                        }""")
                        page.wait_for_function('tape.rows.length===1')
                        wait()
                        result=dict(camera=camera())
                    else:
                        # On the first movement, toggle in the capture phase.
                        # The regular drag handler consumes the very same event.
                        page.evaluate("""()=>{
                            const view=document.querySelector('#inspect-view');
                            function toggle(){
                                if(!view.hasAttribute('data-dragging'))return;
                                view.removeEventListener('pointermove',toggle,true);
                                document.querySelector('#inspect-magnify').click();
                            }
                            view.addEventListener('pointermove',toggle,true);
                        }""")
                        result=drag()
                    press('inspect-magnify')
                    actions.append(dict(zoom=zoom,method=method,before=before,back=camera(),**result))
                    back()
                    if not camera()['zoom']:press('inspect-magnify')
                    send()
            row['actions']=actions
            press('inspect-magnify')
            row['card']=download(page,'cinder-library','Binders’ stamp',folder/f'instant-{w}.png',
                trigger=lambda:page.evaluate("""()=>{
                    document.querySelector('#inspect-magnify').click();
                    document.querySelector('#inspect-postcard').click();
                }"""))
            press('inspect-frontline','Return to start')
            row['returned']=camera()
            rows.append(row)
            continue
        capture('send')
        if w in (1120,320):
            row['card']=download(page,'cinder-library','Binders’ stamp',folder/f'card-{w}.png',
                                trigger=lambda:press('inspect-postcard'))
        press('inspect-expand')
        capture('expand')
        press('inspect-expand')
        press('inspect-magnify')
        capture('unzoom')
        press('inspect-magnify')
        capture('again')
        back()
        press('inspect-magnify')
        send()
        capture('direct')
        press('inspect-magnify')
        back()
        send()
        capture('revisit')
        row['drag']=drag()
        row['zoomBack']=[]
        for _ in range(2):
            press('inspect-magnify')
            row['zoomBack'].append(camera())
        back()
        send()
        row['turn']=input_frames('ArrowLeft',3)
        back()
        send()
        press('inspect-heading')
        row['north']=[camera()]
        for _ in range(2):
            press('inspect-magnify')
            row['north'].append(camera())
        back()
        send()
        row['walk']=input_frames('KeyW',10)
        press('inspect-frontline','Return to start')
        row['returned']=camera()
        rows.append(row)
        print(w,revision[:12],assess(row['samples'][0]),row['walk'][-1]['visit'],flush=True)
    for _ in range(3):
        press('inspect-frontline')
    press('inspect-crew')
    crew=camera()
    press('inspect-magnify')
    crewZoom=camera()
    press('inspect-close')
    page.close()
    assert not errors,errors
    return dict(revision=revision,crew=crew,crewZoom=crewZoom,rows=rows,errors=errors)


def record(url,folder):
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        results=[run(browser,url,touch,folder) for touch in (False,True)]
    story.write(folder/'records.json',results)
    return results


def supplemental(old,url,work):
    from playwright.sync_api import sync_playwright
    from urllib.request import urlopen
    style=urlopen(url.rstrip('/')+'/yard.css',timeout=10).read()
    work=Path(work)
    work.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        style_match=run(browser,old,True,work,'style',style)
        story.write(work/'style.json',dict(style=digest(style),before=style_match))
        for touch in (False,True):
            controls=run(browser,url,touch,work,'controls')
            story.write(work/f'controls-{SIZES[int(touch)][0]}.json',controls)


def pose(zoom,after,yaw=None):
    if yaw is None:
        yaw=TRIAL if after and zoom else DEFAULT
    return story.pose(dict(x=-10.839,y=0,z=-16.337,yaw=yaw,zoom=zoom,crouch=zoom and not after))


def check_pose(camera,zoom,after,yaw=None):
    assert story.pose(camera)==pose(zoom,after,yaw),camera


def verify_batch(batch,after):
    assert not batch['errors']
    check_pose(batch['crew'],False,False)
    check_pose(batch['crewZoom'],True,False)
    for row in batch['rows']:
        w,h=row['size']
        assert story.pose(row['origin'])==story.pose(row['returned'])
        assert (row['book']['x'],row['book']['z'])==(-1.3,-17)
        samples=row['samples']
        start=TRIAL if after else DEFAULT
        for step,r in zip(SAMPLES,samples,strict=True):
            assert r['step']==step and r['view']['size']==[w,h]
            assert r['view']['visible'] and r['view']['overflow']==r['view']['scroll']==0
            zoom=step not in ('unzoom','direct')
            check_pose(r['camera'],zoom,after)
            assert story.pose(r['physical'])==story.pose(dict(x=-10.839,y=0,z=-16.337,
                              yaw=DEFAULT,crouching=False,sprinting=False))
            s=r['sample']
            assert len(bytes.fromhex(s['inside']))==len(bytes.fromhex(s['outside']))==32
            visible,strong,tips,knobs=assess(r)
            assert knobs==3
            if after or not zoom:
                assert visible==9 and tips==2 and s['margin']>2
                if after:
                    assert strong==9
            else:
                assert visible==strong==(5 if w in (844,915) else 0) and s['margin']<0
            if step in ('again','revisit'):
                assert s==samples[0]['sample']
            if step=='direct':
                assert s==samples[2]['sample']
        turn=row['drag']
        yaw=start+math.pi*turn['drag']/turn['width']/2
        check_pose(turn['camera'],True,after,yaw)
        for zoom,r in zip((False,True),row['zoomBack'],strict=True):
            check_pose(r,zoom,after,yaw)
        for zoom,r in zip((True,False,True),row['north'],strict=True):
            check_pose(r,zoom,after,0)
        assert len(row['turn'])==3 and len(row['walk'])==10
        for frame,r in enumerate(row['turn'],1):
            yaw=start-2.3*frame/60
            check_pose(r['visit'],True,after,yaw)
            # The step observer runs before updateView applies the first turn
            # to the visible heading. Later steps start at the handed-off yaw.
            native=(DEFAULT if frame==1 else start)-2.3*frame/60
            assert abs(r['physical']['yaw']-native)<1e-9
        for frame,r in enumerate(row['walk'],1):
            p=r['physical']
            assert abs(p['x']-(-10.839+.1*frame*math.sin(DEFAULT)))<1e-9
            assert abs(p['z']-(-16.337+.1*frame*math.cos(DEFAULT)))<1e-9
            assert p['y']==0 and not p['crouching'] and not p['sprinting']
            assert abs(p['yaw']-DEFAULT)<1e-9
            assert r['visit']==dict(x=p['x'],y=0,z=p['z'],yaw=p['yaw'],zoom=True,crouch=False)
        if w in (1120,320):
            card=row['card']
            assert card['pose']==[-10.839,0,-16.337,start]
            assert card['exactFrame'] and card['caption']=='Binders’ stamp' and card['world']=='cinder-library'
            assert card['frame']==samples[0]['sample']['surface']


def verify_inputs(rows,checks):
    for row,batch in zip(rows,checks,strict=True):
        assert not batch['errors']
        r,=batch['rows']
        assert row['size']==r['size'] and story.pose(r['origin'])==story.pose(r['returned'])
        assert r['card']['sha256']==row['card']['sha256'] and r['card']['exactFrame']
        assert r['card']['pose']==row['card']['pose']
        cases=[(z,m) for z in (False,True) for m in ('key','drag')]
        for (zoom,method),act in zip(cases,r['actions'],strict=True):
            assert act['zoom']==zoom and act['method']==method
            check_pose(act['before'],not zoom,True)
            angle=TRIAL if zoom else DEFAULT
            angle+=-2.3/60 if method=='key' else math.pi*act['drag']/act['width']/(2 if zoom else 1)
            check_pose(act['camera'],zoom,True,angle)
            check_pose(act['back'],not zoom,True,angle)


def rows(batches):
    result=[r for batch in batches for r in batch['rows']]
    assert [tuple(r['size']) for r in result]==list(SIZES)
    return result


def compare(before,after,style,checks):
    for batches,revised in [(before,False),(after,True)]:
        for batch in batches:
            verify_batch(batch,revised)
    revision,={b['revision'] for b in [*before,*after,*checks,style['before']]}
    assert revision==story.read(story.ROOT/'tour.json')['builds']['after'][0]['revision']
    assert not style['before']['errors'] and len(bytes.fromhex(style['style']))==32
    verify_inputs(rows(after)[:2],checks)
    fitted={r['size'][0]:r for r in style['before']['rows']}
    assert set(fitted)=={844,915}
    matches=[]
    for old,new in zip(rows(before),rows(after),strict=True):
        w,h=old['size']
        assert old['walk']==new['walk'] and old['origin']==new['origin'] and old['book']==new['book']
        # Repeat the old code with the published stylesheet for the two resized frames.
        ref=fitted[w] if w in fitted else old['samples'][2]
        assert new['samples'][2]['sample']==ref['sample']
        assert new['samples'][2]['camera']==ref['camera']
        item=dict(size=[w,h],same1xAtEqualSize=True,styleControl=w in fitted,
                  walkSteps=len(new['walk']),walkEnd=new['walk'][-1]['visit'],metres=1,
                  turnFrames=len(new['turn']),manual=True,restored=True,postcard='card' in new)
        for stage,r in [('before',old),('after',new)]:
            item[stage]={}
            for k in r['samples'][:3]:
                visible,strong,tips,knobs=assess(k)
                item[stage][k['step']]=dict(centres=visible,strong=strong,tips=tips,knobs=knobs,
                    margin=k['sample']['margin'],height=k['sample']['surface'][1])
        matches.append(item)
    return matches


def card_pixels(image,s):
    # Reconstruct the exact two SHA-256 inputs from the downloaded postcard.
    x,y,w,h=s['crop']
    m,n=s['surface']
    rgba=image.convert('RGBA')
    assert digest(rgba.crop((x,y,x+w,y+h)).tobytes())==s['inside']
    other=bytearray(rgba.crop((0,0,m,n)).tobytes())
    for i in range(y,y+h):
        other[4*(m*i+x):4*(m*i+x+w)]=bytes(4*w)
    assert digest(other)==s['outside']


def files(row):
    return [r for r in row['samples'] if 'file' in r]+([row['card']] if 'card' in row else [])


def seal(work):
    ROOT.mkdir(exist_ok=True,parents=True)
    builds,photos={},{}
    for tag in ('before','after'):
        source=work/f'story-{tag}'
        builds[tag]=story.read(source/'records.json')
        for row in rows(builds[tag]):
            for r in files(row):
                name=r['file']
                data=(source/name).read_bytes()
                assert digest(data)==r['sha256']
                if name.endswith('.jpg'):
                    photos.setdefault(name,{})[tag]=r['sha256']
                (ROOT/f'{tag}-{name}').write_bytes(data)
    style=story.read(work/'style.json')
    checks=[story.read(work/f'controls-{w}.json') for w in (1120,320)]
    matches=compare(builds['before'],builds['after'],style,checks)
    story.write(ROOT/'report.json',dict(matches=matches,photos=photos,builds=builds,style=style,immediate=checks))


def verify():
    d=story.read(ROOT/'report.json')
    assert len(d['photos'])==7
    for tag in ('before','after'):
        for row in rows(d['builds'][tag]):
            for r in files(row):
                name=r['file']
                path=ROOT/f'{tag}-{name}'
                assert digest(path.read_bytes())==r['sha256']
                with Image.open(path) as im:
                    if name.endswith('.jpg'):
                        assert im.size==tuple(row['size']) and im.format=='JPEG'
                        assert d['photos'][name][tag]==r['sha256']
                        im.verify()
                    else:
                        assert im.format=='PNG'
                        card_pixels(im,row['samples'][0]['sample'])
    assert compare(d['builds']['before'],d['builds']['after'],d['style'],d['immediate'])==d['matches']
    print('Verified 5 paired Send stops, 7 photo pairs, 4 postcard PNGs, 8 immediate turn tests and 50 matching movement steps.')


def live(url,folder):
    current=record(url,Path(folder))
    d=story.read(ROOT/'report.json')
    matches=compare(d['builds']['before'],current,d['style'],d['immediate'])
    assert matches==d['matches']
    for a,b in zip(rows(d['builds']['after']),rows(current),strict=True):
        assert [r['sample'] for r in a['samples']]==[r['sample'] for r in b['samples']]
    return dict(revision=current[0]['revision'],matches=matches,photos=len(d['photos']),
                sizes=[r['size'] for r in matches],sameAsPreview=True,browserErrors=[])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('before','after','controls','seal','verify','live'))
    parser.add_argument('folder',type=Path,nargs='?',default=Path('.local-check/ripcord-send'))
    parser.add_argument('--url')
    parser.add_argument('--original',default='http://127.0.0.1:5081')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action in ('before','after'):
        record(args.url or (args.original if args.action=='before' else 'http://127.0.0.1:7274'),
               args.folder/('story-'+args.action))
    elif args.action=='controls':
        supplemental(args.original,args.url or 'http://127.0.0.1:7274',args.folder)
    elif args.action=='live':
        print(live(args.url or 'http://127.0.0.1:5081',args.folder/'live'))
    else:
        if args.action=='seal':
            seal(args.folder)
        verify()
