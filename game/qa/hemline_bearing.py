"""Turn only the Send destination in an isolated Cinder Library browser comparison."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import math
from pathlib import Path
from urllib.request import urlopen

from PIL import Image
import hemline_tour as public

ROOT=public.ROOT.parent/'bearing'
OLD=b'safe=stop(crew,"The binders have the next frequency.'
NEW=b'safe=stop({...crew,yaw:-.012,lowPanel:false},"The binders have the next frequency.'
SIZES=((1120,790),(320,568),(390,844),(844,390),(915,412))
DEFAULT=.18940770554364536
TRIAL=-.012
STEPS=('send','expand','unzoom','again','revisit')
GEOMETRY="""()=>{
  const c=document.querySelector('#inspect-view'),r=c.getBoundingClientRect(),
        panel=document.querySelector('#inspect-panel');
  return {rect:[r.x,r.y,r.width,r.height],size:[innerWidth,innerHeight],
          overflow:panel.scrollHeight-panel.clientHeight,scroll:panel.scrollTop,
          visible:r.top>=0&&r.left>=0&&r.right<=innerWidth+.01&&r.bottom<=innerHeight+.01};
}"""


def digest(data):
    return sha256(data).hexdigest()


def project(sample,camera):
    # The two south-facing tail tips and the upper corners of the gold ribbon.
    x,y,m,n=sample['crop']
    w,h=sample['surface']
    eye=camera['y']+1.33-.38*camera['crouch']
    f=min(.77*w,1.25*h)*(2 if camera['zoom'] else 1)
    c,s=math.cos(camera['yaw']),math.sin(camera['yaw'])
    def point(u,v,d=.009):
        X=-11-.739+.918*u-camera['x']
        Z=-13.5-.537-d-camera['z']
        Y=1.339+.918*v-eye
        depth=X*s+Z*c
        return w/2+f*(X*c-Z*s)/depth,h/2-f*Y/depth
    corners=[point(.246,.36),point(.366,.387),point(.246,-.479),point(.366,-.479)]
    xx,yy=zip(*corners)
    bounds=[min(xx),min(yy),max(xx),max(yy)]
    sample['bounds']=[round(v,3) for v in bounds]
    sample['margin']=round(min(min(xx),min(yy),w-max(xx),h-max(yy)),3)
    if 'rgba' not in sample:
        return sample
    pixels=b64decode(sample.pop('rgba'))
    assert len(pixels)==4*m*n
    def rgb(q,d):
        a,b=point(.264,q,d)
        u,v=math.floor(a)-x,math.floor(b)-y
        if u<0 or v<0 or u>=m or v>=n:
            return None
        k=4*(v*m+u)
        return list(pixels[k:k+3])
    sample['colours']=[[rgb(q,.012),rgb(q-.0395,.011)] for q in (i*.079-.303 for i in range(9))]
    return sample


def run(browser,url,trial,touch,body):
    from playwright.sync_api import expect
    from platform_tour_check import OBSERVE,WALK
    sizes=SIZES[1:] if touch else SIZES[:1]
    page=browser.new_page(viewport=dict(zip(('width','height'),sizes[0])),is_mobile=touch,has_touch=touch,
                          reduced_motion='reduce')
    page.set_default_timeout(14000)
    errors=[]
    page.on('pageerror',lambda error: errors.append(str(error)))
    hits=[]
    if trial:
        def intercept(route):
            hits.append(True)
            route.fulfill(body=body,content_type='text/javascript')
        page.route('**/frontline-tour.js*',intercept)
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
    press('arda-intro-skip')
    page.evaluate(OBSERVE)
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key','cinder-library',timeout=20000)
    press('inspect-lobby')
    page.wait_for_function("window.arena?.world==='cinder-library'&&window.visit?.zoom===false")
    origin=page.evaluate('visit')
    revision=page.evaluate('arena.mapRevision')
    rows=[]
    for w,h in sizes:
        page.set_viewport_size(dict(width=w,height=h))
        wait()
        row=dict(size=[w,h],samples=[],origin=origin)
        def capture(step):
            expect(page.locator('#inspect-arrival-text')).to_contain_text('next frequency')
            camera=page.evaluate('visit')
            sample=project(page.evaluate(public.PIXELS),camera)
            frame=dict(step=step,camera=camera,view=page.evaluate(GEOMETRY),sample=sample)
            if step=='send' and w in (1120,320,844):
                name=('trial' if trial else 'original')+f'-{w}.jpg'
                frame.update(file=name,sha256=digest(page.screenshot(path=ROOT/name,quality=93)))
            row['samples'].append(frame)
        for label in ('Find book five','Shelf','Four','Ring','Signal','Window','Send'):
            press('inspect-story',label)
        capture('send')
        row['walk']=page.evaluate(WALK)
        press('inspect-expand')
        capture('expand')
        press('inspect-expand')
        press('inspect-magnify')
        capture('unzoom')
        press('inspect-magnify')
        capture('again')
        press('inspect-story-other','Book')
        row['book']=page.evaluate('visit')
        press('inspect-story','Send')
        capture('revisit')
        # A manual north reset followed by zoom out and in must stay at zero.
        press('inspect-heading')
        row['north']=[page.evaluate('visit')]
        for _ in range(2):
            press('inspect-magnify')
            row['north'].append(page.evaluate('visit'))
        press('inspect-frontline','Return to start')
        row['returned']=page.evaluate('visit')
        rows.append(row)
        print('trial' if trial else 'original',w,[(r['sample']['stitch'].count(None),r['sample']['margin']) for r in row['samples']],flush=True)
    for _ in range(3):
        press('inspect-frontline')
    press('inspect-crew')
    crew=page.evaluate('visit')
    press('inspect-magnify')
    crewZoom=page.evaluate('visit')
    press('inspect-close')
    page.close()
    assert not errors and bool(hits)==trial,(errors,hits)
    return dict(revision=revision,crew=crew,crewZoom=crewZoom,rows=rows,errors=errors,intercepted=len(hits))


def capture(url):
    from playwright.sync_api import sync_playwright
    ROOT.mkdir(exist_ok=True,parents=True)
    body=urlopen(url.rstrip('/')+'/frontline-tour.js',timeout=10).read()
    assert body.count(OLD)==1
    edit=body.replace(OLD,NEW)
    report=dict(source=digest(body),trial=digest(edit),runs={})
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for key in ('original','trial'):
            report['runs'][key]=[run(browser,url,key=='trial',touch,edit)for touch in (False,True)]
    report['matches']=summarize(report)
    public.write(ROOT/'report.json',report)


def assess(r):
    s=r['sample']
    w,h=s['surface']
    expected=project(dict(surface=s['surface'],crop=s['crop']),r['camera'])
    assert expected['bounds']==s['bounds'] and expected['margin']==s['margin']
    left,top,right,bottom=s['bounds']
    assert abs(s['margin']-min(left,top,w-right,h-bottom))<.002
    assert len(s['stitch'])==len(s['colours'])==9
    assert len(s['tails'])==2 and len(s['knobs'])==3
    count=0
    for overlay,(stitch,gap) in zip(s['stitch'],s['colours'],strict=True):
        if not overlay:
            assert stitch
            if gap and stitch[1]-gap[1]>=48:
                count+=1
    return (s['stitch'].count(None),count,s['tails'].count(None),s['knobs'].count(None))


def summarize(report):
    def summary(r):
        visible,strong,tips,knobs=assess(r)
        return dict(centres=visible,strong=strong,tips=tips,knobs=knobs,
                    margin=r['sample']['margin'],height=r['sample']['surface'][1])
    comparisons=[]
    for base,pilot in zip(report['runs']['original'],report['runs']['trial'],strict=True):
        for a,b in zip(base['rows'],pilot['rows'],strict=True):
            item=dict(size=a['size'])
            for name,record in [('original',a),('trial',b)]:
                item[name]={r['step']:summary(r) for r in record['samples'] if r['step'] in STEPS[:3]}
            comparisons.append(item)
    return comparisons


def verify():
    d=public.read(ROOT/'report.json')
    assert d['trial']!=d['source'] and d['matches']==summarize(d)
    revision=public.read(public.ROOT/'tour.json')['builds']['after'][0]['revision']
    def pose(zoom,trial=False,yaw=None):
        return public.pose(dict(x=-10.839,y=0,z=-16.337,zoom=zoom,crouch=zoom and not trial,
                                yaw=yaw if yaw is not None else TRIAL if trial else DEFAULT))
    for key,is_trial in [('original',False),('trial',True)]:
        sizes=[]
        for batch in d['runs'][key]:
            assert batch['revision']==revision and not batch['errors']
            assert bool(batch['intercepted'])==is_trial
            assert public.pose(batch['crew'])==pose(False)
            assert public.pose(batch['crewZoom'])==pose(True)
            for row in batch['rows']:
                w,h=row['size']
                sizes.append((w,h))
                assert public.pose(row['origin'])==public.pose(row['returned'])
                assert row['book']['x']==-1.3 and row['book']['z']==-17
                assert [public.pose(q) for q in row['north']]==[pose(z,is_trial,0) for z in (True,False,True)]
                assert row['walk']['clearance']>=2 and abs(row['walk']['metres']-1)<1e-6
                for step,r in zip(STEPS,row['samples'],strict=True):
                    assert r['step']==step and r['view']['size']==[w,h]
                    assert public.pose(r['camera'])==pose(step!='unzoom',is_trial)
                    visible,strong,tips,knobs=assess(r)
                    assert r['view']['visible'] and r['view']['overflow']==r['view']['scroll']==0
                    assert knobs==3
                    if is_trial or step=='unzoom':
                        assert visible==9 and tips==2 and r['sample']['margin']>2
                        if step!='unzoom':
                            assert strong==9
                    else:
                        assert visible==strong==(5 if w in (844,915) else 0)
                        assert tips==(2 if w in (844,915) else 0)
                        assert r['sample']['margin']<0
                    if step=='send' and w in (1120,320,844):
                        assert r['file']==f'{key}-{w}.jpg'
                        path=ROOT/r['file']
                        assert digest(path.read_bytes())==r['sha256']
                        with Image.open(path) as image:
                            assert image.size==(w,h)
                            image.verify()
                    if step in ('again','revisit'):
                        assert r['sample']==row['samples'][0]['sample']
        assert tuple(sizes)==SIZES
    for original,trial in zip(d['runs']['original'],d['runs']['trial'],strict=True):
        for a,b in zip(original['rows'],trial['rows'],strict=True):
            assert a['book']==b['book']
            assert [r['view'] for r in a['samples']]==[r['view'] for r in b['samples']]
            print(a['size'],assess(a['samples'][0]),'to',assess(b['samples'][0]))
    print('Verified five paired Send views, zoom, heading, return, Crew and three photo pairs.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['capture','verify'])
    parser.add_argument('--url',default='http://127.0.0.1:7274')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='capture':
        capture(args.url)
    verify()
