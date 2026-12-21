"""Exercise Call train and both answers about Rosevault's detached petal."""
from argparse import ArgumentParser
from math import hypot
from pathlib import Path
from shutil import copyfile
from raincurl_story import WIDTHS, PANEL, pose
from seedrise_story import pixels
from waystitch_story import DETAIL, TourPage, MODES, STAGES, read, write, digest

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/amberfold/story'
SCRATCH=Path('.local-check/amberfold-story')
REFERENCE=ROOT.parents[1]/'bellflower/story/bellflower.json'
WORLD='yerevan'
CARDS=(8,9,36,37)
PHOTOS=(8,9,12,27,36,37)
# Keep Bellflower's 30 branches. Add Blue and Look at 1x before Orange.
ORDER=(*range(37),9,36,*range(37,50))
LABELS=('Call_train Twelve Clock Twelve Four Three Key Three Four Blue Look Blue Orange '
        'Board Ticket Board Call_box Send_3 Retry Send_3 Turn Retry Send_3 Turn Turn Turn Turn '
        'Send_4 04 Replay 17 Reply 17 Again Call_train Four Four Blue Look Orange Call_box '
        'Send_3 Retry Send_4 04 17 Call_train Four Four Orange Call_box Send_4').split()

# Read dynamic faces where the public train reply draws its lamp row and
# the two number reels. Do not alter the animation clock, camera or faces.
TRACE="""async () => {
  const {ArenaView}=await import('/arena.js');
  const render=ArenaView.prototype.render, seen=new WeakSet();
  window.samples=[];
  document.addEventListener('click',e=>{
    if(e.target.closest('#inspect-story,#inspect-story-other')) window.samples=[];
  },true);
  ArenaView.prototype.render=function(player,...args){
    const scene=this.scene;
    if(this.canvas.id==='inspect-view' && scene && !seen.has(scene)){
      seen.add(scene);
      const faces=scene.viewFaces;
      scene.viewFaces=function(camera,eye,context){
        const result=faces.call(this,camera,eye,context);
        const reply=context.player.bellflower;
        if(reply && result){
          const print=result.filter(f=>f.points.every(p=>Math.abs(p[2]-4.298)<1e-6));
          const lamps=print.filter(f=>f.points[0][1]<1.32).map(f=>f.color[0]);
          const reels=print.filter(f=>f.points[0][1]>1.32);
          samples.push([reply.elapsed,...lamps,
            reels.filter(f=>f.color[0]===255).length,reels.filter(f=>f.color[0]===139).length]);
        }
        return result;
      };
    }
    const result=render.call(this,player,...args);
    if(this.canvas.id==='inspect-view') window.reply=player.bellflower??null;
    return result;
  };
}"""

INSTANT="""key=>{
  document.getElementById(key).addEventListener('click',()=>{
    const line=document.getElementById('inspect-arrival-text');
    window.instant={pose:visit,focus:document.activeElement.id,clue:line.innerText};
    document.getElementById('inspect-postcard').click();
  },{once:true});
}"""

LOOK="""key=>{
  document.getElementById(key).addEventListener('click',()=>{
    const c=document.getElementById('inspect-view');
    window.lookBack=c.toDataURL('image/png').split(',')[1];
  },{once:true});
}"""


def returned_pixels(page,folder,card):
    """Compare the sorter on Look with the first saved card, ignoring its footer."""
    from base64 import b64decode
    from io import BytesIO
    from PIL import Image, ImageChops
    actual=Image.open(BytesIO(b64decode(page.evaluate('lookBack')))).convert('RGB')
    w,h=card['frame']
    assert actual.size==(w,h)
    expected=Image.open(folder/card['file']).convert('RGB').crop((0,0,w,h))
    delta=ImageChops.difference(actual,expected)
    # The centre contains both the captured petal and the rest of the key.
    box=(int(.42*w),int(.45*h),int(.56*w),int(.72*h))
    return dict(box=list(box),keyExact=delta.crop(box).getbbox() is None,
                wholeFrameExact=delta.getbbox() is None)


def reference(touch):
    original=read(REFERENCE)[int(not touch)]['visits']
    route=[original[i] for i in ORDER]
    # The additional 1x hint uses the standing camera on the same paving.
    hint=route[37]
    route[37]=dict(hint,camera=dict(hint['camera'],zoom=False,crouch=False))
    return route


def collect(browser,url,touch,mode,folder):
    from playwright.sync_api import expect
    from platform_tour_check import OBSERVE, WALK
    from world_scenic_check import observe
    from place_postcard_check import download
    from waystitch_story import motion
    width,height=(320,568) if touch else (1120,790)
    folder.mkdir(exist_ok=True,parents=True)
    prefix=f'{mode}-{width}-'
    page=browser.new_page(viewport=dict(width=width,height=height),is_mobile=touch,has_touch=touch,
                          reduced_motion='no-preference')
    page.set_default_timeout(12000)
    TourPage(page,mode,folder)
    errors,visits,cards,photos,returns=[],[],[],{},[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url.rstrip('/')+'/?world='+WORLD,wait_until='domcontentloaded')
    first=page.locator('#inspect-story')
    other=page.locator('#inspect-story-other')

    def press(key):
        button=page.locator('#'+key)
        expect(button).to_be_in_viewport()
        if touch:
            button.tap()
        else:
            button.press('Enter')

    def open_view():
        press('inspect-lobby')
        page.wait_for_function("window.arena?.world==='yerevan' && window.visit?.zoom===false && !window.reply")
        expect(first).to_have_text('Call train')
        expect(other).to_be_hidden()
        return page.evaluate('visit')

    def home():
        press('inspect-frontline')
        page.wait_for_function('o=>!reply && o.zoom===visit.zoom && visit.x===o.x && visit.z===o.z',arg=initial)
        expect(first).to_have_text('Call train')
        expect(other).to_be_hidden()
        returns.append(page.evaluate('visit'))

    press('arda-intro-skip')
    observe(page)
    page.evaluate(OBSERVE)
    page.evaluate(TRACE)
    initial=open_view()
    revision=page.evaluate('arena.mapRevision')
    route=reference(touch)
    for index,(label,stop) in enumerate(zip(LABELS,route,strict=True)):
        if index in (34,46):
            home()
        if index==34:
            page.emulate_media(reduced_motion='reduce')
        if index==36:
            press('inspect-magnify')
            page.wait_for_function('!visit.zoom')
        label=label.replace('_',' ')
        step=stop['step']
        key='inspect-story' if first.inner_text()==label else 'inspect-story-other'
        expect(page.locator('#'+key)).to_have_text(label)
        name=prefix+step+('-2' if stop['camera']['zoom'] else '-1')
        if index in CARDS:
            page.evaluate(INSTANT,key)
            card=download(page,WORLD,stop['text'].split(' · ')[0],folder/(name+'.png'),trigger=lambda:press(key))
            cards.append(dict(card,index=index,instant=page.evaluate('instant'),footer=page.evaluate('postcardText')))
        else:
            if index in (10,38):
                page.evaluate(LOOK,key)
            press(key)
        expect(page.locator('#inspect-arrival-text')).to_have_text(stop['text'])
        expect(page.locator('#inspect-frontline')).to_have_text('Return to start')
        if index in (17,27):
            page.wait_for_function("reply.elapsed>=1820")
        screen=page.evaluate(DETAIL)
        assert pose(screen['pose'],stop['camera']) and screen['engine']==mode,(index,screen)
        entry=dict(label=label,step=step,screen=screen,panel=page.evaluate(PANEL),
                   reply=page.evaluate('reply'),samples=page.evaluate('samples'))
        if 'walk' in stop:
            entry['probe']=page.evaluate(WALK)
        if index in (10,38):
            entry['lookBack']=returned_pixels(page,folder,cards[-2])
        visits.append(entry)
        if index in PHOTOS:
            photo=folder/(name+'.jpg')
            page.screenshot(path=photo,quality=92)
            photos[photo.name]=digest(photo)
    press('inspect-close')
    reopened=open_view()
    press('inspect-story')
    press('inspect-story-other')
    press('inspect-story')
    press('inspect-magnify')
    page.wait_for_function('!visit.zoom&&visit.x===-22.1')
    probe=page.evaluate(WALK)
    walk=motion(page,touch)
    walk['probe']=probe
    home()
    press('inspect-close')
    page.close()
    assert not errors,errors
    return dict(mode=mode,width=width,height=height,touchEmulation=touch,revision=revision,
                initial=initial,visits=visits,walk=walk,cards=cards,photos=photos,
                restored=returns,reopened=reopened,errors=errors)


def record(url,folder):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for mode in MODES:
            for w in WIDTHS:
                row=collect(browser,url,w==320,mode,folder)
                write(folder/f'{mode}-{w}.json',row)
                print(mode,w,len(row['visits']),len(row['cards']),flush=True)


def sections(time,cut):
    # Vertical centres and heights of the seven reel segments. Count only
    # segments that are still showing through the 192 mm aperture.
    segments=((.074,.016),(.037,.07),(.037,.07),(0,.017),(-.037,.07),(-.037,.07),(-.074,.016))
    numbers=((0,4),(1,7))
    strokes={0:(0,1,2,4,5,6),1:(2,5),4:(1,2,3,5),7:(0,2,5)}
    counts=[0,0]
    for i,start in enumerate((1210,1340)):
        u=0 if cut else max(0,min(1,(time-start)/460))
        shift=u*u*(3-2*u)
        for row,number in enumerate(numbers):
            for k in strokes[number[i]]:
                mid,height=segments[k]
                mid+=(row-shift)*.21
                if min(.096,mid+height/2)-max(-.096,mid-height/2)>.00001:
                    counts[row]+=1
    return counts


def check_reply(v,index,ref):
    reply=v['reply']
    samples=v['samples']
    if not ref['stage']:
        assert reply is None and not samples
        return
    assert reply['stage']==ref['stage'] and reply['still']==(index>=34) and samples
    cut=ref['stage']=='cut'
    for elapsed,*values in samples:
        ms=1800 if reply['still'] or reply['stage']=='hold' else elapsed
        lamps=[color if ms>=170+i*265 and not (cut and i==3) else 18
               for i,color in enumerate([139,139,139,255])]
        assert values==lamps+sections(ms,cut),(index,elapsed,values)
    if index in (17,27):
        assert samples[0][0]<170 and samples[-1][0]>=1800
        counts={sum(t!=18 for t in s[1:5]) for s in samples}
        assert counts==set(range(4 if cut else 5))
        if not cut:
            assert any(s[5] and s[6] for s in samples)


def check_panel(row,v):
    screen,panel=v['screen'],v['panel']
    width,height=row['width'],row['height']
    assert panel['title']=='Explore Rosevault' and screen['overflow']==[0,0]
    assert screen['engine']==row['mode'] and screen['revision']==row['revision']
    assert screen['readable'] and len(screen['buttons'])==2
    x,y,w,h=screen['frame']
    assert x>=0 and y>=0 and x+w<=width and y+h<=height and h>=120
    controls=panel['controls']
    assert set(controls)=={'title','postcard','frontline','magnify','close','hint'}|({'touch'} if width==320 else set())
    for key,(left,top,right,bottom,hit) in controls.items():
        assert hit and 0<=left<right<=width and 0<=top<bottom<=height
        assert top>=y+h if key in ('touch','hint') else bottom<=y
    edge=0
    for b in screen['buttons']:
        bx,by,bw,bh=b['box']
        assert b['hit'] and edge<=bx and by>=0 and bx+bw<=width and by+bh<=y
        edge=bx+bw
        if width==320:
            assert min(bw,bh)>=44


def check_row(row):
    touch=row['touchEmulation']
    assert not row['errors'] and touch==(row['width']==320)
    assert row['initial']==row['reopened'] and row['restored']==[row['initial']]*3
    visits=row['visits']
    photos=set()
    branches=set()
    for i,(label,v,ref) in enumerate(zip(LABELS,visits,reference(touch),strict=True)):
        screen=v['screen']
        assert v['step']==ref['step'] and v['label']==label.replace('_',' ')
        assert screen['reduced']==(i>=34) and screen['clue']==ref['text']
        assert pose(screen['pose'],ref['camera']) and screen['frame'][3]==ref['sceneHeight']
        assert [b['name'] for b in screen['buttons']]==[name for name,_ in ref['choices']]
        if i not in (0,34,46):
            branches.add((visits[i-1]['step'],v['label'],v['step']))
        if 'walk' in ref:
            assert all(abs(v['probe'][k]-x)<1e-10 for k,x in ref['walk'].items())
        check_panel(row,v)
        check_reply(v,i,ref)
        if i in PHOTOS:
            zoom=1+int(screen['pose']['zoom'])
            photos.add(f"{row['mode']}-{row['width']}-{v['step']}-{zoom}.jpg")
    assert branches=={(r['step'],name,key) for r in reference(touch) for name,key in r['choices']}
    assert len(branches)==30 and set(row['photos'])==photos
    for start in (8,36):
        assert visits[start]['screen']==visits[start+2]['screen']
    walk=row['walk']
    start,end=walk['start'],walk['stopped']
    assert pose(start,visits[36]['screen']['pose']) and pose(end,walk['settled'])
    assert pose(end,dict(start,x=end['x'],z=end['z']))
    assert hypot(end['x']-start['x'],end['z']-start['z'])>=1
    assert abs(walk['probe']['clearance']-3)<1e-5 and abs(walk['probe']['metres']-1)<1e-5
    for card,index in zip(row['cards'],CARDS,strict=True):
        assert card['index']==index and card['world']==WORLD and card['exactFrame']
        assert card['caption']==('Sorter jaw' if index in (8,36) else 'Sorter pause')
        assert [t[0] for t in card['footer']]==['ARDA','Rosevault',card['caption']]
        screen=visits[index]['screen']
        instant=card['instant']
        assert instant['clue']==screen['clue'] and instant['focus']=='inspect-view'
        assert pose(instant['pose'],screen['pose'])
        assert [instant['pose'][k] for k in ('x','y','z','yaw')]==card['pose']
        assert card['frame']==screen['raw'] and card['frame'][1]<card['footer'][1][1]<card['footer'][2][1]


def compare(old,new):
    check_row(old)
    check_row(new)
    assert old['revision']!=new['revision']
    for key in ('width','height','mode','initial','restored','reopened'):
        assert old[key]==new[key]
    for a,b in zip(old['visits'],new['visits'],strict=True):
        assert a['panel']==b['panel']
        x,y=a['screen'],b['screen']
        assert dict(x,pose=y['pose'],revision=y['revision'])==y
        assert pose(x['pose'],y['pose'])
    for a,b in zip(old['cards'],new['cards'],strict=True):
        assert all(a[f]==b[f] for f in ('file','frame','footer'))
    for index in (10,38):
        returned=new['visits'][index]['lookBack']
        assert returned['keyExact'] and returned['wholeFrameExact']
    return dict(width=new['width'],mode=new['mode'],visits=len(LABELS),returns=3,restored=True,
                postcards=len(CARDS),immediate=len(CARDS),walks=1,branches=30,look=2,
                photos=len(PHOTOS)+len(CARDS))


def prior_trial(builds):
    """Did the earlier isolated colour experiment predict the first real postcard?"""
    import gzip
    import json
    from PIL import Image
    root=ROOT.parents[1]/'raincurl/rose'
    source=root/'pixels.json.gz'
    assert digest(source)==read(root/'results.json')['pixels']
    masks=json.loads(gzip.decompress(source.read_bytes()))
    checks={}
    for stage,variant in [('before','installed'),('after','amber')]:
        for row in builds[stage]:
            for card in row['cards']:
                if card['caption']!='Sorter jaw':
                    continue
                zoom=2 if card['instant']['pose']['zoom'] else 1
                key=f"{row['width']}-{row['mode']}-{zoom}"
                points=masks[key][variant]
                photo=Image.open(ROOT/(stage+'-'+card['file'])).convert('RGB')
                assert all(photo.getpixel((x,y))==(r,g,b) for x,y,r,g,b,*_ in points)
                checks.setdefault(key,{})[stage]=len(points)
    assert len(checks)==8
    return checks


def changed_pixels(paths,frame):
    from PIL import Image
    result=pixels(paths,frame)
    x0,y0,x1,y1=result['box']
    w,h=frame
    assert w*.45<x0<x1<w*.57 and h*.40<y0<y1<h*.72
    before,after=[Image.open(p).convert('RGB') for p in paths]
    rows=[]
    for y in range(y0,y1):
        for x in range(x0,x1):
            a,b=before.getpixel((x,y)),after.getpixel((x,y))
            if a!=b:
                rows.append((a,b))
    assert len(rows)==result['changed']
    for i,stage in enumerate(STAGES):
        colours=(row[i] for row in rows)
        warm=[(r,g,b) for r,g,b in colours if r>=g+32 and g>=b+16]
        result[stage]=dict(warm=len(warm),bright=sum(r>=160 for r,g,b in warm),
                           exactLamp=warm.count((255,115,54)))
    assert result['after']['warm']>=result['before']['warm'] and result['strong']>0
    return result


def archive(source=None):
    path=ROOT/'tour.json'
    if source:
        ROOT.mkdir(exist_ok=True,parents=True)
        builds={stage:[read(source/stage/f'{mode}-{width}.json') for mode in MODES for width in WIDTHS]
                for stage in STAGES}
    else:
        builds=read(path)['builds']
    photos,changes,matches={},{},[]
    for stage,rows in builds.items():
        assert len({row['revision'] for row in rows})==1
        assert [(r['mode'],r['width']) for r in rows]==[(m,w) for m in MODES for w in WIDTHS]
        for row in rows:
            images={**row['photos'],**{card['file']:card['sha256'] for card in row['cards']}}
            for name,sha in images.items():
                target=ROOT/(stage+'-'+name)
                if source:
                    copyfile(source/stage/name,target)
                assert digest(target)==sha
                photos.setdefault(name,{})[stage]=sha
    for a,b in zip(builds['before'],builds['after'],strict=True):
        matches.append(compare(a,b))
        for card in a['cards']:
            name=card['file']
            changes[name]=changed_pixels([ROOT/(stage+'-'+name) for stage in STAGES],card['frame'])
    assert len(photos)==40 and len(changes)==16
    report=dict(builds=builds,matches=matches,photos=photos,differences=changes,
                trialPixels=prior_trial(builds))
    if source:
        write(path,report)
    assert read(path)==report
    print(sum(m['visits'] for m in matches),'paired stops,',len(photos),'photo pairs,',
          len(changes),'first-frame postcard pairs.')


def live(url,touch,folder):
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        row=collect(browser,url,touch,'webgl',folder)
    write(folder/'tour.json',row)
    builds=read(ROOT/'tour.json')['builds']
    index=0 if touch else 1
    assert row['revision']==builds['after'][index]['revision']
    match=compare(builds['before'][index],row)
    return dict(match,input='touch' if touch else 'keyboard',revision=row['revision'],browserErrors=row['errors'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=(*STAGES,'seal','verify','live'))
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--url')
    args=parser.parse_args()
    if not args.url:
        args.url='http://127.0.0.1:7294' if args.action=='after' else 'http://127.0.0.1:5081'
    if args.action in STAGES:
        record(args.url,args.folder/args.action)
    elif args.action=='live':
        for touch in (True,False):
            print(live(args.url,touch,args.folder/('touch' if touch else 'keyboard')))
    else:
        archive(args.folder if args.action=='seal' else None)
