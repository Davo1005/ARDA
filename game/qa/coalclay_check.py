"""Compare Coalclay at fixed times on two published builds. Use Chrome and Playwright."""
import argparse
import base64
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, PAIR, write
from platform_cover_check import actor_target, compare_actor


LOAD = """async () => {
  const k='gyumri',t=await import('/frontline-tour.js'),a=await(await fetch('/api/arena?world='+k)).json();
  const native=window.Image,pending=[];
  window.Image=class extends native{
    constructor(...args){super(...args);pending.push(this);}
  };
  try{
    await view.setArena(a);
    await Promise.all(pending.filter(i=>i.src).map(i=>i.decode()));
  }finally{window.Image=native;}
  const s=view.scene,st=t.frontlineStops(k,s);
  if(!view.depot?.gl || s.atmosphere.weather!=='snow')throw Error('Expected a winter scene');
  const poses={van:st[0],jars:t.crewView(k,s),charger:t.coverView(k,s),display:t.machineLog(k,s),
    bank:st[2],approach:st[1],return:t.returnCrossing(k,s),kilns:{x:16.78,y:1.4,z:-23,yaw:1.577}};
  for(const [name,p] of Object.entries(poses)){
    p.y??=0;
    if(Math.abs((view.floorAt.heightAt.supportAt?.(p.x,p.z)??0)-p.y)>.001 ||
       a.blocks.some(b=>Math.abs(p.x-b.x)<b.w/2+.45 && Math.abs(p.z-b.z)<b.d/2+.45 && b.h>p.y))
      throw Error('Occupied camera '+name);
  }
  const shapes={};
  for(const id of ['frontline-salvage','frontline-foundry','outer-works-E']){
    const m=s.meshes.find(m=>m.id===id),i=s.instances.find(i=>i.mesh===id);
    const bounds=[0,1,2].map(j=>[Math.min(...m.vertices.map(v=>v[j])),Math.max(...m.vertices.map(v=>v[j]))]);
    shapes[id]={bounds,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
    if(id==='outer-works-E' && i.position[0]-bounds[2][1]*i.scale[2]<=a.halfSize)
      throw Error('Kilns intrude on the playfield');
  }
  return {poses,cover:s.frontline.cover,blocks:a.blocks,surfaces:a.walkSurfaces,revision:a.mapRevision,shapes};
}"""

# Tag the two bodies, the gold repairs, five individual fuses and all three doors
# separately. Repaint only the selected face materials and preserve depth and snow.
CAPTURE = """async ({poses,canvas,updated})=>{
  const s=view.scene,gpu=view.depot,ctx=view.ctx;
  if(canvas)view.depot=null;
  function apply(next){
    view.scene=next;view.software=null;
    if(!canvas){gpu.setScene(next,'gyumri');gpu.lastView=null;gpu.stillReady=false;}
  }
  const tags=['cream','teal','gold','left','middle','right','cells'];
  function tint(coded){
    const materials={...s.materials};
    for(const [i,name] of tags.entries()){
      const rgb=[1,2,4].map(n=>coded && ((i+1)&n)?'ff':'00').join('');
      materials['mask'+name]={color:'#'+rgb};
    }
    const meshes=s.meshes.map(m=>{
      if(!['frontline-salvage','frontline-foundry','outer-works-E'].includes(m.id))return m;
      const faces=m.faces.map(f=>{
        const x=m.vertices[f.indices[0]][0];let label;
        if(m.id==='frontline-salvage'){
          if(f.material==='clayGold')label='gold';
          else if(f.material==='claySlip'||f.material==='clayCeladon')label=x<-.2?'cream':'teal';
        }
        if(f.material==='clayShutter')label=x< -8?'left':x<1?'middle':'right';
        if(f.material==='clayFuse')label='cells';
        return label?{...f,material:'mask'+label}:f;
      });
      return {...m,faces};
    });
    apply({...s,meshes,materials});
  }
  const trials=[],photos={},features=[];
  for(const [name,p] of Object.entries(poses))for(const zoom of [1,2])for(const tier of [1,.5,0])
      trials.push({name,p,zoom,tier});
  function frame({p,zoom,tier}){
    view.environmentDetail=tier;view.exploreMagnified=zoom===2;
    view.render({...p,id:'kiln-walk'},[],p.yaw,4500,false);
    return ctx.getImageData(0,0,800,450).data;
  }
  await new Promise(r=>setTimeout(r,120));
  for(const t of trials)if(t.tier===1){
    frame(t);photos[t.name+'-'+t.zoom]=view.canvas.toDataURL('image/jpeg',.93);
  }
  if(updated){
    tint(false);const dark=trials.map(frame);tint(true);
    for(const [i,t] of trials.entries()){
      const a=dark[i],b=frame(t),hits=tags.map(()=>0),fuses=new Set();
      for(let j=0;j<a.length;j+=4){
        let code=0;
        for(let k=0;k<3;k++)if(b[j+k]-a[j+k]>38)code|=1<<k;
        if(code)hits[code-1]++;
        if(code===7)fuses.add((j/4)%800);
      }
      const bars=[...fuses].filter(x=>!fuses.has(x-1)&&fuses.has(x+1)).length;
      features.push({name:t.name,zoom:t.zoom,tier:t.tier,bars,...Object.fromEntries(tags.map((tag,j)=>[tag,hits[j]]))});
    }
    apply(s);
  }
  view.depot=gpu;
  return {features,photos};
}"""


def cover_checks(pages, info):
    masks = []
    for index, cameras in enumerate([('jars', 'van'), ('charger', 'display')]):
        body = info['cover'][index]
        for name in cameras:
            eye = info['poses'][name]
            for crouched in (False, True):
                for pose, fraction in [('behind', 0), ('edge', .5), ('front', None)]:
                    if fraction is None:
                        t = .45
                        target = {a: eye[a]+t*(body[a]-eye[a]) for a in ('x', 'z')}
                        target.update(crouching=crouched)
                    else:
                        # The van is seen obliquely. Aim along the rear corner
                        # rather than through its end panel.
                        edge = .694 if name == 'van' and pose == 'edge' else fraction
                        target = actor_target(body, eye, edge, crouched)
                    masks.append(dict(location=name, position=pose, **compare_actor(pages, eye, target)))
    return masks


def check(before_url, after_url, output):
    output.mkdir(parents=True, exist_ok=True)
    issues = []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        report = dict(browser=browser.version, world='Coalclay', issues=issues, renders={})
        for mode in ('WebGL', 'Canvas'):
            pages = [browser.new_page() for _ in range(2)]
            info = []
            for page, url in zip(pages, (before_url, after_url)):
                page.goto(url.rstrip('/')+'/health')
                page.evaluate(OPEN)
                info.append(page.evaluate(LOAD))
            old, new = info
            for field in ('cover', 'blocks', 'surfaces'):
                assert old[field] == new[field], field
            for name, cam in new['poses'].items():
                assert all(cam[k] == old['poses'][name][k] for k in ('x','y','z','yaw'))
            for name in ('frontline-salvage', 'frontline-foundry'):
                assert old['shapes'][name]['bounds'] == new['shapes'][name]['bounds']
            if mode == 'WebGL':
                report.update(before=old['revision'], after=new['revision'], poses=new['poses'],
                              models=[old['shapes'], new['shapes']], cover=new['cover'])
                masks = cover_checks(pages, new)
                report['actorMasks'] = masks
                for sample in masks:
                    for t in sample['tiers']:
                        if t['gained'] or t['lost']:
                            issues.append(f"{sample['location']} {sample['position']} actor mask changed")
                        if sample['position']=='edge' and not 0 < t['after'] < t['possible']:
                            issues.append(f"{sample['location']} missing edge witness")
            assert new['revision'] == report['after'] and old['revision'] == report['before']
            a, b = [page.evaluate(CAPTURE, dict(poses=new['poses'], canvas=mode=='Canvas', updated=i==1))
                    for i,page in enumerate(pages)]
            photos = []
            for key, prior in a['photos'].items():
                current = b['photos'][key]
                pair = pages[1].evaluate(PAIR, [prior, current, 'Coalclay '+key])
                file = mode.lower()+'-'+key+'.jpg'
                (output/file).write_bytes(base64.b64decode(pair))
                photos.append(dict(image=file, changed=prior!=current))
            report['renders'][mode] = dict(photos=photos, features=b['features'])
            for row in b['features']:
                name = row['name']
                if name in ('van', 'jars') and min(row[k] for k in ('cream','teal','gold'))<4:
                    issues.append(f'{mode} {name} missing jar or seam')
                if name in ('return', 'kilns') and min(row[k] for k in ('left','middle','right'))<12:
                    issues.append(f'{mode} {name} missing shutter')
                if name in ('display','charger','bank') and row['zoom']==1 and row['bars']!=5:
                    issues.append(f'{mode} {name} fuse count {row["bars"]}')
            for page in pages:
                page.close()
        report['method'] = ('Fixed 800 × 450 game view at 4500 ms, two zooms, three detail settings. '
                            'Black and ID-colour passes retain snow and occlusion. Count separate lit '
                            'columns on the fuse strip at normal zoom. Actor coverage uses the WebGL depth buffer.')
        write(output/'coalclay.json', report)
    print('32 paired frames, 96 feature views and 72 actor masks', sorted(set(issues)))
    if issues:
        raise SystemExit(1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before_url, args.after_url, args.output)
