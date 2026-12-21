"""Imprint, the hand press. Compare projected and physical touch locations."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
import math
from pathlib import Path
from PIL import Image
from giltbarb_ink import CASES, OFFSETS

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/presswell/ink'
SCRATCH=Path('.local-check/presswell-ink')
VARIANTS=('before','after')
MEASURE="""()=>{
 const panel=document.querySelector('#inspect-panel'),canvas=document.querySelector('#inspect-view');
 const rect=e=>e.getBoundingClientRect(),box=e=>{const r=rect(e);return [r.x,r.y,r.width,r.height];};
 const [x,y,w,h]=box(canvas),f=Math.min(.77*w,1.25*h)*(visit.zoom?2:1);
 const wells=[-1,0,1].map(k=>[x+w*.5+k*.516*f/3.03,y+h*.5+.324*f/3.03]);
 const handle=[x+w*.5+.678*f/2.94,y+h*.5-.228*f/2.94];
 const hits=([u,v])=>[[0,0],[21,0],[-21,0],[0,21],[0,-21]].map(([a,b])=>document.elementFromPoint(u+a,v+b)===canvas);
 const btn=[...panel.querySelectorAll('button,select')].filter(e=>e.getClientRects().length);
 const overlap=[],bad=[],name=e=>e.id||e.dataset.key||e.innerText;
 let min=Infinity;
 for(const [i,e]of btn.entries()){
    const a=rect(e);
    min=Math.min(min,a.width,a.height);
    if(!e.contains(document.elementFromPoint(a.x+a.width/2,a.y+a.height/2)))bad.push(name(e));
    for (const el of btn.slice(i+1)){
       const b=rect(el);
       if(a.right>b.left && b.right>a.left && a.bottom>b.top && b.bottom>a.top)overlap.push([name(e),name(el)]);
    }
 }
 return {stage:printState.stage,zoom:visit.zoom?2:1,expanded:panel.classList.contains('expanded-view'),
  width:innerWidth,height:innerHeight,canvas:box(canvas),frame:box(canvas.parentElement),wells,handle,
  pitch:f*.516/3.03,hits:[...wells,handle].map(hits),min,bad,overlap,
  scroll:[panel.scrollWidth-panel.clientWidth,panel.scrollHeight-panel.clientHeight],offset:panel.scrollTop,
  marker:panel.hasAttribute('data-imprint'),visit};
}"""


def opening(browser,url,size,patch=None,reduce=True):
    from platform_tour_check import OBSERVE
    from playwright.sync_api import expect
    from world_scenic_check import observe
    w,h=size
    page=browser.new_page(viewport=dict(width=w,height=h),has_touch=True,is_mobile=True,
                          reduced_motion='reduce'if reduce else'no-preference')
    page.set_default_timeout(8000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    if patch:patch(page)
    page.goto(url.rstrip('/')+'/?world=melbourne',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').tap()
    observe(page)
    page.evaluate(OBSERVE.replace('window.arena =','window.printState=p.imprint??null;window.arena ='))
    def tap(key,label=None):
        el=page.locator('#inspect-'+key)
        if label:expect(el).to_have_text(label)
        el.tap()
    tap('lobby')
    page.wait_for_function("window.visit && window.arena?.world==='melbourne'")
    return page,tap,errors


def wait(p,stage):
    p.wait_for_function('s=>window.printState?.stage===s',arg=stage)


def press(p,tap,face):
    tap('story','Find the bird')
    choice='story' if face=='South' else 'story-other'
    tap(choice,face+' face')
    tap(choice,'Left sheet' if face=='South' else 'Right sheet')
    tap('story','See mark')
    tap('story-other','Three')
    tap('story','On air')
    tap('story-third','Hand press')
    wait(p,'choose')


def shot(p,folder,name):
    path=folder/name
    return dict(file=name,sha256=sha256(p.screenshot(path=path,quality=92)).hexdigest())


def measure(p):
    p.locator('#inspect-view').scroll_into_view_if_needed()
    return p.evaluate(MEASURE)


def zoom_to(p,tap,value):
    if p.evaluate('visit.zoom')!=value:
        tap('magnify')
        p.wait_for_function('zoom=>visit.zoom===zoom',arg=value)


def restore(p,tap,start):
    tap('frontline','Return to start')
    p.wait_for_function('p=>!window.printState && Object.keys(p).every(k=>visit[k]===p[k])',arg=start)
    assert not p.locator('#inspect-panel[data-imprint]').count()
    return p.evaluate('visit')


def ink_trial(p,tap,folder,stage,w,face,expanded,zoom):
    data=dict(face=face,expanded=expanded,zoom=int(zoom)+1,taps=[],photos=[])
    prefix=f"{stage}-{w}-{'full'if expanded else'tray'}-{int(zoom)+1}"
    def capture(name):
        data['photos'].append(shot(p,folder,prefix+name+'.jpg'))
    def toggle():
        if expanded:tap('expand')
    toggle()
    zoom_to(p,tap,zoom)
    for turn,(slot,dx) in enumerate([(1,x)for x in OFFSETS]+[(0,-21),(2,21)]):
        wait(p,'choose')
        view=measure(p)
        assert view['expanded']==expanded and view['zoom']==int(zoom)+1
        if face=='South'and turn==0:capture('')
        x,y=view['wells'][slot]
        assert view['hits'][slot][{0:0,21:1,-21:2}[dx]]
        p.touchscreen.tap(x+dx,y)
        p.wait_for_function("['mint','red','ready'].includes(printState?.stage)")
        ink=p.evaluate('printState.stage')
        item=dict(view=view,slot=slot,dx=dx,ink=ink)
        if face=='South'and turn==1 and not expanded and not zoom:capture('-red')
        if slot==2:
            assert ink=='ready'
            handle=measure(p)
            if face=='South'and w in (320,568) and zoom and not expanded:capture('-handle')
            reach=handle['hits'][3]
            shift=21 if reach[1] else 0
            if reach[0]:
                u,v=handle['handle']
                p.touchscreen.tap(u+shift,v)
                wait(p,'proof')
                item.update(handle=handle,pull=shift)
                if face=='South'and w in (320,568) and zoom and not expanded:capture('-proof')
            else:item.update(handle=handle,pull=None)
        toggle()
        if ink=='ready':
            if item.get('pull') is None:
                tap('story','Pull')
                wait(p,'proof')
            tap('story-other','Ink')
        else:tap('story','Retry')
        data['taps'].append(item)
        if turn!=4:toggle()
    wait(p,'choose')
    return data


def write(path,data):
    path.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())


def digests(url):
    from urllib.request import urlopen
    return {k:sha256(urlopen(url.rstrip('/')+'/'+k).read()).hexdigest() for k in
            ('client.js','yard.css','frontline-tour.js','assets/worlds/melbourne/imprint.js')}


def record(url,folder,stage,sizes=CASES):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    files=digests(url)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for size in sizes:
            path=folder/f'{size[0]}.json'
            if path.exists():
                assert json.loads(path.read_bytes())['files']==files
                continue
            p,tap,errors=opening(browser,url,size)
            origin=p.evaluate('visit')
            row=dict(size=list(size),origin=origin,revision=p.evaluate('arena.mapRevision'),
                     files=files,trials=[],returns=[],errors=errors)
            for face in ('South','North'):
                press(p,tap,face)
                for expanded in (False,True):
                    for zoom in (False,True):
                        data=ink_trial(p,tap,folder,stage,size[0],face,expanded,zoom)
                        row['trials'].append(data)
                row['returns'].append(restore(p,tap,origin))
            tap('close')
            p.close()
            assert not errors,errors
            write(path,row)
            print(stage,size,'ok',flush=True)


def direct(p,tap):
    """Use the labelled controls to reach the handle independently."""
    tap('story','Mint')
    wait(p,'mint')
    tap('story','Retry')
    tap('story-other','Red')
    wait(p,'red')
    tap('story','Retry')
    tap('story-third','Gold')
    wait(p,'ready')


def live(url,folder):
    """Replay the press, the rolling cycle, the card and the original camera."""
    from playwright.sync_api import sync_playwright
    from place_postcard_check import download
    from platform_tour_check import WALK
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        p,tap,errors=opening(browser,url,(568,320),reduce=False)
        start=p.evaluate('visit')
        revision=p.evaluate('arena.mapRevision')
        press(p,tap,'South')
        walk=p.evaluate(WALK)
        assert walk['clearance']>.45 and walk['metres']>.25
        zoom_to(p,tap,False)
        view=measure(p)
        assert view['marker'] and view['pitch']>=44
        x,y=view['wells'][1]
        p.touchscreen.tap(x+21,y)
        wait(p,'red')
        tap('story','Retry')
        wait(p,'choose')
        direct(p,tap)
        zoom_to(p,tap,True)
        handle=measure(p)
        assert all(handle['hits'][3])
        x,y=handle['handle']
        p.touchscreen.tap(x+21,y)
        wait(p,'print')
        p.wait_for_function('printState.elapsed>=400')
        mid=p.evaluate('printState')
        assert mid['stage']=='print' and not mid['still']
        rolling=shot(p,folder,'ink-rolling.jpg')
        wait(p,'proof')
        proof=shot(p,folder,'ink-proof.jpg')
        card=download(p,'melbourne','Sunbird print',folder/'ink-card.png')
        assert start==restore(p,tap,start)
        tap('close')
        p.close()
        assert not errors,errors
        result=dict(revision=revision,frame=view['frame'][2:],pitch=round(view['pitch'],3),tap='red',
                    handle='print',proof=card['caption'],postcard=card['exactFrame'],restored=True)
        write(folder/'ink.json',dict(summary=result,view=view,handle=handle,rolling=rolling,
                                       proof=proof,walk=walk,mid=mid,card=card,files=digests(url)))
        return result


EXTRA=((512,320,47,20),(568,320,44,0),(720,360,44,0),(320,568,0,0))


def extra(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    out=[]
    def canvas(p):
        p.add_init_script("""const get=HTMLCanvasElement.prototype.getContext;
            HTMLCanvasElement.prototype.getContext=function(k,...args){
                return k.includes("webgl") ? null : get.call(this,k,...args);
            }""")
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        p,tap,errors=opening(browser,url,CASES[0],canvas)
        start=p.evaluate('visit')
        press(p,tap,'North')
        assert p.evaluate('scenicFrame.software')
        session=p.context.new_cdp_session(p)
        for w,h,side,top in EXTRA:
            p.set_viewport_size(dict(width=w,height=h))
            session.send('Emulation.setSafeAreaInsetsOverride',dict(insets=dict(
                top=top,left=side,right=side,bottom=21 if side else 0)))
            for expanded in (False,True):
                if expanded:tap('expand')
                for zoom in (False,True):
                    zoom_to(p,tap,zoom)
                    view=measure(p)
                    assert view['expanded']==expanded and view['pitch']>=44
                    x,y=view['wells'][0]
                    p.touchscreen.tap(x-21,y)
                    wait(p,'mint')
                    if expanded:tap('expand')
                    tap('story','Retry')
                    wait(p,'choose')
                    if expanded:tap('expand')
                    out.append(view)
                if expanded:tap('expand')
        p.keyboard.press('Digit3')
        wait(p,'ready')
        p.keyboard.press('Digit1')
        wait(p,'proof')
        tap('story-third','On air')
        p.wait_for_function('!window.printState')
        assert not p.locator('#inspect-panel[data-imprint]').count()
        assert restore(p,tap,start)==start
        tap('close')
        p.close()
        assert not errors,errors
        write(folder/'canvas.json',dict(views=out,software=True,errors=errors,files=digests(url)))


def projected(v,stage,zoom,expanded,after):
    assert (v['stage'],v['zoom'],v['expanded'],v['marker'])==(stage,zoom,expanded,after)
    assert v['visit']==dict(x=4.35,y=0,z=12.25,yaw=-math.pi/2,crouch=False,zoom=zoom==2)
    x,y,w,h=v['canvas']
    focal=min(.77*w,1.25*h)*zoom
    pitch=.516*focal/3.03
    assert math.isclose(v['pitch'],pitch)
    sites=[(x+w/2+i*pitch,y+h/2+.324*focal/3.03)for i in (-1,0,1)]
    sites.append((x+w/2+.678*focal/2.94,y+h/2-.228*focal/2.94))
    for (u,r),point in zip(sites,v['wells']+[v['handle']],strict=True):
        assert math.isclose(u,point[0])and math.isclose(r,point[1])
        if after:
            l,t,a,b=v['frame']
            assert min(u-l,r-t,l+a-u,t+b-r)>=22
    if after:
        assert pitch>=44 and v['min']>=44
        assert not v['bad']and not v['overlap']and v['scroll']==[0,0] and not v['offset']
        assert v['hits']==[[True]*5]*4
    return pitch


def report(blob):
    data=json.loads(gzip.decompress(blob))
    rev={k:data[k][0]['revision'] for k in VARIANTS}
    files={k:data[k][0]['files'] for k in VARIANTS}
    for name in files['before']:
        assert (files['before'][name]==files['after'][name])==(name not in ('yard.css','client.js'))
    photos,metrics,counts={},{},{}
    for stage in VARIANTS:
        total=counts[stage]=dict(attempts=0,red=0,outer=0,handles=0,returns=0)
        metrics[stage]={}
        after=stage=='after'
        for row,(w,h)in zip(data[stage],CASES,strict=True):
            assert row['size']==[w,h] and not row['errors']and row['revision']==rev[stage]
            assert row['files']==files[stage] and row['returns']==[row['origin']]*2
            total['returns']+=2
            table=metrics[stage][str(w)]={}
            groups=((face,full,z)for face in ('South','North')for full in (False,True)for z in (1,2))
            for q,(face,full,z)in zip(row['trials'],groups,strict=True):
                assert (q['face'],q['expanded'],q['zoom'])==(face,full,z)
                key=('full-'if full else'tray-')+str(z)
                for item in q['photos']:
                    assert item['file'].startswith(f'{stage}-{w}-{key}') and face=='South'
                    photos[item['file']]=item['sha256']
                for t,(slot,dx)in zip(q['taps'],[(1,x)for x in OFFSETS]+[(0,-21),(2,21)],strict=True):
                    v=t['view']
                    assert (t['slot'],t['dx'],v['width'],v['height'])==(slot,dx,w,h)
                    pitch=projected(v,'choose',z,full,after)
                    result=min(range(3),key=lambda i:abs((i-slot)*pitch-dx))
                    assert t['ink']==('mint','red','ready')[result]
                    assert v['hits'][slot][{0:0,21:1,-21:2}[dx]]
                    if slot==1:
                        total['attempts']+=1
                        total['red']+=result==1
                        sample=table.setdefault(key,dict(frame=v['frame'][2:],canvas=v['canvas'][2:],
                            pitch=round(pitch,3),red=0,attempts=0,overflow=v['scroll'][1]))
                        assert sample['pitch']==round(pitch,3)
                        sample['attempts']+=1
                        sample['red']+=result==1
                    else:
                        assert result==slot
                        total['outer']+=1
                    if slot==2:
                        projected(t['handle'],'ready',z,full,after)
                        assert t['pull']==21 and t['handle']['hits'][3][1]
                        total['handles']+=1
        assert total==dict(attempts=96,red=96 if after else 72,outer=64,handles=32,returns=8)
    canvas=data['canvas']
    assert canvas['files']==files['after']and canvas['software']and not canvas['errors']
    checks=((size,expanded,z)for size in EXTRA for expanded in (False,True)for z in (1,2))
    for v,((w,h,side,top),expanded,z)in zip(canvas['views'],checks,strict=True):
        assert (v['width'],v['height'])==(w,h)
        x,y,a,b=v['frame']
        assert min(x,w-x-a)>=side and y>=top
        projected(v,'choose',z,expanded,True)
    run=data['live']
    assert run['files']==files['after']and run['summary']['revision']==rev['after']
    projected(run['view'],'choose',1,False,True)
    projected(run['handle'],'ready',2,False,True)
    assert run['mid']['stage']=='print' and not run['mid']['still']and run['mid']['elapsed']>=400
    assert run['card']['exactFrame']and run['card']['caption']=='Sunbird print'
    assert run['walk']['metres']>.25 and run['summary']['restored']
    assert len(photos)==48
    motion={run[k]['file']:run[k]['sha256']for k in ('rolling','proof','card')}
    return dict(revision=rev['after'],revisions=rev,files=files,counts=counts,metrics=metrics,photos=photos,
                motion=motion,canvas=len(canvas['views']),samples=sha256(blob).hexdigest())


def read(path):
    return json.loads(path.read_bytes())


def seal(folder):
    data={stage:[read(folder/stage/f'{w}.json')for w,h in CASES]for stage in VARIANTS}
    data['canvas']=read(folder/'after/canvas.json')
    data['live']=read(folder/'after/live/ink.json')
    blob=gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0)
    result=report(blob)
    ROOT.mkdir(exist_ok=True,parents=True)
    for k in ('photos','motion'):
        for name,digest in result[k].items():
            source=folder/name.split('-')[0] if k=='photos'else folder/'after/live'
            pic=(source/name).read_bytes()
            assert sha256(pic).hexdigest()==digest
            (ROOT/name).write_bytes(pic)
    (ROOT/'samples.json.gz').write_bytes(blob)
    write(ROOT/'report.json',result)


def verify():
    result=report((ROOT/'samples.json.gz').read_bytes())
    assert result==read(ROOT/'report.json')
    for name,digest in (result['photos']|result['motion']).items():
        assert sha256((ROOT/name).read_bytes()).hexdigest()==digest
        with Image.open(ROOT/name)as pic:
            if name in result['photos']:
                w=int(name.split('-')[1])
                assert pic.size==(w,dict(CASES)[w])
            pic.verify()
    print(result['counts'])


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('action',choices=['before','after','live','seal','verify'])
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    args=parser.parse_args()
    path=args.folder/args.action
    if args.action in VARIANTS:
        record(args.url,path,args.action)
        if args.action=='after':
            extra(args.url,path)
            live(args.url,path/'live')
    elif args.action=='live':
        print(live(args.url,path))
    else:
        if args.action=='seal':seal(args.folder)
        verify()
