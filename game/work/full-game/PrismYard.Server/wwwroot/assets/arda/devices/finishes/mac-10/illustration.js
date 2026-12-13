import { cut, line, oval } from "../five-seven/paper.js";
import { paintFiveSeven as paint } from "../five-seven/paint.js";

export { cut, line, oval };
export function star(ink,x,y,rx,ry,tips=5,notch=0.42) {
  return cut(ink,Array.from({length:tips*2},(_,i)=>{
    const a=Math.PI/2+i*Math.PI/tips, r=i%2?notch:1;
    return [x+rx*r*Math.cos(a),y+ry*r*Math.sin(a)];
  }));
}
export function arc(ink,x,y,rx,ry,start,end,width) {
  const steps=Math.max(3,Math.ceil(Math.abs(end-start)/28));
  const points=Array.from({length:steps+1},(_,i)=>{
    const a=(start+(end-start)*i/steps)*Math.PI/180;
    return [x+rx*Math.cos(a),y+ry*Math.sin(a)];
  });
  return line(ink,points,width);
}

function mapDrawing(shapes,point) {
  return shapes.map(({ink,points})=>cut(ink,points.map(([x,y])=>point(x,y))));
}

function onSurface(field, x, y) {
  if (!field.spine) return [x,y];
  const station = Math.max(0,Math.min(1,x/100))*(field.spine.length-1);
  const first = Math.min(Math.floor(station),field.spine.length-2);
  const t = station-first;
  const [u0,v0] = field.spine[first], [u1,v1] = field.spine[first+1];
  return [u0+(u1-u0)*t+(y-15)*field.cross, v0+(v1-v0)*t];
}

export function fitDrawing(field,design) {
  const {center,width,height}=field;
  const [dx,dy,scale]=design.placement;
  const place=(x,y)=>onSurface(field,center[0]+dx+(x-10)*width*scale/20,
    center[1]+dy+(y-10)*height*scale/20);
  const border=mapDrawing(design.border,(x,y)=>onSurface(field,x,y));
  const patches=[...border,...mapDrawing(design.subject,place)];
  const front=mapDrawing(design.subject,(x,y)=>[10+x*4,3+y*1.2]);
  return {...design,patches,front};
}

export function finishCollection(base,field,drawings) {
  const materials=new Set([base.skinSurface,base.wrapSkinSurface]);
  const faces=base.mesh.faces.flatMap(face=>{
    if(!materials.has(face.material)||face.indices.length<=3) return [face];
    return face.indices.slice(2).map((last,i)=>({material:face.material,
      indices:[face.indices[0],face.indices[i+1],last]}));
  });
  const prepared={...base,mesh:{...base.mesh,faces}};
  const designs=new Map(drawings.map(d=>[d.id,d]));
  const cache=new Map();
  function getFinish(skinId) {
    if(!designs.has(skinId)) return base;
    if(!cache.has(skinId)) cache.set(skinId,paint(prepared,fitDrawing(field,designs.get(skinId))));
    return cache.get(skinId);
  }
  return {finishes:Object.freeze(drawings.map(({id,name})=>Object.freeze({id,name}))),getFinish};
}
