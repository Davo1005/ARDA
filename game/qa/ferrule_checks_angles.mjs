// Trace all native workshop aims against both the stand/bench cover and the city's visible triangles.
// Actor pixels come from the renderer separately, with its own eye height.
import {readFileSync,writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
import assert from 'node:assert/strict';

const [folder,pairsFile,fixtureFile,out]=process.argv.slice(2);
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
      const ranges=[[19.4,25.2],[.86,1.26],[8.3,14.7]];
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
const results={};
for(const [key,outcomes] of Object.entries(sample.local)){
  const [place,i,side,stance]=key.split('/');
  if(!['stand','bench'].includes(place))continue;
  const [p,q]=pairs[place+'/'+i],[[x,z],[X,Z]]=side==='a'?[p,q]:[q,p];
  const height=tag=>tag==='S'?1.25:.87;
  const origin=[x,height(stance[0]),z],distance=Math.hypot(X-x,Z-z);
  const base=Math.atan2(X-x,Z-z);
  const block=blocks[place==='stand'?40:41];
  const direct=[];
  for (let j=0;j<outcomes.length;j++){
    const offset=sample.offsets[j];
    const offsetRad=j<17?Math.atan2(offset,distance):Math.asin(offset/distance);
    const yaw=base+offsetRad,dx=Math.sin(yaw),dz=Math.cos(yaw);
    const mid=(X-x)*dx+(Z-z)*dz,lat=(X-x)*dz-(Z-z)*dx;
    const ray=[dx,(height(stance[1])-height(stance[0]))/mid,dz];
    // At exact tangency the server's recipient ledger decides whether the target
    // cylinder was reached. A no-recipient result with no blocker is kept apart.
    const limit=mid-Math.sqrt(Math.max(0,.45*.45-lat*lat));
    const wall=entry(origin,ray,block,limit);
    const mesh=firstHit(origin,ray,limit);
    const id=key+'/'+j,aim=origin.map((p,i)=>p+mid*ray[i]);
    const hit=outcomes[j]==='*';
    assert(hit||outcomes[j]==='.',id);
    assert(!hit||!wall,id);
    if(!hit&&!wall)assert(Math.abs(offset)===.45,id);
    if(hit)direct.push(id);
    results[id]={kind:hit?'clear':wall?'stop':'tangent',yaw,offsetRad,start:origin,aim,wall,mesh};
  }
  direct.sort((a,b)=>results[a].offsetRad-results[b].offsetRad);
  if(direct.length){
    results[direct[0]].kind='hit';
    results[direct.at(-1)].kind='hit';
  }
}
assert.equal(Object.keys(results).length,21800);
writeFileSync(out,JSON.stringify(results));
console.log('Workshop angular samples',Object.values(results).reduce((c,{kind,mesh})=>{
  const k=kind+(mesh?'Art':'Gap');c[k]=(c[k]??0)+1;return c;
},{}));
