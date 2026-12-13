import { cut } from "../five-seven/paper.js";
import { paintFiveSeven } from "../five-seven/paint.js";

// Cross sections in the illustration grid run from the heel to the rounded tip.
// Interpolating both edges gives the upper curl its full visible thickness.
const rails = [
  [[-1,6],[2,7]], [[-2,10],[1,12]], [[-4,14],[-2,17]],
  [[-8,18],[-8,21]], [[-14,21],[-13,22]]
];
function sidePoint(station, across) {
  const scaled = Math.max(0, Math.min(1,station/100))*(rails.length-1);
  const index = Math.min(Math.floor(scaled),rails.length-2), t = scaled-index;
  const [a,b]=rails[index], [c,d]=rails[index+1];
  const blend = (from,to,factor)=>from+(to-from)*factor;
  const z = blend(blend(a[0],c[0],t),blend(b[0],d[0],t),across/30);
  const height = blend(blend(a[1],c[1],t),blend(b[1],d[1],t),across/30);
  return [(z+14)*100/16,(height-6)*30/16];
}

// An extra edge point at each bend keeps long bands on the same four panels.
function wrapCut(shape, toBand) {
  const loop=shape.points.map(([x,y])=>toBand(x,y)), wrapped=[];
  for(let i=0;i<loop.length;i++){
    const [x,y]=loop[i], [nx,ny]=loop[(i+1)%loop.length];
    wrapped.push(sidePoint(x,y));
    if(x===nx)continue;
    const bends=(nx>x?[25,50,75]:[75,50,25]).filter(b=>b>Math.min(x,nx)&&b<Math.max(x,nx));
    for(const bend of bends)wrapped.push(sidePoint(bend,y+(bend-x)*(ny-y)/(nx-x)));
  }
  return cut(shape.ink,wrapped);
}

// The wide convex rim has its own visible plane. Unroll its four base faces
// for the paper tool, then interpolate every clipped vertex back on its face.
function outerRibbon(base) {
  const verts=base.mesh.vertices;
  const outer=rails.map(([,right])=>right);
  const rows=new Map(),flat={id:"crescent-rim",vertices:[],faces:[]};
  for(const face of base.mesh.faces){
    if(face.material!==base.wrapSkinSurface && face.material!==base.frontSkinSurface)continue;
    const points=face.indices.map(i=>verts[i]);
    const stations=points.map(([,height,z])=>outer.findIndex(([u,v])=>
      Math.abs(u*.008-z)<1e-10 && Math.abs(v*.008-height)<1e-10));
    if(stations.includes(-1))continue;
    const first=Math.min(...stations);
    if(Math.max(...stations)!==first+1)continue;
    const ids=points.map((p,i)=>flat.vertices.push([first,p[0],stations[i]])-1);
    flat.faces.push({material:base.skinSurface,indices:ids});
    rows.set(face,first);
  }
  if(rows.size!==4)throw Error("Chroma Crescent is missing an outer paint face.");
  function roll([panel,x,station]){
    const a=outer[panel],b=outer[panel+1],t=station-panel;
    return [x,.008*(a[1]+(b[1]-a[1])*t),.008*(a[0]+(b[0]-a[0])*t)];
  }
  return {flat,rows,roll};
}

export function crescentCollection(base, drawings) {
  const ribbon=outerRibbon(base);
  const paintFields = new Set([base.skinSurface,base.wrapSkinSurface]);
  const faces = base.mesh.faces.filter(f=>!ribbon.rows.has(f)).flatMap(f=>!paintFields.has(f.material)||f.indices.length<=3 ? [f] :
    f.indices.slice(2).map((last,i)=>({material:f.material,indices:[f.indices[0],f.indices[i+1],last]})));
  const prepared = {...base,mesh:{...base.mesh,faces}};
  const cache = new Map(), designs = new Map(drawings.map(d=>[d.id,d]));
  function getFinish(id) {
    if(!designs.has(id))return base;
    if(cache.has(id))return cache.get(id);
    const design=designs.get(id), {along,across,station}=design;
    const [dx,dy,scale]=design.placement;
    const subject=(x,y)=>[station+dx+(x-10)*along*scale/20,15+dy+(y-10)*across*scale/20];
    const patches=[...design.border.map(c=>wrapCut(c,(x,y)=>[x,y])),...design.subject.map(c=>wrapCut(c,subject))];
    const front=design.subject.map(s=>cut(s.ink,s.points.map(([x,y])=>[10+4*x,3+1.2*y])));
    const result=paintFiveSeven(prepared,{...design,patches,front});
    const flatDesign={...design,front:[],patches:[...design.border,...design.subject.map(s=>
      cut(s.ink,s.points.map(([x,y])=>subject(x,y))))]};
    const rim=paintFiveSeven({...base,mesh:ribbon.flat},flatDesign).mesh;
    const offset=result.mesh.vertices.length;
    result.mesh.vertices.push(...rim.vertices.map(ribbon.roll));
    for(const f of rim.faces) result.mesh.faces.push({material:f.material,indices:f.indices.map(i=>offset+i)});
    cache.set(id,result);
    return result;
  }
  return {finishes:Object.freeze(drawings.map(({id,name})=>Object.freeze({id,name}))),getFinish};
}
