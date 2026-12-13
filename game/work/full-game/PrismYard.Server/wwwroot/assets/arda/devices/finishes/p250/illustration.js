import { cut, line, oval } from "../five-seven/paper.js";
import { paintFiveSeven } from "../five-seven/paint.js";

export { cut, line, oval };

export function arc(ink,x,y,rx,ry,start,end,width) {
  const steps=Math.max(3,Math.ceil(Math.abs(end-start)/22));
  const points=Array.from({length:steps+1},(_,i)=>{
    const angle=(start+(end-start)*i/steps)*Math.PI/180;
    return [x+rx*Math.cos(angle),y+ry*Math.sin(angle)];
  });
  return line(ink,points,width);
}

export function finishCollection(base,field,drawings) {
  const areas=new Set([base.skinSurface,base.wrapSkinSurface]);
  const faces=base.mesh.faces.flatMap(face=>{
    if(!areas.has(face.material)||face.indices.length<=3) return [face];
    return face.indices.slice(2).map((last,i)=>({material:face.material,
      indices:[face.indices[0],face.indices[i+1],last]}));
  });
  const prepared={...base,mesh:{...base.mesh,faces}};
  const cache=new Map();
  const finishes=Object.freeze(drawings.map(({id,name})=>Object.freeze({id,name})));
  function getFinish(id) {
    const drawing=drawings.find(item=>item.id===id);
    if(!drawing) return base;
    if(cache.has(id)) return cache.get(id);
    const [dx,dy,scale]=drawing.placement;
    const project=fn=>drawing.subject.map(shape=>cut(shape.ink,shape.points.map(([x,y])=>fn(x,y))));
    const subject=project((x,y)=>[field.center[0]+dx+(x-10)*field.width*scale/20,
      field.center[1]+dy+(y-10)*field.height*scale/20]);
    const front=project((x,y)=>[8+4.2*x,2+1.3*y]);
    const prop=paintFiveSeven(prepared,{...drawing,patches:[...drawing.border,...subject],front});
    cache.set(id,prop);
    return prop;
  }
  return {finishes,getFinish};
}
