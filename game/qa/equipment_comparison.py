"""Shared controls for measuring painted details against normal game depth in both renderers."""
import base64

from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, PAIR, write
from platform_cover_check import actor_target, compare_actor


LOAD = """async ({world,weather}) => {
  const k=world,t=await import('/frontline-tour.js'),a=await(await fetch('/api/arena?world='+k)).json();
  const native=window.Image,pending=[];
  window.Image=class extends native{
    constructor(...args){super(...args);pending.push(this);}
  };
  try{
    await view.setArena(a);
    await Promise.all(pending.filter(i=>i.src).map(i=>i.decode()));
  }finally{window.Image=native;}
  const s=view.scene,st=t.frontlineStops(k,s);
  if(!view.depot?.gl || s.atmosphere.weather!==weather)throw Error('Unexpected scene or weather');
  /* CAMERAS */
  for(const [name,p] of Object.entries(poses)){
    p.y??=0;
    if(Math.abs((view.floorAt.heightAt.supportAt?.(p.x,p.z)??0)-p.y)>.001 ||
       a.blocks.some(b=>Math.abs(p.x-b.x)<b.w/2+.45 && Math.abs(p.z-b.z)<b.d/2+.45 && b.h>p.y))
      throw Error('Occupied camera '+name);
  }
  /* GEOMETRY */
  return {poses,cover:s.frontline.cover,blocks:a.blocks,surfaces:a.walkSurfaces,revision:a.mapRevision,shapes};
}"""

CAPTURE = """async ({world,poses,canvas,updated})=>{
  const s=view.scene,gpu=view.depot,ctx=view.ctx;
  if(canvas)view.depot=null;
  function apply(next){
    view.scene=next;view.software=null;
    if(!canvas){gpu.setScene(next,world);gpu.lastView=null;gpu.stillReady=false;}
  }
  /* TAGS */
  if(tags.length>7)throw Error('RGB feature pass supports at most seven IDs');
  function tint(coded){
    const materials={...s.materials};
    for(const [i,name] of tags.entries()){
      const rgb=[1,2,4].map(n=>coded && ((i+1)&n)?'ff':'00').join('');
      materials['mask'+name]={color:'#'+rgb};
    }
    const meshes=s.meshes.map(m=>{
      /* SELECT */
      return {...m,faces};
    });
    apply({...s,meshes,materials});
  }
  const trials=[],photos={},features=[];
  for(const [name,p] of Object.entries(poses))for(const zoom of [1,2])for(const tier of [1,.5,0])
      trials.push({name,p,zoom,tier});
  function frame({p,zoom,tier}){
    view.environmentDetail=tier;view.exploreMagnified=zoom===2;
    // Overhead inspection changes only the lens height. Footing and the
    // camera used for actor coverage remain at the signed ground position.
    const y=zoom===2 && p.detailHeight && p.y===0?p.detailHeight:p.y;
    const crouching=zoom===2 && p.lowPanel && p.y===0;
    view.render({...p,y,crouching,id:'equipment-walk'},[],p.yaw,4500,false);
    return ctx.getImageData(0,0,800,450).data;
  }
  await new Promise(r=>setTimeout(r,120));
  for(const t of trials)if(t.tier===1){
    frame(t);photos[t.name+'-'+t.zoom]=view.canvas.toDataURL('image/jpeg',.93);
  }
  if(updated){
    tint(false);const dark=trials.map(frame);tint(true);
    for(const [i,t] of trials.entries()){
      const a=dark[i],b=frame(t),hits=tags.map(()=>0),columns=tags.map(()=>new Uint16Array(800));
      // Two devices can display the same pattern in one shot. A camera
      // may restrict the count to its own subject in the 800px frame.
      // Both renders and their occlusion tests still use the entire scene.
      const [left,right]=t.p.featureColumns??[0,800];
      for(let j=0;j<a.length;j+=4){
        let code=0;
        for(let k=0;k<3;k++)if(b[j+k]-a[j+k]>38)code|=1<<k;
        if(code && code<=tags.length){
          const x=(j/4)%800;
          if(x<left || x>=right)continue;
          hits[code-1]++;
          columns[code-1][x]++;
        }
      }
      // A thin antialiased edge of another tint can share an ID. Count only
      // runs at least two columns wide containing 1% of that feature's pixels.
      function runs(xs,minimum){
        let n=0,width=0,area=0;
        for(let x=0;x<=xs.length;x++){
          if(xs[x]){width++;area+=xs[x];continue;}
          if(width>=2 && area>=minimum)n++;
          width=area=0;
        }
        return n;
      }
      const groups=Object.fromEntries(tags.map((tag,j)=>[tag,runs(columns[j],hits[j]*.01)]));
      const bars=tags[6]==='cells'?runs(columns[6],0):undefined;
      const result={name:t.name,zoom:t.zoom,tier:t.tier,groups,bars,...Object.fromEntries(tags.map((tag,j)=>[tag,hits[j]]))};
      if(t.p.witnesses){
        // Count tagged pixels within 12 cm of each projected marker. For
        // repeated objects, require separate windows to prevent double counts.
        const {x,z,yaw}=t.p,c=Math.cos(yaw),s=Math.sin(yaw);
        result.witnesses={};
        for(const [name,points] of Object.entries(t.p.witnesses)){
          const windows=[],xs=columns[tags.indexOf(name)];
          result.witnesses[name]=points.map(([u,v])=>{
            const distance=(u-x)*s+(v-z)*c;
            if(distance<=.06)throw Error('Marker behind camera '+name);
            const scale=562.5*t.zoom/distance,mid=400+((u-x)*c-(v-z)*s)*scale;
            const lo=Math.max(0,Math.floor(mid-.12*scale)),hi=Math.min(800,Math.ceil(mid+.12*scale));
            if(lo>=hi || windows.some(([a,b])=>lo<b && hi>a))throw Error('Bad marker window '+name);
            windows.push([lo,hi]);
            return xs.subarray(lo,hi).reduce((a,b)=>a+b,0);
          });
        }
      }
      features.push(result);
    }
    apply(s);
  }
  view.depot=gpu;
  return {features,photos};
}"""


def cover_checks(pages, info, pairs, edges, walls, edge_clearances=None):
    masks = []
    bodies = list(info['cover'][:len(pairs)])
    # A sign can be fixed to an existing building wall outside the cover list.
    for point in walls:
        body, = [b for b in info['blocks'] if (b['x'], b['z']) == point]
        bodies.append(body)
    for body, cameras in zip(bodies, [*pairs, *walls.values()], strict=True):
        for name in cameras:
            eye = info['poses'][name]
            for crouched in (False, True):
                for pose, fraction in [('behind', 0), ('edge', .5), ('front', None)]:
                    if fraction is None:
                        t = .45
                        target = {a: eye[a]+t*(body[a]-eye[a]) for a in ('x', 'z')}
                        target.update(crouching=crouched)
                    else:
                        edge = edges.get(name, fraction) if pose == 'edge' else fraction
                        clearance = (edge_clearances or {}).get(name, .59) if pose == 'edge' else .59
                        target = actor_target(body, eye, edge, crouched, clearance=clearance)
                    masks.append(dict(location=name, position=pose, **compare_actor(pages, eye, target)))
    return masks


# A low housing should only hide actor samples inside its actual collider.
# Rasterise the server box at the same MSAA sample locations as the real art.
ADD_SOLID = """async blocks => {
  const {box,mesh,instance}=await import('/assets/depot/geometry.js');
  const s=view.scene,solid=mesh('cover-reference');
  for(const b of blocks)box(solid,'flIron',b.x,b.h/2,b.z,b.w,b.h,b.d);
  view.depot.setScene({...s,meshes:[...s.meshes,solid],
    instances:[...s.instances,instance(solid.id,0,0,0)]},view.layout.world);
  view.depot.lastView=null;
}"""


def compare_equipment(before_url, after_url, output, *, world, title, weather, cameras, geometry,
                      tags, select, pairs, edges, validate, filename, method, walls=None,
                      sealed_centres=(), solid_index=None, added_cover=(), edge_clearances=None,
                      west_extensions=(), east_extensions=(), south_extensions=(), pulse_surfaces=(),
                      added_blocks=(), north_extensions=()):
    load = LOAD.replace('/* CAMERAS */', cameras).replace('/* GEOMETRY */', geometry)
    capture = CAPTURE.replace('/* TAGS */', tags).replace('/* SELECT */', select)
    output.mkdir(parents=True, exist_ok=True)
    issues = []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        report = dict(browser=browser.version, world=title, issues=issues, renders={})
        for mode in ('WebGL', 'Canvas'):
            pages = [browser.new_page() for _ in range(2)]
            info = []
            for page, url in zip(pages, (before_url, after_url)):
                page.goto(url.rstrip('/')+'/health')
                page.evaluate(OPEN)
                info.append(page.evaluate(load, dict(world=world, weather=weather)))
            old, new = info
            controls = list(added_cover) + list(added_blocks)
            # Render just the extensions. A full box would fill existing recesses.
            extensions = [(a, b, 'w', 'x', -1) for a, b in west_extensions]
            extensions.extend((a, b, 'w', 'x', 1) for a, b in east_extensions)
            extensions.extend((a, b, 'd', 'z', -1) for a, b in south_extensions)
            extensions.extend((a, b, 'd', 'z', 1) for a, b in north_extensions)
            for prior, wider, size, axis, direction in extensions:
                assert not added_cover and solid_index is None
                gain = wider[size] - prior[size]
                assert gain > 0 and abs(wider[axis] - direction*gain/2 - prior[axis]) < 1e-9
                assert all(prior[k] == wider[k] for k in prior if k not in (size, axis))
                controls.append({**prior, axis: prior[axis] + direction*wider[size]/2, size: gain})
            for field in ('cover', 'blocks', 'surfaces'):
                expected = old[field].copy()
                if field != 'surfaces':
                    for prior, wider, _, _, _ in extensions:
                        assert expected.count(prior) == 1
                        expected[expected.index(prior)] = wider
                    if field == 'blocks' and added_blocks:
                        # Map solids precede the frontline cover in the arena packet.
                        start = len(old['blocks']) - len(old['cover'])
                        assert old['blocks'][start:] == old['cover']
                        expected[start:start] = added_blocks
                    expected.extend(added_cover)
                else:
                    # Existing masonry may acquire pulse collision. Compare all
                    # signed dimensions and heights, including unmarked surfaces.
                    for solid in pulse_surfaces:
                        assert expected.count(solid) == 1
                        expected[expected.index(solid)] = {**solid, 'blocksPulse': True}
                assert expected == new[field], field
            for name, cam in new['poses'].items():
                assert all(cam[k] == old['poses'][name][k] for k in ('x','y','z','yaw'))
            for name in ('frontline-salvage', 'frontline-foundry'):
                assert old['shapes'][name]['bounds'] == new['shapes'][name]['bounds']
            if mode == 'WebGL':
                report.update(before=old['revision'], after=new['revision'], poses=new['poses'],
                              models=[old['shapes'], new['shapes']], cover=new['cover'])
                masks = cover_checks(pages, new, pairs, edges, walls or {}, edge_clearances)
                if solid_index is not None or controls:
                    # Preserve the unmodified before/after data too. Use a separate
                    # page so the opaque reference cannot leak into the photographs.
                    report['originalActorMasks'] = masks
                    reference = browser.new_page()
                    reference.goto(before_url.rstrip('/')+'/health')
                    reference.evaluate(OPEN)
                    reference.evaluate(load, dict(world=world, weather=weather))
                    controls = controls or [old['cover'][solid_index]]
                    reference.evaluate(ADD_SOLID, controls)
                    masks = cover_checks([reference, pages[1]], new, pairs, edges, walls or {}, edge_clearances)
                    reference.close()
                    # New panels may screen a neighbouring edge. Retain the original
                    # front witnesses and require every change to match solid cover.
                    fitted = pairs[solid_index] if solid_index is not None else ()
                    for sample in report['originalActorMasks']:
                        for tier in sample['tiers']:
                            if tier['gained'] or (tier['lost'] and
                                    ((solid_index is not None and sample['location'] not in fitted) or sample['position'] == 'front')):
                                issues.append(f"{sample['location']} unexpected change outside fitted cover")
                report['actorMasks'] = masks
                # New solid centre plates must hide both standing and crouching actors.
                # At their edges and in front we still require bit-for-bit equivalence.
                for name in sealed_centres:
                    behind = [m for m in masks if m['location'] == name and m['position'] == 'behind']
                    if {m['target']['crouching'] for m in behind} != {True, False}:
                        issues.append(f"{name} missing centre controls")
                for sample in masks:
                    for t in sample['tiers']:
                        if sample['location'] in sealed_centres and sample['position'] == 'behind':
                            if t['after'] or t['gained'] or t['lost'] != t['before'] or not t['possible']:
                                issues.append(f"{sample['location']} visible through solid panel")
                        elif t['gained'] or t['lost']:
                            issues.append(f"{sample['location']} {sample['position']} actor mask changed")
                        if sample['position']=='edge' and not 0 < t['after'] < t['possible']:
                            issues.append(f"{sample['location']} missing edge witness")
            assert new['revision'] == report['after'] and old['revision'] == report['before']
            a, b = [page.evaluate(capture, dict(world=world, poses=new['poses'], canvas=mode=='Canvas', updated=i==1))
                    for i,page in enumerate(pages)]
            photos = []
            for key, prior in a['photos'].items():
                current = b['photos'][key]
                pair = pages[1].evaluate(PAIR, [prior, current, title+' '+key])
                file = mode.lower()+'-'+key+'.jpg'
                (output/file).write_bytes(base64.b64decode(pair))
                photos.append(dict(image=file, changed=prior!=current))
            report['renders'][mode] = dict(photos=photos, features=b['features'])
            for row in b['features']:
                validate(mode, row, issues)
            for page in pages:
                page.close()
        report['method'] = ('Fixed 800 × 450 game view at 4500 ms, two zooms, three detail settings. '
                            'Black and ID-colour passes retain weather and occlusion. '
                            'Actor coverage uses the WebGL depth buffer. ' + method)
        write(output/filename, report)
    print(f'{2*len(photos)} paired frames, {2*len(b["features"])} feature views and {len(masks)*3} actor masks',
          sorted(set(issues)))
    if issues:
        raise SystemExit(1)
