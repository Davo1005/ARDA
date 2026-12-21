"""Walk Opal Viaduct from the survey van to the lamp wire and verify paired public views."""
from argparse import ArgumentParser
from base64 import b64decode
from copy import deepcopy
import gzip
from hashlib import sha256
import json
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/rivetmark/story'
SIZES=((1120,790),(320,568))
STAGES=('before','after')
FRAMES=('crewWide','crewExpandedWide','crew','crewExpanded','van')
HALL=('scanner','lantern')
TOUR=('front','crew','chart','crewBack','frontBack','cross','survey','scan','car','scanBack','surveyBack','home')
ROUTE=('van chart gate eye gate ticket outer ticket pair scan pair path car path car van '
       'van chart gate ticket pair path car path car van '
       'van gate eye chart van gate ticket outer gate ticket pair scan path pair').split()
OPTIONS=dict(van=('chart','gate'),chart=('gate','van'),gate=('eye','ticket'),eye=('gate','chart'),
             ticket=('outer','pair'),outer=('ticket','gate'),pair=('path','scan'),scan=('path','pair'),
             path=('car','pair'),car=('van','path'))
BRANCHES=({'Turn':1,'Train':2},{'Cradle':3,'Train':2},{'Turn':1,'Restart':0},{'Left':4,'Right':5},
          {'Retry':3,'Right':5},{'Two':6,'Three':7},{'Replay':5,'Three':7},{'Again':0,'Replay':5})
CHOICES=('Train Restart Turn Train Turn Cradle Left Retry Left Right Two Replay Two '
         'Three Again Turn Cradle Right Three Replay Three').split()
STATES=(None,None,None,'idle','catch','pass','lit','lit')
PHRASES=('clear track','scratched out','never moved','gold arrows','hit the brake','switch in turn','stone piers','guide the passengers')


def read(file):
    return json.loads(file.read_bytes())


def write(path,data):
    path.write_bytes((json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode())


def pose(cam):
    return dict(cam,yaw=round(cam['yaw'],10))


# Native canvas samples on the south side of the van. Project the bolt centres
# and the two small copies of the crew's painted marks, including their tracks.
PIXELS="""()=>{
    const canvas=document.querySelector('#inspect-view'),r=canvas.getBoundingClientRect(),
          w=canvas.width,h=canvas.height,ctx=canvas.getContext('2d'),p=window.visit,
          f=Math.min(.77*w,1.25*h)*(p.zoom?2:1),eye=p.y+1.33-(p.crouch?.38:0),
          sn=Math.sin(p.yaw),cs=Math.cos(p.yaw);
    const point=(low,u,v)=>{
      const y=low?.435+v*.115:.715+v*.206,
            X=-10+3.25*(low?.025+u*.174:.214+u*.184)-p.x,
            Z=-13-1.2*((low?.43385:.424-.033*(y-.55)/.291+.00040)+.0006)-p.z,
            depth=X*sn+Z*cs;
      return [w/2+f*(X*cs-Z*sn)/depth,h/2-f*(1.45*y-eye)/depth];
    };
    const check=([u,v])=>{
      if(u<0||v<0||u>=w||v>=h)return 'clipped';
      const hit=document.elementFromPoint(r.left+(Math.floor(u)+.5)*r.width/w,r.top+(Math.floor(v)+.5)*r.height/h);
      return hit===canvas?null:hit?.closest('button')?.id??'other';
    };
    const rings=[],feet=[];
    for(const low of [false,true]){
      for(const u of [-.385,-.2765,.2765,.385]){
        const at=point(low,u,.165);
        const bounds=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>point(low,u+a*.045,.165+b*.066));
        rings.push({at,bounds,overlay:check(at)});
      }
      for(const [u,v] of [[-.32,-.163],[-.17,-.275],[0,-.321],[.17,-.265],[.32,-.153]])
        feet.push(point(low,u,v));
    }
    const pts=[...rings.flatMap(t=>t.bounds),...feet];
    const X=pts.map(a=>a[0]),Y=pts.map(a=>a[1]);
    const x=Math.max(0,Math.floor(Math.min(...X))-8),y=Math.max(0,Math.floor(Math.min(...Y))-8),
          width=Math.min(w,Math.ceil(Math.max(...X))+8)-x,height=Math.min(h,Math.ceil(Math.max(...Y))+8)-y;
    const bytes=ctx.getImageData(x,y,width,height).data;
    let b='';
    for(let i=0;i<bytes.length;i+=4096)b+=String.fromCharCode(...bytes.slice(i,i+4096));
    return {surface:[w,h],crop:[x,y,width,height],rings,feet,rgba:btoa(b)};
}"""


# The desktop survey gained a flexible frame. An extra private control on
# the baseline keeps the camera and the candidate's canvas height identical.
FIT_ONLY="""#inspect-panel[open]:has(#inspect-platform:not([hidden])):not(.expanded-view) {
  display:flex;flex-direction:column
}
#inspect-panel:has(#inspect-platform:not([hidden])):not(.expanded-view)>:not(.inspection-frame) {flex:none}
#inspect-panel:has(#inspect-platform:not([hidden])):not(.expanded-view) .inspection-frame {flex:0 1 auto;min-height:64px}"""


def public(browser,url,folder,touch,control_only=False):
    from playwright.sync_api import expect
    from platform_tour_check import OBSERVE,WALK
    w,h=SIZES[int(touch)]
    page=browser.new_page(viewport=dict(width=w,height=h),is_mobile=touch,has_touch=touch,reduced_motion='reduce')
    page.set_default_timeout(10000)
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.goto(url.rstrip('/')+'/?world=opal-viaduct',wait_until='domcontentloaded')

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
    page.evaluate(OBSERVE.replace('window.arena =','window.flow=p.lantern??null;window.arena ='))
    expect(control('lobby')).to_have_attribute('data-world-key','opal-viaduct',timeout=20000)
    if control_only:
        assert not touch
        page.add_style_tag(content=FIT_ONLY)
    press('lobby')
    page.wait_for_function("window.arena?.world==='opal-viaduct' && window.visit?.zoom===false")
    revision=page.evaluate('arena.mapRevision')
    origin=page.evaluate('visit')
    survey,wide,guide=[],[],[]
    def photograph(photo):
        name=f'{photo}-{w}.jpg'
        page.screenshot(path=folder/name,quality=94)
        return name
    def capture(name):
        info=geometry()
        pixels=page.evaluate(PIXELS)
        row=dict(step=name,camera=page.evaluate('visit'),surface=info,samples=pixels)
        if name!='van' and not control_only:
            row['file']=photograph(name)
        wide.append(row)
    def restored():
        expect(control('story')).to_have_text('Find the kite')
        expect(control('thread')).to_have_text('Fly signal')
        expect(control('hall')).to_have_text('Light span')
        assert not page.evaluate('flow')
        assert pose(page.evaluate('visit'))==pose(origin)

    actions=('frontline','crew','platform','platform','district','frontline','frontline',
             'machine','platform','platform','district','frontline')
    for step,action in zip(TOUR,actions,strict=True):
        press(action)
        info=dict(step=step,camera=page.evaluate('visit'),text=clue.inner_text() if clue.is_visible() else '')
        survey.append(info)
        if step=='crew':
            expect(clue).to_contain_text('rail split between the bolts')
            info['walk']=page.evaluate(WALK)
            capture('crewWide')
            if control_only:
                press('magnify')
                capture('crew')
                page.close()
                assert not errors
                return dict(revision=revision,frames=wide)
            press('expand')
            capture('crewExpandedWide')
            press('expand')
            press('magnify')
            capture('crew')
            press('expand')
            capture('crewExpanded')
            press('expand')
            press('magnify')
    restored()
    press('story','Find the kite')
    expect(clue).to_contain_text('cleared a broken rail')
    capture('van')
    press('frontline','Return to start')
    restored()

    press('hall','Light span')
    step=0
    for choice in CHOICES+[None]:
        stage=STATES[step]
        page.wait_for_function('s=>(flow?.stage??null)===s && visit.zoom===!s',arg=stage)
        if stage:
            assert page.evaluate('flow.still')
        expect(clue).to_contain_text(PHRASES[step])
        for name,label in zip(('story','story-other'),BRANCHES[step],strict=True):
            expect(control(name)).to_have_text(label)
            expect(control(name)).to_be_in_viewport()
        row=dict(step=step,text=clue.inner_text(),camera=page.evaluate('visit'),stage=stage,choice=choice)
        if step in (0,7) and not any(s['step']==step for s in guide):
            row['file']=photograph('scanner' if step==0 else 'lantern')
        guide.append(row)
        if choice:
            index=list(BRANCHES[step]).index(choice)
            press(('story','story-other')[index],choice)
            step=BRANCHES[step][choice]
    press('frontline','Return to start')
    restored()
    press('close')
    expect(control('lobby')).to_be_visible()
    page.close()
    assert not errors,errors
    return dict(origin=origin,revision=revision,wide=wide,survey=survey,guide=guide,exited=True,restored=True)


def pictures(row):
    return {q['file'] for key in ('visits','wide','guide') for q in row[key] if 'file' in q}


def record(url,folder,touches):
    from playwright.sync_api import sync_playwright
    from waypost_tour_check import check
    folder.mkdir(exist_ok=True,parents=True)
    rows=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for touch in touches:
            row=check(browser,url,folder,touch)
            row.update(public(browser,url,folder,touch))
            rows.append(row)
            print(row['width'],row['revision'],len(row['visits']),flush=True)
    return rows


def matched(url,folder):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        write(folder/'control.json',public(browser,url,folder,False,True))


def validate(row):
    w=row['width']
    assert (w,row['height'])==SIZES[int(row['touchEmulation'])]
    assert row['restored'] and row['exited'] and not row['errors']
    assert pictures(row)=={f'{s}-{w}.jpg' for s in set(OPTIONS)|set(FRAMES)|set(HALL)}
    assert [v['step'] for v in row['visits']]==ROUTE
    stops={
        'van':(-9.916,-16.105,'broken rail'),'chart':(4.602,-20.26,'red line'),
        'gate':(4.37,-19.84,'flies over'),'eye':(0,20.5,'two bows'),
        'ticket':(.65,0,'holes'),'outer':(-.125,31.86,'One punch'),
        'pair':(.9,-10.08,'Two punches'),'scan':(-1.701,8.702,'blue joint'),
        'path':(-.65,5.5,'gold arrow'),'car':(14.45,22,'passengers take')
    }
    assert {(ROUTE[i-1],key) for i,key in enumerate(ROUTE) if i not in (0,16,26)}=={
        (key,target) for key,choices in OPTIONS.items() for target in choices}
    for i,r in enumerate(row['visits']):
        x,z,phrase=stops[r['step']]
        assert r['sceneHeight']>=120 and phrase in r['text']
        assert (r['camera']['x'],r['camera']['z'])==(x,z)
        assert r['camera']['zoom']==(not 17<=i<=25)
        if 'walk' in r:
            assert r['walk']['clearance']>.45 and r['walk']['metres']>.25
    visits=row['survey']
    assert [q['step'] for q in visits]==list(TOUR)
    assert all(not q['camera']['zoom'] for q in visits)
    assert pose(visits[-1]['camera'])==pose(row['origin'])
    for i,j in ((0,4),(1,3),(6,10),(7,9)):
        assert visits[i]['text']==visits[j]['text'] and pose(visits[i]['camera'])==pose(visits[j]['camera'])
    assert 'rail split between the bolts' in visits[1]['text'] and 'bootprints' in visits[1]['text']
    assert 'No bolts' in visits[7]['text'] and visits[1]['walk']['clearance']>.45
    assert [q['step'] for q in row['wide']]==list(FRAMES)
    for frame in row['wide']:
        name=frame['step']
        zoom=name in ('crew','crewExpanded','van')
        assert frame['camera']['zoom']==zoom and frame['camera']['crouch']==zoom
        expected=row['visits'][0] if zoom else visits[1]
        assert pose(frame['camera'])==pose(expected['camera'])
        assert frame['surface']['expanded']==('Expanded' in name)
        assert all(not q['overlay'] for q in frame['samples']['rings'])
    guide=row['guide']
    step=0
    edges=set()
    for r,choice in zip(guide,CHOICES+[None],strict=True):
        assert r['step']==step and r['choice']==choice and r['stage']==STATES[step]
        assert PHRASES[step] in r['text'] and r['camera']['zoom']==(step<3)
        if choice:
            edges.add((step,choice))
            step=BRANCHES[step][choice]
    assert len(edges)==16 and step==7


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


def delta(old,new):
    assert old['surface']==new['surface'] and old['crop']==new['crop']
    x,y,w,h=old['crop']
    a,b=raw(old),raw(new)
    changed=[0]*8
    same=[]
    outside=0
    def pixel(p):
        u,v=map(int,p)
        assert x<=u<x+w and y<=v<y+h
        return 4*((v-y)*w+u-x)
    bounds=[]
    for before,after in zip(old['rings'],new['rings'],strict=True):
        assert not before['overlay'] and not after['overlay']
        assert all(abs(p-q)<1e-6 for p,q in zip(before['at'],after['at']))
        u,v=before['at']
        k=pixel((u,v))
        same.append(a[k:k+3]==b[k:k+3])
        xs,ys=zip(*before['bounds'])
        bounds.append((u,v,min(xs),min(ys),max(xs),max(ys)))
    assert len(bounds)==8 and len(new['feet'])==10
    for p,q in zip(old['feet'],new['feet'],strict=True):
        assert all(abs(i-j)<1e-6 for i,j in zip(p,q))
        k=pixel(p)
        assert a[k:k+3]==b[k:k+3]
    for k in range(0,len(a),4):
        if a[k:k+3]==b[k:k+3]:
            continue
        u,v=x+(k//4)%w+.5,y+(k//4)//w+.5
        i=min(range(8),key=lambda j:(bounds[j][0]-u)**2+(bounds[j][1]-v)**2)
        _,_,left,top,right,bottom=bounds[i]
        if left-1.5<=u<=right+1.5 and top-1.5<=v<=bottom+1.5:
            changed[i]+=1
        else:
            outside+=1
    assert outside==0 and sum(changed)>0
    return dict(changed=changed,centreSame=same,outside=outside)


def compare(before,after,control):
    validate(before)
    validate(after)
    assert before['revision']!=after['revision'] and control['revision']==before['revision']
    assert len(control['frames'])==2 and all(s['surface']['fits'] for s in control['frames'])
    a,b=deepcopy(before),deepcopy(after)
    w=a['width']
    frames={}
    for old,new in zip(a['wide'],b['wide'],strict=True):
        name=old['step']
        left,right=old.pop('samples'),new.pop('samples')
        original,final=old.pop('surface'),new.pop('surface')
        assert final['fits']
        matchedHeight=w==1120 and name in ('crew','crewWide')
        assert original['fits']!=matchedHeight
        if matchedHeight:
            helper=next(r for r in control['frames'] if r['step']==name)
            assert pose(helper['camera'])==pose(old['camera']) and helper['surface']==final
            left=helper['samples']
        else:
            assert original==final
        stats=delta(left,right)
        if not (w==320 and name in ('crew','crewWide')):
            assert min(stats['changed'])>0 and all(stats['centreSame'])
        frames[name]=dict(stats,matchedHeight=matchedHeight,heightBefore=original['rect'][3],heightAfter=final['rect'][3])
    for r in (a,b):
        r.pop('revision')
        for key in ('visits','wide','survey','guide'):
            for v in r[key]:
                v['camera']=pose(v['camera'])
    assert a==b
    return dict(width=w,input='keyboard' if w==1120 else 'touch',visits=len(a['visits']),choices=20,
                guide=len(a['guide']),guideChoices=16,survey=len(a['survey']),photos=len(pictures(a)),
                walks=sum('walk' in v for v in a['visits']),wide=len(a['wide']),frames=frames,
                restored=True,replayed=True,exited=True,reducedMotionFrames=True)


def save_rows(frames,prefix):
    for item in frames:
        sample=item['samples']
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
    control=read(work/'story-before/control.json')
    save_rows(control['frames'],'fit-before-1120')
    matches=[compare(x,y,control) for x,y in zip(*builds.values(),strict=True)]
    write(ROOT/'tour.json',dict(builds=builds,photos=photos,matches=matches,control=control))


def verify():
    data=read(ROOT/'tour.json')
    assert len(data['photos'])==32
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
            for frame in row['wide']:
                raw(frame['samples'])
    assert data['matches']==[compare(a,b,data['control']) for a,b in zip(data['builds']['before'],data['builds']['after'],strict=True)]
    print('Verified 32 public photo pairs, 20 kite and 16 lamp choices, 10 matched bolt checks, returns and exit.')


def live(url,touch,folder):
    run,=record(url,Path(folder),[touch])
    data=read(ROOT/'tour.json')
    index=int(touch)
    assert run['revision']==data['builds']['after'][index]['revision']
    result=compare(data['builds']['before'][index],run,data['control'])
    assert result==data['matches'][index]
    return dict(result,browserErrors=[],sameAsPreview=True,revision=run['revision'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',help='Recording URL, seal, verify or live')
    parser.add_argument('folder',type=Path,nargs='?')
    parser.add_argument('--url')
    parser.add_argument('--touch',action='store_true')
    parser.add_argument('--baseline',action='store_true')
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
        if args.baseline:
            matched(args.action,args.folder)
