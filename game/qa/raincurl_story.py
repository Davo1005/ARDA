"""Carry mail on public Coil Market tours and check the animated receipt and postcards."""
from argparse import ArgumentParser
from math import hypot
from pathlib import Path
from shutil import copyfile
from waystitch_story import DETAIL, TourPage, MODES, STAGES, read, write, digest
from seedrise_story import pixels

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/raincurl/story'
SCRATCH=Path('.local-check/raincurl-story')
REFERENCE=ROOT.parents[1]/'quilltip/story/tour.json'
WORLD='tokyo'
WIDTHS=(320,1120)
LABELS=('Carry_mail 70 Retry 70 07 Up Retry Up Down Right Retry Right Van Down Left Eye Lockers '
        'Wings Turn Turn Post Kites Receipt Replay Kites Replay Umbrellas Receipt Umbrellas Again '
        'Carry_mail 07 Down Left Wings Post Umbrellas Receipt Carry_mail 07 Down Left Wings').split()
CARDS=(20,22,35,37)
PHOTOS=(19,20,21,22,26,35,37)

# Keep scene geometry intact. The two paper edges have known widths and share a
# stationary lip. Count ornaments independently from the shape of each handle.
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
        const mail=context.player.waxwing;
        if(mail && result){
          const paper=result.filter(f=>f.points.every(([x,y,z])=>
            x>=-.136&&x<=.386&&y>.75&&y<1.14&&z>=-21.172&&z<-20.87));
          const marks=paper.filter(f=>f.color[0]===202);
          const border=paper.find(f=>f.color[0]===32 && f.points.some(([x])=>x===.125+.26||x===.125+.232));
          const edge=border?.points.map(p=>p[1]);
          const count=r=>paper.filter(f=>f.color[0]===r).length;
          samples.push([+mail.elapsed.toFixed(3),edge?+(Math.max(...edge)-Math.min(...edge)).toFixed(6):0,
            count(230),count(178),count(30),count(255),marks.length]);
        }
        return result;
      };
    }
    const result=render.call(this,player,...args);
    if(this.canvas.id==='inspect-view') window.mail=player.waxwing??null;
    return result;
  };
}"""

INSTANT="""key=>{
  document.getElementById(key).addEventListener('click',()=>{
    window.instant={pose:visit,focus:document.activeElement.id,stage:mail.stage,first:samples[0]};
    document.getElementById('inspect-postcard').click();
  },{once:true});
}"""

PANEL="""()=>{
  const byId=k=>document.getElementById('inspect-'+k);
  const controls=['title','postcard','frontline','close','magnify','touch','hint'];
  return {title:byId('title').textContent,controls:Object.fromEntries(controls.flatMap(key=>{
    const e=byId(key),r=e.getBoundingClientRect();
    if(!r.width||!r.height)return [];
    const hit=e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
    return [[key,[r.x,r.y,r.right,r.bottom,hit]]];
  }))};
}"""


def pose(a,b):
    return dict(a,yaw=b['yaw'])==b and abs(a['yaw']-b['yaw'])<1e-10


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
        page.wait_for_function("window.arena?.world==='tokyo' && window.visit?.zoom===false && !window.mail")
        expect(first).to_have_text('Carry mail')
        expect(other).to_be_hidden()
        return page.evaluate('visit')

    def home():
        press('inspect-frontline')
        page.wait_for_function('o=>!mail && o.zoom===visit.zoom && visit.x===o.x && visit.z===o.z',arg=initial)
        expect(first).to_have_text('Carry mail')
        expect(other).to_be_hidden()
        returns.append(page.evaluate('visit'))

    press('arda-intro-skip')
    observe(page)
    page.evaluate(OBSERVE)
    page.evaluate(TRACE)
    initial=open_view()
    revision=page.evaluate('arena.mapRevision')
    reference=read(REFERENCE)['loops'][int(not touch)]['visits']
    for index,(label,stop) in enumerate(zip(LABELS,reference,strict=True)):
        if index in (30,38):
            home()
        if index==30:
            page.emulate_media(reduced_motion='reduce')
        if index==32:
            press('inspect-magnify')
            page.wait_for_function('!visit.zoom')
        label=label.replace('_',' ')
        step=stop['step']
        key='inspect-story' if first.inner_text()==label else 'inspect-story-other'
        expect(page.locator('#'+key)).to_have_text(label)
        name=prefix+step+('-2' if stop['camera']['zoom'] else '-1')
        if index in CARDS:
            page.evaluate(INSTANT,key)
            card=download(page,WORLD,'Hand slot',folder/(name+'.png'),trigger=lambda:press(key))
            cards.append(dict(card,index=index,instant=page.evaluate('instant'),footer=page.evaluate('postcardText')))
        else:
            press(key)
        expect(page.locator('#inspect-arrival-text')).to_have_text(stop['text'])
        expect(page.locator('#inspect-frontline')).to_have_text('Return to start')
        if index==20:
            page.wait_for_function("mail.elapsed>=2020")
        screen=page.evaluate(DETAIL)
        assert pose(screen['pose'],stop['camera']) and screen['engine']==mode,(index,screen)
        entry=dict(label=label,step=step,screen=screen,panel=page.evaluate(PANEL),
                   mail=page.evaluate('mail'),samples=page.evaluate('samples'))
        if 'walk' in stop:
            entry['probe']=page.evaluate(WALK)
        visits.append(entry)
        if index in PHOTOS:
            photo=folder/(name+'.jpg')
            page.screenshot(path=photo,quality=92)
            photos[photo.name]=digest(photo)
    press('inspect-close')
    reopened=open_view()
    press('inspect-story')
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


# In each sample the first two columns are elapsed milliseconds and the
# vertical span of the ink border in metres. The next five are face counts
# grouped by red-channel value, independent of the black umbrella handles.
# These are the lowest printed points of the two pieces of paper, in metres.
ENVELOPE=([.284]*2,[.29,.29,.222],[.214,.124]*2,[.296,.17,.206,.133],[.259,.169]*2)
RECEIPT=([],[.310]*12,[.049]*6+[.111]*2,[.329]+[.351]*12+[.13]*2+[.14]+[.22]*3,[.049,.23]*6)


def ease(value):
    u=max(0,min(1,value))
    return u*u*(3-2*u)


def check_paper(index,entry,ref):
    from math import cos
    state=entry['mail']
    samples=entry['samples']
    if 'stage' not in ref:
        assert state is None and not samples
        return
    assert state['stage']==ref['stage'] and state['still']==ref['still'] and samples
    moving=state['stage']=='send' and not state['still']
    assert all(a[0]<=b[0] for a,b in zip(samples,samples[1:]))
    for elapsed,span,*counts in samples:
        time=elapsed if moving else (0 if state['stage']=='offer' else 2020)
        if time<1100:
            cut=.302*ease((time-230)/830)
            expected=(.302-cut)*cos(.21+.82*ease(time/740))
            marks=ENVELOPE
        else:
            cut=.351*(1-ease((time-1100)/920))
            expected=max(0,.333-cut)*cos(.082)
            marks=RECEIPT
        # An elapsed time rounded to the nearest microsecond can place
        # a face right at its clipping point. Permit either side there.
        assert abs(span-expected)<.000002,(elapsed,span,expected)
        for value,ends in zip(counts,marks,strict=True):
            assert sum(y>cut+.000001 for y in ends)<=value<=sum(y>=cut-.000001 for y in ends),(
                elapsed,cut,value,ends)
    if moving:
        assert samples[0][1]>.29 and samples[0][2:]==[2,3,4,4,4]
    if index==20:
        assert moving and samples[-1][0]>=2020
        assert any(0<h<.2 and t<1060 for t,h,*_ in samples)
        assert any(0<h<.2 and t>1100 for t,h,*_ in samples)
        assert min(s[1] for s in samples)==0 and samples[-1][2:]==[0,12,8,19,12]


def check_panel(entry,row):
    touch,width,height=row['touchEmulation'],row['width'],row['height']
    panel,screen=entry['panel'],entry['screen']
    assert panel['title']=='Explore Coil Market'
    controls=panel['controls']
    assert set(controls)=={'title','frontline','postcard','close','magnify','hint'}|({'touch'} if touch else set())
    x,y,w,h=screen['frame']
    assert x>=0 and y>=0 and w+x<=width and h+y<=height and h>=120
    for key,(left,top,right,bottom,hit) in controls.items():
        assert hit and 0<=left<right<=width and 0<=top<bottom<=height
        if key in ('touch','hint'):
            assert top>=y+h
        else:
            assert bottom<=y
        if touch and key not in ('title','hint'):
            assert min(bottom-top,right-left)>=44
    assert screen['readable'] and screen['overflow']==[0,0]
    assert len(screen['buttons'])==2
    first,second=screen['buttons']
    assert first['box'][0]+first['box'][2]<=second['box'][0]
    for b in screen['buttons']:
        bx,by,bw,bh=b['box']
        assert b['hit'] and bx>=0 and by>=0 and bx+bw<=width and by+bh<=y
        if touch:
            assert min(bw,bh)>=44


def check_row(row):
    touch=row['touchEmulation']
    assert not row['errors'] and touch==(row['width']==320)
    assert row['initial']==row['reopened'] and row['restored']==[row['initial']]*3
    reference=read(REFERENCE)['loops'][int(not touch)]['visits']
    photos=set()
    for i,(label,v,ref) in enumerate(zip(LABELS,row['visits'],reference,strict=True)):
        screen=v['screen']
        assert v['step']==ref['step'] and v['label']==label.replace('_',' ')
        assert screen['engine']==row['mode'] and screen['revision']==row['revision']
        assert screen['reduced']==(i>=30) and screen['clue']==ref['text']
        assert pose(screen['pose'],ref['camera']) and screen['frame'][3]==ref['sceneHeight']
        if 'walk' in ref:
            assert all(abs(v['probe'][k]-x)<1e-10 for k,x in ref['walk'].items())
        check_panel(v,row)
        check_paper(i,v,ref)
        if i in PHOTOS:
            zoom=1+int(screen['pose']['zoom'])
            photos.add(f"{row['mode']}-{row['width']}-{v['step']}-{zoom}.jpg")
    assert set(row['photos'])==photos
    walk=row['walk']
    start,end=walk['start'],walk['stopped']
    assert pose(start,reference[0]['camera']) and pose(end,walk['settled'])
    assert pose(end,dict(start,x=end['x'],z=end['z']))
    assert hypot(end['x']-start['x'],end['z']-start['z'])>=1
    assert walk['probe']['clearance']>2 and abs(walk['probe']['metres']-1)<1e-5
    for card,index in zip(row['cards'],CARDS,strict=True):
        assert card['index']==index and card['world']==WORLD and card['caption']=='Hand slot'
        assert card['exactFrame'] and [t[0] for t in card['footer']]==['ARDA','Coil Market','Hand slot']
        visit=row['visits'][index]
        instant=card['instant']
        assert instant['first']==visit['samples'][0] and instant['focus']=='inspect-view'
        assert instant['stage']==visit['mail']['stage']
        assert pose(instant['pose'],visit['screen']['pose'])
        assert [instant['pose'][k] for k in ('x','y','z','yaw')]==card['pose']
        assert card['frame']==visit['screen']['raw']
        assert card['frame'][1]<card['footer'][1][1]<card['footer'][2][1]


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
    return dict(width=new['width'],mode=new['mode'],visits=len(LABELS),returns=3,restored=True,
                postcards=len(CARDS),immediate=len(CARDS),walks=1,retries=LABELS.count('Retry'),
                wrongStalls=LABELS.count('Kites'),replays=LABELS.count('Replay'),
                deliveries=LABELS.count('Umbrellas'),
                photos=len(PHOTOS)+len(CARDS))


def changes_in_card(paths,card):
    from itertools import groupby
    from PIL import Image, ImageChops
    width,height=card['frame']
    changes=pixels(paths,card['frame'])
    if card['index']==20:
        # The animation starts during the click. A fresh run may begin
        # a few milliseconds earlier or later than the archived envelope.
        return changes
    before,after=[Image.open(path).convert('RGB') for path in paths]
    delta=ImageChops.difference(before,after)
    columns,_=delta.getprojection()
    bands=[]
    left=0
    for changed,group in groupby(columns):
        right=left+len(list(group))
        if changed:
            _,top,_,bottom=delta.crop((left,0,right,height)).getbbox()
            bands.append([left,top,right,bottom])
        left=right
    assert len(bands)==3 and changes['strong']>0
    assert all(.39*width<x0<x1<.60*width and .65*height<y0<y1<.81*height
               for x0,y0,x1,y1 in bands)
    assert all(b[0]-a[2]>=4 for a,b in zip(bands,bands[1:]))
    return dict(changes,bands=bands)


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
            changes[name]=changes_in_card([ROOT/(stage+'-'+name) for stage in STAGES],card)
    assert len(photos)==44 and len(changes)==16
    report=dict(builds=builds,matches=matches,photos=photos,differences=changes)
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
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    args=parser.parse_args()
    if args.action in STAGES:
        record(args.url,args.folder/args.action)
    elif args.action=='live':
        for touch in (True,False):
            print(live(args.url,touch,args.folder/('touch' if touch else 'keyboard')))
    else:
        archive(args.folder if args.action=='seal' else None)
