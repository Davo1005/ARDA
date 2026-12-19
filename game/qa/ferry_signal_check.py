"""Compare Rime Ferry's nursery and receiver at walkable stops in winter daylight."""
import argparse
import base64
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, PAIR, write
from platform_cover_check import actor_target, compare_actor


OPEN_FERRY = """async () => {
    const key='stockholm', tour=await import('/frontline-tour.js');
    const layout=await(await fetch('/api/arena?world='+key)).json();await view.setArena(layout);
    const scene=view.scene,cover=scene.frontline.cover,stops=tour.frontlineStops(key,scene);
    if(!view.depot || scene.atmosphere.weather!=='snow')throw Error('Missing winter WebGL scene');
    const at=(x,z,y,b)=>({x,y,z,yaw:Math.atan2(b.x-x,b.z-z)});
    const cross=tour.returnCrossing(key,scene),deck=scene.frontline.walkSurfaces[1];
    const cameras={nursery:stops[2],crew:tour.crewView(key,scene),market:at(-17.15,-8.4,0,cover[0]),
        receiver:stops[0],brick:tour.coverView(key,scene),lock:tour.machineLog(key,scene),
        detour:{x:-22.5,z:-9,y:0,yaw:1.77092},ramp:stops[1],return:cross,
        deckReceiver:at(deck.x,deck.z,deck.startY,cover[1]),deckNursery:at(deck.x,deck.z,deck.startY,cover[0])};
    // The yellow post on the pontoon now screens the receiver from deck
    // centre. Retain that exact sightline and also look around the post.
    cameras.deckLane=at(deck.x+.51,deck.z,deck.startY,cover[1]);
    const hasBoom=scene.instances.some(i=>i.mesh==='ferry-boom');
    for(const [name,p] of Object.entries(cameras)){
        p.y??=0;
        if(Math.abs((view.floorAt.heightAt.supportAt?.(p.x,p.z)??0)-p.y)>.001 ||
           layout.blocks.some(b=>Math.abs(b.x-p.x)<b.w/2+.45 && Math.abs(b.z-p.z)<b.d/2+.45))
            throw Error('Invalid walkable camera '+name);
    }
    return {cameras,hasBoom,cover,blocks:layout.blocks,walkSurfaces:layout.walkSurfaces,revision:layout.mapRevision};
}"""

MEASURE = """async ({cameras,updated})=>{
    const scene=view.scene,renderer=view.depot,tiers=[1,.5,0],ctx=view.ctx,canvas=view.canvas;
    const groups={rimeInsulation:1,rimeTray:1,rimeLeaf:2,rimeSeal:3,rimePulse:4,
        rimeGate:5,rimeLatch:6,rimeFunnel:7};
    const labels=['','tray','leaf','seal','pulse','gate','latch','funnel'];
    const fittings=['frontline-salvage','frontline-foundry'].map(id=>scene.meshes.find(m=>m.id===id));
    const registered=Object.keys(groups).filter(id=>fittings.some(m=>m.faces.some(f=>f.material===id)));
    if(updated && registered.length!==Object.keys(groups).length)throw Error('Missing feature materials '+registered);
    const localBounds=fittings.map(m=>[0,1,2].map(a=>[Math.min(...m.vertices.map(v=>v[a])),Math.max(...m.vertices.map(v=>v[a]))]));
    const parts=[];
    for(const m of fittings){
      const inst=scene.instances.find(i=>i.mesh===m.id), [tx,,tz]=inst.position;
      for(const side of [-1,1])for(const [mat,label] of [['rimeTray','tray'],['rimeGate','shutter'],['rimePulse','bar']]){
        const surfaces=m.faces.filter(f=>f.material===mat).map(f=>f.indices.map(k=>m.vertices[k])).filter(pts=>{
          const span=a=>Math.max(...pts.map(v=>v[a]))-Math.min(...pts.map(v=>v[a]));
          return side*pts[0][2]>0 && (mat==='rimeTray'?span(0)>.35:mat==='rimeGate'?span(1)>.15:true);
        }).sort((a,b)=>label==='tray'?a[0][1]-b[0][1]:side*(b[0][0]-a[0][0]));
        for(const [i,pts] of surfaces.entries()){
          const xs=pts.map(v=>v[0]),ys=pts.map(v=>v[1]);
          parts.push({label:label+(i+1),id:groups[mat],tx,tz,side,scale:inst.scale,depth:pts[0][2],
            lowX:Math.min(...xs),hiX:Math.max(...xs),lowY:Math.min(...ys),hiY:Math.max(...ys)});
        }
      }
    }
    const photoPoses=new Set(['crew','market','brick','lock','nursery','receiver','ramp','return','deckReceiver','deckLane','deckNursery','detour']);
    const records=[],photos={};
    for(const [name,pose] of Object.entries(cameras))for(const zoom of [1,2])for(const tier of tiers)
       records.push({name,pose,zoom,tier});
    function frame(r){
      view.environmentDetail=r.tier;view.exploreMagnified=r.zoom===2;renderer.lastView=null;
      view.render({...r.pose,id:'ferry-camera'},[],r.pose.yaw,4500,false);
      return ctx.getImageData(0,0,800,450).data;
    }
    // Only the feature palette changes in the ID passes. Normal scene depth,
    // settings, snowy atmosphere and optical projection are all retained.
    function tint(coded){
      const materials={...scene.materials};
      for(const id of registered){
        const n=coded?groups[id]:0;
        const rgb=[1,2,4].map(bit=>n&bit?'ff':'00').join('');
        materials[id]={...scene.materials[id],color:'#'+rgb};
      }
      renderer.setScene({...scene,materials},'stockholm');
    }
    const pictures=[];
    await new Promise(r=>setTimeout(r,180));
    for(const r of records){
      const image=frame(r);if(updated)pictures.push(image);
      if(r.tier===1 && photoPoses.has(r.name))photos[r.name+'-'+r.zoom]=canvas.toDataURL('image/jpeg',.93);
    }
    const counts=[];
    if(updated){
      tint(false);const black=records.map(frame);tint(true);
      for(const [i,r] of records.entries()){
        const a=black[i],b=frame(r),natural=pictures[i],labelsAt=new Uint8Array(800*450);
        const totals=labels.map(()=>0),luma=labels.map(()=>0);
        for(let p=0;p<labelsAt.length;p++){
          const k=p*4;let id=0;
          for(let c=0;c<3;c++)if(b[k+c]-a[k+c]>38)id|=(1<<c);
          if(id){
            labelsAt[p]=id;totals[id]++;
            luma[id]+=.2126*natural[k]+.7152*natural[k+1]+.0722*natural[k+2];
          }
        }
        const partPixels={};
        for(const part of parts){
          const {tx,tz,side,scale,lowX,hiX,lowY,hiY,depth}=part;
          if((r.pose.x-tx)*side<=0)continue;
          const visible=new Set(),s=Math.sin(r.pose.yaw),c=Math.cos(r.pose.yaw),f=562.5*r.zoom;
          for(let u=0;u<19;u++)for(let v=0;v<15;v++){
            const x=tx+depth*scale[2],z=tz-(lowX+(hiX-lowX)*(u+.5)/19)*scale[0];
            const y=(lowY+(hiY-lowY)*(v+.5)/15)*scale[1];
            const dx=x-r.pose.x,dz=z-r.pose.z,t=dx*s+dz*c;if(t<.06)continue;
            const col=Math.floor(400+f*(dx*c-dz*s)/t),row=Math.floor(225-f*(y-1.33-r.pose.y)/t);
            if(col<0||col>=800||row<0||row>=450)continue;
            const loc=row*800+col;if(labelsAt[loc]===part.id)visible.add(loc);
          }
          partPixels[part.label]=visible.size;
        }
        const components=labels.map(()=>[]),queue=new Int32Array(labelsAt.length);
        for(let start=0;start<labelsAt.length;start++){
          const id=labelsAt[start];if(!id)continue;
          let head=0,tail=1;queue[0]=start;labelsAt[start]=0;
          const visit=n=>{if(labelsAt[n]===id){labelsAt[n]=0;queue[tail++]=n;}};
          while(head<tail){
            const p=queue[head++],x=p%800;
            if(x>0)visit(p-1);if(x<799)visit(p+1);
            if(p>=800)visit(p-800);if(p<449*800)visit(p+800);
          }
          if(tail>=4)components[id].push(tail);
        }
        const features={};
        for(let id=1;id<labels.length;id++)features[labels[id]]={pixels:totals[id],
          meanLuma:totals[id]?Math.round(luma[id]/totals[id]):null,
          components:components[id].sort((x,y)=>y-x).slice(0,5)};
        counts.push({name:r.name,zoom:r.zoom,tier:r.tier,features,partPixels});
      }
      renderer.setScene(scene,'stockholm');
    }
    if(renderer.gl.getError())throw Error('WebGL mask error');
    return {registered,localBounds,photos,counts};
}"""

# Both shots keep the real near-side view and isolate the object's silhouette.
# Flooding from the opacity mask's exterior separates legitimate openings from
# the background around the equipment. Before/after raw masks locate new gaps.
SILHOUETTE = """({id,cameras})=>{
    const scene=view.scene,r=view.depot,panel=scene.instances.find(i=>i.mesh===id);
    const canvas=document.createElement('canvas');canvas.width=480;canvas.height=270;
    const ctx=canvas.getContext('2d',{willReadFrequently:true}),rows=[];
    r.setScene({...scene,instances:[panel]},'stockholm');
    for(const p of cameras){
        r.lastView=null;ctx.clearRect(0,0,480,270);
        r.draw(ctx,p,[],p.yaw,4500,337.5,1.33);
        const px=ctx.getImageData(0,0,480,270).data,n=480*270,seen=new Uint8Array(n),q=new Int32Array(n);
        const solid=new Uint8Array(n/8),hole=new Uint8Array(n/8);let tail=0,head=0;
        function visit(i){if(!seen[i] && !px[i*4+3]){seen[i]=1;q[tail++]=i;}}
        for(let x=0;x<480;x++){visit(x);visit(269*480+x);}
        for(let y=0;y<270;y++){visit(y*480);visit(y*480+479);}
        while(head<tail){const i=q[head++],x=i%480;if(x)visit(i-1);if(x<479)visit(i+1);
          if(i>=480)visit(i-480);if(i<269*480)visit(i+480);}
        for(let i=0;i<n;i++){
          if(px[i*4+3])solid[i>>3]|=1<<(i%8);
          else if(!seen[i])hole[i>>3]|=1<<(i%8);
        }
        rows.push([solid,hole].map(b=>btoa(String.fromCharCode(...b))));
    }
    r.setScene(scene,'stockholm');return rows;
}"""


def integer(encoded):
    return int.from_bytes(base64.b64decode(encoded), 'little')


def check(before_url, after_url, output):
    output.mkdir(parents=True, exist_ok=True)
    issues = []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        pages = [browser.new_page() for _ in range(2)]
        info = []
        for page, url in zip(pages, (before_url, after_url)):
            page.goto(url.rstrip('/') + '/health')
            # Seed only this disposable browser context with a non-default mix.
            page.evaluate("""()=>{localStorage.setItem('arda.sector-audio.v1','{"bed":0.37,"steps":0.62}');
                localStorage.setItem('prism-yard.game-audio.v1','{"muted":true,"volume":0.41}');}""")
            page.evaluate(OPEN)
            info.append(page.evaluate(OPEN_FERRY))
        old, new = info
        for key in ('cover','blocks','walkSurfaces'):
            assert old[key] == new[key], f'Changed published {key}'
        if old['hasBoom'] and not new['hasBoom']:
            raise AssertionError('The existing pontoon is missing')
        cams = new['cameras']
        for name,pose in cams.items():
            assert all(pose[field]==old['cameras'][name][field] for field in ('x','y','z','yaw')), name
        actors = []
        for i, stops in enumerate([('crew','market'),('brick','lock')]):
            solid = new['cover'][i]
            for side in stops:
                camera = cams[side]
                for stance in ('stand','crouch'):
                    crouched = stance == 'crouch'
                    for position, fraction in [('covered',0),('edge',.5),('front',None)]:
                        if fraction is None:
                            distance = math.hypot(solid['x']-camera['x'],solid['z']-camera['z'])
                            t = (distance-1.58)/distance
                            target = dict(x=camera['x']+t*(solid['x']-camera['x']),
                                          z=camera['z']+t*(solid['z']-camera['z']),crouching=crouched)
                        else:
                            # The angled market aisle reveals the actor slightly past the
                            # projected near corner of the nursery.
                            edge = .59 if side == 'market' and position == 'edge' else fraction
                            target=actor_target(solid,camera,edge,crouched)
                        sample=compare_actor(pages,camera,target)
                        actors.append(dict(side=side,stance=stance,position=position,**sample))
                        if any(row['gained'] or row['lost'] for row in sample['tiers']):
                            issues.append(f'{side} {stance} {position}: actor mask changed')
                        if position == 'edge' and any(not 0 < row['after'] < row['possible']
                                                      for row in sample['tiers']):
                            issues.append(f'{side} {stance}: missing partial silhouette at edge')
                        if position == 'front' and any(not row['after'] or row['gained'] or row['lost']
                                                       for row in sample['tiers']):
                            issues.append(f'{side} {stance}: clear actor changed')
        runs=[page.evaluate(MEASURE,dict(cameras=cams,updated=i==1)) for i,page in enumerate(pages)]
        before,after=runs
        photos=[]
        for key,prior in before['photos'].items():
            current=after['photos'][key]
            pair=pages[1].evaluate(PAIR,[prior,current,'Rime Ferry '+key])
            file=key+'.jpg'
            (output/file).write_bytes(base64.b64decode(pair))
            photos.append(dict(image=file,changed=prior!=current))
        for row in after['counts']:
            side,f=row['name'],row['features']
            if side == 'deckReceiver' and new['hasBoom']:
                if any(f[k]['pixels'] for k in ('pulse','gate','latch','funnel')) or any(row['partPixels'].values()):
                    issues.append(f'Deck centre {row["zoom"]}x {row["tier"]}: yellow post no longer screens the receiver')
            elif side in ('brick','lock','receiver','detour','deckReceiver','deckLane'):
                for name in ('pulse','gate','latch'):
                    if f[name]['pixels']<10:issues.append(f'{side} {row["zoom"]}x {row["tier"]}: {name} hidden')
                for name in ('bar1','bar2','bar3','shutter1','shutter2'):
                    if row['partPixels'].get(name,0)<4:
                        issues.append(f'{side} {row["zoom"]}x {row["tier"]}: {name} unreadable')
            if side in ('nursery','crew','market','detour'):
                for name in ('tray1','tray2'):
                    if row['partPixels'].get(name,0)<4:
                        issues.append(f'{side} {row["zoom"]}x {row["tier"]}: {name} unreadable')
            if side in ('nursery','crew','market') and f['tray']['pixels']<20:
                issues.append(f'{side} {row["zoom"]}x {row["tier"]}: trays hidden')
        masks=[]
        for mesh, sides in [('frontline-salvage',('crew','market')),('frontline-foundry',('brick','lock'))]:
            data=[page.evaluate(SILHOUETTE,dict(id=mesh,cameras=[cams[s] for s in sides])) for page in pages]
            for side,a,b in zip(sides,*data,strict=True):
                prior,old_holes=map(integer,a);current,new_holes=map(integer,b)
                masks.append(dict(side=side,original=prior.bit_count(),current=current.bit_count(),
                                  beforeEnclosed=old_holes.bit_count(),afterEnclosed=new_holes.bit_count(),
                                  closed=(old_holes&current).bit_count(),newlyOpen=(prior&new_holes).bit_count(),
                                  outlineGained=(current&~prior).bit_count(),outlineLost=(prior&~current).bit_count()))
        for row in masks:
            if row['newlyOpen']:
                issues.append(f'{row["side"]}: new enclosed hole')
        if before['localBounds']!=after['localBounds']:
            issues.append('Equipment bounds changed')
        mix_script = """()=>[JSON.parse(localStorage.getItem('arda.sector-audio.v1')),
            JSON.parse(localStorage.getItem('prism-yard.game-audio.v1'))]"""
        mix = [page.evaluate(mix_script) for page in pages]
        assert all(v == [{'bed':.37, 'steps':.62}, {'muted':True, 'volume':.41}] for v in mix)
        report=dict(savedMix=mix[1],sector='Rime Ferry',before=old['revision'],after=new['revision'],weather='snow',
                    browser=browser.version,poses=cams,solids=new['cover'],beforeBounds=before['localBounds'],
                    afterBounds=after['localBounds'],pontoon=new['hasBoom'],photos=photos,features=after['counts'],actorMasks=actors,
                    silhouettes=masks,issues=list(dict.fromkeys(issues)),
                    method='Fixed time 4500 ms, unmodified Explore render at 800 by 450. 1x and 2x use the game lens. Feature-colour and black reference passes preserve scene depth, snow and tier. Native 2x, Low and sheltered poses suppress airborne particles. Part pixels count distinct ID-buffer hits from a 19 by 15 sampling grid on each physical shutter, bar and tray. Each component has at least four adjacent pixels. Actor alpha masks keep full scene depth or clear it for the reference rig. Closed interiors and isolated mesh outlines are compared from both sides.')
        write(output/'ferry-signal.json',report)
        print(f'{len(photos)} paired photos, {len(actors)*3} actor masks, {len(after["counts"])} feature views',report['issues'],flush=True)
    if issues:raise SystemExit(1)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args=parser.parse_args()
    check(args.before_url,args.after_url,args.output)
