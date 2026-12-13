import { face, mesh, strut } from "../depot/geometry.js";

const outerGripDevices = new Set(["long-emitter", "compact-emitter", "echo-prism",
  "chime-loom", "mosaic-halo", "lunar-shuttle", "chorus-knot", "lantern-fold"]);

export function device(id, colors) {
  const materials = Object.fromEntries(Object.entries(colors).map(([key,color]) => [key,{color}]));
  const pivot = [outerGripDevices.has(id) ? 0.038 : 0, -0.055, 0.025];
  return {mesh:mesh(id),materials,parent:"handR",pivot,baseSkinKey:id+"-base",skinSurface:"skinPanel"};
}

// Convex side drawings use [forward, height]. The flat cheeks accept a printed finish.
export function slab(part, outline, width, surface, rim, x = 0) {
  const area = outline.reduce((sum,[z,y],i) => {
    const next = outline[(i+1) % outline.length];
    return sum + z*next[1] - y*next[0];
  },0);
  const loop = area > 0 ? [...outline].reverse() : outline;
  const left = loop.map(([z,y])=>[x-width/2,y,z]);
  const right = loop.map(([z,y])=>[x+width/2,y,z]);
  face(part,surface,[...left].reverse());
  face(part,surface,right);
  for (let i=0; i<loop.length; i++) {
    const j=(i+1)%loop.length;
    face(part,rim,[left[i],left[j],right[j],right[i]]);
  }
}

export function band(part, z, y, radiusZ, radiusY, thickness, width, count, surface, rim, x = 0) {
  function point(i,inset) {
    const angle=i*2*Math.PI/count;
    return [z+(radiusZ-inset)*Math.cos(angle),y+(radiusY-inset)*Math.sin(angle)];
  }
  for (let i=0; i<count; i++) {
    slab(part,[point(i,0),point(i+1,0),point(i+1,thickness),point(i,thickness)],width,surface,rim,x);
  }
}

export function jewel(part, outline, halfDepth, highlight, shade, x = 0) {
  const middle = outline.map(([z,y])=>[x,y,z]);
  const z = outline.reduce((sum,p)=>sum+p[0],0)/outline.length;
  const y = outline.reduce((sum,p)=>sum+p[1],0)/outline.length;
  for (let i=0; i<middle.length; i++) {
    const j=(i+1)%middle.length;
    const front = [middle[i],middle[j],[x+halfDepth,y,z]];
    const back = [middle[j],middle[i],[x-halfDepth,y,z]];
    face(part,i % 2 === 0 ? highlight : shade,front);
    face(part,i % 2 === 0 ? shade : highlight,back);
  }
}

export { strut };
