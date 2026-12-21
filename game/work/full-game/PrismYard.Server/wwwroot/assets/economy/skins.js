import { portrait } from "../arda/devices/studio.js";
import { getDeviceProp } from "../devices/index.js";
import { finishFamily } from "../arda/devices/finishes/registry.js";
import { face } from "../depot/geometry.js";
import { patinaColor } from "../devices/panel-patina.js";
import longEmitterEmber from "./finishes/long-emitter-ember.js";
import compactEmitterTide from "./finishes/compact-emitter-tide.js";
import primaryAurora from "./finishes/primary-aurora.js";
import { echoPrismFinishes } from "./finishes/echo-prism.js";
import chimeLoomFinishes from "./finishes/chime-loom.js";
import mosaicHaloFinishes from "./finishes/mosaic-halo.js";
import lunarShuttleFinishes from "./finishes/lunar-shuttle.js";
import chorusKnotFinishes from "./finishes/chorus-knot.js";
import lanternFoldFinishes from "./finishes/lantern-fold.js";

// Authored finishes for Prism Yard. Coordinates are normalized across a painted panel.
// A patch is a convex polygon so the existing Canvas and WebGL triangulators agree.
const copper = {
  ground: "#9b4938", shadow: "#582f32", edge: "#e3996c",
  stripe: "#f5ca83", detail: "#703b37"
};
const night = {
  ground: "#654873", shadow: "#382c4a", edge: "#bca2bd",
  stripe: "#adf2c9", detail: "#a783b7"
};
const tide = {
  ground: "#215381", shadow: "#203747", edge: "#7fa9c9",
  stripe: "#e2eff4", detail: "#689dbd"
};

function kilnMotif() {
  const patches = [];
  for (const u of [0.12, 0.41, 0.70]) {
    patches.push({ ink:"stripe", uv:[[u-0.10,0],[u+0.01,0],[u+0.21,1],[u+0.10,1]] });
    patches.push({ ink:"detail", uv:[[u+0.037,0],[u+0.059,0],[u+0.259,1],[u+0.237,1]] });
  }
  return { palette:copper, patches };
}

function nightMotif(palette) {
  const patches = [];
  for (const u of [0.125, 0.375, 0.625, 0.875]) {
    patches.push({ ink:"detail", uv:[[u-0.013,0],[u+0.013,0],[u+0.013,1],[u-0.013,1]] });
  }
  for (const v of [0.23, 0.75]) {
    patches.push({ ink:"detail", uv:[[0,v-0.027],[1,v-0.027],[1,v+0.027],[0,v+0.027]] });
  }
  for (const [u,v] of [[0.125,0.23],[0.375,0.75],[0.625,0.23],[0.875,0.75]]) {
    patches.push({ ink:"stripe", uv:[[u-0.04,v],[u,v-0.12],[u+0.04,v],[u,v+0.12]] });
  }
  return { palette, patches };
}

const finishes = new Map([
  ["ember", kilnMotif()], ["tide", nightMotif(tide)], ["aurora", nightMotif(night)]
]);
const deviceFinishes = new Map([
  ["long-emitter/ember", longEmitterEmber],
  ["long-emitter/tide", compactEmitterTide],
  ["long-emitter/aurora", primaryAurora],
  ["compact-emitter/ember", longEmitterEmber],
  ["compact-emitter/tide", compactEmitterTide],
  ["compact-emitter/aurora", primaryAurora],
  ...Object.entries({
    "echo-prism": echoPrismFinishes,
    "chime-loom": chimeLoomFinishes,
    "mosaic-halo": mosaicHaloFinishes,
    "lunar-shuttle": lunarShuttleFinishes,
    "chorus-knot": chorusKnotFinishes,
    "lantern-fold": lanternFoldFinishes
  }).flatMap(([weaponId, patterns]) =>
    Object.entries(patterns).map(([skinId, finish]) => [weaponId + "/" + skinId, finish]))
]);
export const skinArtKeys = Object.freeze({ember:"kiln-stripe", tide:"night-grid", aurora:"night-grid"});

// Partition the original planar faces along the motif boundaries. Adjacent colors
// share an edge so both the depth-buffered and painter's renderers see the same paint.
function clipEdge(polygon, a, b, side) {
  const distance = ([u,v]) => side * ((b[0]-a[0])*(v-a[1]) - (b[1]-a[1])*(u-a[0]));
  const result = [];
  let previous = polygon.at(-1);
  let before = distance(previous);
  for (const current of polygon) {
    const after = distance(current);
    if (before*after < 0) {
      const t = before/(before-after);
      result.push(previous.map((value,i) => value+t*(current[i]-value)));
    }
    if (after >= 0) result.push(current);
    previous = current;
    before = after;
  }
  // Discard zero-length edges and collinear corners introduced at patch boundaries.
  return result.filter(([u,v],i,points) => {
    const left=points[(i+points.length-1)%points.length], right=points[(i+1)%points.length];
    return Math.abs((u-left[0])*(right[1]-v)-(v-left[1])*(right[0]-u)) > 1e-10;
  });
}

function paintPatch(piece, patch) {
  let inside = piece.uv;
  const outside = [];
  for (let i=0; i<patch.uv.length; i++) {
    const a = patch.uv[i], b = patch.uv[(i+1)%patch.uv.length];
    const remainder = clipEdge(inside,a,b,-1);
    inside = clipEdge(inside,a,b,1);
    if (inside.length < 3) return [piece];
    if (remainder.length >= 3) outside.push({ink:piece.ink,uv:remainder});
  }
  return [...outside,{ink:patch.ink,uv:inside}];
}

function paintPanel(mesh, points, patches, bounds, projectFromSide = false, prefix = "finish-") {
  const [a,b,c]=points;
  const p=b.map((n,i)=>n-a[i]), q=c.map((n,i)=>n-a[i]);
  const normal=[p[1]*q[2]-p[2]*q[1],p[2]*q[0]-p[0]*q[2],p[0]*q[1]-p[1]*q[0]];
  const dominant=normal.map(Math.abs);
  const depth=projectFromSide ? 0 : dominant.indexOf(Math.max(...dominant));
  const [u,v]=[[2,1],[2,0],[0,1]][depth];
  const {min,span}=bounds;
  let pieces = [{ink:"ground",uv:points.map(point=>[(point[u]-min[u])/span[u],(point[v]-min[v])/span[v]])}];
  for (const patch of patches) pieces = pieces.flatMap(piece => paintPatch(piece,patch));
  for (const piece of pieces) {
    face(mesh,prefix+piece.ink,piece.uv.map(([s,t])=>{
      const point=[...a];
      point[u]=min[u]+s*span[u];
      point[v]=min[v]+t*span[v];
      point[depth]=a[depth]-(normal[u]*(point[u]-a[u])+normal[v]*(point[v]-a[v]))/normal[depth];
      return point;
    }));
  }
}

function paintBounds(points) {
  const min = [0,1,2].map(i=>Math.min(...points.map(point=>point[i])));
  const span = min.map((value,i)=>Math.max(1e-9,Math.max(...points.map(point=>point[i]))-value));
  return { min, span };
}

function finishProp(base,id) {
  const {palette, patches, surfaces, frontPatches} = deviceFinishes.get(base.mesh.id+"/"+id) ?? finishes.get(id);
  const mesh = {id:base.mesh.id+"-"+id,vertices:[...base.mesh.vertices],faces:[]};
  const materials = {...base.materials};
  for (const [key,color] of Object.entries(surfaces ?? {})) materials[key] = {color};
  for (const [key,color] of Object.entries(palette)) {
    materials["finish-"+key] = {color};
    for (const tone of base.patinaMaterials ?? []) {
      materials["finish-"+tone+"-"+key] = {color:patinaColor(color,tone)};
    }
    if (base.wrapSkinSurface) {
      const channels = color.slice(1).match(/../g).map(hex => parseInt(hex,16));
      const highlight = channels.map(value => Math.round(value + (235-value)*0.16));
      materials["finish-trim-"+key] = {color:"#"+highlight.map(v=>v.toString(16).padStart(2,"0")).join("")};
    }
  }
  const panels = base.mesh.faces.filter(f => f.material===base.skinSurface || f.material===base.wrapSkinSurface);
  const paintVertices = panels.flatMap(f => f.indices.map(i=>base.mesh.vertices[i]));
  const sideBounds = paintBounds(paintVertices);
  for (const original of base.mesh.faces) {
    if (original.material===base.skinSurface || original.material===base.wrapSkinSurface) {
      // The same Z/Y coordinates continue across the beveled shoulder.
      paintPanel(mesh,original.indices.map(i=>base.mesh.vertices[i]),patches,sideBounds,
        original.material===base.wrapSkinSurface,original.material===base.wrapSkinSurface ? "finish-trim-" : "finish-");
    } else if (base.patinaMaterials?.includes(original.material)) {
      paintPanel(mesh,original.indices.map(i=>base.mesh.vertices[i]),patches,sideBounds,
        true,"finish-"+original.material+"-");
    } else if (original.material===base.frontSkinSurface) {
      const points=original.indices.map(i=>base.mesh.vertices[i]);
      paintPanel(mesh,points,frontPatches ?? patches,paintBounds(points));
    } else {
      mesh.faces.push(original);
    }
  }
  return {...base,mesh,materials};
}

const paintedProps = new Map();

// Pass the server's sale skinId. Legacy/default players use the original finish.
export function getEconomyProp(slot = 1, skinId = null) {
  return getFinishedDevice(getDeviceProp(slot), skinId);
}

export function getFinishedDevice(base, skinId) {
  const family = finishFamily(base.mesh.id);
  if (family) return family.finishes.some(finish => finish.id === skinId) ? family.getModel(skinId) : base;
  if (!finishes.has(skinId)) return base;
  const key=base.mesh.id+"/"+skinId;
  if (!paintedProps.has(key)) paintedProps.set(key,finishProp(base,skinId));
  return paintedProps.get(key);
}

// Paint the exact equipped mesh into the caller's canvas at one fixed studio angle.
// Preserve transparency so the shop can supply its own background and accessible label.
export function drawSkinPreview(canvas,skinId,slot=1) {
  const ctx=canvas.getContext("2d");
  if (!ctx || !canvas.width || !canvas.height) return;
  const art=getEconomyProp(slot,skinId);
  if (art.studioPortrait) {
    const {pixels,width,height}=portrait(art,canvas.width,canvas.height);
    ctx.putImageData(new ImageData(pixels,width,height),0,0);
    return;
  }
  const {mesh,materials}=art;
  const vertices=mesh.vertices.map(([x,y,z])=>[
    0.918*z-0.397*x, 0.963*y-0.247*x-0.107*z, 0.884*x+0.269*y+0.382*z
  ]);
  const polygons=mesh.faces.map(({indices,material})=>{
    const corners=indices.map(i=>vertices[i]);
    const [a,b,c]=corners;
    const u=b.map((n,i)=>n-a[i]),v=c.map((n,i)=>n-a[i]);
    const normal=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];
    const light=0.79+0.23*Math.max(0,(0.34*normal[0]-0.78*normal[1]-0.52*normal[2])/(Math.hypot(...normal)||1));
    const rgb=parseInt(materials[material].color.slice(1),16);
    const color=[rgb>>16,(rgb>>8)&255,rgb&255].map(n=>Math.min(255,Math.round(n*light)));
    return {corners,color:"rgb("+color.join(",")+")",depth:corners.reduce((sum,p)=>sum+p[2],0)/corners.length};
  });
  const {width,height}=canvas;
  const xs=vertices.map(p=>p[0]),ys=vertices.map(p=>p[1]);
  const left=Math.min(...xs),right=Math.max(...xs),bottom=Math.min(...ys),top=Math.max(...ys);
  const scale=Math.min(width*0.88/(right-left),height*0.86/(top-bottom));
  ctx.save();
  ctx.resetTransform();
  ctx.clearRect(0,0,width,height);
  ctx.translate(width/2-(right+left)*scale/2,height/2+(top+bottom)*scale/2);
  ctx.scale(scale,-scale);
  for (const {corners,color} of polygons.sort((a,b)=>a.depth-b.depth)) {
    ctx.beginPath();
    ctx.moveTo(corners[0][0],corners[0][1]);
    for (const [x,y] of corners.slice(1)) ctx.lineTo(x,y);
    ctx.closePath();
    ctx.fillStyle=color;
    ctx.fill();
  }
  ctx.restore();
}
