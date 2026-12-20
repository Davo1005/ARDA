// Runs in the Sailcloth published-scene harness, sharing its triangle function.
const id="quay-tide-guards";
const rail=scene.meshes.find(m=>m.id===id);
const tests=[], packed=[];
for(const [face,{indices,material}] of (rail?.faces??[]).entries()){
  for(let j=2;j<indices.length;j++){
    const corners=[indices[0],indices[j-1],indices[j]].map(k=>rail.vertices[k]);
    tests.push(triangle(...corners));
    packed.push(triangle(...corners.map(vertex=>vertex.map(Math.fround))));
  }
}
function meets(tests,r){
  const d=sub(r.end,r.start);
  return tests.some(fn=>fn(r.start,d)!==false);
}
const lines=rays.map(r=>sight(r.start,r.end));
const guard={id,triangles:tests.length,outside:[],bounds:{},packedDifferences:[]};
if(rail){
  for(const index of [71,74,79]){
    const b=map.blocks[index];
    const points=rail.vertices.filter(([x])=>(x<-19?71:x<-17?74:79)===index);
    if(!points.length)continue;
    guard.bounds[index]=[0,1,2].map(j=>{
      const v=points.map(p=>p[j]);
      return [Math.min(...v),Math.max(...v)];
    });
    const beyond=points.filter(([x,y,z])=>Math.abs(x-b.x)>b.w/2+1e-8||
      (index===79?Math.abs(z-b.z)>b.d/2+1e-8:z< -24-1e-8||z> -18+1e-8));
    guard.outside.push({index,vertices:beyond.length,first:beyond[0]});
  }
  for(const [k,r] of rays.entries())if(!!lines[k][id]!==meets(packed,r))guard.packedDifferences.push(k);
}
const gaugeID='quay-tide-gauge',gauge=scene.meshes.find(m=>m.id===gaugeID);
if(gauge){
  const start=tests.length,b=map.blocks[64];
  for(const {indices}of gauge.faces)for(let i=2;i<indices.length;i++){
    const p=[indices[0],indices[i-1],indices[i]].map(k=>gauge.vertices[k]);
    tests.push(triangle(...p));
    packed.push(triangle(...p.map(v=>v.map(Math.fround))));
  }
  guard.gaugeTriangles=tests.length-start;
  guard.bounds[64]=[0,1,2].map(k=>{
    const v=gauge.vertices.map(p=>p[k]);
    return [Math.min(...v),Math.max(...v)];
  });
  const beyond=gauge.vertices.filter(([x,y,z])=>Math.abs(x-b.x)>b.w/2+1e-8||Math.abs(z-b.z)>b.d/2+1e-8);
  guard.outside.push({index:64,vertices:beyond.length,first:beyond[0]});
  const packedGauge=packed.slice(start);
  for(const [k,r]of rays.entries())if(!!lines[k][gaugeID]!==meets(packedGauge,r))guard.packedDifferences.push(k);
}
// A segment exactly in the end-cap plane has no unique plane crossing.
// Preserve the strict result and export the real end quad for a separate check.
if(rail)guard.westEnds=rail.faces.map(f=>f.indices.map(k=>rail.vertices[k]))
  .filter(points=>points.every(([x,y,z])=>x<-19&&z===-18));
const extra=process.argv[5]?JSON.parse(readFileSync(process.argv[5],"utf8")):[];
const added=extra.map((r,i)=>{
  const hit=meets(tests,r);
  return +hit+2*Number(meets(packed,r));
});
const other=[];
for(const [i,r] of extra.entries())if(r.roomTest||r.visible){
  const result=sight(r.start,r.end);
  if(r.roomTest||Object.keys(result).length)other.push({i,result});
}
// Rebuild the original hash. Report any sub-ulp movement on back faces separately.
const base=scene.meshes.find(m=>m.id==="cape-quay-sail-loft");
const copy=structuredClone(base),changes=[];
for(const k of [54,60,126,132])for(const j of base.faces[k].indices){
  const xyz=base.vertices[j];
  const z=k===54||k===126?-24.051:-24.058;
  if(xyz[2]!==z)changes.push({face:k,vertex:j,xyz,from:z});
  copy.vertices[j][2]=z;
}
const rounding=[];
for(const k of [55,127])for(const j of base.faces[k].indices){
  const zz=base.vertices[j][2];
  if(zz!==-23.949){
    if(Math.abs(zz+23.949)>4e-15||Math.fround(zz)!==Math.fround(-23.949))throw Error("rear shift");
    rounding.push({vertex:j,z:zz});
    copy.vertices[j][2]=-23.949;
  }
}
const original=createHash("sha256").update(JSON.stringify(copy)).digest("hex");
// Offset the heights of the original Fitter probes to include Signal and Wayfinder.
// These are geometric extrapolations, separate from room shots.
const mixed={};
const nearbyPosts=entries.filter(e=>e.mesh===base.id&&((e.face>=42&&e.face<66)||(e.face>=114&&e.face<138)));
for(const da of [0,.03,.04])for(const db of [0,.03,.04]){
  let hits=0;
  for(const r of extra.slice(0,800)){
    const p=r.start.slice(),q=r.end.slice();
    p[1]+=da;
    q[1]+=da+(db-da)*r.length/r.range;
    const d=sub(q,p);
    if(nearbyPosts.some(e=>e.hit(p,d)!==false))hits++;
  }
  mixed[[da,db].join("/")]=hits;
}
console.log(JSON.stringify({patch,meshes,cameras,lines,guard,added,other,changes,rounding,original,mixed}));
