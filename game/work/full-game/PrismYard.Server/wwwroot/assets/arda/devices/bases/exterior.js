import { face } from "../../../depot/geometry.js";
import { device, slab } from "../../../devices/forms.js";
import { mouldedGrip } from "../../../devices/cast-casing.js";

// All drawing coordinates are in an arbitrary illustration grid. The profiles
// describe only a closed game surface. Positive horizontal goes towards +Z.
const grid = 0.008;
const palette = {
  metal: "#484d4e", bevel: "#717875", polymer: "#363936", rubber: "#292c2a",
  seam: "#242827", inset: "#343b3b", skinPanel: "#484f4e", skinTrim: "#606866", skinFront: "#424944", graphite: "#252b2d", brushed: "#69716e",
  stamp: "#8e9490", darkEdge: "#404744"
};

export function exterior(id, finishes = {}) {
  const art = device(id, {...palette, ...finishes});
  art.gripCenter = [0, -0.032, 0];
  art.wrapSkinSurface = "skinTrim";
  art.frontSkinSurface = "skinFront";
  return art;
}

// Sections follow a hand-drawn silhouette. Each station is [forward, low, high, width].
// The rounded shoulders catch light at low angles in the character's hand.
export function casting(art, sections, surface = "skinPanel", edge = "skinTrim") {
  const sectionShape = [[0,.00],[.66,.00],[.94,.09],[1,.24],[1,.72],[.94,.87],
    [.69,.98],[.36,1],[-.36,1],[-.69,.98],[-.94,.87],[-1,.72],[-1,.24],[-.94,.09],[-.66,0]];
  const rows = sections.map(([z,low,high,width]) => sectionShape.map(([x,t]) =>
    [x*width*grid,(low+(high-low)*t)*grid,z*grid]));
  const curved = ["seam","inset",edge,surface,surface,edge,"metal","metal",
    "metal",edge,surface,surface,edge,"inset","seam"];
  face(art.mesh,"inset",[...rows[0]].reverse());
  for (let s=1;s<rows.length;s++) {
    for (let j=0;j<sectionShape.length;j++) {
      const k=(j+1)%sectionShape.length;
      face(art.mesh,curved[j],[rows[s-1][j],rows[s-1][k],rows[s][k],rows[s][j]]);
    }
  }
  face(art.mesh,surface==="skinPanel"?"skinFront":surface,rows.at(-1));
}

export function shape(art, outline, width, surface = "polymer", rim = "inset", centerX = 0) {
  const first = art.mesh.faces.length;
  slab(art.mesh,outline.map(([z,y])=>[z*grid,y*grid]),width*grid,surface,rim,centerX*grid);
  if (surface==="skinPanel" && width>=1) {
    const edges=art.mesh.faces.slice(first+2);
    const forward=edge=>edge.indices.reduce((sum,i)=>sum+art.mesh.vertices[i][2],0)/edge.indices.length;
    const leading=edges.reduce((best,candidate)=>forward(candidate)>forward(best)?candidate:best);
    leading.material="skinFront";
  }
  const caps = art.mesh.faces.slice(first,first+2);
  art.mesh.faces.splice(first,2,...caps.flatMap(cap => triangulateCap(art.mesh,cap)));
}

// The renderer fans polygon faces. Split concave illustrated outlines into
// interior triangles here so their negative space survives every camera angle.
function triangulateCap(mesh, cap) {
  const ids=[...cap.indices], triangles=[];
  const turn=(a,b,c)=>{
    const pa=mesh.vertices[a], pb=mesh.vertices[b], pc=mesh.vertices[c];
    return (pb[2]-pa[2])*(pc[1]-pa[1])-(pb[1]-pa[1])*(pc[2]-pa[2]);
  };
  const direction=Math.sign(ids.reduce((area,id,i)=>{
    const a=mesh.vertices[id], b=mesh.vertices[ids[(i+1)%ids.length]];
    return area+a[2]*b[1]-b[2]*a[1];
  },0));
  const inside=(a,b,c,p)=>[turn(a,b,p),turn(b,c,p),turn(c,a,p)].every(k=>k*direction>=-1e-12);
  while (ids.length>3) {
    const at=ids.findIndex((b,i)=>{
      const a=ids[(i+ids.length-1)%ids.length], c=ids[(i+1)%ids.length];
      return turn(a,b,c)*direction>1e-12 &&
        !ids.some(p=>p!==a&&p!==b&&p!==c&&inside(a,b,c,p));
    });
    if (at<0) throw new Error("Invalid exterior outline on "+mesh.id);
    triangles.push({material:cap.material,indices:[ids[(at+ids.length-1)%ids.length],ids[at],ids[(at+1)%ids.length]]});
    ids.splice(at,1);
  }
  return [...triangles,{material:cap.material,indices:ids}];
}

// Individual artwork controls the heel, waist and palm swell.
export function grip(art, sections) {
  mouldedGrip(art.mesh,sections.map(([y,z,r,w,mat])=>[y*grid,z*grid,r*grid,w*grid,mat]));
}

export function cheeks(art, outline, offset, surface = "skinPanel") {
  for (const side of [-1,1]) shape(art,outline,0.36,surface,"skinTrim",side*offset);
}

export function flutes(art, z, y, count, step, rise, offset) {
  for (let n=0;n<count;n++) {
    const start=z+n*step;
    cheeks(art,[[start,y],[start+0.85,y],[start+1.85,y+rise],[start+1,y+rise]],offset,"inset");
  }
}

export function roundel(art, z, y, radiusZ, radiusY, width, surface, rim) {
  const profile=Array.from({length:16},(_,i)=>{
    const angle=i*Math.PI/8;
    return [z+radiusZ*Math.cos(angle),y+radiusY*Math.sin(angle)];
  });
  shape(art,profile,width,surface,rim);
}

// Faceted surfaces catch highlights when the prop turns in the player's view.
// Each ring is a point along the painted silhouette and its illustration radius.
export function turnedSurface(art, height, rings, material, endMaterial = material) {
  const sides = 16;
  const rows = rings.map(([forward, radius]) => Array.from({length:sides}, (_, i) => {
    const angle = i * Math.PI * 2 / sides;
    return [Math.cos(angle)*radius*grid, (height + Math.sin(angle)*radius)*grid, forward*grid];
  }));
  face(art.mesh, endMaterial, [...rows[0]].reverse());
  for (let row=1; row<rows.length; row++) {
    for (let i=0; i<sides; i++) {
      const j=(i+1)%sides;
      face(art.mesh, material, [rows[row-1][i],rows[row-1][j],rows[row][j],rows[row][i]]);
    }
  }
  face(art.mesh, endMaterial, rows.at(-1));
}
