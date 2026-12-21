import { face } from "../../../depot/geometry.js";
import { shell } from "../../../devices/weapon-shell.js";
import { shape } from "./exterior.js";

// Shared drawing tools. X is across the prop. All outlines follow exterior.js.
const unit = .008;
export const steel = {
  skinPanel:"#373b40", skinTrim:"#565d64", skinFront:"#30363b",
  polymer:"#292b2e", rubber:"#1b1d20", recess:"#15181b", graphite:"#24282c",
  seam:"#171a1d", metal:"#42474d", bevel:"#646a6f", inset:"#303338",
  brushed:"#737a7d", worn:"#9b9c96", polymerHighlight:"#494c50", polymerShade:"#1c1f22",
  glassDark:"#112631", lensLight:"#406774", glint:"#a7c4c8", indicator:"#da7546"
};

export function bevel(art, sections, finish="skinPanel", edge="metal") {
  shell(art.mesh, sections.map(row=>row.map(x=>x*unit)), finish, edge,
    finish==="skinPanel" ? "skinFront" : edge);
}

// Each ring can switch the material up to the next ring. Flat end caps keep
// the front-centre marker aligned with the prop even on a stepped silhouette.
export function sleeve(art, y, rings, body="metal", ends="seam", sides=12) {
  const loops=rings.map(([z,r])=>Array.from({length:sides},(_,i)=>{
    const theta=(i+.5)*2*Math.PI/sides;
    return [r*Math.cos(theta)*unit,(y+r*Math.sin(theta))*unit,z*unit];
  }));
  face(art.mesh,ends,[...loops[0]].reverse());
  for (let n=1;n<loops.length;n++) {
    const p=loops[n-1], q=loops[n];
    for (let i=0;i<sides;i++) {
      const j=(i+1)%sides;
      face(art.mesh,rings[n-1][2]??body,[p[i],p[j],q[j],q[i]]);
    }
  }
  face(art.mesh,ends,loops.at(-1));
}

// Slim graphic accents sit on both flat flanks. Draw convex islands and
// short connected segments instead of tessellating a heavy second shell.
export function mark(art, x, material, points) {
  let area=0;
  for (let i=0;i<points.length;i++) {
    const [z,y]=points[i], [nz,ny]=points[(i+1)%points.length];
    area+=z*ny-y*nz;
  }
  for (const side of [-1,1]) {
    const row=points.map(([z,y])=>[side*x*unit,y*unit,z*unit]);
    face(art.mesh,material,side*area>0 ? row.reverse() : row);
  }
}

export function stroke(art, x, material, width, points) {
  for (let i=1;i<points.length;i++) {
    const [z,y]=points[i-1], [to,h]=points[i];
    const scale=width*.5/Math.hypot(to-z,h-y), a=(h-y)*scale, b=(z-to)*scale;
    mark(art,x,material,[[z-a,y-b],[to-a,h-b],[to+a,h+b],[z+a,y+b]]);
  }
}

export function pin(art,x,z,y,r) {
  for (const [depth,size,dy,mat] of [[0,1.12,0,"recess"],[.04,.86,.04,"metal"],[.08,.61,.12,"bevel"]]) {
    mark(art,x+depth,mat,Array.from({length:8},(_,i)=>{
      const a=i*Math.PI/4;
      return [z+r*size*Math.cos(a),y+r*(dy+size*Math.sin(a))];
    }));
  }
  stroke(art,x+.11,"seam",.16,[[z-r*.48,y-r*.28],[z+r*.48,y+r*.28]]);
}

export function fingerLoop(art) {
  shape(art,[[-1.25,3.8],[-.65,3.8],[-.35,.38],[.26,-.15],[4.42,-.15],
    [4.94,.46],[5.58,3.8],[6.28,3.8],[5.6,.18],[4.75,-.83],[-.04,-.83],[-1,-.03]],
  1.7,"metal","graphite");
  shape(art,[[1.34,3.95],[2.5,3.95],[1.94,2.55],[1.89,1.83],[2.32,1.25],
    [2.94,1.02],[2.48,.72],[1.69,1.08],[1.16,1.94]],.85,"graphite","metal");
}

// A soft curved silhouette with pressed ribs, individual edge glints and
// a folded, sloping lip. Its curvature distinguishes the two dark props.
export function crescent(art, arc) {
  const row=(t,i)=>{
    const [z,y,dx,dy]=arc[i];
    return [z+t*dx,y+t*dy];
  };
  const path=t=>arc.map((_,i)=>row(t,i));
  const band=(lo,hi)=>[...path(lo),...path(hi).reverse()];
  shape(art,band(0,1),4.6,"inset","graphite");
  for (const t of [.04,.25,.47,.69,.91]) {
    stroke(art,2.32,"seam",.38,path(t));
    stroke(art,2.35,"polymerHighlight",.18,path(t+.053));
    stroke(art,2.37,"metal",.09,path(t+.083));
  }
  const [z,y,dx,dy]=arc.at(-1), length=Math.hypot(dx,dy);
  const h=dy/length, w=dx/length;
  shape(art,[[-.25,.4],[length+.25,.4],[length+.25,-.5],[-.25,-.5]].map(
    ([s,d])=>[z+s*w-d*h,y+s*h+d*w]),5.02,"polymer","metal");
  stroke(art,2.53,"bevel",.12,[[z,y],[z+dx,y+dy]]);
}

// Two separate sloped ears leave daylight around the small centre post.
export function hood(art,z,y) {
  for (const side of [-1,1]) {
    shape(art,[[z-1.25,y-3.8],[z-.77,y-.7],[z-.37,y],[z+.55,y],
      [z+.91,y-3.8]],.5,"metal","bevel",side*1.25);
    stroke(art,1.52,"graphite",.3,[[z-.43,y-3.5],[z-.12,y-.85]]);
  }
  shape(art,[[z-.43,y-3.9],[z-.26,y-.72],[z+.23,y-.72],[z+.42,y-3.9]],
    .44,"graphite","bevel");
}

// Rear-facing highlights for the optic and shoulder pad. These flat accents
// face the player and do not extend the forward end used for the shot cue.
function rear(art,z,mat,outline) {
  const row=outline.map(([x,y])=>[x*unit,y*unit,z*unit]);
  const [a,b,c]=outline;
  const turn=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
  face(art.mesh,mat,turn>0?row.reverse():row);
}

export function opticGlass(art,z,y,r) {
  const ring=Array.from({length:16},(_,i)=>{
    const angle=(i+.5)*Math.PI/8;
    return [r*Math.cos(angle),y+r*Math.sin(angle)];
  });
  for (let i=0;i<16;i++) {
    const a=ring[i], b=ring[(i+1)%16];
    rear(art,z,i<8?"glassDark":"lens",[[0,y],a,b]);
  }
  rear(art,z-.014,"lensLight",[ring[0],ring[1],ring[2],ring[3],ring[4],[-.42*r,y+.45*r]]);
  rear(art,z-.028,"glint",[[.43*r,y+.61*r],[.33*r,y+.73*r],[.51*r,y+.68*r],
    [.63*r,y+.54*r],[.66*r,y+.36*r]]);
  rear(art,z-.02,"indicator",[[-.08,y],[0,y+.08],[.08,y],[0,y-.08]]);
}

export function heel(art,z,low,high,x) {
  rear(art,z,"rubber",[[-x,low+.65],[-x+.54,low],[x-.54,low],[x,low+.65],
    [x,high-.65],[x-.54,high],[-x+.54,high],[-x,high-.65]]);
  for (let y=low+2;y<high-1.6;y+=.78) {
    rear(art,z-.02,"inset",[[-x+.19,y],[x-.19,y],[x-.19,y+.23],[-x+.19,y+.23]]);
  }
  for (const y of [low+.86,high-.86]) {
    rear(art,z-.03,"metal",Array.from({length:8},(_,i)=>
      [.46*Math.cos(i*Math.PI/4),y+.46*Math.sin(i*Math.PI/4)]));
    rear(art,z-.05,"seam",[[-.29,y-.12],[.29,y-.12],[.29,y+.12],[-.29,y+.12]]);
  }
}

export function top(art,y,material,outline) {
  const row=outline.map(([z,x])=>[x*unit,y*unit,z*unit]);
  const [a,b,c]=outline;
  const turn=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
  face(art.mesh,material,turn<0?row.reverse():row);
}

// A true aperture, open along Z. Each side of the ring has a different
// finish so the rear edge still reads against a dark room.
export function aperture(art,z,y,r,wall,depth,blade=false) {
  const sides=16;
  const loops=[[-1,r],[1,r],[1,r-wall],[-1,r-wall]].map(([sign,radius])=>
    Array.from({length:sides},(_,i)=>{
      const a=(i+.5)*2*Math.PI/sides;
      return [radius*Math.cos(a)*unit,(y+radius*Math.sin(a))*unit,(z+sign*depth/2)*unit];
    }));
  for (let k=0;k<4;k++) {
    const p=loops[k], q=loops[(k+1)%4];
    for(let i=0;i<sides;i++) {
      const j=(i+1)%sides;
      const materials=["metal","inset","seam",i<7?"bevel":"graphite"];
      face(art.mesh,materials[k],[p[i],p[j],q[j],q[i]]);
    }
  }
  if (blade) shape(art,[[z-depth*.37,y-r],[z-depth*.16,y],
    [z+depth*.16,y],[z+depth*.37,y-r]],.32,"inset","graphite");
}

export function rail(art,from,to,y,count) {
  bevel(art,[[from,y-.53,y+.18,1.57,.19],[to,y-.53,y+.18,1.57,.19]],"inset","seam");
  const step=(to-from)/count;
  for(let i=0;i<count;i++) {
    const z=from+i*step;
    shape(art,[[z,y+.12],[z+.12,y+.55],[z+step*.64,y+.55],[z+step*.73,y+.12]],
      3.72,"graphite","metal");
    top(art,y+.568,"bevel",[[z+.13,-1.78],[z+.24,-1.78],[z+.24,1.78],[z+.13,1.78]]);
  }
}
