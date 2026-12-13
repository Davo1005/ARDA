import { face } from "../../depot/geometry.js";

// A sealed exterior made of connected panels. Each station gives the forward
// position, lower and upper silhouettes, and half-width. The narrow bevels,
// paint, dark register and rubber crown meet along shared edges.
const cross = [
  [0,0,"polymer"], [0.72,0,"metal"], [0.96,0.075,"bevel"],
  [1,0.16,"skinTrim"], [1,0.19,"skinPanel"], [1,0.65,"skinTrim"],
  [1,0.675,"metal"], [1,0.70,"metal"], [1,0.91,"bevel"],
  [0.89,0.97,"metal"], [0.70,1,"polymer"], [0,1]
];
function vertex(section, side, i) {
  const [z,bottom,top,width]=section, [x,t]=cross[i];
  return [side*x*width,bottom+(top-bottom)*t,z];
}
function lerp(a,b,t) { return a.map((n,i)=>n+(b[i]-n)*t); }

// rows = [height, left ink start/end, right ink start/end]. Subdividing
// the register itself keeps the fine inlay readable in the painter's view.
function inlay(mesh, quad, side, {rows,inks}) {
  const point=(u,v)=>lerp(lerp(quad[0],quad[1],v),lerp(quad[3],quad[2],v),u);
  let last;
  for(const [v,...marks] of rows) {
    const line=[0,...marks,1].map(u=>point(u,v));
    if(last) for(let i=0;i<5;i++) {
      const points=[last[i],line[i],line[i+1],last[i+1]];
      const material=i===1 ? inks[0] : i===3 ? inks[1] : "inset";
      face(mesh,material,side>0 ? points : points.reverse());
    }
    last=line;
  }
}

export function foldedHull(art, sections, register) {
  const mesh=art.mesh;
  for(const side of [-1,1]) {
    for(let s=1;s<sections.length;s++) {
      const back=sections[s-1],front=sections[s];
      for(let i=0;i<cross.length-1;i++) {
        const quad=[vertex(back,side,i),vertex(back,side,i+1),
          vertex(front,side,i+1),vertex(front,side,i)];
        if(i===7 && back[0]===register.start) {
          inlay(mesh,quad,side,register);
        } else {
          let material=cross[i][2];
          if((s===1 || s===sections.length-1) && material.startsWith("skin")) material="metal";
          face(mesh,material,side>0 ? quad : quad.reverse());
        }
      }
    }
  }
  for(const [section,nose] of [[sections[0],false],[sections.at(-1),true]]) {
    const loop=[...cross.map((_,i)=>vertex(section,1,i)),
      ...cross.slice(1,-1).map((_,i)=>vertex(section,-1,i+1)).reverse()];
    face(mesh,nose ? "skinFront" : "metal",nose ? loop : loop.reverse());
  }
}
