"""Follow the public Resonance call and compare both ends of its radio walk."""
from argparse import ArgumentParser
import json
import math
from pathlib import Path
from shutil import copyfile
from PIL import Image, ImageChops

from waystitch_story import DETAIL, MODES, STAGES, TourBrowser, TourPage, digest, motion, read, write

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/pinroll/story'
SCRATCH=Path('.local-check/pinroll-story')
WORLD='rio-de-janeiro'
WIDTHS=(1120,320)
GALLERY=('crew','wide','lane','bank','machine','strip','pin2','miss2','pin5','sent')
RADIO=('crew','wide')


class DownbeatPage(TourPage):
    """Keep the original driver, including both saved poses, and record 1× too."""
    def wait_for_function(self,expr,*args,**kwargs):
        result=super().wait_for_function(expr,*args,**kwargs)
        if '!visit.zoom && visit.y === 0'in expr and 'wide'not in self.walks:
            self.wide=self.page.evaluate(DETAIL)
            width=self.page.viewport_size['width']
            self.screenshot(path=self.folder/f'downbeat-{width}-wide.jpg',quality=92)
        return result

    def screenshot(self,*,path,quality):
        from place_postcard_check import download
        from platform_tour_check import WALK
        _,width,step=path.stem.split('-')
        pic=self.page.screenshot(path=path,quality=quality)
        self.photos[path.name]=digest(path)
        self.walks[step]=self.page.evaluate(WALK)
        if (step in RADIO and (self.mode=='webgl'or width=='320'))or (
                step=='sent'and self.mode=='webgl'and width=='320'):
            name='Speaker bank'if step=='sent'else'Five beats'
            card=self.folder/f'{self.mode}-{step}-{width}.png'
            info=download(self.page,WORLD,name,card)
            self.cards.append(dict(info,step=step))
        return pic


class DownbeatBrowser(TourBrowser):
    def new_page(self,**options):
        self.view=DownbeatPage(self.browser.new_page(**options),self.mode,self.folder)
        return self.view


def run(browser,url,folder,mode,touch):
    from downbeat_tour_check import check
    folder.mkdir(exist_ok=True,parents=True)
    recorder=DownbeatBrowser(browser,mode,folder)
    row=check(recorder,url,folder,touch)
    page=recorder.view
    poses=page.poses
    origins=[poses[0]['pose'],poses[3]['pose']]
    for entry,screen in zip(row['visits'],poses[1:3]+poses[4:],strict=True):
        assert entry['camera']==screen.pop('pose')and entry['text']==screen.pop('clue')
        entry['screen']=screen
    row.update(mode=mode,origins=origins,revision=poses[0]['revision'],restored=page.returns,
               photos=page.photos,cards=page.cards,walks=page.walks,wide=page.wide)
    return row


def record(url,folder,mode):
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    rows=[]
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for width in WIDTHS:
            row=run(browser,url,folder/mode,mode,width==320)
            print(mode,row['width'],len(row['visits']),len(row['cards']),flush=True)
            rows.append(row)
            write(folder/mode/f'story-{width}.json',row)
    write(folder/('downbeat.json'if mode=='webgl'else'canvas.json'),rows)


# Hold actual browser input to compare ground movement at both magnifications.
# Also capture the controls and player volume without changing their values.
PANEL="""()=>{
   const panel=document.getElementById('inspect-panel');
   const controls=[...panel.querySelectorAll('button,select')].filter(e=>e.getClientRects().length)
     .map(e=>{
       const r=e.getBoundingClientRect();
       return [e.id||e.dataset.key,r.width,r.height,e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))];
     });
   return {controls,volume:document.getElementById('audio-volume').value,
     mute:document.getElementById('mute-audio').checked};
}"""


def movement(browser,url,mode,touch):
    from platform_tour_check import OBSERVE
    from world_scenic_check import observe
    size=dict(width=320,height=568)if touch else dict(width=1120,height=790)
    page=browser.new_page(viewport=size,is_mobile=touch,has_touch=touch,reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    TourPage(page,mode,None)
    page.goto(url.rstrip('/')+'/?world='+WORLD,wait_until='domcontentloaded')
    def button(key):
        el=page.locator('#'+key)
        if touch:el.tap()
        else:el.press('Enter')
    button('arda-intro-skip')
    observe(page)
    page.evaluate(OBSERVE)
    button('inspect-lobby')
    page.wait_for_function("window.arena?.world==='rio-de-janeiro' && window.visit?.zoom===false")
    start=page.evaluate(PANEL)
    paths=[]
    for zoom in (False,True):
        if zoom:
            button('inspect-magnify')
            page.wait_for_function('visit.zoom')
        origin=page.evaluate('visit')
        button('inspect-story')
        if not zoom:button('inspect-magnify')
        page.wait_for_function('z=>visit.zoom===z&&Math.abs(visit.x+3.896)<1e-5',arg=zoom)
        screen=page.evaluate(DETAIL)
        controls=page.evaluate(PANEL)
        trip=motion(page,touch)
        button('inspect-frontline')
        page.wait_for_function('p=>Math.hypot(visit.x-p.x,visit.z-p.z)<.0001',arg=origin)
        paths.append(dict(trip,screen=screen,controls=controls,origin=origin,returned=page.evaluate('visit')))
    finish=page.evaluate(PANEL)
    button('inspect-close')
    page.close()
    assert not errors,errors
    return dict(mode=mode,touch=touch,start=start,finish=finish,paths=paths,errors=errors)


def extra(url,folder):
    from playwright.sync_api import sync_playwright
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        rows=[]
        for mode in MODES:
            for width in WIDTHS:
                x=movement(browser,url,mode,width==320)
                rows.append(x)
                print(mode,width,[(v['stopped'],v['settled']==v['stopped'])for v in x['paths']],flush=True)
        write(folder/'movement.json',rows)


ROUTE="""crew lane crew lane bank machine strip pin2 miss2 crew lane bank machine strip pin2 miss2
pin2 pin3 miss3 pin3 pin4 miss4 pin4 pin5 miss5 pin5 sent machine strip pin2 pin3 pin4 pin5 sent pin2""".split()
BUTTONS=dict(crew=['Radio lane'],lane=['Speaker bank'],bank=['Carrier loop'],machine=['Centre strip'],
             strip=['Send call'],pin=['Higher','Lower'],miss=['Retry pin','Read pins'],
             sent=['Play again','See relay'])


def check_screen(row,screen,step):
    assert screen['revision']==row['revision']and screen['engine']==row['mode']and screen['readable']
    assert [b['name']for b in screen['buttons']]==BUTTONS[step.rstrip('2345')]
    assert not screen['overflow'][0]
    if row['touchEmulation']:assert not screen['overflow'][1]
    for e in screen['buttons']:
        assert e['hit']
        if row['touchEmulation']:assert min(e['box'][2:])>=44
    x,y,w,h=screen['frame']
    assert x>=0 and y>=0 and h>=120 and x+w<=row['width']and y+h<=row['height']


def radio_pose(zoom):
    return dict(x=-3.896,y=-.5 if zoom else 0,z=-8.706,yaw=0,crouch=False,zoom=zoom)


def check_row(row):
    assert row['touchEmulation']==(row['width']==320)
    assert not row['errors']and row['origins']==row['restored']
    assert [p['zoom']for p in row['origins']]==[False,True]
    assert set(row['walks'])==set(ROUTE)|{'wide'}
    assert set(row['photos'])=={f"downbeat-{row['width']}-{step}.jpg" for step in row['walks']}
    for walk in row['walks'].values():
        assert walk['clearance']>.45 and walk['metres']>.25
    check_screen(row,row['wide'],'crew')
    assert row['wide']['pose']==radio_pose(False)
    for i,(step,entry)in enumerate(zip(ROUTE,row['visits'],strict=True)):
        assert step==entry['step']
        check_screen(row,entry['screen'],step)
        camera=entry['camera']
        assert camera['zoom']==(i!=1)
        assert camera['crouch']==(step=='machine'or step.startswith('miss'))
        if step=='crew'or step.startswith('pin'):assert camera==radio_pose(True)
        if step.startswith('pin'):assert f'Pin {step[-1]} of 5.'in entry['text']
        if step.startswith('miss'):assert f'Check pin {step[-1]}'in entry['text']
        if step=='sent':assert 'Low · high · middle · peak · low.'in entry['text']
    expected=[]if row['mode']=='canvas'and row['width']==1120 else ['wide','crew']
    if row['mode']=='webgl'and row['width']==320:expected.append('sent')
    assert [c['step']for c in row['cards']]==expected
    for c in row['cards']:
        assert c['world']==WORLD and c['exactFrame']
        assert c['caption']==('Speaker bank'if c['step']=='sent'else'Five beats')
        if c['step']=='wide':
            camera,screen=row['wide']['pose'],row['wide']
        else:
            item=next(v for v in row['visits']if v['step']==c['step'])
            camera,screen=item['camera'],item['screen']
        assert c['pose']==[camera[k] for k in ('x','y','z','yaw')]
        assert c['frame']==screen['raw']


def stable(screen):
    return {k:v for k,v in screen.items()if k!='revision'}


def compare(a,b):
    for row in (a,b):check_row(row)
    for key in ('width','height','mode','origins','restored','walks'):assert a[key]==b[key]
    assert stable(a['wide'])==stable(b['wide'])
    for old,new in zip(a['visits'],b['visits'],strict=True):
        assert stable(old['screen'])==stable(new['screen'])
        assert dict(old,screen=new['screen'])==new
    return dict(width=b['width'],mode=b['mode'],visits=len(ROUTE),returns=2,restored=True,
                walks=len(b['walks']),postcards=len(b['cards']),frame=b['wide']['raw'],
                pins=b['visits'][7]['screen']['raw'],retries=4,delivered=2)


def inspect_motion(row,study):
    assert (row['mode'],row['touchEmulation'])==(study['mode'],study['touch']) and not study['errors']
    values=study['start']
    result=[]
    for i,path in enumerate(study['paths']):
        assert path['origin']==path['returned']==row['origins'][i]
        a,b=path['start'],path['stopped']
        assert path['screen']['pose']==a==radio_pose(bool(i))
        check_screen(row,path['screen'],'crew')
        assert b==path['settled']and b==dict(a,y=0,z=b['z']) and b['z']-a['z']>=1
        for k in ('mute','volume'):assert values[k]==study['finish'][k]==path['controls'][k]
        for _,width,height,hit in path['controls']['controls']:
            assert hit and (not study['touch']or min(width,height)>=44)
        result.append(round(b['z']-a['z'],4))
    assert len(result)==2
    return result


def gallery(row):
    w=row['width']
    normal=row['mode']=='webgl'
    for step in GALLERY if normal else RADIO:
        name=step if normal else 'canvas'+step.title()
        source=f'downbeat-{w}-{step}.jpg'
        yield f'{name}-{w}.jpg',source,row['photos'][source]


def barrel(size,zoom):
    # Case centre and front face, from the map and fitBarrel geometry.
    w,h=size
    P=min(w*.77,h*1.25)*zoom/(2.706-(.451+.00024+.86*.0017)*1.4)
    u=w/2
    v=h/2+((1.33 if zoom==1 else .83)-.397*2.05)*P
    dx,dy=.136*3*P,.267*2.05*P
    return [math.floor(u-.35*dx),math.floor(v-.20*dy),math.ceil(u+.35*dx),math.ceil(v+.20*dy)]


def repeat(url,folder):
    from playwright.sync_api import sync_playwright
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for w in WIDTHS:
            out=folder/str(w)
            row=run(browser,url,out,'webgl',w==320)
            write(out/'tour.json',dict(row=row))


def difference(name,size,reference='before',box=None):
    """Compare the captured scene only, excluding the postcard footer."""
    with Image.open(ROOT/(reference+'-'+name))as a,Image.open(ROOT/('after-'+name))as b:
        assert a.size==b.size and a.width==size[0] and a.height>size[1]
        raw=ImageChops.difference(a.convert('RGB'),b.convert('RGB'))
        r,g,blue=raw.crop(box or (0,0,*size)).split()
        delta=ImageChops.lighter(blue,ImageChops.lighter(r,g))
        hist=delta.histogram()
        return dict(changed=sum(hist[1:]),strong=sum(hist[32:]),bounds=list(delta.getbbox()or []))


def assemble(source=None):
    if source:
        ROOT.mkdir(exist_ok=True,parents=True)
        data=dict(builds={k:read(source/k/'downbeat.json')+read(source/k/'canvas.json')for k in STAGES},
                  movement={k:read(source/k/'movement.json')for k in STAGES})
    else:data=read(ROOT/'tour.json')
    before,after=(data['builds'][k]for k in STAGES)
    matches=[compare(a,b)for a,b in zip(before,after,strict=True)]
    photos,travel={},{}
    for key in STAGES:
        rows=data['builds'][key]
        assert [(r['mode'],r['width'])for r in rows]==[(m,w)for m in MODES for w in WIDTHS]
        assert len({r['revision']for r in rows})==1
        travel[key]=[]
        for row,study in zip(rows,data['movement'][key],strict=True):
            travel[key].extend(inspect_motion(row,study))
            for alias,name,sha in gallery(row):
                target=ROOT/(key+'-'+alias)
                if source:copyfile(source/key/row['mode']/name,target)
                assert digest(target)==sha
                with Image.open(target)as img:
                    assert img.size==(row['width'],row['height'])
                    img.verify()
                photos.setdefault(alias,{})[key]=sha
            for c in row['cards']:
                target=ROOT/(key+'-'+c['file'])
                if source:copyfile(source/key/row['mode']/c['file'],target)
                assert digest(target)==c['sha256']
    assert len(photos)==24 and all(set(p)==set(STAGES)for p in photos.values())
    for a,b in zip(data['movement']['before'],data['movement']['after'],strict=True):
        for x,y in zip(a['paths'],b['paths'],strict=True):assert x['controls']==y['controls']
    delta={c['file']:difference(c['file'],c['frame'])for row in after for c in row['cards']}
    bands={}
    for row in after:
        for c in row['cards']:
            if c['step'] not in RADIO:
                assert not delta[c['file']]['changed']
                continue
            box=barrel(c['frame'],1 if c['step']=='wide'else 2)
            band=difference(c['file'],c['frame'],box=box)
            assert band['strong']>0
            bands[c['file']]=dict(box=box,**band)
    repeats={}
    # A second capture controls for changing scenery in the wide view.
    # Store a second PNG only if its bytes differ from the first.
    for row in after[:2]:
        if source:
            folder=source/'after'/'repeat'/str(row['width'])
            reread=read(folder/'tour.json')['row']
            assert row['visits']==reread['visits'] and row['revision']==reread['revision']
        for i,c in enumerate(row['cards']):
            name=c['file']
            sha=reread['cards'][i]['sha256']if source else data['repeat'][name]['sha256']
            prefix='after'if sha==c['sha256']else'repeat'
            target=ROOT/(prefix+'-'+name)
            if source and prefix=='repeat':copyfile(folder/name,target)
            assert digest(target)==sha
            frame=difference(name,c['frame'],prefix)
            region=bands[name]['box']if name in bands else None
            local=difference(name,c['frame'],prefix,region)
            assert local['changed']==0
            repeats[name]=dict(sha256=sha,frame=frame,local=local)
    if source:
        data.update(matches=matches,photos=photos,metres=travel,delta=delta,bands=bands,repeat=repeats)
        (ROOT/'tour.json').write_bytes((json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n').encode())
    else:
        assert data['photos']==photos and data['matches']==matches and data['metres']==travel
        assert data['delta']==delta and data['bands']==bands and data['repeat']==repeats
    print('Resonance',len(matches)*len(ROUTE),'paired visits,',len(photos),'photo pairs,',
          sum(m['postcards'] for m in matches)*2,'postcards, metres',travel)


def verify():
    assemble()


def live(url,touch,folder):
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        row=run(browser,url,folder,'webgl',touch)
        actual=movement(browser,url,'webgl',touch)
    write(folder/'tour.json',dict(row=row,movement=actual))
    builds=read(ROOT/'tour.json')['builds']
    index=1 if touch else 0
    match=compare(builds['before'][index],row)
    expected=builds['after'][index]
    assert row['visits']==expected['visits'] and row['revision']==expected['revision']
    return dict(match,input='touch'if touch else'keyboard',revision=row['revision'],
                metres=inspect_motion(row,actual),photos=len(row['photos']),browserErrors=row['errors'])


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('action',choices=['before','after','seal','verify','live'])
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    args=parser.parse_args()
    if args.action in STAGES:
        folder=args.folder/args.action
        for mode in MODES:record(args.url,folder,mode)
        extra(args.url,folder)
        if args.action=='after':repeat(args.url,folder/'repeat')
    elif args.action=='live':
        for touch in (True,False):
            print(live(args.url,touch,args.folder/('touch'if touch else'keyboard')))
    else:
        if args.action=='seal':assemble(args.folder)
        verify()
