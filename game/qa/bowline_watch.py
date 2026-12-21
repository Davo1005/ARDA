"""Check the cut of the sails in both zoom modes and the atlas."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json
import shutil

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/bowline/watch'
WORLD='cape-town'
SIZES=((1120,790),(320,568),(390,844),(740,360),(915,412))
STEPS=('story','crew','zoom','patch','album','return')
WATCH="""()=>{
  const c=document.getElementById('inspect-view'),ctx=c.getContext('2d'),p=visit,
      w=c.width,h=c.height,f=Math.min(.77*w,1.25*h)*(p.zoom?2:1),eye=p.y+1.33-(p.crouch?.38:0),
      sn=Math.sin(p.yaw),cs=Math.cos(p.yaw),bound=c.getBoundingClientRect();
  function sample(u,v,s){
    const x=u-p.x,z=s-p.z,depth=x*sn+z*cs,
      i=Math.floor(w/2+f*(x*cs-z*sn)/depth),j=Math.floor(h/2-f*(v-eye)/depth);
    if(depth<=0||i<0||i>=w||j<0||j>=h)return null;
    const target=document.elementFromPoint(bound.x+(i+.5)*bound.width/w,bound.y+(j+.5)*bound.height/h);
    return {i,j,rgb:[...ctx.getImageData(i,j,1,1).data].slice(0,3),clear:target===c};
  }
  const points=[.056,.228,.394].flatMap(cx=>[[-.064,.43],[.063,.262]].map(
    ([dx,dy])=>sample(-5+2.75*cx+dx*.315,1.347+dy*.315,-17.552)));
  return {pose:p,surface:[w,h],points,clue:document.querySelector('#inspect-arrival-text').innerText};
}"""


def write(p,obj):
    p.write_bytes((json.dumps(obj,indent=2,ensure_ascii=False)+'\n').encode())


def read(p):
    return json.loads(p.read_bytes())


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def route(browser,url,folder,w,h):
    from platform_tour_check import OBSERVE
    from playwright.sync_api import expect
    touch=w!=1120
    page=browser.new_page(viewport=dict(width=w,height=h),has_touch=touch,is_mobile=touch,reduced_motion='reduce')
    page.set_default_timeout(9000)
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.goto(url.rstrip('/')+'/?world='+WORLD,wait_until='domcontentloaded')
    def press(name):
        button=page.locator('#inspect-'+name)
        button.tap()if touch else button.press('Enter')
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
    page.locator('#arda-intro-skip').click()
    page.evaluate(OBSERVE)
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key',WORLD)
    press('lobby')
    page.wait_for_function("window.arena?.world==='cape-town' && window.visit?.zoom===false")
    original=page.evaluate('visit')
    rev=page.evaluate('arena.mapRevision')
    rows={}
    def inspect(step):
        row=page.evaluate(WATCH)
        if w in (320,1120,740):
            row['file']=step+'-'+str(w)+'.jpg'
            page.screenshot(path=folder/row['file'],quality=94)
            row['digest']=digest(folder/row['file'])
        rows[step]=row
    press('story')
    inspect('story')
    press('frontline')
    for _ in range(3):
        press('frontline')
    press('crew')
    inspect('crew')
    press('magnify')
    inspect('zoom')
    press('magnify')
    press('platform')
    inspect('patch')
    press('platform')
    press('district')
    press('frontline')
    returned=page.evaluate('visit')
    assert all(abs(original[k]-returned[k])<1e-9 for k in original)
    def control(name):
        button=page.locator('#'+name)
        button.tap()if touch else button.press('Enter')
    control('journal-toggle')
    control('journal-atlas-open')
    expect(page.locator('#atlas-world')).to_have_value(WORLD)
    for k in ('front','machine','crew'):
        control('atlas-'+k)
        page.wait_for_function("!document.querySelector('#atlas-photo').classList.contains('atlas-loading')")
        for name in ('then','split','now'):
            control('atlas-'+name)
            expect(page.locator('#atlas-range')).to_have_value(dict(then='100',split='50',now='0')[name])
    caption=page.locator('#atlas-note').evaluate('n=>n.lastChild.nodeValue')
    assert caption in rows['crew']['clue']
    inspect('album')
    control('atlas-visit')
    expect(page.locator('#inspect-arrival-text')).to_have_text(rows['crew']['clue'])
    page.wait_for_function("window.visit && Math.abs(visit.x+4.839)<.01")
    inspect('return')
    assert not errors
    page.close()
    return dict(size=[w,h],revision=rev,rows=rows,caption=caption,errors=errors,restored=True)


def capture(url,folder,sizes=SIZES):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for w,h in sizes:
            data=route(browser,url,folder,w,h)
            write(folder/f'screen-{w}.json',data)
            print(w,data['caption'],flush=True)

def evaluate(data,final):
    rows=data['rows']
    assert not data['errors'] and data['restored'] and tuple(rows)==STEPS
    assert rows['crew']['pose']==rows['return']['pose']
    assert rows['story']['pose']==rows['zoom']['pose']
    assert rows['story']['pose']['zoom'] and rows['story']['pose']['crouch']!=final
    assert rows['patch']['clue'].startswith('Sail patches')
    points={s:sum(1 for p in rows[s]['points'] if p and p['clear']) for s in ('story','crew','zoom','return')}
    if final:
        assert set(points.values())=={6},points
    return points


def compare(a,b):
    assert a['size']==b['size']
    for k,row in a['rows'].items():
        other=b['rows'][k]
        expected=row['pose'].copy()
        if k in ('story','zoom'):
            expected['crouch']=False
        assert other['pose']==expected
        assert other['surface']==row['surface'] and other['clue']==row['clue']
    return dict(size=a['size'],before=evaluate(a,False),after=evaluate(b,True))


def seal(folder):
    import gzip
    ROOT.mkdir(exist_ok=True,parents=True)
    builds={}
    for stage in ('before','after'):
        src=folder/stage
        builds[stage]=[]
        for w,h in SIZES:
            data=read(src/f'screen-{w}.json')
            builds[stage].append(data)
            for row in data['rows'].values():
                if 'file' in row:
                    shutil.copyfile(src/row['file'],ROOT/(stage+'-'+row['file']))
    proof=ROOT/'samples.json.gz'
    proof.write_bytes(gzip.compress(json.dumps(builds,ensure_ascii=False).encode(),mtime=0))
    write(ROOT/'report.json',dict(samples=digest(proof),
          sizes=[compare(a,b) for a,b in zip(builds['before'],builds['after'],strict=True)]))


def verify():
    import gzip
    report=read(ROOT/'report.json')
    proof=ROOT/'samples.json.gz'
    assert digest(proof)==report['samples']
    data=json.loads(gzip.decompress(proof.read_bytes()))
    assert [tuple(t['size']) for t in data['after']]==list(SIZES)
    for i,(a,b) in enumerate(zip(data['before'],data['after'],strict=True)):
        assert report['sizes'][i]==compare(a,b)
        for side,d in [('before',a),('after',b)]:
            for row in d['rows'].values():
                if 'file' in row:
                    assert digest(ROOT/(side+'-'+row['file']))==row['digest']
    print('Five sail views. Atlas returns and 18 photo pairs verified.')


def live(url,folder):
    capture(url,folder,((320,568),))
    d=read(folder/'screen-320.json')
    sizes=evaluate(d,True)
    assert sizes==read(ROOT/'report.json')['sizes'][1]['after']
    return dict(revision=d['revision'],sizes=sizes,restored=d['restored'],browserErrors=d['errors'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action')
    parser.add_argument('folder',type=Path,nargs='?')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='verify':
        verify()
    elif args.action=='seal':
        seal(args.folder)
        verify()
    else:
        capture(args.action,args.folder)
