// Measure the floor triangles under the recorded west-north t58 pixel.
// Usage after haulback_edge.py: node game/qa/haulback_edge.mjs PUBLICATION WORK
import {readFile, writeFile} from "node:fs/promises";
import {resolve} from "node:path";
import {pathToFileURL} from "node:url";
import {gunzipSync} from "node:zlib";
import {strict as assert} from "node:assert";

const [publication,work] = process.argv.slice(2);
const root = resolve(publication,"wwwroot/assets");
const base = pathToFileURL(resolve(root,"worlds/cloudbell-conservatory/scene.js"));
const {worldScene} = await import(base);
const hall = worldScene.meshes.find(m=>m.id==="cloudbell-glass-seed-hall");
const instance = worldScene.instances.find(p=>p.mesh===hall.id);
assert.deepEqual(instance.position,[0,0,0]);
assert.equal(instance.rotationY,0);
assert.deepEqual(instance.scale,[1,1,1]);
const path = "game/verification/arda-worlds";
const {routes} = JSON.parse(gunzipSync(await readFile(path+"/petal/motion/poses.json.gz")));
const trace = routes.find(r=>r.site==="west-north"&&r.face==="west"&&r.posture==="CC"&&r.returning);
const {camera,actor,pulse} = trace.samples.find(s=>s.tick===58);
const key="west-north/west/CC/back/58";
const publicationChecks = JSON.parse(await readFile(path+"/wayfern/checks/regression.json"));
const delta=publicationChecks.cloudbell.masks.detail.find(r=>r.mode==="640-off"&&r.key===key);
const [[x,y,oldAlpha,newAlpha]]=delta.xyBeforeAfterAlpha;
const eye=camera.y+1.33-(camera.crouching?.38:0),focal=Math.min(640*.77,360*1.25);
const sin=Math.sin(camera.yaw),cos=Math.cos(camera.yaw);
const project=(offset,height)=>{
  const depth=focal*(eye-height)/(y+offset[1]-180),right=(x+offset[0]-320)*depth/focal;
  return [camera.x+sin*depth+cos*right,camera.z+cos*depth-sin*right];
};
const offsets=[[0,0],[1,0],[1,1],[0,1]];
const bound = (points,index)=>[Math.min(...points.map(p=>p[index])),Math.max(...points.map(p=>p[index]))];
const area2=([x,z],[a,b],[c,d])=>(a-x)*(d-z)-(b-z)*(c-x);
function measure(mesh){
  const triangles=[];
  const paint=[];
  for(const [index,{indices,material}] of mesh.faces.entries()){
    const points=indices.map(i=>mesh.vertices[i]);
    if(!points.every(p=>p[1]===points[0][1])) continue;
    const height=points[0][1];
    if(height<-.024||height>.001)continue;
    if(material.startsWith("pt"))paint.push(...points);
    for(let i=1;i<points.length-1;i++){
      // Same face fan as worldTriangles. A triangle containing all four projected
      // corners covers this entire pixel in ideal real-valued coordinates.
      const tri=[points[0],points[i],points[i+1]].map(([x,,z])=>[x,z]);
      const total=area2(...tri);
      if(Math.abs(total)<1e-12) continue;
      const weights=offsets.map(offset=>{
        const p=project(offset,height);
        return tri.map((a,j)=>area2(a,tri[(j+1)%3],p)/total);
      });
      const minimum=Math.min(...weights.flat());
      if(minimum>=0)triangles.push({index,fan:i,material,height,triangleXZ:tri,minimumBarycentric:minimum});
    }
  }
  return {faces:mesh.faces.length,triangles,paintBoundsXYZ:paint.length?[0,1,2].map(i=>bound(paint,i)):null};
}

const trials={control:measure(hall)};
for(const name of ["carved","tileOnly","insert","offset","centred"]){
  const src=await readFile(name==="carved"?new URL("wayfern.js",base):resolve(work,name+".js"),"utf8");
  const geometry=JSON.stringify(pathToFileURL(resolve(root,"depot/geometry.js")).href);
  const code=src.replace('"../../depot/geometry.js"',geometry)+"\nexport {tiles};";
  const {tiles}=await import("data:text/javascript;base64,"+Buffer.from(code).toString("base64"));
  const models=[hall];
  tiles(models);
  assert.deepEqual(models[0].floorFaces,hall.faces);
  trials[name]=measure(models[0]);
}
const old=trials.control.triangles.find(t=>t.material==="seedTile");
assert(old);
assert.notDeepEqual(trials.carved.triangles.find(t=>t.material==="seedTile")?.triangleXZ,old.triangleXZ);
for(const name of ["tileOnly","insert","offset","centred"])
  assert.deepEqual(trials[name].triangles.find(t=>t.material==="seedTile")?.triangleXZ,old.triangleXZ);
const geometry={key,pulse,eye,focal,camera,actor,pixel:{x,y,oldAlpha,newAlpha},
  pixelCornersXZ:offsets.map(offset=>project(offset,old.height)),trials};
await writeFile(resolve(work,"triangle.json"),JSON.stringify(geometry,null,2)+"\n");
console.log({old,carved:trials.carved.triangles,centred:trials.centred.paintBoundsXYZ});
