"""Visit the transmitter, the passenger and both atlas photographs."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json
import shutil

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/shutter/watch'
WORLD='kestrel-cableway'
SIZES=((1120,790),(320,568),(390,844),(740,360),(915,412))
STEPS=('field','radio','shutter','watch','lamp','album','return')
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
  const points={
    mitten:sample(-7.496,1.108,-16.108),
    badge:sample(-7.501,1.0711,-16.26568),
    shutter:sample(-7.467,1.119,-17.0275),
    lamp:sample(22.119,7.6884375,-14.65),
    glove:sample(21.833,7.7134375,-14.642)
  };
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
    page.wait_for_function("window.arena?.world==='kestrel-cableway' && window.visit?.zoom===false")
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
    press('frontline')
    inspect('field')
    press('crew')
    inspect('radio')
    expect(page.locator('#inspect-platform')).to_have_text('Rescue watch')
    press('magnify')
    inspect('shutter')
    press('magnify')
    press('platform')
    inspect('watch')
    press('magnify')
    inspect('lamp')
    press('magnify')
    press('platform')
    press('district')
    press('frontline')
    press('frontline')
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
    assert caption in rows['radio']['clue']
    inspect('album')
    control('atlas-visit')
    expect(page.locator('#inspect-arrival-text')).to_have_text(rows['radio']['clue'])
    page.wait_for_function("window.visit && Math.abs(visit.x+10.328)<.01")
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
    assert rows['radio']['pose']==rows['return']['pose']
    for step in ('radio','shutter','return'):
        assert rows[step]['clue']=='Rescue gondola · '+data['caption']
        assert rows[step]['points']['shutter']['clear']
    for step in ('radio','return'):
        points=rows[step]['points']
        assert points['mitten']['clear'] and points['badge']['clear']
        if final:
            assert points['mitten']['rgb'][0]>150>points['mitten']['rgb'][1]
            assert points['badge']['rgb'][0]>190 and points['badge']['rgb'][1]>165
        else:
            assert points['mitten']['rgb'][0]<75 and points['badge']['rgb'][0]<75
    lamp=rows['lamp']['points']['lamp']
    assert rows['lamp']['pose']['zoom'] and lamp['clear'] and lamp['rgb'][0]>160
    assert rows['lamp']['clue'].startswith('Rescue watch')
    if final:
        assert 'Choose Rescue watch' in data['caption']
    return {s:rows[s]['surface'] for s in ('radio','shutter','lamp','return')}


def compare(a,b):
    assert a['size']==b['size']
    for k,row in a['rows'].items():
        other=b['rows'][k]
        assert other['pose']==row['pose']
        assert other['surface'][0]==row['surface'][0] and other['surface'][1]>=row['surface'][1]
        if k not in ('radio','shutter','return'):
            assert other['clue']==row['clue']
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
    print('Five radio and lamp routes. Atlas returns and 21 photo pairs verified.')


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
