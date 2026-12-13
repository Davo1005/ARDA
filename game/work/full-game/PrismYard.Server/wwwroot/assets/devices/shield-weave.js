import { device, slab } from "./forms.js";

const art = device("shield-weave", {
  skinPanel:"#69bba4", binding:"#274f53", silk:"#d9efc4", weft:"#78bbba",
  ribbonEdge:"#497673", brass:"#c7a66d", handle:"#3c4843"
});
const part=art.mesh;
slab(part,[[-0.046,-0.055],[0.01,-0.064],[0.055,0.112],[-0.018,0.123]],0.065,"handle","binding");
// The loom rails enclose a kite of negative space.
const tip=[0.05,-0.047], heel=[-0.143,0.143], crown=[-0.074,0.327];
const peak=[0.108,0.382], nose=[0.267,0.232], toe=[0.215,0.107];
const frame=[tip,heel,crown,peak,nose,toe];
const center=[0.067,0.184];
const inset=frame.map(([z,y])=>[center[0]+(z-center[0])*0.76,center[1]+(y-center[1])*0.76]);
for(let i=0;i<frame.length;i++) {
  const j=(i+1)%frame.length;
  slab(part,[frame[i],frame[j],inset[j],inset[i]],0.06,"skinPanel","binding");
}
// In loom coordinates the crossings are integers. The fractional ends reach
// into the six rails, so the open border anchors every ribbon on both sides.
const warpEnds = [[-1.23, 3.01], [-1.15, 3.61], [-1.08, 3.59], [-0.81, 3.19]];
const weftEnds = [[-0.66, 4.22], [-0.77, 4.08], [-0.89, 3.95]];
const pitch = 0.059, cosine = 0.78, sine = Math.sqrt(1 - cosine * cosine);

function addRibbon(isWarp, lane, [start, end]) {
  const material = isWarp ? "silk" : "weft";
  const crossings = isWarp ? weftEnds.length : warpEnds.length;
  const stations = [[start, 0]];
  for (let cross = 0; cross < crossings; cross++) {
    const warpAbove = (lane + cross) % 2 === 0;
    const depth = isWarp === warpAbove ? 0.0105 : -0.0105;
    // Keep a short flat crown across the entire opposing ribbon before the dip.
    stations.push([cross - 0.24, depth], [cross + 0.24, depth]);
  }
  stations.push([end, 0]);

  const first = part.vertices.length;
  const dY = isWarp ? cosine : sine;
  const dZ = isWarp ? -sine : cosine;
  const halfWidth = isWarp ? 0.0105 : 0.0095;
  const halfThickness = 0.002;
  for (const [along, depth] of stations) {
    const u = ((isWarp ? lane : along) - 1.5) * pitch;
    const v = ((isWarp ? along : lane) - 1) * pitch;
    const z = 0.062 + cosine * u - sine * v;
    const y = 0.174 + sine * u + cosine * v;
    for (const [side, edge] of [[-1,-1], [1,-1], [1,1], [-1,1]]) {
      part.vertices.push([depth + side * halfThickness,
        y + edge * dZ * halfWidth, z - edge * dY * halfWidth]);
    }
  }
  for (let step = 0; step < stations.length - 1; step++) {
    const base = first + 4 * step;
    for (let edge = 0; edge < 4; edge++) {
      const a = base + edge, b = base + (edge + 1) % 4;
      part.faces.push({material: edge % 2 ? material : "ribbonEdge", indices: [a, b, b + 4, a + 4]});
    }
  }
  const last = first + 4 * (stations.length - 1);
  part.faces.push({material: "ribbonEdge", indices: [first + 3, first + 2, first + 1, first]},
    {material: "ribbonEdge", indices: [last, last + 1, last + 2, last + 3]});
}

warpEnds.forEach((ends, lane) => addRibbon(true, lane, ends));
weftEnds.forEach((ends, lane) => addRibbon(false, lane, ends));
slab(part,[[0.007,0.147],[0.058,0.197],[0.115,0.15],[0.059,0.097]],0.081,"brass","binding");
export default art;
