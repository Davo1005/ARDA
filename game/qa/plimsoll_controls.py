"""Check the first combined turn at Send and direct, inset-aware taps on the skiff."""
from argparse import ArgumentParser
import gzip
import json
import math
from pathlib import Path
from PIL import Image
import ripcord_send as lens
from hemline_tour import read,write,pose
from hemline_bearing import digest,DEFAULT,TRIAL

ROOT=lens.ROOT.parent.parent/'plimsoll/controls'
LAND=((740,360),(844,390),(915,412))
CINDER='cinder-library'
PORT='saffron-tideworks'
INPUT=lens.OBSERVER.replace("key(code,'keydown');","for(const k of code)key(k,'keydown');").replace(
    "key(tape.code,'keyup');","for(const k of tape.code)key(k,'keyup');")
CASES=[(a,d) for a in ('KeyW','KeyS') for d in ('ArrowLeft','ArrowRight',None)]


def settle(page):
    page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')


def setup(browser,url,world,size,touch,observer,software=False):
    from playwright.sync_api import expect
    page=browser.new_page(viewport=dict(zip(('width','height'),size)),is_mobile=touch,has_touch=touch,
                          reduced_motion='reduce')
    page.set_default_timeout(12000)
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    if software:
        page.add_init_script("""const get=HTMLCanvasElement.prototype.getContext;
          HTMLCanvasElement.prototype.getContext=function(k,...args){
            return k.includes("webgl") ? null : get.call(this,k,...args);
          }""")
    page.goto(url.rstrip('/')+'/?world='+world,wait_until='domcontentloaded')
    def press(name,label=None):
        button=page.locator('#'+name)
        if label:
            expect(button).to_have_text(label)
        button.tap() if touch else button.press('Enter')
        settle(page)
    press('arda-intro-skip')
    page.evaluate(observer)
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key',world,timeout=20000)
    press('inspect-lobby')
    page.wait_for_function("w=>window.arena?.world===w&&window.visit?.zoom===false",arg=world)
    return page,press,errors


def photo(page,folder,name):
    return dict(file=name,sha256=digest(page.screenshot(path=folder/name,quality=94)))


def cinder(browser,url,folder):
    from place_postcard_check import install_postcard_observer,download
    page,press,errors=setup(browser,url,CINDER,(1120,790),False,INPUT)
    install_postcard_observer(page)
    def view():
        return page.evaluate('visit')
    origin=view()
    revision=page.evaluate('arena.mapRevision')
    for label in ('Find book five','Shelf','Four','Ring','Signal','Window','Send'):
        press('inspect-story',label)
    def revisit():
        press('inspect-story-other','Book')
        press('inspect-story','Send')
    def journal():
        initial=view()
        press('journal-toggle')
        page.locator('#journal-filter').select_option('landmarks')
        page.locator('button[data-landmark="kiln-arcade"]').click()
        page.wait_for_function("arena.world==='kiln-arcade'")
        press('journal-city-return')
        page.wait_for_function("arena.world==='cinder-library'")
        settle(page)
        return [initial,view()]
    saved=[journal()]
    rows=[]
    for zoom in (True,False):
        if not zoom:
            press('inspect-magnify')
        for walk,turn in CASES:
            revisit()
            row=dict(start=view(),walk=walk,turn=turn)
            page.evaluate('startInput',arg=[[key for key in (walk,turn) if key],10])
            page.wait_for_function('tape.rows.length===10')
            row['frames']=page.evaluate('tape.rows')
            settle(page)
            row['release']=view()
            if zoom and walk=='KeyW' and turn=='ArrowLeft':
                row['photo']=photo(page,folder,'turn.jpg')
            rows.append(row)
    press('inspect-magnify')
    revisit()
    c=page.locator('#inspect-view')
    width=c.evaluate('c=>c.clientWidth')
    box=c.bounding_box()
    x=round(box['x']+box['width']/2)
    y=round(box['y']+box['height']/2)
    page.mouse.move(x,y)
    page.mouse.down()
    page.evaluate("""()=>document.querySelector('#inspect-view').addEventListener(
        'pointermove',()=>startInput([['KeyS'],3]),{capture:true,once:true})""")
    page.mouse.move(x-48,y)
    page.mouse.up()
    page.wait_for_function('tape.rows.length===3')
    settle(page)
    pointer=dict(width=width,delta=-48,frames=page.evaluate('tape.rows'),release=view(),
                 captured=c.evaluate("e=>e.hasAttribute('data-dragging')"))
    saved.append(journal())
    press('inspect-heading')
    north=view()
    revisit()
    press('inspect-magnify')
    card=download(page,CINDER,'Binders’ stamp',folder/'card.png',
            trigger=lambda:page.evaluate("""()=>{
                document.querySelector('#inspect-magnify').click();
                document.querySelector('#inspect-postcard').click();
            }"""))
    press('inspect-frontline','Return to start')
    returned=view()
    press('inspect-close')
    page.close()
    assert not errors,errors
    return dict(revision=revision,origin=origin,returned=returned,saved=saved,pointer=pointer,
                north=north,card=card,rows=rows,errors=errors)


def capture(url,folder,mode):
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        if mode in ('all','cinder'):
            result=cinder(browser,url,folder)
            write(folder/'cinder.json',result)
            print('Cinder turn',result['rows'][0]['frames'][0],flush=True)
        if mode in ('all','port'):
            result=port(browser,url,folder)
            write(folder/'port.json',result)


SITES="""()=>{
  const canvas=document.querySelector('#inspect-view'),r=canvas.getBoundingClientRect(),
      panel=document.querySelector('#inspect-panel'),c=visit,f=Math.min(r.width*.77,r.height*1.25)*(c.zoom?2:1),
      sites=phase.stage==='answer'?viewer.scene.skiffLamp:viewer.scene.skiffSites;
  const centres=sites.map(([x,y,z])=>{
      const scale=f/(z-c.z),sx=r.x+r.width/2+(x-c.x)*scale,sy=r.y+r.height/2+(1.33-y)*scale;
      return {x:sx,y:sy,radius:Math.max(22,.16*scale),hit:document.elementFromPoint(sx,sy)===canvas};
  });
  const buttons=[...panel.querySelectorAll('#inspect-story,#inspect-story-other,#inspect-story-third')]
      .filter(e=>e.offsetWidth).map(e=>{const b=e.getBoundingClientRect();return {label:e.innerText,
          edge:Math.min(b.width,b.height),hit:e.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2))}});
  return {stage:phase.stage,zoom:c.zoom,rect:[r.x,r.y,r.width,r.height],centres,buttons,
    renderer:viewer.depot?'webgl':'canvas',overflow:panel.scrollHeight-panel.clientHeight,
    expanded:panel.classList.contains('expanded-view')};
}"""
PORT_OBSERVER="""async()=>{
    const {ArenaView}=await import('/arena.js'),render=ArenaView.prototype.render;
    ArenaView.prototype.render=function(p,...args){
        const frame=render.call(this,p,...args);
        if(this.canvas.id==='inspect-view'){
            window.phase=p.skiff??null;
            window.arena=this.layout;
            window.viewer=this;
            window.visit={x:p.x,y:p.y,z:p.z,yaw:p.yaw,crouch:!!p.crouching,zoom:this.exploreMagnified};
        }
        return frame;
    };
}"""


def port(browser,url,folder,software=False,brief=False):
    page,press,errors=setup(browser,url,PORT,LAND[0],True,PORT_OBSERVER,software)
    cdp=page.context.new_cdp_session(page)
    origin=page.evaluate('visit')
    revision=page.evaluate('arena.mapRevision')
    cases=[]
    def button(name):
        # Tap the centre of the visible button without Playwright scrolling.
        x,y=page.evaluate("""name=>{
          const el=document.getElementById('inspect-'+name),b=el.getBoundingClientRect();
          return [b.x+b.width/2,b.y+b.height/2];
        }""",name)
        page.touchscreen.tap(x,y)
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
    def state():
        return page.evaluate('()=>[phase?.stage,phase?.slot]')
    for size in (LAND[:1] if software or brief else LAND):
        w,h=size
        page.set_viewport_size(dict(width=w,height=h))
        for inset in ([True] if software or brief else [False,True]):
            sides=dict(top=0,bottom=21 if inset else 0,left=44 if inset else 0,right=44 if inset else 0)
            cdp.send('Emulation.setSafeAreaInsetsOverride',dict(insets=sides))
            settle(page)
            for expanded in (False,True):
                for zoom in (False,True):
                    row=dict(size=list(size),insets=sides,zoom=zoom,expanded=expanded,taps=[])
                    def pick(stage,slot,expected):
                        if expanded:button('expand')
                        info=page.evaluate(SITES)
                        assert (info['stage'],info['expanded'],info['zoom'])==(stage,expanded,zoom),info
                        centre=info['centres'][slot]
                        if w==740 and inset and not software and slot in (0,1) and (
                            (not expanded and not zoom and slot==0) or
                            (expanded and zoom and slot==1 and stage=='signal')):
                            info.update(photo(page,folder,f"{stage}-{'expanded' if expanded else 'normal'}.jpg"))
                        # Test the outer radius of the first site and the lone bow lamp.
                        if not expanded and slot==0:
                            x,y=centre['x']-centre['radius']-3,centre['y']
                            page.touchscreen.tap(x,y)
                            settle(page)
                            info['outside']=state()
                        dx=0
                        if not expanded and slot in (0,2) and len(info['centres'])==3:
                            dx=(1 if slot==0 else -1)*min(centre['radius'],
                               abs(centre['x']-info['centres'][1]['x'])/2)
                            dx-=math.copysign(2,dx)
                        # Keep the smallest baseline at the actual drawn centres as well.
                        if w==740 and not software:dx=0
                        page.touchscreen.tap(centre['x']+dx,centre['y'])
                        settle(page)
                        info.update(slot=slot,offset=dx,result=state())
                        assert info['result']==expected,(w,info,expected)
                        row['taps'].append(info)
                        if expanded:button('expand')
                    button('thread')
                    if not zoom:button('magnify')
                    for slot in (0,2):
                        pick('cargo',slot,['wrong',slot])
                        button('story')
                    pick('cargo',1,['loaded',1])
                    button('story')
                    button('story')
                    button('story-third')
                    for slot in (0,2):
                        pick('signal',slot,['missed',slot])
                        button('story')
                    pick('signal',1,['answer',1])
                    pick('answer',0,['home',1])
                    button('frontline')
                    row['returned']=page.evaluate('visit')
                    cases.append(row)
                    print('Port',w,inset,expanded,zoom,len(row['taps']),flush=True)
    press('inspect-close')
    page.close()
    assert not errors,errors
    return dict(origin=origin,revision=revision,errors=errors,cases=cases)


def multitouch(browser,url):
    page,press,errors=setup(browser,url,CINDER,(320,568),True,INPUT)
    cdp=page.context.new_cdp_session(page)
    for label in ('Find book five','Shelf','Four','Ring','Signal','Window','Send'):
        press('inspect-story',label)
    records=[]
    for i,(walk,turn) in enumerate([('ArrowUp','ArrowLeft'),('ArrowDown','ArrowRight')]):
        if i:
            press('inspect-story-other','Book')
            press('inspect-story','Send')
        points=[]
        for key in (walk,turn):
            rect=page.locator(f'#inspect-touch [data-key={key}]').bounding_box()
            points.append(dict(id=len(points)+1,x=rect['x']+rect['width']/2,y=rect['y']+rect['height']/2))
        page.evaluate("""()=>{
          let count=0;
          const area=document.getElementById('inspect-touch');
          function arm(){
            if(++count===2){
              area.removeEventListener('pointerdown',arm,true);
              startInput([[],3]);
            }
          }
          area.addEventListener('pointerdown',arm,true);
          window.tape=null;
        }""")
        cdp.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=points))
        page.wait_for_function("tape?.rows.length===3")
        cdp.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
        page.wait_for_timeout(230)
        release=page.evaluate('visit')
        page.wait_for_timeout(120)
        records.append(dict(walk=walk,turn=turn,frames=page.evaluate('tape.rows'),
                            release=release,settled=page.evaluate('visit')))
    press('inspect-frontline')
    press('inspect-close')
    page.close()
    assert not errors,errors
    return records


def extra(url,folder):
    from playwright.sync_api import sync_playwright
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        touch=multitouch(browser,url)
        write(folder/'touch.json',touch)
        print('Multi-touch',touch[0]['frames'][0],flush=True)
        canvas=port(browser,url,folder,software=True)
        write(folder/'canvas.json',canvas)


def close(a,b):
    assert abs(a-b)<1e-8,(a,b)


def trace(frames,heading,offset,sign,zoom):
    x,z=-10.839,-16.337
    for event in frames:
        heading+=offset
        x+=sign*.1*math.sin(heading)
        z+=sign*.1*math.cos(heading)
        for key in ('physical','visit'):
            p=event[key]
            close(p['x'],x)
            close(p['z'],z)
            close(p['yaw'],heading)
            assert p['y']==0
        assert event['visit']['zoom']==zoom and not event['visit']['crouch']


def check_movement(d,fixed):
    assert not d['errors'] and pose(d['origin'])==pose(d['returned'])
    for a,b in d['saved']:
        assert pose(a)==pose(b)
    assert len(d['saved'])==2 and d['saved'][0][0]==d['rows'][0]['start']
    assert d['north']['yaw']==0
    assert d['card']['exactFrame'] and d['card']['caption']=='Binders’ stamp'
    assert d['card']['pose']==[-10.839,0,-16.337,TRIAL]
    assert digest((lens.ROOT/'after-card-1120.png').read_bytes())==d['card']['sha256']
    tests=[(zoom,walk,turn) for zoom in (True,False) for walk,turn in CASES]
    for row,(zoom,walk,turn) in zip(d['rows'],tests,strict=True):
        assert row['walk']==walk and row['turn']==turn
        lens.check_pose(row['start'],zoom,True)
        direction={'ArrowLeft':-1,'ArrowRight':1,None:0}[turn]
        start=TRIAL if fixed and zoom and turn else DEFAULT
        assert len(row['frames'])==10
        trace(row['frames'],start,direction*2.3/60,1 if walk=='KeyW' else -1,zoom)
        assert pose(row['frames'][-1]['visit'])==pose(row['release'])
    p=d['pointer']
    assert not p['captured'] and len(p['frames'])==3
    angle=(TRIAL if fixed else DEFAULT)+math.pi*p['delta']/p['width']/2
    trace(p['frames'],angle,0,-1,True)
    assert pose(p['release'])==pose(p['frames'][-1]['visit'])==pose(d['saved'][1][0])


def check_two_touch(controls,motion):
    for r,i in zip(controls,(0,4),strict=True):
        assert (r['walk'],r['turn'])==(('ArrowUp','ArrowLeft') if not i else ('ArrowDown','ArrowRight'))
        assert r['frames']==motion['rows'][i]['frames'][:3]
        assert pose(r['release'])==pose(r['settled'])


BUTTONS={'cargo':['Left','Middle','Right'],'signal':['One','Two','Three'],'answer':['Go dark','Sail']}
SEQUENCE=[('cargo',0,'wrong'),('cargo',2,'wrong'),('cargo',1,'loaded'),('signal',0,'missed'),
          ('signal',2,'missed'),('signal',1,'answer'),('answer',0,'home')]


def sites(data,software=False,brief=False):
    assert not data['errors']
    widths=[]
    edge=[]
    offsets=0
    rejected=0
    cases=data['cases']
    expected=[(list(size),inset,expanded,zoom) for size in (LAND[:1] if software or brief else LAND)
        for inset in ([True] if software or brief else [False,True]) for expanded in (False,True) for zoom in (False,True)]
    for row,(size,inset,expanded,zoom) in zip(cases,expected,strict=True):
        assert row['size']==size and row['zoom']==zoom and row['expanded']==expanded
        assert row['insets']==dict(top=0,left=44*inset,right=44*inset,bottom=21*inset)
        assert pose(row['returned'])==pose(data['origin'])
        for r,(stage,slot,result) in zip(row['taps'],SEQUENCE,strict=True):
            assert r['stage']==stage and r['slot']==slot and r['result']==[result,1 if stage=='answer' else slot]
            assert r['renderer']==('canvas' if software else 'webgl')
            assert r['zoom']==zoom and r['expanded']==expanded and not r['overflow']
            assert [q['label'] for q in r['buttons']]==([] if expanded else BUTTONS[stage])
            for q in r['buttons']:
                assert q['hit'] and q['edge']>=44
                edge.append(q['edge'])
            left,top,w,h=r['rect']
            focal=min(.77*w,1.25*h)*(2 if zoom else 1)
            lamp=stage=='answer'
            scale=focal/(2.434 if lamp else 2.44)
            radius=max(22,.16*scale)
            for centre,dx in zip(r['centres'],(.358,) if lamp else (-.48,0,.48),strict=True):
                assert centre['hit']
                close(centre['x'],left+w/2+dx*scale)
                close(centre['y'],top+h/2+(-.037 if lamp else .234)*scale)
                close(centre['radius'],radius)
                assert centre['y']-radius>=top and centre['y']+radius<=top+h
            step=.48*scale
            if slot==0:
                # Equal-radius discs are divided at the nearest-centre bisector.
                span=2*radius if lamp else min(2*radius,step)
                widths.append(dict(size=size,inset=inset,expanded=expanded,zoom=zoom,stage=stage,
                    width=round(span,3),height=round(2*radius,3),canvas=round(h,3)))
                if not expanded:
                    assert r['outside']==[stage,1 if lamp else None]
                    rejected+=1
            if r['offset']:
                assert not expanded and slot in (0,2) and not lamp
                close(abs(r['offset'])+2,min(radius,step/2))
                offsets+=1
    return dict(cases=len(cases),picks=len(cases)*7,nearEdges=offsets,misses=rejected,
                minButton=min(edge),minWidth=min(x['width'] for x in widths),widths=widths)


def actions(cases):
    # A touch highlight can briefly differ between fresh photographs.
    return [[{k:v for k,v in tap.items() if k not in ('file','sha256')} for tap in row['taps']]
            for row in cases]


def compare(before,after):
    base,release=before['cinder'],after['cinder']
    assert base['revision']==release['revision']
    for data,fixed in ((before,False),(after,True)):
        check_movement(data['cinder'],fixed)
        check_two_touch(data['touch'],data['cinder'])
    changed=[]
    for i,(a,b) in enumerate(zip(base['rows'],release['rows'],strict=True)):
        if a['frames']!=b['frames']:
            changed.append(i)
    assert changed==[0,1,3,4]
    def movement(d):
        first=d['rows'][0]['frames'][0]['visit']
        return dict(first=first,yawDelta=round(math.degrees(first['yaw']-TRIAL),5),
                    dragRelease=d['pointer']['release']['yaw'])
    controls=dict(pairs=12,changed=changed,unchanged=8,frames=120,firstTurn=movement(base),
                  corrected=movement(release),savedReturns=2,instantCard=True,twoTouch=2)
    for key in ('port','canvas'):
        assert before[key]['revision']==after[key]['revision'] and before[key]['origin']==after[key]['origin']
        assert actions(before[key]['cases'])==actions(after[key]['cases'])
        sites(before[key],key=='canvas')
    return dict(cinder=controls,skiff=sites(after['port']),software=sites(after['canvas'],True),
                revisions={CINDER:release['revision'],PORT:after['port']['revision']})


def gallery(data):
    frames=[data['cinder']['rows'][0]['photo']]
    frames.extend(t for row in data['port']['cases'] for t in row['taps'] if 'file' in t)
    assert len(frames)==5
    return {f['file']:f['sha256'] for f in frames}


def seal(folder):
    ROOT.mkdir(parents=True,exist_ok=True)
    pairs={}
    photos={}
    for tag in ('before','after'):
        source=folder/tag
        pairs[tag]=record={key:read(source/f'{key}.json') for key in ('cinder','port','canvas','touch')}
        for file,sha in gallery(record).items():
            data=(source/file).read_bytes()
            assert digest(data)==sha
            photos.setdefault(file,{})[tag]=sha
            (ROOT/(tag+'-'+file)).write_bytes(data)
    summary=compare(pairs['before'],pairs['after'])
    packed=gzip.compress(json.dumps(pairs,separators=(',',':'),ensure_ascii=False).encode(),mtime=0)
    (ROOT/'samples.json.gz').write_bytes(packed)
    write(ROOT/'report.json',dict(summary,photos=photos,samples=digest(packed)))


def archive():
    data=read(ROOT/'report.json')
    packed=(ROOT/'samples.json.gz').read_bytes()
    assert data['samples']==digest(packed)
    return data,json.loads(gzip.decompress(packed))


def verify():
    data,pairs=archive()
    assert len(data['photos'])==5
    for tag in ('before','after'):
        for file,sha in gallery(pairs[tag]).items():
            path=ROOT/(tag+'-'+file)
            assert digest(path.read_bytes())==sha==data['photos'][file][tag]
            with Image.open(path) as im:
                assert im.size==((1120,790) if file=='turn.jpg' else LAND[0])
                im.verify()
    summary=compare(pairs['before'],pairs['after'])
    assert data==dict(summary,photos=data['photos'],samples=data['samples'])
    print('Verified 12 Cinder movement pairs, pointer release, two-touch turns, two saved views and five photo pairs.')
    print('Skiff per build:',summary['skiff']['picks'],'WebGL taps and',summary['software']['picks'],'Canvas taps.')


def live(url,folder):
    from playwright.sync_api import sync_playwright
    data,pairs=archive()
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        movement=cinder(browser,url,folder)
        direct=port(browser,url,folder,brief=True)
    check_movement(movement,True)
    stats=sites(direct,brief=True)
    previous=pairs['after']
    assert [r['frames'] for r in movement['rows']]==[r['frames'] for r in previous['cinder']['rows']]
    assert actions(direct['cases'])==actions(previous['port']['cases'][4:8])
    assert movement['revision']==data['revisions'][CINDER] and direct['revision']==data['revisions'][PORT]
    return dict(revisions=data['revisions'],movement=len(movement['rows']),turn=movement['rows'][0]['frames'][0]['visit'],
                skiffPicks=stats['picks'],sameAsPreview=True,browserErrors=[])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','extra','seal','verify','live'))
    parser.add_argument('folder',type=Path,nargs='?',default=Path('.local-check/plimsoll-controls'))
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='capture':
        capture(args.url,args.folder,'all')
        extra(args.url,args.folder)
    elif args.action=='extra':
        extra(args.url,args.folder)
    elif args.action=='live':
        print(live(args.url,args.folder/'live'))
    else:
        if args.action=='seal':
            seal(args.folder)
        verify()
