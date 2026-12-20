"""Measure the courier's transfer on the two copper tram panels in Ink Junction."""
import argparse
import json
from math import atan2, pi, sin, cos
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from clasp_views import ART, SIZE, save, sha
from frontline_render_check import OPEN
from prismline_art import LOAD
from quillbend_views import measure

POSES = {
    'stop': (-22.05, -18.5, pi/2),
    'opposite': (-16.95, -18.5, -pi/2),
    'west-step': (-22.80, -18.5, pi/2),
    'east-step': (-14.55, -18.5, -pi/2),
    'west-north': (-22.70, -15.1, atan2(1.8275, -3.4)),
    'west-south': (-22.50, -22, atan2(1.6275, 3.5)),
    'east-north': (-15.7, -14.7, atan2(-2.4275, -3.8)),
    'east-south': (-15.7, -22.3, atan2(-2.4275, 3.8)),
    'flag': (-22.7, -15.1, atan2(1.35, -1.82)),
    'workshop': (-22.05, -18.5, atan2(-1.35, -4.95)),
    'exchange': (-21.55, 3.35, -pi/2),
    'cabinet': (4.35, 12.25, -pi/2),
}
MAIN = tuple(POSES)[:8]


def cameras():
    return {
        f"{tag}-{'c' if crouch else 's'}-{zoom}x": dict(
            tag=tag, x=x, y=0, z=z, yaw=yaw, zoom=zoom, crouch=crouch, active=False)
        for tag,(x,z,yaw) in POSES.items()
        for crouch in (False, True) for zoom in (1,2)
    }


# Compare the complete tram apart from the two 830 by 800 mm copper fields.
# The old face is replaced by four bevels and one inset rectangle. Their
# summed area projected along the normal must cover the same footprint.
IDENTITY = """async after=>{
  const tram=view.scene.meshes.find(m=>m.id==='melbourne-fern-and-cream-tram');
  const retained=[],stats={};
  for(const f of tram.faces){
    const pts=f.indices.map(i=>tram.vertices[i]);
    const side=Math.sign(pts[0][0]+19.5);
    const ticket=pts.every(([x,y,z])=>side*(x+19.5)>=1.3676999 &&
      y>=.6699999 && y<=1.4700001 && Math.abs(z+18.5)<=.4150001);
    if(!ticket){
      retained.push([f.material,pts]);
      continue;
    }
    const key=side<0?'west':'east';
    const s=stats[key]??={faces:0,triangles:0,minRecessMm:10,maxRecessMm:0,areaMm2:0};
    for(const [x] of pts){
      const r=1000*(1.3725-side*(x+19.5));
      if(r<-.00001 || r>4.80001)throw Error('Outside metal');
      const d=Math.round(r*1e4)/1e4;
      s.minRecessMm=Math.min(d,s.minRecessMm);
      s.maxRecessMm=Math.max(d,s.maxRecessMm);
    }
    s.faces++;
    s.triangles+=pts.length-2;
    if(!after||s.faces<=5){
      const area=pts.reduce((sum,[,y,z],i)=>{
        const [,Y,Z]=pts[(i+1)%pts.length];
        return sum+y*Z-Y*z;
      },0)/2;
      s.areaMm2+=Math.round(Math.abs(area)*1e6);
    }
  }
  for(const side of ['west','east']){
    const s=stats[side];
    if(!s||s.areaMm2!==664000||s.minRecessMm!==0||s.maxRecessMm!==(after?4.8:0))
      throw Error('Unmatched panel '+side+' '+JSON.stringify(s));
  }
  const a=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(retained)));
  const digest=Array.from(new Uint8Array(a),x=>x.toString(16).padStart(2,'0')).join('');
  return {digest,retained:retained.length,...stats};
}"""

# Sample primary pixels a safe 40 mm inside the bevel at direct, level
# views. SoftwareWorld stores inverse depth. The two extra central
# antialiasing samples are left out of this physical depth measurement.
DEPTH = """
    if(Math.abs(Math.cos(yaw))<1e-8){
      const sw=v.software;
      const front=Math.abs(x+19.5)-1.3725;
      let lo=Infinity,hi=-Infinity,count=0;
      for(let row=0;row<sw.h;row++){
        const vertical=sw.eye-(row+.5-sw.h/2)*front/sw.f;
        if(Math.abs(vertical-1.07)>.36)continue;
        for(let col=0;col<sw.w;col++){
          if(Math.abs(col+.5-sw.w/2)*front/sw.f>.375)continue;
          const recess=1000*(1/sw.depth[row*sw.w+col]-front);
          lo=Math.min(lo,recess);hi=Math.max(hi,recess);count++;
        }
      }
      if(!count||!Number.isFinite(hi))throw Error('Missing panel depth '+id);
      result[id].depth={count,minMm:+lo.toFixed(4),maxMm:+hi.toFixed(4)};
    }"""

CANVAS = (ART.replace('const result={},v=view;',
                      'const result={},v=view; v.depot=null;v.software=null;')
          .replace('v.depot.lastView=null;','').replace('v.depot.stillReady=false;','')
          .replace('v.software||v.depot.gl.getError()','!v.software')
          .replace("result[id]=v.canvas.toDataURL().split(',')[1];",
                   "result[id]={png:v.canvas.toDataURL().split(',')[1]};"+DEPTH))


def capture(browser,url,folder,after):
    page=browser.new_page()
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'melbourne')
    geometry=page.evaluate(IDENTITY,after)
    shots=cameras()
    photos=page.evaluate(ART,shots)
    software=page.evaluate(CANVAS,{k:v for k,v in shots.items() if v["tag"] in MAIN})
    page.close()
    folder.mkdir(parents=True,exist_ok=True)
    for key,png in photos.items():
        save(folder,key,png,shots[key])
    comparison=folder/"canvas"
    comparison.mkdir(exist_ok=True)
    for key,item in software.items():
        png=item.pop("png")
        shots[key]["canvas"]=item
        save(comparison,key,png,item)
    return dict(mapRevision=revision,geometry=geometry,shots=shots)

def projected_frame(shot):
    side=-1 if shot['x']<-19.5 else 1
    s,c=sin(shot['yaw']),cos(shot['yaw'])
    focus=450*shot['zoom']
    eye=.95 if shot['crouch'] else 1.33
    dx=-19.5+side*1.3725-shot['x']
    pts=[]
    for z in (-18.915,-18.085):
        dz=z-shot['z']
        depth=dx*s+dz*c
        if depth<=0:
            return None
        for y in (.67,1.47):
            pts.append((320+focus*(dx*c-dz*s)/depth,180+focus*(eye-y)/depth))
    x,y=zip(*pts)
    return [round(v,2) for v in (min(x),min(y),max(x),max(y))]


def compare(out,editions):
    old,new=(editions[k] for k in ('before','after'))
    assert old['mapRevision'] != new['mapRevision']
    assert old['geometry']['digest']==new['geometry']['digest']
    views=cameras()
    for name,edition in editions.items():
        assert set(views)==set(edition['shots'])=={p.stem for p in (out/name).glob('*.webp')}
    changes={}
    for key,planned in views.items():
        pictures=[]
        canvas=[]
        for name in ('before','after'):
            path=out/name/(key+'.webp')
            meta=dict(editions[name]['shots'][key])
            software=meta.pop('canvas',None)
            assert meta==dict(planned,sha256=sha(path.read_bytes()))
            if software:
                raw=path.parent/'canvas'/path.name
                assert software['sha256']==sha(raw.read_bytes())
                canvas.append(Image.open(raw).convert('RGB'))
                depth=software.get('depth')
                if depth:
                    low,high=depth['minMm'],depth['maxMm']
                    if name=='before':
                        assert -.005<=low<=high<=.005,(key,depth)
                    else:
                        assert .395<=low<high<=4.805,(key,depth)
            image=Image.open(path).convert('RGB')
            assert image.size==SIZE
            pictures.append(image)
        r,g,b=ImageChops.difference(*pictures).split()
        delta=ImageChops.lighter(ImageChops.lighter(r,g),b)
        row=measure(delta)
        if planned['tag'] in MAIN:
            assert len(canvas)==2
            r,g,b=ImageChops.difference(*canvas).split()
            software=ImageChops.lighter(ImageChops.lighter(r,g),b)
            row['canvas']=measure(software)
            assert row['canvas']['strong']>=100,key
            l,t,r,b=projected_frame(planned)
            row['outerLTRB']=[l,t,r,b]
            row['fits']=0<=l<r<=640 and 0<=t<b<=360
            assert row['strong']>=100,key
            # An antialiased boundary can occupy a neighbouring pixel.
            # Track all changes outside a two-pixel margin separately.
            left,top,right,bottom=map(round,row['outerLTRB'])
            for diff,change in [(delta,row),(software,row['canvas'])]:
                diff.paste(0,(left-2,top-2,right+2,bottom+2))
                change['outside']=measure(diff)
                assert change['outside']['strong']==0,(key,change)
        elif planned['tag']=='cabinet':
            half=48*planned['zoom']
            row['cabinetPixels']=measure(delta.crop((320-half,0,320+half,360)))['pixels']
            assert row['cabinetPixels']==0,key
        elif planned['tag'] in ('workshop','exchange'):
            assert not row['pixels'],(key,row)
        changes[key]=row
    result=dict(views=list(views),editions=editions,changes=changes)
    (out/'visibility.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(len(views),'pairs,',sum(bool(r['pixels']) for r in changes.values()),'changed')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    with sync_playwright() as p,p.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        editions={name:capture(browser,url,args.out/name,name=='after')
                  for name,url in [('before',args.before),('after',args.after)]}
    compare(args.out,editions)


if __name__=='__main__':
    main()
