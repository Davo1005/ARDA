"""Trace Frostwheel's two public rescue routes and the bakery postcards."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import math
from pathlib import Path
from shutil import copyfile
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/waystitch/story'
SCRATCH=Path('.local-check/waystitch-story')
STAGES=('before','after')
MODES=('webgl','canvas')
WIDTHS=(320,1120)
GALLERY=('shift','die','crewLast','wrongRear','carry','rear','bundle','join','signs','chest')
BAKERY=('carry','crewLast')
CLUE='Bakery · The crew painted their rescue. Which coat has the white arrow?'
AFTER=dict(carry=CLUE,crewLast=CLUE,
           rear='Rear pole · The red coat follows the stretcher. Blue wears the arrow.',
           wrongRear='Rear pole · The red coat is at the back. Retry to see the arrow on blue.')

# Record the actual page every time the original spokeline driver reads a pose.
# Arguments and results of story choices, waits and screenshots remain untouched.
DETAIL="""()=>{
  const panel=document.querySelector('#inspect-panel'), clue=document.querySelector('#inspect-arrival-text'),
    frame=document.querySelector('#inspect-view'), box=e=>e.getBoundingClientRect(),
    bounds=e=>{const r=box(e);return [r.x,r.y,r.width,r.height];};
  const buttons=['story','story-other'].map(s=>document.getElementById('inspect-'+s))
    .filter(b=>b.getClientRects().length).map(b=>{
      const r=box(b);
      return {name:b.innerText,box:bounds(b),hit:b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))};
    });
  const range=document.createRange();range.selectNodeContents(clue);
  const lines=Array.from(range.getClientRects());
  const readable=lines.length>0&&lines.every(r=>r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight
    &&clue.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)));
  return {pose:visit,revision:arena.mapRevision,engine:scenicFrame.software?'canvas':'webgl',
    clue:clue.innerText,readable,lines:lines.length,clueBox:bounds(clue),frame:bounds(frame),
    raw:[frame.width,frame.height],overflow:[panel.scrollWidth-panel.clientWidth,panel.scrollHeight-panel.clientHeight],
    reduced:matchMedia('(prefers-reduced-motion:reduce)').matches,buttons};
}"""


def write(path,value):
    path.write_bytes((json.dumps(value,indent=2,ensure_ascii=False)+'\n').encode())


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


class TourPage:
    """Use the public tour as-is and attach measurements to its first photographs."""
    def __init__(self,page,mode,folder):
        self.page=page
        self.folder=folder
        self.mode=mode
        self.poses=[]
        self.returns=[]
        self.cards=[]
        self.walks={}
        self.photos={}
        if mode=='canvas':
            page.add_init_script("""const get=HTMLCanvasElement.prototype.getContext;
              HTMLCanvasElement.prototype.getContext=function(k,...args){
                return k.includes('webgl')?null:get.call(this,k,...args);
              }""")

    def __getattr__(self,name):
        return getattr(self.page,name)

    def evaluate(self,expr,*args,**kwargs):
        from platform_tour_check import OBSERVE
        if expr==OBSERVE:
            from world_scenic_check import observe
            observe(self.page)
        if expr=='visit':
            sample=self.page.evaluate(DETAIL)
            self.poses.append(sample)
            return sample['pose']
        return self.page.evaluate(expr,*args,**kwargs)

    def wait_for_function(self,expr,*args,**kwargs):
        result=self.page.wait_for_function(expr,*args,**kwargs)
        if 'Object.keys(p).every' in expr:
            self.returns.append(self.page.evaluate('visit'))
        return result

    def screenshot(self,*,path,quality):
        from place_postcard_check import download
        from platform_tour_check import WALK
        key,width=path.stem.split('-')
        pic=self.page.screenshot(path=path,quality=quality)
        self.photos[path.name]=sha256(pic).hexdigest()
        self.walks[key]=self.page.evaluate(WALK)
        if key in BAKERY and (self.mode=='webgl'or width=='320'):
            card=self.folder/f'{self.mode}-{key}-{width}.png'
            info=download(self.page,'montreal','Bakery',card)
            info['step']=key
            self.cards.append(info)
        return pic


class TourBrowser:
    def __init__(self,browser,mode,folder):
        self.browser=browser
        self.mode=mode
        self.folder=folder

    def new_page(self,**options):
        self.view=TourPage(self.browser.new_page(**options),self.mode,self.folder)
        return self.view


def run(browser,url,folder,mode,touch):
    from spokeline_tour_check import check
    folder.mkdir(exist_ok=True,parents=True)
    recorder=TourBrowser(browser,mode,folder)
    row=check(recorder,url,folder,touch)
    page=recorder.view
    initial,*samples=page.poses
    for entry,details in zip(row['visits'],samples,strict=True):
        assert entry['camera']==details.pop('pose')and entry['text']==details.pop('clue')
        entry['screen']=details
    row.update(mode=mode,origin=initial['pose'],revision=initial['revision'],restored=page.returns,
               photos=page.photos,cards=page.cards,walks=page.walks)
    return row


def record(url,folder,mode):
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    rows=[]
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for touch in (True,False):
            row=run(browser,url,folder/mode,mode,touch)
            print(mode,row['width'],len(row['visits']),len(row['cards']),flush=True)
            rows.append(row)
            write(folder/mode/f"story-{row['width']}.json",row)
    write(folder/('spokeline.json'if mode=='webgl'else'canvas.json'),rows)


def motion(page,touch):
    """Traverse the first metre with actual key or touch events, then release."""
    start=page.evaluate('visit')
    if touch:
        session=page.context.new_cdp_session(page)
        box=page.locator('button[data-key=ArrowUp]').bounding_box()
        point=dict(x=box['x']+box['width']/2,y=box['y']+box['height']/2)
        session.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[point]))
    else:
        page.keyboard.down('w')
    try:
        page.wait_for_function('p=>Math.hypot(visit.x-p.x,visit.z-p.z)>=1',arg=start,timeout=5000)
    finally:
        if touch:session.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
        else:page.keyboard.up('w')
    page.wait_for_timeout(300)
    stopped=page.evaluate('visit')
    page.wait_for_timeout(150)
    settled=page.evaluate('visit')
    return dict(start=start,stopped=stopped,settled=settled)


def movement(browser,url,mode,touch):
    from platform_tour_check import OBSERVE
    from world_scenic_check import observe
    size=dict(width=320,height=568)if touch else dict(width=1120,height=790)
    page=browser.new_page(viewport=size,is_mobile=touch,has_touch=touch,reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    TourPage(page,mode,None)
    page.goto(url.rstrip('/')+'/?world=montreal',wait_until='domcontentloaded')
    def button(key):
        el=page.locator('#'+key)
        if touch:el.tap()
        else:el.press('Enter')
    button('arda-intro-skip')
    observe(page)
    page.evaluate(OBSERVE)
    button('inspect-lobby')
    page.wait_for_function("window.arena?.world==='montreal' && window.visit?.zoom===false")
    origin=page.evaluate('visit')
    paths=[]
    for last in (False,True):
        button('inspect-story')
        if last:
            button('inspect-story')
            button('inspect-story-other')
            button('inspect-story')
        else:
            button('inspect-magnify')
            button('inspect-story-other')
        page.wait_for_function('z=>visit.zoom===z&&Math.abs(visit.x-22.92)<1e-5',arg=last)
        screen=page.evaluate(DETAIL)
        trip=motion(page,touch)
        button('inspect-frontline')
        page.wait_for_function('p=>Math.hypot(visit.x-p.x,visit.z-p.z)<.0001',arg=origin)
        paths.append(dict(trip,screen=screen,returned=page.evaluate('visit')))
    button('inspect-close')
    page.close()
    assert not errors,errors
    return dict(mode=mode,touch=touch,origin=origin,paths=paths,errors=errors)


def extra(url,folder):
    from playwright.sync_api import sync_playwright
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        rows=[]
        for mode in MODES:
            for touch in (True,False):
                x=movement(browser,url,mode,touch)
                rows.append(x)
                print(mode,touch,[(v['stopped'],v['settled']==v['stopped'])for v in x['paths']],flush=True)
        write(folder/'movement.json',rows)


ROUTE="""shift die double die steps crewLast wrongRear crewLast join stairs signs arrows signs chest shift
shift carry rear carry bundle dieLast wrongSlots dieLast join signs chest shift
shift die double shift die steps die steps crewLast wrongRear steps crewLast join stairs join signs chest signs
arrows join signs chest shift carry rear shift carry bundle carry bundle dieLast wrongSlots bundle""".split()
BEFORE=dict(carry='Bakery · The crew painted their rescue here. Which coat leads the stretcher?',
            crewLast='Bakery · The crew painted their rescue here. Which coat is in front?',
            rear='Rear pole · The red coat follows the stretcher. Look where both scarves blow.',
            wrongRear='Rear pole · The red coat is at the back. Follow the workers’ gaze.')


def check_screen(screen,mode,revision,width):
    assert screen['engine']==mode and screen['revision']==revision
    assert screen['readable'] and screen['lines']>=1 and not any(screen['overflow'])
    assert len(screen['buttons'])==2
    for button in screen['buttons']:
        assert button['hit']
        if width==320:assert min(button['box'][2:])>=44
    x,y,w,h=screen['frame']
    assert h>=120 and x>=0 and y>=0 and x+w<=width and y+h<=(568 if width==320 else 790)


def check_row(row,change):
    mode,width,revision=row['mode'],row['width'],row['revision']
    assert row['touchEmulation']==(width==320)
    assert not row['errors'] and row['restored']==[row['origin']]*3
    assert len(row['walks'])==len(set(ROUTE))==16
    assert set(row['photos'])=={f'{s}-{width}.jpg'for s in ROUTE}
    for walk in row['walks'].values():
        assert walk['clearance']>.45 and walk['metres']>.25
    for n,(entry,step)in enumerate(zip(row['visits'],ROUTE,strict=True)):
        assert entry['step']==step
        screen=entry['screen']
        check_screen(screen,mode,revision,width)
        assert entry['sceneHeight']==screen['frame'][3]
        assert screen['reduced']==(n>=16)
        assert entry['camera']['zoom']==(not 16<=n<=26)
        if step in change:assert entry['text']==change[step]
        if step in BAKERY:
            assert [b['name'] for b in screen['buttons']]==['Red','Blue']
            expected=1.17 if entry['camera']['zoom'] else 0
            assert entry['camera']==dict(x=22.92,y=expected,z=6.43,crouch=False,
                                         yaw=-3.0498,zoom=expected>0)
        if step in ('rear','wrongRear'):assert screen['buttons'][0]['name']=='Retry'
        if step=='chest':assert screen['buttons'][0]['name']=='Again'
    assert len(row['cards'])==(2 if mode=='webgl' or width==320 else 0)
    for card in row['cards']:
        item=next(e for e in row['visits']if e['step']==card['step'])
        assert card['exactFrame']and card['world']=='montreal'and card['caption']=='Bakery'
        assert card['frame']==item['screen']['raw']
        assert card['pose']==[item['camera'][k] for k in ('x','y','z','yaw')]


def compare(a,b):
    assert (a['mode'],a['width'],a['origin'],a['walks'])==(b['mode'],b['width'],b['origin'],b['walks'])
    check_row(a,BEFORE)
    check_row(b,AFTER)
    revised,resized=[],[]
    for before,after in zip(a['visits'],b['visits'],strict=True):
        step=before['step']
        assert before['camera']==after['camera'] and before.get('walk')==after.get('walk')
        assert [e['name'] for e in before['screen']['buttons']]==[e['name']for e in after['screen']['buttons']]
        if before['text']!=after['text']:revised.append(step)
        if before['screen']['raw']!=after['screen']['raw']:resized.append(step)
    assert set(revised)==set(AFTER)and set(resized)<=set(AFTER)
    return dict(width=b['width'],mode=b['mode'],visits=len(ROUTE),returns=3,restored=True,
                walks=len(b['walks']),postcards=len(b['cards']),questions=len(revised),resized=resized,
                bakery={s:{k:next(v['screen']['raw']for v in r['visits']if v['step']==s)
                        for k,r in zip(STAGES,(a,b),strict=True)}for s in BAKERY})


def inspect_motion(row,study):
    assert row['mode']==study['mode'] and row['touchEmulation']==study['touch']
    assert row['origin']==study['origin'] and not study['errors']
    result=[]
    for leg,name in zip(study['paths'],BAKERY,strict=True):
        original=next(x for x in row['visits'] if x['step']==name)
        a,b=leg['start'],leg['stopped']
        assert leg['screen']['clue']==original['text']and original['camera']==leg['screen']['pose']==a
        check_screen(leg['screen'],row['mode'],row['revision'],row['width'])
        assert b==leg['settled'] and b['y']==0 and b['zoom']==a['zoom']and leg['returned']==row['origin']
        dx,dz=b['x']-a['x'],b['z']-a['z']
        along=dx*math.sin(a['yaw'])+dz*math.cos(a['yaw'])
        assert along>=1 and abs(dx*math.cos(a['yaw'])-dz*math.sin(a['yaw']))<1e-6
        result.append(round(along,4))
    return result


def gallery(row):
    width=row['width']
    normal=row['mode']=='webgl'
    for step in GALLERY if normal else BAKERY:
        file=f'{step}-{width}.jpg'
        name=file if normal else 'canvas'+file[0].upper()+file[1:]
        yield name,file,row['photos'][file]



def ink(card,path):
    """Read the local contrast around the projected centre of the arrow."""
    width,height=card['frame']
    x,y,z,yaw=card['pose']
    s,c=math.sin(yaw),math.cos(yaw)
    # Boulangerie centre, south face and the stitched insignia, in map units.
    dx=21.5-(1.942+.04)-x
    dy=(2.78-.346+.126)-(1.33+y)
    dz=-15+6+.002+.00138*20-z
    focal=min(width*.77,height*1.25)*(2 if card['step']=='crewLast' else 1)
    scale=focal/(dx*s+dz*c)
    u=width/2+(dx*c-dz*s)*scale
    v=height/2-dy*scale
    radius=.24*scale
    box=[math.floor(u-radius),math.floor(v-radius),math.ceil(u+radius),math.ceil(v+radius)]
    assert 0<box[0]<box[2]<width and 0<box[1]<box[3]<height
    with Image.open(path)as im:
        lo,hi=im.crop(tuple(box)).convert('L').getextrema()
    return dict(bounds=box,darkest=lo,brightest=hi,range=hi-lo)


def assemble(source=None):
    if source:
        ROOT.mkdir(exist_ok=True,parents=True)
        data=dict(builds={key:read(source/key/'spokeline.json')+read(source/key/'canvas.json')for key in STAGES},
                  movement={key:read(source/key/'movement.json')for key in STAGES})
    else:data=read(ROOT/'tour.json')
    before,after=(data['builds'][key]for key in STAGES)
    matches=[compare(a,b)for a,b in zip(before,after,strict=True)]
    photos,travel,contrast={},{},{}
    for key in STAGES:
        rows=data['builds'][key]
        assert [(r['mode'],r['width'])for r in rows]==[(m,w)for m in MODES for w in WIDTHS]
        assert len({r['revision']for r in rows})==1
        travel[key]=[]
        for row,study in zip(rows,data['movement'][key],strict=True):
            travel[key].extend(inspect_motion(row,study))
            for alias,name,value in gallery(row):
                target=ROOT/(key+'-'+alias)
                if source:copyfile(source/key/row['mode']/name,target)
                assert digest(target)==value
                with Image.open(target)as image:
                    assert image.size==(row['width'],row['height'])
                    image.verify()
                photos.setdefault(alias,{})[key]=value
            for card in row['cards']:
                target=ROOT/(key+'-'+card['file'])
                if source:copyfile(source/key/row['mode']/card['file'],target)
                assert digest(target)==card['sha256']
                contrast.setdefault(card['file'],{})[key]=ink(card,target)
                with Image.open(target)as image:
                    assert image.width==card['frame'][0] and image.height>card['frame'][1]
                    image.verify()
    assert len(photos)==24 and all(set(p)==set(STAGES)for p in photos.values())
    assert len(contrast)==6
    for pair in contrast.values():
        assert pair['after']['range']>pair['before']['range']
    if source:
        data.update(matches=matches,photos=photos,metres=travel,contrast=contrast)
        (ROOT/'tour.json').write_bytes((json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n').encode())
    else:
        assert data['photos']==photos and data['matches']==matches and data['metres']==travel
        assert data['contrast']==contrast
    print('Frostwheel',len(matches)*len(ROUTE),'paired visits,',len(photos),'photo pairs,',
          sum(m['postcards']for m in matches)*2,'postcards, metres',travel)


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
    index=0 if touch else 1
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
    elif args.action=='live':
        for touch in (True,False):
            print(live(args.url,touch,args.folder/('touch'if touch else'keyboard')))
    else:
        if args.action=='seal':assemble(args.folder)
        verify()
