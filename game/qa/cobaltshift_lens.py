"""Check the visible Kiln story panel at eight browser sizes including the expand control."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from cobaltshift_tour import PIXELS, OBSERVE, sync_playwright, expect, WORLD, write
from cobaltshift_frames import SIZES

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/cobaltshift/lens'
MEASURE="""() => {
  const canvas=document.querySelector('#inspect-view');
  const {width:w,height:h}=canvas, box=canvas.getBoundingClientRect();
  const action=document.querySelector('#inspect-expand').getBoundingClientRect();
  const {x,z,y,yaw,zoom,crouch}=visit;
  const c=Math.cos(yaw),s=Math.sin(yaw);
  const focal=Math.min(.77*w,1.25*h)*(zoom?2:1);
  const mesh=kiln.meshes.find(m=>m.id==='frontline-salvage');
  const kit=kiln.instances.find(p=>p.mesh===mesh.id);
  const shapes={tags:[],ties:[],brace:[]};
  for(const {indices,material} of mesh.faces){
    const local=indices.map(i=>mesh.vertices[i].map((v,j)=>v*kit.scale[j]));
    if(!local.every(([u,v,d])=>v>1.42&&v<1.82&&u>.05&&u<1.01&&d<-.479))continue;
    let name;
    if(material==='smCobalt'||material==='smGold')name='tags';
    else if(material==='fyTape')name='ties';
    else if(material==='fyBone'&&local.every(p=>p[1]<1.7))name='brace';
    else continue;
    for(const [u,v,d] of local){
      const dx=u+kit.position[0]-x,dz=d+kit.position[2]-z;
      const scale=focal/(s*dx+c*dz);
      const px=box.left+box.width*(.5+scale*(c*dx-s*dz)/w);
      const py=box.top+box.height*(.5+scale*(y+1.33-(crouch?.38:0)-v)/h);
      shapes[name].push([px,py]);
    }
  }
  const parts={};
  for(const [key,points] of Object.entries(shapes)){
    const xs=points.map(p=>p[0]),ys=points.map(p=>p[1]);
    const l=Math.min(...xs),r=Math.max(...xs),t=Math.min(...ys),b=Math.max(...ys);
    const gap=Math.min(l-Math.max(0,box.left),Math.min(box.right,innerWidth)-r,
                       t-Math.max(0,box.top),Math.min(box.bottom,innerHeight)-b);
    const overlap=action.width>0&&l<action.right&&action.left<r&&t<action.bottom&&action.top<b;
    parts[key]={vertices:points.length,margin:+gap.toFixed(2),overlap};
  }
  return {canvas:[w,h],pose:visit,parts};
}"""


def record(browser,url,w,h):
    touch=w<=768 or h<410
    page=browser.new_page(viewport=dict(width=w,height=h),is_mobile=touch,has_touch=touch,
                          reduced_motion='reduce')
    page.set_default_timeout(12000)
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(url.rstrip('/')+'/?world='+WORLD,wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    page.evaluate(OBSERVE.replace('window.visit =','window.kiln=this.scene;window.heading=args[1];window.visit ='))
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key',WORLD,timeout=20000)

    def press(key):
        button=page.locator('#inspect-'+key)
        if touch:
            button.tap()
        else:
            button.press('Enter')

    press('lobby')
    page.wait_for_function("window.arena?.world==='kiln-arcade' && window.visit?.zoom===false")
    press('story')
    expect(page.locator('#inspect-arrival-text')).to_contain_text('Night furnaces')
    states={}
    for name,buttons in [('start',[]),('expanded',['expand']),('wide',['expand','magnify']),('back',['magnify'])]:
        for key in buttons:
            press(key)
        page.wait_for_function('zoom=>visit.zoom===zoom&&Math.abs(visit.x+7.737)<1e-5',arg=name!='wide')
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
        assert page.evaluate('heading===visit.yaw')
        shot=page.evaluate(MEASURE)
        shot['samples']=page.evaluate(PIXELS,name)
        if w in (390,844) and name in ('start','expanded'):
            path=ROOT/f'{w}-{name}.jpg'
            shot['sha256']=sha256(page.screenshot(path=path,quality=94)).hexdigest()
        states[name]=shot
    revision=page.evaluate('arena.mapRevision')
    page.close()
    assert not errors,errors
    return dict(screen=[w,h],revision=revision,states=states)


def verify(rows):
    assert [tuple(r['screen']) for r in rows]==SIZES
    revision=json.loads((ROOT.parent/'atlas.json').read_bytes())['sectors'][WORLD]['after']
    for row in rows:
        assert row['revision']==revision
        assert list(row['states'])==['start','expanded','wide','back']
        assert all(
            row['states']['start'][k]==v for k,v in row['states']['back'].items())
        for name,shot in row['states'].items():
            pose=shot['pose']
            assert not pose['crouch'] and pose['y']==(.31 if pose['zoom'] else 0)
            assert pose['zoom']==(name!='wide')
            for key,count in (('tags',48),('ties',16),('brace',13)):
                shape=shot['parts'][key]
                assert shape['vertices']==count,(key,shape)
                assert shape['margin']>=15 and not shape['overlap'],(name,key,shape)
            if 'sha256' in shot:
                assert sha256((ROOT/f"{row['screen'][0]}-{name}.jpg").read_bytes()).hexdigest()==shot['sha256']
            samples=shot['samples']
            assert list(map(len,samples['diamonds']))==[1,2,3] and len(samples['ties'])==2
            assert all(p is not None and p['rgb'][0]>p['rgb'][1]>p['rgb'][2] for p in sum(samples['diamonds'],[])+samples['ties']),(row['screen'],name,samples)
    print(len(rows),'sizes, 32 poses')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url')
    args=parser.parse_args()
    path=ROOT/'comparison.json'
    if args.url:
        ROOT.mkdir(parents=True,exist_ok=True)
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
            results=[]
            for w,h in SIZES:
                row=record(browser,args.url,w,h)
                print(w,row['states']['start']['parts'],flush=True)
                results.append(row)
        verify(results)
        write(path,results)
    verify(json.loads(path.read_bytes()))
