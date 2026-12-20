// Trace centre pulses against both the stand/bench cover and the city's visible triangles.
// Actor pixels come from the renderer separately, with its own eye height.
import {readFileSync,writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
import assert from 'node:assert/strict';

const [folder,pairsFile,fixtureFile,out,mode]=process.argv.slice(2);
const oblique=mode==='--angles';
assert(!mode || oblique);
const ranges=oblique ? [[19.5,25.1],[.86,1.26],[8.3,14.5]] : [[20,24.6],[.87,1.25],[8.8,14.1]];
const json=p=>JSON.parse(readFileSync(p,'utf8'));
const pairs=json(pairsFile),sample=json(fixtureFile);
const {worldScene:scene}=await import(pathToFileURL(resolve(folder,'wwwroot/assets/worlds/montreal/scene.js')).href);
const blocks=json(resolve(folder,'wwwroot/assets/maps/montreal.json')).blocks;
const sub=(a,b)=>a.map((v,i)=>v-b[i]);
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const triangles=[];
for (const {mesh,position,scale,rotationY} of scene.instances) {
  const shape=scene.meshes.find(m=>m.id===mesh);
  const c=Math.cos(rotationY),s=Math.sin(rotationY);
  const vertices=shape.vertices.map(p=>{
    const [x,y,z]=p.map((v,i)=>v*scale[i]);
    return [position[0]+c*x+s*z,position[1]+y,position[2]-s*x+c*z];
  });
  for (const {indices,material} of shape.faces) {
    for(let i=1;i<indices.length-1;i++){
      const points=[indices[0],indices[i],indices[i+1]].map(j=>vertices[j]);
      if (ranges.some(([lo,hi],j)=>points.every(p=>p[j]<lo)||points.every(p=>p[j]>hi))) continue;
      const [a,b,d]=points;
      triangles.push({mesh,material,a,u:sub(b,a),v:sub(d,a)});
    }
  }
}
function firstHit(origin,ray,limit){
  let result=null;
  for(const {mesh,material,a,u,v} of triangles){
    const q=cross(ray,v), det=dot(q,u);
    if(Math.abs(det)<1e-10)continue;
    const delta=sub(origin,a), t=dot(delta,q)/det;
    if(t<0||t>1)continue;
    const w=cross(delta,u), b=dot(w,ray)/det;
    if(b<0||b+t>1)continue;
    const d=dot(v,w)/det;
    if(d<0||d>limit)continue;
    result={mesh,material,d};limit=d;
  }
  return result;
}
function entry(origin,ray,block,limit){
  let lo=0,hi=limit;
  for(const [i,k,h] of [[0,'x',block.w/2],[2,'z',block.d/2]]){
    if(!ray[i]){
      if(Math.abs(origin[i]-block[k])>h)return null;
    }else{
      const a=(block[k]-h-origin[i])/ray[i],b=(block[k]+h-origin[i])/ray[i];
      lo=Math.max(lo,Math.min(a,b));hi=Math.min(hi,Math.max(a,b));
    }
  }
  return lo<=hi?origin.map((v,i)=>v+lo*ray[i]):null;
}
const results={},tangent=[];
for(const [key,outcomes] of Object.entries(sample.local)){
  const [place,i,side,stance]=key.split('/');
  if(!['stand','bench'].includes(place))continue;
  const [p,q]=pairs[place+'/'+i],[[x,z],[X,Z]]=side==='a'?[p,q]:[q,p];
  const height=tag=>tag==='S'?1.25:.87;
  const origin=[x,height(stance[0]),z],distance=Math.hypot(X-x,Z-z);
  const ray=sub([X,height(stance[1]),Z],origin).map(v=>v/distance);
  const block=blocks[place==='stand'?40:41];
  assert.equal(block.id,place==='stand'?'velo-repair-stand':'velo-wheel-bench');
  if(oblique){
    // Match the two yaw families in goldspoke_checks_room. End at the
    // near side of the target cylinder. Native outcomes decide who was hit.
    const yaw=Math.atan2(X-x,Z-z);
    for(let j=0;j<outcomes.length;j++){
      const offset=sample.offsets[j];
      const turn=j<17?Math.atan2(offset,distance):Math.asin(offset/distance);
      const mid=distance*Math.cos(turn),lateral=distance*Math.sin(turn);
      const direction=[Math.sin(yaw+turn),(height(stance[1])-origin[1])/mid,Math.cos(yaw+turn)];
      const limit=mid-Math.sqrt(Math.max(0,.45*.45-lateral*lateral));
      const wall=entry(origin,direction,block,limit);
      const id=key+'/'+j;
      assert(outcomes[j]==='.' || outcomes[j]==='*');
      if(!wall && outcomes[j]==='.'){
        assert(Math.abs(Math.abs(lateral)-.45)<1e-8,id);
        tangent.push(id);
        continue;
      }
      assert.equal(Boolean(wall),outcomes[j]==='.',id);
      results[id]={wall,mesh:firstHit(origin,direction,limit)};
    }
    continue;
  }
  const wall=entry(origin,ray,block,distance-.45),mesh=firstHit(origin,ray,distance-.45);
  assert.equal(Boolean(wall),outcomes[8]==='.',key);
  results[key]={wall,mesh};
}
assert.equal(Object.keys(results).length+tangent.length,oblique?200*sample.offsets.length:200);
writeFileSync(out,JSON.stringify(oblique?{results,tangent}:results));
console.log(oblique?'Workshop angular sweep':'Workshop direct rays',Object.values(results).reduce((c,{wall,mesh})=>{
  const k=(wall?'blocked':'hit')+(mesh?'Art':'Gap');c[k]=(c[k]??0)+1;return c;
},{}));
