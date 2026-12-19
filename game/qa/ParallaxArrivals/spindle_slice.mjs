// Use the published scene so the cut follows the actual fittings and rotation.
import {readFileSync} from "node:fs";
import {pathToFileURL} from "node:url";

const root=pathToFileURL(process.argv[2]+"/wwwroot/assets/");
const json=async file=>(await import(new URL(file,root),{with:{type:"json"}})).default;
const {dressSector}=await import(new URL("frontline-art.js",root));
const {worldScene}=await import(new URL("worlds/cape-town/scene.js",root));
const world="cape-town", map=await json("maps/cape-town.json"), line=(await json("frontlines.json"))[world];
const scene=dressSector(worldScene,{...map,world,blocks:[...map.blocks,...line.cover],
  walkSurfaces:[...map.walkSurfaces,...line.walkSurfaces]});

function slice({mesh:id,position:[px,py,pz],scale:[sx,sy,sz],rotationY},height) {
  const mesh=scene.meshes.find(m=>m.id===id);
  const c=Math.cos(rotationY),s=Math.sin(rotationY);
  const points=mesh.vertices.map(([x,y,z])=>[px+c*x*sx+s*z*sz,py+sy*y,pz-s*x*sx+c*z*sz]);
  return mesh.faces.flatMap(({indices},face)=>{
    const ends=[];
    for(const [i,index] of indices.entries()) {
      const [x,y,z]=points[index], [xx,yy,zz]=points[indices[(i+1)%indices.length]];
      if((y>height)===(yy>height))continue;
      const t=(height-y)/(yy-y);
      ends.push([x+t*(xx-x),z+t*(zz-z)]);
    }
    if(!ends.length)return [];
    if(ends.length!==2)throw new Error("Ambiguous cut "+id+"/"+face);
    return [[face,...ends]];
  });
}

const contact=JSON.parse(readFileSync(process.argv[3],"utf8"));
const {cyan:c,amber:a}=contact.assignments.find(({samples:[{cyan,amber}]})=>
  cyan.seat===5&&amber.seat===5).samples[97];
const height=c.torsoY;
const shutter=[], receiver=[], otherHits=[];
const gap=([x,z])=>x-(c.x+(a.x-c.x)*(z-c.z)/(a.z-c.z));
for(const inst of scene.instances) {
  for(const edge of slice(inst,height)) {
    const [face,p,q]=edge;
    if(inst.mesh==="frontline-foundry")receiver.push(edge);
    if(inst.mesh==="cape-auction-hall-fittings"&&[p,q].every(([x,z])=>x>=7.25&&z>=5&&z<7.1)){
      shutter.push(edge);
      continue;
    }
    const u=gap(p), v=gap(q);
    if(u*v>0||u===v)continue;
    const z=p[1]+(q[1]-p[1])*u/(u-v);
    if(z>c.z&&z<a.z)otherHits.push([inst.mesh,face,Number(z.toFixed(6))]);
  }
}
console.log(JSON.stringify({height,shutter,receiver,otherHits}));
