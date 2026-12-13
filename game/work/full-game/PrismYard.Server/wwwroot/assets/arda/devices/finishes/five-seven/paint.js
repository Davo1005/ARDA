import { face } from "../../../../depot/geometry.js";

const epsilon=1e-8;
const turn=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);

// Most paper cuts are convex. Triangulate only the concave drawings before clipping.
function convexCuts({ink,points}) {
  const area=points.reduce((sum,a,i)=>{
    const b=points[(i+1)%points.length];
    return sum+a[0]*b[1]-b[0]*a[1];
  },0);
  const loop=area>0?[...points]:[...points].reverse();
  const neighbors=(ring,i)=>[ring[(i+ring.length-1)%ring.length],ring[i],ring[(i+1)%ring.length]];
  if (loop.every((_,i)=>turn(...neighbors(loop,i))>=-epsilon)) return [{ink,points:loop}];
  const result=[];
  while (loop.length>3) {
    const at=loop.findIndex((_,i)=>{
      const [a,b,c]=neighbors(loop,i);
      return turn(a,b,c)>epsilon && !loop.some(p=>p!==a&&p!==b&&p!==c &&
        turn(a,b,p)>=-epsilon && turn(b,c,p)>=-epsilon && turn(c,a,p)>=-epsilon);
    });
    if(at<0) throw new Error("Invalid painted outline in ink "+ink);
    result.push({ink,points:neighbors(loop,at)});
    loop.splice(at,1);
  }
  return [...result,{ink,points:loop}];
}

// Carry XYZ through a UV cut. A thin end face can have zero projected width,
// so reconstructing XYZ from the projected normal would be ambiguous there.
function split(polygon,a,b) {
  const distances=polygon.map(p=>(b[0]-a[0])*(p[4]-a[1])-(b[1]-a[1])*(p[3]-a[0]));
  if(distances.every(d=>d>=-epsilon)) return [polygon,[]];
  if(distances.every(d=>d<=epsilon)) return [[],polygon];
  const inside=[],outside=[];
  for(let i=0;i<polygon.length;i++) {
    const j=(i+1)%polygon.length, p=polygon[i], d=distances[i], next=distances[j];
    if(d>=-epsilon) inside.push(p);
    if(d<=epsilon) outside.push(p);
    if((d>epsilon&&next<-epsilon)||(d<-epsilon&&next>epsilon)) {
      const t=d/(d-next), intersection=p.map((v,c)=>v+t*(polygon[j][c]-v));
      inside.push(intersection);
      outside.push(intersection);
    }
  }
  return [inside,outside];
}

function bounds(points,x,y) {
  let left=Infinity,right=-Infinity,low=Infinity,high=-Infinity;
  for(const p of points) {
    left=Math.min(left,p[x]); right=Math.max(right,p[x]);
    low=Math.min(low,p[y]); high=Math.max(high,p[y]);
  }
  return {left,right,low,high};
}

function pieceOf(ink,polygon) {
  return {ink,polygon,box:bounds(polygon,3,4)};
}

function stamp(piece,cut) {
  const a=piece.box,b=cut.box;
  if(a.right<b.left || b.right<a.left || a.high<b.low || b.high<a.low) return [piece];
  let inside=piece.polygon;
  const remainder=[];
  for(let i=0;i<cut.points.length;i++) {
    const [intersection,outside]=split(inside,cut.points[i],cut.points[(i+1)%cut.points.length]);
    if(intersection.length<3) return [piece];
    if(outside.length>=3) remainder.push(pieceOf(piece.ink,outside));
    inside=intersection;
  }
  return [...remainder,pieceOf(cut.ink,inside)];
}

function clean(polygon) {
  return polygon.filter((p,i)=>{
    const a=polygon[(i+polygon.length-1)%polygon.length],b=polygon[(i+1)%polygon.length];
    const u=[p[0]-a[0],p[1]-a[1],p[2]-a[2]],v=[b[0]-p[0],b[1]-p[1],b[2]-p[2]];
    return Math.hypot(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])>1e-13;
  }).map(p=>p.slice(0,3));
}

function project(points,horizontal) {
  const xs=points.map(p=>p[horizontal]),ys=points.map(p=>p[1]);
  const left=Math.min(...xs),bottom=Math.min(...ys);
  const width=Math.max(...xs)-left,height=Math.max(...ys)-bottom;
  return p=>[...p,100*(p[horizontal]-left)/width,30*(p[1]-bottom)/height];
}

export function paintFiveSeven(base,design) {
  const side=design.patches.flatMap(convexCuts),front=design.front.flatMap(convexCuts);
  for(const cut of [...side,...front]) cut.box=bounds(cut.points,0,1);
  const regions=[base.skinSurface,base.wrapSkinSurface,base.frontSkinSurface];
  const sidePoints=base.mesh.faces.filter(f=>regions.slice(0,2).includes(f.material))
    .flatMap(f=>f.indices.map(i=>base.mesh.vertices[i]));
  const sideProject=project(sidePoints,2);
  const mesh={id:design.id,vertices:[...base.mesh.vertices],faces:[]};
  const materials={...base.materials};
  for(const [key,color] of Object.entries(design.surfaces)) materials[key]={color};
  for(const [ink,color] of Object.entries(design.palette)) materials["finish-"+ink]={color};
  for(const original of base.mesh.faces) {
    if(!regions.includes(original.material)) {
      mesh.faces.push(original);
      continue;
    }
    const points=original.indices.map(i=>base.mesh.vertices[i]);
    const atFront=original.material===base.frontSkinSurface;
    const uv=atFront?project(points,0):sideProject;
    let pieces=[pieceOf("ground",points.map(uv))];
    for(const cut of atFront?front:side) {
      if(!design.palette[cut.ink]) throw new Error("Unknown finish ink "+cut.ink);
      pieces=pieces.flatMap(piece=>stamp(piece,cut));
    }
    for(const piece of pieces) {
      const corners=clean(piece.polygon);
      if(corners.length>=3) face(mesh,"finish-"+piece.ink,corners);
    }
  }
  return {...base,mesh,materials};
}
