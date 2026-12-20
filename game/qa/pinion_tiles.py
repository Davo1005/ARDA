"""Rosevault. Isolate the glazed jug and return clock on actual station walks."""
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


def select(data):
    # Use recorded walking yaw unless explicitly photographing a glance.
    poses = {}
    for track in data['tracks']:
        team, direction, crouch = track['team'], track['direction'], track['crouch']
        frames = track['frames']
        tag = 'c' if crouch else 's'
        def first(leg):
            return next(f for f in frames if f['leg']==leg)

        def shot(key, f, look='walk', photo=True):
            yaw = f['yaw']
            if look == 'jug':
                yaw = f['aim']
            if look == 'clock':
                yaw = math.atan2(-39.43-f['x'], 35.404-f['z'])
            for zoom in (1, 2):
                name = f'{key}-{tag}-{zoom}x'
                poses[name] = dict(tag=key, team=team, direction=direction, zoom=zoom,
                                   crouch=crouch, look=look, photo=photo, **dict(f, yaw=yaw))

        out = direction == 'out'
        event = first(6 if out else 12)
        shot(team+'-'+direction+'-first', event, photo=False)
        shot(team+'-'+direction+'-prev', frames[event['tick']-1], photo=False)
        if out:
            debut = min((f for f in frames if f['leg']==2), key=lambda f:abs(f['x']+14.20))
            for i in range(9 if crouch else 6):
                shot(team+'-road-'+str(i),frames[debut['tick']+i],photo=False)
        if team!='cyan':
            continue
        if out:
            shot('street', min((f for f in frames if f['leg']==2),key=lambda f:abs(f['x']+14.5)))
            shot('street-close', min((f for f in frames if f['leg']==2),key=lambda f:abs(f['x']+16.0)))
            shot('clock', event)
            shot('bend', first(9))
            shot('approach', min((f for f in frames if f['leg']==9), key=lambda f:abs(f['x']+32)))
            shot('turn', min((f for f in frames if f['leg']==9), key=lambda f:abs(f['x']+35)), 'jug')
        else:
            shot('reverse', first(10))
            shot('return', first(9), 'jug')
            shot('ret-far', event)
            shot('ret-yard', min((f for f in frames if f['leg']==11), key=lambda f:abs(f['z']-45)))
            shot('ret-story', dict(first(10),tick=None,x=-37.45,y=0,z=38.42,leg=None,clear=None,hitDistance=None,aim=None,isMoving=False),'clock')
            shot('ret-close', first(10), 'clock')
    return poses


# Clip the projection of the tower faces out of an oversized rectangular jug
# footprint. This tests every movement tick, including the long glimpse down
# the station street before the first time the player turns towards the tiles.
PREFIX = """async tracks=>{
  const {worldTriangles}=await import('/depot-renderer.js');
  const {eyeHeight}=await import('/movement-stance.js');
  const {data}=worldTriangles(view.scene,view.world), triangles=[];
  for(let i=0;i<data.length;i+=24){
    const t=[0,8,16].map(s=>Array.from(data.slice(i+s,i+s+3)));
    if(t.every(([x])=>x>-38&&x<-17.5)&&t.some(p=>p[1]>.9)&&t.some(p=>p[1]<2.1)&&
       t.some(p=>p[2]>27)&&t.some(p=>p[2]<34))triangles.push(t);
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
  function hidden(x,y,z){
    let cells=[[[1.36,33.38],[2.04,33.38],[2.04,33.90],[1.36,33.90]]];
    for(const tri of triangles){
      const t=tri.map(([a,b,c])=>{const q=(-38.293-x)/(a-x);return [y+(b-y)*q,z+(c-z)*q]});
      if(t.every(p=>p[1]>33.90)||t.every(p=>p[1]<33.38))continue;
      if(area(t)<0)t.reverse();
      const next=[];
      for(let p of cells)for(let j=0;j<3&&p.length;j++){
        const [inside,out]=split(p,t[j],t[(j+1)%3]);
        if(Math.abs(area(out))>1e-10)next.push(out);
        p=inside;
      }
      cells=next;
      if(!cells.length)return true;
    }
    return false;
  }
  return tracks.map(({team,crouch,direction,frames})=>{
    const o={team,crouch,direction,offscreen:0,screened:0,test:[]};
    for(const [tick,x,y,z,yaw] of frames){
      const sin=Math.sin(yaw),cos=Math.cos(yaw);
      const q=[-38.30,-38.28].flatMap(X=>[33.38,33.9].map(Z=>{
        const side=(X-x)*cos-(Z-z)*sin,depth=(X-x)*sin+(Z-z)*cos;
        return [side,depth]}));
      if(q.every(([s,d])=>d<0)||[-1,1].some(n=>q.every(([s,d])=>n*s>.713*d)))o.offscreen++;
      else if(x>-20&&hidden(x,eyeHeight({y,crouching:crouch}),z))o.screened++;
      else o.test.push(tick);
    }
    return o;
  });
}"""


def until_turn(data):
    tracks=[]
    for t in data['tracks']:
        frames=[]
        for f in t['frames']:
            if f['leg']==(6 if t['direction']=='out' else 12):
                break
            frames.append([f[k] for k in ('tick','x','y','z','yaw')])
        tracks.append(dict(t,frames=frames))
    return tracks


MEASURE = """async poses=>{
  const base=view.scene,id='yerevan-station-walk-signs',other='rosevault-return-clock';
  const board=base.meshes.find(m=>m.id===id),clock=base.meshes.find(m=>m.id===other);
  const jug=f=>f.indices.every(i=>{
    const [x,y,z]=board.vertices[i];
    return x>=-38.294&&x<=-38.288&&z<33.97&&z>33.37;
  });
  if(board.faces.filter(jug).length!==26)throw Error('jug shape changed');
  const empty={pixels:0,strong:0,box:null};
  const read=(p,detail)=>{
    view.exploreMagnified=p.zoom===2;
    view.environmentDetail=detail;
    view.movement.reset();view.depot.lastView=null;
    view.render({id:'tiles',team:p.team,x:p.x,y:p.y,z:p.z,crouching:p.crouch},[],p.yaw,4500,false);
    return view.ctx.getImageData(0,0,640,360).data;
  };
  function compare(a,b){
    let pixels=0,strong=0,l=640,t=360,r=0,s=0;
    for(let i=0;i<a.length;i+=4){
      const d=Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]));
      if(!d)continue;
      pixels++;
      if(d>=32)strong++;
      const x=(i/4)%640,y=Math.floor(i/2560);
      l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);s=Math.max(s,y);
    }
    return {pixels,strong,box:pixels?[l,t,r-l+1,s-t+1]:null};
  }
  const results={},frames={};
  const pause=()=>new Promise(resolve=>setTimeout(resolve,225));
  await pause();
  for(const [k,p] of Object.entries(poses)){
    results[k]={jug:empty,returnSign:empty,plain:{jug:empty,returnSign:empty}};
    frames[k]=[read(p,0),read(p,1)];
    if(p.photo)results[k].png=view.canvas.toDataURL().split(',')[1];
  }
  for(const name of (clock?['jug','returnSign']:['jug'])){
    const m=name==='jug'?board:clock;
    view.scene={...base,meshes:base.meshes.map(shape=>shape!==m?shape:
      {...shape,faces:m.faces.filter(f=>name==='jug'&&!jug(f))})};
    view.depot.setScene(view.scene,view.world);
    await pause();
    for(const [k,p] of Object.entries(poses)){
      const o=results[k];
      if(name==='returnSign'&&p.direction==='out'&&!p.photo)continue;
      o[name]=compare(frames[k][1],read(p,1));
      o.plain[name]=compare(frames[k][0],read(p,0));
    }
  }
  return {results,faces:clock?.faces.length||0};
}"""


def capture(url, root, edition, source):
    raw=readwalk(source)
    data=json.loads(raw)
    if source.suffix=='.gz':
        comparison=json.loads((source.parent/'comparison.json').read_bytes())
        assert hashlib.sha256(raw).hexdigest()==comparison['after']['files']['walk.json']
        data['mapRevision']=comparison[edition]['mapRevision']
    poses=select(data)
    out=root/edition
    out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        page.goto(url+'/health')
        page.evaluate(OPEN)
        revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'yerevan')
        assert revision==data['mapRevision']
        prefix=page.evaluate(PREFIX,until_turn(data))
        measured=page.evaluate(MEASURE,poses)
        assert bool(measured['faces'])==(edition=='after')
        for key,row in measured['results'].items():
            if 'png' in row:
                image=Image.open(io.BytesIO(base64.b64decode(row.pop('png')))).convert('RGB')
                path=out/(key+'.webp')
                image.save(path,lossless=True,method=1)
                assert image.size==(640,360) and image.tobytes()==Image.open(path).convert('RGB').tobytes()
            poses[key].update(row)
            print(key,row['jug'],row['returnSign'],flush=True)
        report=dict(mapRevision=revision,returnFaces=measured['faces'],shots=poses,prefix=prefix)
        (root/(edition+'.json')).write_text(json.dumps(report),encoding='utf-8')
        return report


def readwalk(path):
    return gzip.decompress(path.read_bytes()) if path.suffix=='.gz' else path.read_bytes()




def footprint(p, kind):
    """Return a conservative sensor box including any off-screen clipping."""
    bounds = ((-38.293,-38.289), (1.38,2.02),(33.403,33.875)) if kind=='jug' else (
              (-40.34,-38.52),(1.59,2.93),(35.30,35.404))
    a, b = math.sin(p['yaw']), math.cos(p['yaw'])
    eye = p['y']+1.33-(.38 if p['crouch'] else 0)
    pts=[]
    for x in bounds[0]:
        for z in bounds[2]:
            dx, dz = x-p['x'], z-p['z']
            depth = a*dx+b*dz
            if depth<=0:
                continue
            k = 450*p['zoom']/depth
            pts.extend((320+k*(dx*b-dz*a),180-k*(y-eye)) for y in bounds[1])
    if not pts:
        return None
    x,y=zip(*pts)
    left,top=max(0,math.floor(min(x))),max(0,math.floor(min(y)))
    right,bottom=min(640,math.ceil(max(x))),min(360,math.ceil(max(y)))
    return [left,top,right-left,bottom-top] if left<right and top<bottom else None


def finish(root):
    result={'editions':{},'views':[]}
    for edition in ('before','after'):
        data=json.loads((root/(edition+'.json')).read_bytes())
        shots=data['shots']
        for key,row in shots.items():
            for name in ['jug','returnSign']:
                box=footprint(row,name)
                for detail in (row,row['plain']):
                    detail[name]={'strong':detail[name]['strong'],'box':box if detail[name]['strong'] else None}
            if row['photo']:
                img=root/edition/(key+'.webp')
                assert Image.open(img).size==(640,360)
                row['sha256']=hashlib.sha256(img.read_bytes()).hexdigest()
                if edition=='before':
                    result['views'].append(key)
        data['first']=[]
        data['minStrong']=4
        for p in data['prefix']:
            team,direction=p['team'],p['direction']
            label='c' if p['crouch'] else 's'
            for zoom in (1,2):
                suffix=f'-{label}-{zoom}x'
                candidates=[(k,v) for k,v in shots.items() if k.endswith(suffix) and k.startswith(team+'-')
                            and v['direction']==direction]
                candidates.sort(key=lambda kv:kv[1]['tick'])
                for detail in ('full','plain'):
                    def read(v):
                        return (v if detail=='full' else v['plain'])['jug']['strong']
                    k,row=next((k,v) for k,v in candidates if read(v)>=4)
                    tested={v['tick'] for _,v in candidates}
                    assert all(i in tested for i in p['test'] if i<row['tick'])
                    data['first'].append(dict(key=k,team=team,direction=direction,zoom=zoom,crouch=p['crouch'],
                        detail=detail,tick=row['tick'],strong=read(row),clear=row['clear']))
            p['projectedFrom']=p.pop('test')[:1]
        result['editions'][edition]=data
    assert len(result['views'])==48
    result['views'].sort()
    old,new=[result['editions'][e] for e in ('before','after')]
    assert len(old['shots'])==len(new['shots'])==140
    assert [r['tick'] for r in old['first']]==[r['tick'] for r in new['first']]
    assert len(old['first'])==32
    result['changes']={}
    for key in result['views']:
        a,b=old['shots'][key],new['shots'][key]
        assert all(a[k]==b[k] for k in ('x','y','z','yaw','zoom','crouch','tick'))
        original,current=[Image.open(root/e/(key+'.webp')).convert('RGB') for e in ('before','after')]
        r,g,b=ImageChops.difference(original,current).split()
        peak=ImageChops.lighter(ImageChops.lighter(r,g),b)
        changed=peak.point(lambda d:255 if d>=32 else 0)
        result['changes'][key]=dict(strong=changed.histogram()[255],boundsLTRB=changed.getbbox())
    assert all(result['changes'][k]['strong']>100 for k in result['views'] if k.startswith('ret-'))
    (root/'visibility.json').write_text(json.dumps(result,indent=1)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('walk',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    for name in ('before','after'):
        capture(getattr(args,name),args.output,name,args.walk)
    finish(args.output)
    for name in ('before','after'):
        (args.output/(name+'.json')).unlink()
