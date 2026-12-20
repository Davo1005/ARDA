"""Review the three individual forged shafts on the firing and return views."""
import argparse
import base64
import hashlib
import io
import math
from pathlib import Path
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright
from equipment_comparison import LOAD,OPEN
from brassline_edges import read,write,ARCHIVE

ROOT=ARCHIVE/'quillfire/edges'
WORK=Path('.local-check/quillfire-edges')
BASE='http://127.0.0.1:5081'
SETUP="""
  const crew=t.crewView(k,s),display=t.machineLog(k,s),cover=t.coverView(k,s);
  const story=t.fieldStory(k,crew,cover,display);
  const poses={jars:crew,kilns:display.alternate,return:t.returnCrossing(k,s)};
  const shots=story.views.filter(v=>v.kiln==='fired' && !v.glaze);
  if(shots.length!==2)throw Error('Firing views changed');
  poses.right=shots.find(p=>p.name==='Feather kiln');
  const shapes=s.meshes.flatMap(m=>{
    const faces=m.faces.filter(f=>f.material==='rkNick').map(f=>f.indices.map(j=>m.vertices[j]));
    return faces.length?[{id:m.id,faces}]:[];
  });
"""


def projection(faces,pose):
    """Sample the actual polygon scanlines before any depth comparison or scaling."""
    assert abs(pose['yaw']-math.pi/2)<1e-8 and pose['y']==0
    result=[]
    for v in faces:
        p=[(320-(z-pose['z'])*450/(x-pose['x']),180-(y-1.33)*450/(x-pose['x'])) for x,y,z in v]
        assert min(x for x,y in p)>365  # Outside SoftwareWorld's central multisample area.
        rows=[]
        for j in range(360):
            xs=[x+(u-x)*(j+.5-y)/(w-y) for (x,y),(u,w) in zip(p,p[1:]+p[:1]) if (y<=j+.5)!=(w<=j+.5)]
            if xs:
                width=math.ceil(max(xs)-.5)-math.ceil(min(xs)-.5)
                rows.append(width)
        result.append(dict(points=p,samplesByRow=rows,centres=sum(rows)))
    return result


# A diagnostic frame changes only these faces' material. The RGB channels encode
# the three bands in authoring order, including the clipped facets on both jars.
CAPTURE="""async ({poses,mode,jar})=>{
  const s=view.scene,gpu=view.depot,canvas=mode==='canvas';
  if(canvas)view.depot=null;
  function set(scene){
    view.scene=scene;view.software=null;
    if(!canvas){gpu.setScene(scene,'gyumri');gpu.lastView=null;gpu.stillReady=false;}
  }
  const names=['probeA','probeB','probeC'];
  let groups=0,n=0;
  const meshes=s.meshes.map(m=>{
    if(m.id!==(jar?'frontline-salvage':'rekindle-firebox'))return m;
    const faces=m.faces.map((f,i)=>{
      if(f.material!=='rkNick')return f;
      const [x,y]=m.vertices[f.indices[0]];
      if(jar && (x>=0 || y<.6)) return f;
      if(m.faces[i-1]?.material!=='rkNick')groups++;
      n++;
      return {...f,material:names[(groups-1)%3]};
    });
    return {...m,faces};
  });
  if(groups!==(jar?6:3) || n!==(jar?24:3))throw Error('Check shaft groups '+groups+' '+n);
  function tint(on){
    const materials={...s.materials};
    names.forEach((id,i)=>{materials[id]={color:on?['#ff0000','#00ff00','#0000ff'][i]:'#000000'};});
    set({...s,materials,meshes});
  }
  const tests=[],photos={},rows=[];
  for(const [id,p] of Object.entries(poses)){
    if((id==='jars')!==jar)continue;
    for(const z of [1,2]){
      for(const d of (jar||id==='right'?[1]:[1,.5,0]))tests.push({id,p,z,d,offset:0});
      for(const offset of [-4,-2,2,4])tests.push({id,p,z,d:1,offset});
      if(id==='right')tests.push({id,p,z,d:1,offset:0,lit:true});
    }
  }
  function draw(t){
    view.environmentDetail=t.d;view.exploreMagnified=t.z===2;
    view.render({...t.p,id:'equipment-walk',kilnFired:!!t.lit,kilnStill:true},
                [],t.p.yaw+t.offset*.001,4500,false);
    const out=view.ctx.getImageData(0,0,800,450);
    if(view.canvas.width!==800||view.canvas.height!==450||!!view.depot===canvas)throw Error('Frame changed');
    return out.data;
  }
  await new Promise(r=>setTimeout(r,120));
  for(const t of tests)if(t.d===1&&!t.offset){
    draw(t);
    photos[(t.lit?'fired':t.id)+'-'+t.z+'x-'+mode+'.webp']=view.canvas.toDataURL().split(',')[1];
  }
  tint(false);const blank=tests.map(draw);tint(true);
  for(const [i,t] of tests.entries()){
    const a=blank[i],b=draw(t),hits=[0,0,0],box=hits.map(()=>[800,450,0,0]);
    for(let j=0;j<b.length;j+=4)for(let c=0;c<3;c++)if(b[j+c]-a[j+c]>38){
      const x=(j/4)%800,y=Math.floor(j/3200),q=box[c];
      q[0]=Math.min(q[0],x);q[1]=Math.min(q[1],y);
      q[2]=Math.max(q[2],x+1);q[3]=Math.max(q[3],y+1);hits[c]++;
    }
    rows.push({id:t.lit?'fired':t.id,zoom:t.z,detail:t.d,yawMrad:t.offset,hits,
      ...(t.d===1&&!t.offset?{box:box.map((q,j)=>hits[j]?q:null)}:{})});
  }
  set(s);view.depot=gpu;
  return {rows,photos};
}"""


def capture(edition,url):
    dest=ROOT/edition
    dest.mkdir(parents=True,exist_ok=True)
    WORK.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        res=page.evaluate(LOAD.replace('/* CAMERAS */',SETUP),dict(world='gyumri',weather='snow'))
        info=dict(revision=res['revision'],poses={name:{k:p[k] for k in ('x','y','z','yaw')}
                  for name,p in res['poses'].items()},modes={},files={},
                  geometry={m['id']:hashlib.sha256(str(m['faces']).encode()).hexdigest() for m in res['shapes']})
        info['projection']=projection(next(m['faces'] for m in res['shapes'] if m['id']=='rekindle-firebox'),info['poses']['return'])
        for mode in ('canvas','webgl'):
            rows=[]
            for jar in (True,False):
                sample=page.evaluate(CAPTURE,dict(poses=res['poses'],mode=mode,jar=jar))
                rows.extend(sample['rows'])
                for name,data in sample['photos'].items():
                    img=Image.open(io.BytesIO(base64.b64decode(data))).convert('RGB')
                    assert img.size==(800,450)
                    img.save(dest/name,lossless=True,method=1)
                    assert Image.open(dest/name).convert('RGB').tobytes()==img.tobytes()
                    info['files'][name]=hashlib.sha256(img.tobytes()).hexdigest()
            info['modes'][mode]=rows
            print(mode,[(r['id'],r['zoom'],r['hits']) for r in rows if 'box' in r],flush=True)
    write(WORK/(edition+'.json'),info)
    return info


def compare():
    editions={k:read(WORK/(k+'.json')) for k in ('before','after')}
    old,new=editions.values()
    assert old['poses']==new['poses'] and old['revision']!=new['revision']
    assert old['geometry'].keys()==new['geometry'].keys()
    assert [k for k in old['geometry'] if old['geometry'][k]!=new['geometry'][k]]==['rekindle-firebox']
    assert old['projection'][2]['centres']==0 and min(r['centres'] for r in new['projection'])>0
    baseline=read(ARCHIVE/'rekindle/art/return-shafts.json')
    receipt=dict(poses=old['poses'],output=[800,450],before=old['revision'],after=new['revision'],
                 geometry={k:v['geometry'] for k,v in editions.items()},
                 returnGrid={k:v['projection'] for k,v in editions.items()},pairs={},measurements={})
    for mode in ('webgl','canvas'):
        left,right=[v['modes'][mode] for v in editions.values()]
        assert len(left)==len(right)==50
        rows=receipt['measurements'][mode]=[]
        for a,b in zip(left,right):
            key={k:a[k] for k in ('id','zoom','detail','yawMrad')}
            assert all(b[k]==v for k,v in key.items()) and min(b['hits'])>0
            if key['id']=='jars':
                assert a==b
            else:
                assert all(x<y for x,y in zip(a['hits'],b['hits']))
            if key['id']=='return' and not key['yawMrad'] and mode=='canvas':
                match=[next(r['pixels'] for r in baseline[tag] if r['camera']=='return'
                            and r['zoom']==a['zoom'] and r['tier']==a['detail']) for tag in ('first','middle','third')]
                assert a['hits']==match
            if 'box' not in a:
                rows.append(dict(**key,before=a['hits'],after=b['hits']))
                continue
            name=f"{key['id']}-{key['zoom']}x-{mode}.webp"
            pair=receipt['pairs'][name]={}
            images=[]
            for (k,e),r in zip(editions.items(),(a,b)):
                img=Image.open(ROOT/k/name).convert('RGB')
                images.append(img)
                digest=hashlib.sha256(img.tobytes()).hexdigest()
                assert digest==e['files'][name]
                pair[k]=dict(sha256=digest,pixels=r['hits'],box=r['box'])
            delta=ImageChops.difference(*images)
            red,green,blue=delta.split()
            pair['changed']=800*450-ImageChops.lighter(ImageChops.lighter(red,green),blue).histogram()[0]
            pair['box']=delta.getbbox()
            assert (pair['changed']==0)==(key['id']=='jars')
            if key['id']!='jars':
                assert all(q and delta.crop(q).getbbox() for q in b['box'])
    assert len(receipt['pairs'])==20
    for k in editions:
        assert {f.name for f in (ROOT/k).glob('*.webp')}==set(receipt['pairs'])
        for zoom in (1,2):
            for mode in ('canvas','webgl'):
                files=editions[k]['files']
                assert files[f'right-{zoom}x-{mode}.webp']!=files[f'fired-{zoom}x-{mode}.webp']
    write(ROOT/'comparison.json',receipt)
    print('Verified 20 pairs, 100 camera/detail samples per publication.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('before','after','compare'))
    parser.add_argument('--url',help='Base URL of an already published local build')
    args=parser.parse_args()
    if args.action!='compare':
        capture(args.action,args.url or (BASE if args.action=='before' else 'http://127.0.0.1:7200'))
    if args.action!='before':
        compare()
