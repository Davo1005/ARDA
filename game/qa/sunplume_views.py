"""Isolate real Coalclay walking cues in the complete 640x360 Explore canvas."""
import argparse
import base64
import gzip
import hashlib
import io
import json
import math
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN
from prismline_art import LOAD

TAGS = ('east-ramp', 'deck', 'entry', 'corridor', 'turn', 'edge', 'jar', 'inspect',
        'return', 'retrace', 'east', 'return-bowl')


def plan(data, prefix):
    shots = {}
    tracks = data['tracks']
    for t in tracks:
        frames, reverse, crouch = t['frames'], t['direction']=='back', t['crouch']
        if t['team']!='cyan':
            other=next(s['frames'] for s in tracks if s['team']=='cyan' and s['crouch']==crouch
                       and t['direction']==s['direction'])
            start = 0 if reverse else prefix[str(crouch)]
            assert other[start:]==frames[start:]
            continue
        def first(leg):
            return next(f for f in frames if f['leg']==leg)
        def nearest(leg, x):
            return min((f for f in frames if f['leg']==leg),key=lambda f:abs(f['x']-x))
        def add(tag, f, yaw=None, mode='walk', check=None):
            for zoom in (1,2):
                key = f"{tag}-{'c' if crouch else 's'}-{zoom}x"
                shots[key]=dict(f, direction=t['direction'], zoom=zoom, crouch=crouch,
                    yaw=f['yaw'] if yaw is None else yaw, camera=mode, tag=tag, check=check, photo=tag in TAGS)
        if not reverse:
            add('east-ramp', first(1))
            add('deck',first(3))
            add('entry',first(5))
            add('corridor',nearest(5,6))
            p=nearest(5,9.0 if crouch else 7.4)
            add('turn',p,math.atan2(1.954-p['x'],-18.54-p['z']),'gate')
            add('edge',nearest(6,-17))
            add('jar',first(7))
            add('inspect',dict(x=-25.322,y=0,z=-19.025,tick=None),4.023461,'display')
            add('start',frames[0],check='bowl')
            start=prefix[str(crouch)]
            for i in range(22 if crouch else 13):
                add(f'edge-{i}',frames[start+i],check='key')
        else:
            add('return',first(5))
            p=nearest(5,-9.0 if crouch else -7.4)
            add('retrace',p,math.atan2(-1.954-p['x'],-18.54-p['z']),'gate')
            add('east',first(4))
            p=first(1)
            add('return-bowl',p,p['bowlAim'],'bowl')
            add('back-0',frames[0],check='key')
            add('back-1',frames[1],check='key')
    return shots



# Project the static world to a plane through the rack. Subtract every nearer
# opaque triangle from the projected hull. Only a fully covered hull lets us skip
# the GL comparison for a walking tick. The first open sliver still needs a draw.
BLOCK = """async tracks=>{
  const {worldTriangles}=await import('/depot-renderer.js');
  const {data}=worldTriangles(view.scene,view.world), triangles=[];
  const m=view.scene.meshes.find(m=>m.id==="coalclay-rack");
  const mark=m.faces.filter(f=>f.material.startsWith('rk')).flatMap(f=>f.indices.map(i=>m.vertices[i]));
  for(let i=0;i<data.length;i+=24){
    const t=[0,8,16].map(s=>Array.from(data.slice(i+s,i+s+3)));
    if(t.every(p=>p[0]>-29&&p[0]<23.5)&&t.some(p=>p[1]>.5)&&t.some(p=>p[1]<2.8)&&
       t.some(p=>p[2]>-24)&&t.some(p=>p[2]<-20))triangles.push(t);
  }
  function area(p){
    return p.reduce((a,[x,y],i)=>a+x*p[(i+1)%p.length][1]-y*p[(i+1)%p.length][0],0);
  }
  function split(p,a,b){
    const pos=[],neg=[], d=([x,y])=>(b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]);
    for(let i=0;i<p.length;i++){
      const v=p[i],w=p[(i+1)%p.length],l=d(v),r=d(w);
      (l>=0?pos:neg).push(v);
      if((l>=0)!==(r>=0)){
        const c=v.map((x,j)=>x+(w[j]-x)*l/(l-r));pos.push(c);neg.push(c);
      }
    }
    return [pos,neg];
  }
  function hull(points){
    const half=p=>{
      const chain=[];
      for(const q of p){
        while(chain.length>1&&area([chain.at(-2),chain.at(-1),q])<=0)chain.pop();
        chain.push(q);
      }
      return chain.slice(0,-1);
    };
    points.sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
    return [...half(points),...half(points.reverse())];
  }
  const weight=t=>Math.abs(area(t.map(([x,y,z])=>[y,z])));
  triangles.sort((a,b)=>weight(b)-weight(a));
  function hidden(x,y,z){
    const project=([a,b,c])=>{const q=(-31.2-x)/(a-x);return [y+(b-y)*q,z+(c-z)*q]};
    let cells=[hull(mark.map(project))];
    for(const tri of triangles){
      if(!tri.every(p=>p[0]<x-.12))continue;
      const t=tri.map(project);
      if(t.every(p=>p[1]>-22.1)||t.every(p=>p[1]<-23.05))continue;
      if(Math.abs(area(t))<1e-11)continue;
      if(area(t)<0)t.reverse();
      const next=[];
      for(let p of cells)for(let j=0;j<3&&p.length;j++){
        const [inside,out]=split(p,t[j],t[(j+1)%3]);
        if(Math.abs(area(out))>1e-10)next.push(out);
        p=inside;
      }
      cells=next;
      if(!cells.length)return true;
      if(cells.length>160)return false;
    }
    return false;
  }
  return tracks.map(frames=>frames.filter(([tick,x,y,z])=>!hidden(x,y,z)).map(t=>t[0]));
}"""

# The attribution pass collapses only the selected triangles already in the
# static WebGL buffer. It preserves all textures, shadows, batch order and
# camera clipping. Every stored photograph is captured with the original data.
MEASURE="""async poses=>{
 const v=view,{worldTriangles}=await import('/depot-renderer.js'),{gl,staticBuffer}=v.depot;
 const geo=worldTriangles(v.scene,v.world);
 const data=geo.data;
 const bits={}, faces={},points={};
 for(const [name,id,pick] of [
   ['key','coalclay-rack',f=>f.material.startsWith("rk")],
   ['copper','coalclay-rack',f=>['rkFeather','rkNick','rkEye'].includes(f.material)],
   ['bowl','eastwind-path',(f,i)=>i>=2&&i<7],
   ['yard','thread-yard',()=>true],['ramp','thread-ramp',()=>true]
 ]){
   const m=v.scene.meshes.find(m=>m.id===id);
   if(!m && ['yard','ramp'].includes(name))continue;
   const sub={...m,faces:m.faces.filter(pick)};
   points[name]=sub.faces.flatMap(f=>f.indices.map(i=>m.vertices[i]));
   const tris=worldTriangles({...v.scene,meshes:[sub],instances:v.scene.instances.filter(x=>x.mesh===id)},v.world).data;
   const sig=(arr,i)=>[0,1,2,8,9,10,16,17,18].map(j=>arr[i+j]).join();
   const positions=new Set();
   for(let i=0;i<tris.length;i+=24)positions.add(sig(tris,i));
   const copy=data.slice();
   let count=0;
   for(let i=0;i<copy.length;i+=24)if(positions.has(sig(data,i))){
      copy.copyWithin(i+8,i,i+8);copy.copyWithin(i+16,i,i+8);count++;
   }
   if(count!==tris.length/24||!count)throw Error('triangle mismatch '+id+' '+count);
   bits[name]=copy;faces[name]=[sub.faces.length,count];
 }
 const toggle=buffer=>{gl.bindBuffer(gl.ARRAY_BUFFER,staticBuffer);gl.bufferSubData(gl.ARRAY_BUFFER,0,buffer)};
 function read(p){
   v.exploreMagnified=p.zoom===2;v.depot.lastView=null;v.depot.stillReady=false;v.movement.reset();
   v.render({x:p.x,y:p.y||0,z:p.z,crouching:!!p.crouch,id:'test'},[],p.yaw,4500,false);
   return v.ctx.getImageData(0,0,640,360).data;
 }
 function measure(a,b){
   let n=0,strong=0,x0=640,y0=360,x1=0,y1=0;
   for(let i=0;i<a.length;i+=4){
     const d=Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]));
     if(!d)continue;n++;
     if(d>=32)strong++;
     const x=(i/4)%640,y=(i/2560)|0;
     x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y);
   }
   return {pixels:n,strong,box:n?[x0,y0,x1-x0+1,y1-y0+1]:null};
 }

 function projection(name,p){
   const s=Math.sin(p.yaw),c=Math.cos(p.yaw),k=450*p.zoom,h=p.y+(p.crouch ? .95 : 1.33);
   const proj=points[name].map(([x,y,z])=>{
     const d=(x-p.x)*s+(z-p.z)*c;
     return [d,k*((x-p.x)*c-(z-p.z)*s),k*(y-h)];
   });
   return proj;
 }
 function inView(name,p){
   const proj=projection(name,p);
   return !proj.every(([d])=>d<0)&&![-1,1].some(n=>proj.every(([d,x])=>d*321<n*x)||
       proj.every(([d,x,y])=>d*181<n*y));
 }
 // Repeated canvas readback can switch the browser's compositing path.
 // Repeat any pair whose differences are outside the projected symbol.
 function stable(mask,name,p){
   if(!mask.box)return true;
   const q=projection(name,p);
   if(q.some(([d])=>d<.06))return true;
   const xs=q.map(([d,x])=>320+x/d),ys=q.map(([d,x,y])=>180-y/d);
   const [x,y,w,h]=mask.box;
   return x>=Math.min(...xs)-2 && y>=Math.min(...ys)-2 &&
     x+w<=Math.max(...xs)+2 && y+h<=Math.max(...ys)+2;
 }
 const result={},done=new Set();
 for(const [id,p] of Object.entries(poses)){
    const group=p.direction+'/'+p.zoom+'/'+p.crouch;
    if(p.check==='key'&&p.direction==='out'&&done.has(group))continue;
    const row=result[id]={plain:{}};
    const names=p.check==='key'?['key','copper']:p.check?[p.check]:['key','copper','bowl','yard','ramp'];
    const selected=names.filter(name=>bits[name]&&inView(name,p));
    for(const detail of [1,0]){
      v.environmentDetail=detail;
      const r=detail?row:row.plain;
      for(const name of names)r[name]={pixels:0,strong:0,box:null};
      if(!selected.length&&!(p.photo&&detail))continue;
      let a=read(p);
      if(p.photo&&detail)row.png=v.canvas.toDataURL().split(',')[1];
      for(const name of selected){
        toggle(bits[name]);
        r[name]=measure(a,read(p));
        if(!stable(r[name],name,p)){
          toggle(data);
          a=read(p);
          toggle(bits[name]);
          r[name]=measure(a,read(p));
          if(!stable(r[name],name,p))throw Error('Unstable pair '+id+'/'+name);
        }
      }
      toggle(data);
    }
    if(p.check==='key'&&row.key.strong>0&&row.plain.key.strong>0&&row.copper.strong>0&&row.plain.copper.strong>0)done.add(group);
 }
 if(gl.isContextLost()||gl.getError()!==gl.NO_ERROR||v.software)throw Error('WebGL required');
 return {faces,result};
}"""


def collect(browser,url,data,folder,after):
    folder.mkdir(parents=True,exist_ok=True)
    page=browser.new_page()
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'gyumri')
    assert revision==data['mapRevision']
    tracks=[t for t in data['tracks'] if t['direction']=='out']
    windows=page.evaluate(BLOCK,[[[f[k] for k in ('tick','x','eye','z')] for f in t['frames']
                                  if f['leg']<=6] for t in tracks])
    prefix={str(t['crouch']):w[0] for t,w in zip(tracks,windows)}
    assert all(w and w[0]==prefix[str(t['crouch'])] for t,w in zip(tracks,windows))
    poses=plan(data,prefix)
    result=page.evaluate(MEASURE,poses)
    page.close()
    assert result['faces']['key']==[15,52] and result['faces']['bowl']==[5,13]
    assert all((name in result['faces'])==after for name in ('yard','ramp'))
    shots={}
    for key,row in result['result'].items():
        if 'png' in row:
            pic=Image.open(io.BytesIO(base64.b64decode(row.pop('png')))).convert('RGB')
            path=folder/(key+'.webp')
            pic.save(path,lossless=True,method=1)
            assert pic.size==(640,360) and pic.tobytes()==Image.open(path).convert('RGB').tobytes()
            row['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
        shots[key]=dict(poses[key],**row)
    return dict(mapRevision=revision,faces=result['faces'],shots=shots,prefix=prefix)


def record(edition,origin,walk,output):
    raw=gzip.decompress(walk.read_bytes())
    data=json.loads(raw)
    provenance=json.loads((walk.parent/'comparison.json').read_bytes())
    assert hashlib.sha256(raw).hexdigest()==provenance['after']['files']['walk.json']
    data['mapRevision']=provenance[edition]['mapRevision']
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        report=collect(browser,origin,data,output/edition,edition=='after')
    (output/(edition+'.json')).write_text(json.dumps(report),encoding='utf-8')
    print(edition,len(report['shots']),report['faces'],flush=True)



def thresholds(report):
    rows=[]
    for reverse in (False,True):
        direction='back' if reverse else 'out'
        for crouch in (False,True):
            for zoom in (1,2):
                tests=[p for p in report['shots'].values() if p['check']=='key' and p['zoom']==zoom
                       and p['direction']==direction and p['crouch']==crouch]
                tests.sort(key=lambda f:f['tick'])
                start=0 if reverse else report['prefix'][str(crouch)]
                assert [f['tick'] for f in tests]==list(range(start,start+len(tests)))
                for detail in ('full','plain'):
                    def tick(cue,metric):
                        return next(p['tick'] for p in tests if (p if detail=='full' else p['plain'])[cue][metric]>0)
                    rows.append(dict(direction=direction,crouch=crouch,zoom=zoom,detail=detail,
                                     key=tick('key','pixels'),keyStrong=tick('key','strong'),
                                     copper=tick('copper','pixels'),copperStrong=tick('copper','strong')))
    return rows


def seal(root):
    editions={}
    for which in ('before','after'):
        data=json.loads((root/(which+'.json')).read_bytes())
        data['first']=thresholds(data)
        editions[which]=data
    old,new=editions['before'],editions['after']
    assert old['first']==new['first']
    views=[f'{tag}-{stance}-{zoom}x' for tag in TAGS for stance in 'sc' for zoom in [1,2]]
    changes={}
    for key in views:
        left,right=old['shots'][key],new['shots'][key]
        assert all(left[k]==right[k] for k in ('tick','x','y','z','yaw','crouch','zoom'))
        for record,edition in ((left,'before'),(right,'after')):
            path=root/edition/(key+'.webp')
            assert hashlib.sha256(path.read_bytes()).hexdigest()==record['sha256']
        for name in ('key','bowl','copper'):
            assert left[name]==right[name] and left['plain'][name]==right['plain'][name],(key,name)
        a,b=(Image.open(root/edition/(key+'.webp')).convert('RGB') for edition in ('before','after'))
        r,g,b=ImageChops.difference(a,b).split()
        peak=ImageChops.lighter(ImageChops.lighter(r,g),b)
        hist=peak.histogram()
        changes[key]=dict(pixels=sum(hist[1:]),strong=sum(hist[32:]),boundsLTRB=peak.getbbox())
    assert all(changes[k]['strong']>100 for k in views if k.startswith(('turn-','retrace-')))
    report=dict(views=views,editions=editions,changes=changes)
    (root/'visibility.json').write_text(json.dumps(report,indent=1)+'\n',encoding='utf-8')
    print('Verified',len(views),'paired views, first sightings',new['first'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('walk',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    for name in ('before','after'):
        record(name,getattr(args,name),args.walk,args.output)
    seal(args.output)
    for name in ('before','after'):
        (args.output/(name+'.json')).unlink()
