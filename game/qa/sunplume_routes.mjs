import {indexScene} from './ParallaxArrivals/scene_segments.mjs';
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
const [game,dest,phase]=process.argv.slice(2);
assert(['before','after'].includes(phase));
const base=pathToFileURL(game+'/wwwroot/assets/');
const world='gyumri';
const {worldScene}=await import(new URL('worlds/'+world+'/scene.js',base));
const {dressSector}=await import(new URL('frontline-art.js',base));
const map=JSON.parse(readFileSync(new URL('maps/'+world+'.json',base)));
const line=JSON.parse(readFileSync(new URL('frontlines.json',base)))[world];
const scene=dressSector(worldScene,{...map,world,blocks:[...map.blocks,...line.cover],walkSurfaces:[...(map.walkSurfaces??[]),...line.walkSurfaces]});
const names=['thread-yard','thread-ramp'];
const plates=scene.meshes.filter(m=>names.includes(m.id));
assert.equal(plates.length,phase==='after'?2:0);
const actual=indexScene(scene);
const moved=phase==='after'?indexScene({...scene,instances:scene.instances.filter(i=>names.includes(i.mesh)),
  meshes:plates.map(m=>({...m,vertices:m.vertices.map(([x,y,z])=>[x,y-.16,z])}))}):null;
const read=file=>JSON.parse(readFileSync(dest+'/'+file+'.json'));
const native=read('grazing');
const controls=read('probes').shots;
const values=plates.flatMap(m=>m.vertices.map(p=>p[1]));
const bounds=values.length?[Math.min(...values),Math.max(...values)]:null;
if(bounds)assert(bounds[0]>1.25);
function first(index,a,b){
  const hit=index?.cast(a,b)[0];
  return hit?[...hit.slice(0,3),...hit.slice(5).map(x=>+x.toFixed(7))]:null;
}
// Reconstruct the low prototype solely by translating the final two panels.
// The other meshes and the actual collision records are untouched.
const shots=[...native,...controls].map(row=>{
  const {origin:p,target:q,height:y= (row.low ? .87 : 1.25),clear}=row;
  const length=Math.hypot(q.x-p.x,q.z-p.z);
  const t=(length-.45)/length;
  const a=[p.x,y,p.z],b=[p.x+(q.x-p.x)*t,y,p.z+(q.z-p.z)*t];
  const current=first(actual,a,b),lowered=first(moved,a,b);
  if(clear)assert(!current,'Unexpected opaque contact '+JSON.stringify({row,current}));
  return {clear,current,lowered};
});
const fan=[];
for(const side of [-1,1])for(const height of [1.21,1.25]){
  let prior=0,clear=0,probes=0;
  for(let i=1;i<=13;i++)for(let j=2;j<=19;j++){
    const a=[side*(1.95+i*.0002),height,-20.75],b=[side*(1.95+j*.001),height,-8.45];
    probes++;
    if(first(moved,a,b))prior++;
    if(!first(actual,a,b))clear++;
  }
  assert.equal(clear,probes);
  fan.push({side,height,probes,loweredIntersections:prior,clear});
}
const result={bounds,triangles:actual.count,shots,fan};
writeFileSync(dest+'/triangles.json',JSON.stringify(result)+'\n');
console.log(phase,fan,shots.filter(s=>s.lowered).length);
