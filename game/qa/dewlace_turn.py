"""Compare the shipped Water tug controls with the stand-alone Cobaltshift lens trial."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import gzip
import json
import math
from dewlace_turn_build import client
from urllib.request import urlopen

import cobaltshift_frames as reference

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/dewlace/turn'
DELTA=.026-.18952093661032016
OBSERVE="""async () => {
  const {ArenaView}=await import('/arena.js'),{SoloCamera}=await import('/solo-camera.js');
  const step=SoloCamera.prototype.step,draw=ArenaView.prototype.render;
  window.framesSeen=[];
  SoloCamera.prototype.step=function(...args){
    const pose=step.apply(this,args);
    window.lastPose={...pose};
    return pose;
  };
  ArenaView.prototype.render=function(p,players,heading,...args){
    const result=draw.call(this,p,players,heading,...args);
    if(this.canvas.id==='inspect-view'){
      const state={x:p.x,z:p.z,eye:p.y+1.33-(p.crouching?.38:0),yaw:p.yaw,heading,
        zoom:this.exploreMagnified,raw:lastPose.yaw,revision:this.layout.mapRevision};
      window.currentPose=state;
      queueMicrotask(()=>{
        state.compass=document.querySelector('#inspect-heading').textContent;
        framesSeen.push(state);
      });
    }
    return result;
  };
}"""


def snap(page,directory,width,stage,point):
    from PIL import Image
    with page.expect_download() as pending:
        source=page.evaluate("""()=>{
          const raw=document.querySelector('#inspect-view').toDataURL('image/png');
          document.querySelector('#inspect-postcard').click();
          return raw.split(',')[1];
        }""")
    card=pending.value.path().read_bytes()
    with Image.open(BytesIO(card))as image,Image.open(BytesIO(b64decode(source)))as frame:
        assert image.width==frame.width and image.height>frame.height
        assert frame.convert('RGB').tobytes()==image.crop((0,0,*frame.size)).convert('RGB').tobytes()
        dimensions=list(image.size)
    filename=f'{stage}-{width}-{point}.png'
    (directory/filename).write_bytes(card)
    return dict(file=filename,size=dimensions,sha256=sha256(card).hexdigest())


def run(browser,url,size,tag,out):
    from playwright.sync_api import expect
    w,h=size
    touch=w<600
    page=browser.new_page(viewport=dict(width=w,height=h),is_mobile=touch,has_touch=touch,
                          reduced_motion='reduce',accept_downloads=True)
    page.set_default_timeout(10000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url.rstrip('/')+'/?world=harbor',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    page.evaluate(OBSERVE)
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key','harbor',timeout=20000)
    rows={}
    def press(key):
        control=page.locator('#inspect-'+key)
        control.tap() if touch else control.press('Enter')

    def record(point,save=False):
        state=page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(currentPose))))')
        if save:
            state['postcard']=snap(page,out,w,tag,point)
        rows[point]=state
        return state

    def action(code,predicate):
        view=page.locator('#inspect-view')
        view.focus()
        page.evaluate('()=>{framesSeen.length=0}')
        if touch:
            button=page.locator('[data-key="'+code+'"]')
            pos=button.bounding_box()
            finger=dict(x=pos['x']+pos['width']/2,y=pos['y']+pos['height']/2)
            cdp=page.context.new_cdp_session(page)
            cdp.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[finger]))
        else:
            page.keyboard.down(code)
        try:
            page.wait_for_function(predicate)
        finally:
            if touch:
                cdp.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
                cdp.detach()
            else:
                page.keyboard.up(code)

    press('lobby')
    page.wait_for_function('window.currentPose?.zoom===false')
    record('origin')
    press('story')
    page.wait_for_function('currentPose.zoom && Math.abs(currentPose.x+3.529)<.00001')
    record('entry',True)
    action('ArrowRight','currentPose.raw>.43')
    record('turn',True)
    press('magnify')
    record('wide')
    press('magnify')
    record('back')
    press('heading')
    record('north')
    action('ArrowUp','Math.abs(currentPose.z+7.99)>.01')
    rows['first']=page.evaluate('framesSeen.find(s=>Math.abs(s.z+7.99)>.0000001)')
    record('walk',True)
    press('frontline')
    expect(page.locator('#inspect-story')).to_have_text('Follow the sand')
    record('restored')
    page.close()
    assert not errors,errors
    return dict(screen=list(size),input='touch' if touch else 'keyboard',rows=rows)


def verify_steps(data,root):
    for tag in ('shipped','trial','adjusted'):
        for entry in data[tag]:
            rows=entry['rows']
            assert rows['origin']==rows['restored']
            assert rows['entry']['zoom'] and rows['turn']['zoom'] and rows['back']['zoom']
            assert not rows['wide']['zoom']
            assert rows['turn']['raw']>.43
            for name,row in rows.items():
                assert row['revision']==data['revision'] and math.isclose(row['yaw'],row['heading'],abs_tol=1e-9)
                index=math.floor(row['heading']*4/math.pi+.5)%8
                assert row['compass']=='Facing '+('N','NE','E','SE','S','SW','W','NW')[index],(name,row)
                expected=DELTA if tag=='trial' and name in ('entry','turn','back','north') else 0
                assert abs(row['heading']-row['raw']-expected)<1e-7,(tag,name,row)
                if 'postcard' in row:
                    card=row['postcard']
                    assert sha256((root/card['file']).read_bytes()).hexdigest()==card['sha256']
            assert math.isclose(rows['back']['heading'],rows['turn']['heading'],abs_tol=1e-8)
            assert abs(rows['north']['raw'])<1e-8
            assert rows['first']['z']>-7.99 and rows['first']['heading']==0
            if tag=='adjusted':
                assert abs(rows['turn']['heading']-rows['wide']['heading'])<1e-8
                assert abs(rows['entry']['heading']-.026)<1e-8
                for key in ('first','walk'):
                    moved=rows[key]
                    t=min(1,math.hypot(moved['x']+3.529,moved['z']+7.99)/1.2)
                    assert abs(moved['eye']-(1.33-.34*(1-t*t*(3-2*t))))<1e-7,moved
            else:
                assert rows['walk']['eye']==1.33
            print(tag,entry['screen'],rows['north']['heading'],rows['first']['heading'])


def sweep(folder,tag):
    expected=json.loads(gzip.decompress((reference.ROOT/'visits.json.gz').read_bytes()))
    records=[]
    for size,saved in zip(reference.SIZES,expected,strict=True):
        data=json.loads((folder/f'candidate-{size[0]}.json').read_bytes())
        check_pose(size,data,saved['trial'])
        for item in data['records']:
            if 'photo' in item:
                path=folder/item['photo']
                assert reference.digest(path.read_bytes())==item['sha256']
                filename=tag+'-'+item['photo']
                (ROOT/filename).write_bytes(path.read_bytes())
                item['photo']=filename
        records.append(data)
    return records


def check_pose(size,data,saved):
    # Only the final binary digit differs between the literal 0.026 and the old
    # sum of the crew angle and a relative offset. Keep the complete projections.
    def canonical(value):
        if isinstance(value,list):
            return [canonical(item)for item in value]
        if isinstance(value,dict):
            return {key:round(item,14) if key=='yaw' else canonical(item)for key,item in value.items()}
        return value
    assert data['revision']==saved['revision']
    reference.compare_visit(size,canonical(data),canonical(saved))


def seal(folder,adjusted):
    ROOT.mkdir(exist_ok=True,parents=True)
    data=json.loads((folder/'visits.json').read_bytes())
    verify_steps(data,folder)
    for k in ('shipped','trial','adjusted'):
        for run in data[k]:
            for row in run['rows'].values():
                if 'postcard' in row:
                    name=row['postcard']['file']
                    (ROOT/name).write_bytes((folder/name).read_bytes())
    records={'trial':sweep(folder,'trial'),'adjusted':sweep(adjusted,'adjusted')}
    raw=gzip.compress(json.dumps(records,separators=(',',':')).encode(),mtime=0)
    (ROOT/'fixed-poses.json.gz').write_bytes(raw)
    data['sha256']=reference.digest(raw)
    (ROOT/'visits.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())


def verify():
    data=json.loads((ROOT/'visits.json').read_bytes())
    verify_steps(data,ROOT)
    raw=(ROOT/'fixed-poses.json.gz').read_bytes()
    assert reference.digest(raw)==data['sha256']
    results=json.loads(gzip.decompress(raw))
    expected=json.loads(gzip.decompress((reference.ROOT/'visits.json.gz').read_bytes()))
    for key in ('trial','adjusted'):
        for size,run,saved in zip(reference.SIZES,results[key],expected,strict=True):
            check_pose(size,run,saved['trial'])
            for item in run['records']:
                if 'photo' in item:
                    assert reference.digest((ROOT/item['photo']).read_bytes())==item['sha256']
    print('Matched all eight layouts on both private builds.')


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--before')
    parser.add_argument('--trial')
    parser.add_argument('--adjusted')
    parser.add_argument('--scratch',type=Path)
    parser.add_argument('--sweep',action='store_true')
    parser.add_argument('--seal',action='store_true')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.seal:
        seal(args.scratch,args.scratch.parent/'fixed-out')
        verify()
        return
    if args.sweep:
        from playwright.sync_api import sync_playwright
        fixed=args.scratch.parent/'fixed-out'
        reference.check_candidate(args.trial,args.scratch)
        fixed.mkdir(exist_ok=True,parents=True)
        with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
            for size in reference.SIZES:
                data=reference.capture(browser,args.adjusted,size,True,fixed,route_scripts=False)
                (fixed/f'candidate-{size[0]}.json').write_text(json.dumps(data),encoding='utf8')
    if args.trial:
        from playwright.sync_api import sync_playwright
        out=args.scratch
        out.mkdir(exist_ok=True,parents=True)
        scripts={}
        for name,args_pair in reference.PATCH.items():
            old,new=[urlopen(server.rstrip('/')+'/'+name,timeout=8).read()for server in (args.before,args.trial)]
            changed=old.decode().replace(*args_pair)
            if name=='client.js':
                changed=changed.replace(*reference.OUTPUT)
            assert changed.encode()==new and new!=old
            adjusted=urlopen(args.adjusted.rstrip('/')+'/'+name,timeout=8).read()
            expected=client(old.decode(),True).encode() if name=='client.js' else new
            assert expected==adjusted
            scripts[name]=[sha256(v).hexdigest()for v in (old,new,adjusted)]
        data=dict(scripts=scripts)
        with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
            for tag,url in [('shipped',args.before),('trial',args.trial),('adjusted',args.adjusted)]:
                data[tag]=[]
                for size in [(1120,790),(320,568)]:
                    data[tag].append(run(browser,url,size,tag,out))
                    (out/'visits.json').write_text(json.dumps(data,indent=2),encoding='utf8')
        data['revision']=data['shipped'][0]['rows']['entry']['revision']
        verify_steps(data,out)
        (out/'visits.json').write_text(json.dumps(data,indent=2),encoding='utf8')
    else:
        verify()


if __name__=='__main__':
    main()
