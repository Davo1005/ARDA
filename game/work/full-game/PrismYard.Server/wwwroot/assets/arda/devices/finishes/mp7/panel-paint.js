import { cut, line, oval } from "../five-seven/paper.js";
import { paintFiveSeven as paint } from "../five-seven/paint.js";

export { cut, line, oval };

export function arc(ink, x, y, rx, ry, start, end, width) {
  const steps = Math.max(3, Math.ceil(Math.abs(end-start)/24));
  const points = Array.from({length:steps+1}, (_, i) => {
    const angle = (start + (end-start)*i/steps)*Math.PI/180;
    return [x + rx*Math.cos(angle), y + ry*Math.sin(angle)];
  });
  return line(ink, points, width);
}

export function star(ink, x, y, rx, ry, tips) {
  return cut(ink, Array.from({length:2*tips}, (_, i) => {
    const radius = i%2 ? 0.36 : 1;
    const angle = Math.PI/2 + i*Math.PI/tips;
    return [x + rx*radius*Math.cos(angle), y + ry*radius*Math.sin(angle)];
  }));
}

function transform(shapes, project) {
  return shapes.map(({ink,points})=>cut(ink, points.map(([x,y])=>project(x,y))));
}

export function finishCollection(base, field, drawings) {
  // Use the same fan as the game when clipping the paper to a curved side.
  const paintedFields = new Set([base.skinSurface, base.wrapSkinSurface]);
  const faces = base.mesh.faces.flatMap(face => {
    if (!paintedFields.has(face.material) || face.indices.length<=3) return [face];
    return face.indices.slice(2).map((end,i)=>({
      material:face.material, indices:[face.indices[0], face.indices[i+1], end]
    }));
  });
  const prepared = {...base, mesh:{...base.mesh, faces}};
  const catalog = new Map(drawings.map(d=>[d.id,d]));
  const cache = new Map();
  function getFinish(id) {
    const drawing = catalog.get(id);
    if (!drawing) return base;
    if (cache.has(id)) return cache.get(id);
    const [dx,dy,scale] = drawing.placement;
    const side = transform(drawing.subject, (x,y)=>[
      field.center[0]+dx+(x-10)*field.width*scale/20,
      field.center[1]+dy+(y-10)*field.height*scale/20
    ]);
    const front = transform(drawing.subject, (x,y)=>[10+4*x,3+1.2*y]);
    const prop = paint(prepared, {...drawing, patches:[...drawing.border,...side], front});
    cache.set(id, prop);
    return prop;
  }
  return {getFinish, finishes:Object.freeze(drawings.map(({id,name})=>Object.freeze({id,name})))};
}
