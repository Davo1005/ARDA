// node game/qa/wayfern_saffron.mjs BASELINE CANDIDATE WORK REPORT
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {indexScene} from './ParallaxArrivals/scene_segments.mjs';
const [before,after,work,output]=process.argv.slice(2);
const read=p=>JSON.parse(readFileSync(p,'utf8'));
const record={};
async function build(dir,world){
  const root=pathToFileURL(dir+'/wwwroot/assets/');
  const {dressSector}=await import(new URL('frontline-art.js',root));
  const {worldScene}=await import(new URL('worlds/'+world+'/scene.js',root));
  const map=read(new URL('maps/'+world+'.json',root)),front=read(new URL('frontlines.json',root))[world];
  const layout={...map,world,blocks:[...map.blocks,...front.cover],
    walkSurfaces:[...(map.walkSurfaces??[]),...front.walkSurfaces]};
  const scene=dressSector(worldScene,layout);
  return {layout,scene,...indexScene(scene)};
}
function checkPaint(a,b){
  const old=a.meshes,newer=b.meshes;
  assert.deepEqual(a.instances,b.instances);
  assert.equal(old.length,newer.length);
  const changed={};
  for(const [i,m] of old.entries()){
    const n=newer[i];
    if(!['frontline-screen-0','frontline-screen-1'].includes(m.id)){
      assert.deepEqual(n,m);
      continue;
    }
    assert.equal(n.id,m.id);
    assert.deepEqual(n.vertices.slice(0,m.vertices.length),m.vertices);
    const prior=n.faces.filter(f=>f.indices[0]<m.vertices.length);
    const added=n.faces.filter(f=>f.indices[0]>=m.vertices.length);
    const kept=new Set(prior.map(f=>f.indices[0]+'|'+f.indices.join()));
    const cut=m.faces.filter(f=>!kept.has(f.indices[0]+'|'+f.indices.join()));
    assert.equal(cut.length,2);
    assert.deepEqual(prior,m.faces.filter(f=>!cut.includes(f)));
    assert.equal(added.length,45);
    const areas=[];
    // Each original vertical rectangle stays on its old plane. Inspect
    // winding, all vertex bounds, area and the join of the two paint bands.
    for(const f of cut){
      assert.equal(f.material,'flAluminium');
      const points=f.indices.map(j=>m.vertices[j]);
      const fixed=points.every(p=>p[0]===points[0][0])?0:2,axis=2-fixed;
      const coords=points.map(p=>p[axis]),ys=points.map(p=>p[1]);
      const repl=added.map(r=>r.indices.map(j=>n.vertices[j]))
        .filter(vs=>vs.every(p=>p[fixed]===points[0][fixed]));
      const area=vs=>vs.reduce((sum,p,k)=>{
        const q=vs[(k+1)%vs.length];
        return sum+(p[axis]*q[1]-q[axis]*p[1])/2;
      },0);
      for(const vs of repl){
        assert.ok(area(vs)*area(points)>0);
        for(const p of vs)assert.ok(p[axis]>=Math.min(...coords)&&p[axis]<=Math.max(...coords)
          &&p[1]>=Math.min(...ys)&&p[1]<=Math.max(...ys));
      }
      assert.ok(Math.abs(area(points)-repl.reduce((sum,v)=>sum+area(v),0))<1e-9);
      areas.push({fixedAxis:fixed,plane:points[0][fixed],faces:repl.length});
    }
    const bands=added.filter(f=>f.material==='tpIce');
    assert.equal(bands.length,4);
    for(const f of bands) {
      const vs=f.indices.map(j=>n.vertices[j]);
      assert.ok(Math.abs(Math.abs(vs[0][1]-vs[3][1])*1.85-.064)<1e-9);
    }
    changed[m.id]={before:m.faces.length,after:n.faces.length,replaced:cut.length,
      planes:areas,paintHeightMm:64};
  }
  assert.equal(Object.keys(changed).length,2);
  return changed;
}
for(const [key,world] of [['saffron','saffron-tideworks'],['cinder','cinder-library']]){
  const a=await build(before,world),b=await build(after,world);
  assert.deepEqual(a.layout,b.layout);
  const left=read(work+'/before/'+key+'-input.json');
  const right=read(work+'/after/'+key+'-input.json');
  assert.deepEqual(left,right);
  const old=read(work+'/before/geometry.json').worlds[key],fresh=read(work+'/after/geometry.json').worlds[key];
  assert.deepEqual(old.fixed,fresh.fixed);
  const result=record[world]={before:old.revision,after:fresh.revision,servers:[old.server,fresh.server],
    probes:left.length,open:0,unmarked:0,triangleDistancesChanged:0,maxDeltaMm:0,
    native:fresh.native,nativeHits:fresh.damage,static:fresh.fixed};
  if(key==='saffron'){
    assert.notEqual(old.revision,fresh.revision);
    result.metal=checkPaint(a.scene,b.scene);
  }else{
    assert.equal(old.revision,fresh.revision);
    assert.deepEqual(a.scene.meshes,b.scene.meshes);
  }
  for(const {from,to,stop,offset} of left){
    const x=a.cast(from,to)[0],y=b.cast(from,to)[0];
    assert.equal(Boolean(x),Boolean(y));
    if(stop===null){
      assert.ok(!y);
      result.open++;
    }else if(!y){
      assert.notEqual(offset%50,0);
      result.unmarked++;
    }else{
      const delta=1000*Math.abs(x[3]-y[3]);
      result.maxDeltaMm=Math.max(result.maxDeltaMm,delta);
      if(delta>1e-6)result.triangleDistancesChanged++;
    }
  }
  assert.equal(result.open,old.open);
  assert.equal(result.unmarked,old.gaps);
  assert.equal(result.triangleDistancesChanged,0);
  console.log(world,result);
}
writeFileSync(output,JSON.stringify(record,null,2)+'\n');
