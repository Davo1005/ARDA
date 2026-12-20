// Appended to the shared finite-triangle and published-scene imports by the route runner.
const {walk}=JSON.parse(readFileSync(process.argv[3],"utf8"));
const {rays}=JSON.parse(readFileSync(process.argv[4],"utf8"));
const active=scene.instances.filter(v=>["cape-quay-sail-loft","quay-sailmakers"].includes(v.mesh));
const entries=[], meshes=[];
for(const item of active){
  if(item.position.some(Boolean)||item.rotationY||item.scale.some(x=>x!==1))throw Error("unexpected transform");
  const m=scene.meshes.find(q=>q.id===item.mesh);
  meshes.push({id:m.id,faces:m.faces.length,sha256:createHash("sha256").update(JSON.stringify(m)).digest("hex")});
  for(const [face,{indices,material}] of m.faces.entries())for(let j=2;j<indices.length;j++){
    const [a,b,c]=[indices[0],indices[j-1],indices[j]].map(i=>m.vertices[i]);
    entries.push({mesh:m.id,face,material,hit:triangle(a,b,c)});
  }
}
// Other static triangles in these lanes. Cull with a padded axis-aligned box.
const nearby=[];
for(const inst of scene.instances.filter(m=>!active.includes(m))){
  const m=scene.meshes.find(q=>q.id===inst.mesh);
  const [tx,ty,tz]=inst.position,[sx,sy,sz]=inst.scale,s=Math.sin(inst.rotationY),c=Math.cos(inst.rotationY);
  const points=m.vertices.map(([x,y,z])=>[tx+c*x*sx+s*z*sz,ty+y*sy,tz-s*x*sx+c*z*sz]);
  for(const [face,{indices,material}] of m.faces.entries()){
    const p=indices.map(i=>points[i]);
    if(p.every(a=>a[0]<-22.3)||p.every(a=>a[0]>-11.7)||p.every(a=>a[1]<.8)||p.every(a=>a[1]>4.6)||p.every(a=>a[2]<-25.1)||p.every(a=>a[2]>-7))continue;
    for(let j=2;j<p.length;j++)nearby.push({mesh:m.id,face,material,hit:triangle(p[0],p[j-1],p[j])});
  }
}
function sight(start,end){
  const d=sub(end,start),near={};
  for(const {mesh,face,material,hit}of entries){
    const t=hit(start,d);
    if(t&&(!near[mesh]||near[mesh].t>t))near[mesh]={t,face,material};
  }
  for(const {mesh,face,material,hit} of nearby){
    const t=hit(start,d);
    if(t&&(!near.other||near.other.t>t))near.other={mesh,t,face,material};
  }
  return near;
}
const u=.5575,v=.495,s=Math.sin(Math.PI*u);
const patch=[-18.78+3.12*v+3.65*(1-v)*u,2.78+3.20*v+.18*u*(1-v)-.12*s*(1-v),
             -10.47-.24*s*Math.sin(Math.PI*v)-.10*s*(1-v)-.04];
const cameras=[];
for(const w of walk)for(const stop of w.stops.filter(i=>["repair","bench","cutting floor"].includes(i.id))){
  const start=[stop.x,stop.y+1.33-(w.crouch?.38:0),stop.z];
  const end=patch.map((v,i)=>v+.06*(v-start[i]));
  const seen=sight(start,end);
  cameras.push({team:w.team,from:w.from,crouch:w.crouch,id:stop.id,returning:stop.returning,start,seen});
}
console.log(JSON.stringify({patch,meshes,cameras,lines:rays.map(r=>sight(r.start,r.end))}));
