import { face } from "../depot/geometry.js";

// A continuous arched cross-section. The enamel occupies a recessed belt
// between the cast shoulder and the darker lower edge. The curved crown stays bare.
const rightSide = [
  [0.52,0.00], [0.79,0.05], [0.93,0.14], [0.995,0.26],
  [0.975,0.31], [0.997,0.58], [1.00,0.64], [0.965,0.74],
  [0.86,0.85], [0.67,0.936], [0.40,0.982], [0,1]
];
const rightSurfaces = ["metal","metal","metal","skinTrim","skinPanel",
  "skinTrim","metal","metal","metal","metal","metal"];
const contour = [...rightSide,...rightSide.slice(0,-1).reverse().map(([x,y])=>[-x,y])];
const surfaces = [...rightSurfaces,...[...rightSurfaces].reverse(),"metal"];

function mantlePoint(section, point, scale = 1) {
  const [z,low,high,width] = section, [x,t] = point;
  return [x*width*scale, (low+high)/2+(t-0.5)*(high-low)*scale, z];
}

// The heel faces the wearer. A separate dark end pad takes the light along
// its worn shoulder while the shallow molded chevrons stay inside that rim.
export function heelPad(mesh, section, marks) {
  const layers = [[0,1],[-0.003,0.95],[-0.009,0.82],[-0.011,0.77]];
  const loops = layers.map(([offset,scale])=>
    contour.map(p=>mantlePoint([section[0]+offset,...section.slice(1)],p,scale)));
  for (let n=1;n<loops.length;n++) {
    const rim=loops[n-1], pad=loops[n];
    for (let j=0;j<rim.length;j++) {
      const k=(j+1)%rim.length;
      face(mesh,["bevel","polymer","grainShade"][n-1],[rim[j],pad[j],pad[k],rim[k]]);
    }
  }
  face(mesh,"polymer",[...loops.at(-1)].reverse());
  const front = [section[0]-0.0115,...section.slice(1)];
  for (let i=0;i<marks;i++) {
    const t=0.27+i*(0.44/(marks-1));
    for (const side of [-1,1]) {
      const mark=[[0,t-0.024],[side*0.54,t+0.052],[side*0.54,t+0.072],[0,t-0.004]];
      const quad=mark.map(p=>mantlePoint(front,p));
      face(mesh,"grainShade",side>0 ? quad.reverse() : quad);
    }
  }
}

export function castMantle(mesh, sections, sideFinish = true) {
  const rings = sections.map(section=>contour.map(point=>mantlePoint(section,point)));
  face(mesh,"metal",[...rings[0]].reverse());
  for (let s=1; s<rings.length; s++) {
    const back=rings[s-1], front=rings[s];
    for (const [i,surface] of surfaces.entries()) {
      const material = !sideFinish && surface.startsWith("skin") ? "metal" : surface;
      const j=(i+1)%surfaces.length;
      // Triangles keep the paint tied to the surface through a change in crown height.
      face(mesh,material,[back[i],back[j],front[j]]);
      face(mesh,material,[back[i],front[j],front[i]]);
    }
  }
  const end=sections.at(-1), lip=rings.at(-1);
  const inset=contour.map(p=>mantlePoint([end[0]+0.0025,...end.slice(1)],p,0.78));
  for (let i=0; i<lip.length; i++) {
    const j=(i+1)%lip.length;
    face(mesh,"bevel",[lip[i],lip[j],inset[j],inset[i]]);
  }
  face(mesh,"skinFront",inset);
}

// Trace relief on the actual casting. Intermediate section breaks also have to be
// sampled, or long overlays cut through the curved shell between their endpoints.
function profileAt(profile, z) {
  const end = profile.findIndex(point => point[0] >= z);
  if (end < 0) return profile.at(-1);
  if (!end || profile[end][0] === z) return profile[end];
  const a = profile[end-1], b = profile[end];
  const blend = (z-a[0])/(b[0]-a[0]);
  return a.map((v,i) => v + (b[i]-v)*blend);
}

function panelStations(sections, profile) {
  const front = profile.at(-1)[0], back = profile[0][0];
  return [...new Set([...profile,...sections].map(row=>row[0])
    .filter(z=>z>=back && z<=front))].sort((a,b)=>a-b);
}

const topArc = rightSide.slice(7).reverse().map(([x,t])=>[x,t]);
const sideByHeight = rightSide.map(([x,t])=>[t,x]);

// Dark crown cushions and enamel are raised above a narrow skirt. The lip and
// shadow at each end are geometry visible from the player's shallow view.
export function crownPanel(mesh, sections, profile, surface, lip) {
  const stations = panelStations(sections,profile);
  const across = [-1,-0.89,-0.52,0,0.52,0.89,1];
  const rows = stations.map(z=>{
    const section = profileAt(sections,z);
    const [,span,rise] = profileAt(profile,z);
    return across.map(u=>{
      const outer = Math.abs(u) === 1;
      const x = Math.abs(u)*span;
      const [,t] = profileAt(topArc,x);
      const p = mantlePoint(section,[Math.sign(u)*x,t]);
      const lift = outer ? rise*0.28 : rise;
      p[0] += u*lift*0.45;
      p[1] += lift;
      return p;
    });
  });
  for(let s=1;s<rows.length;s++) {
    for(let j=1;j<across.length;j++) {
      const edge = j===1 || j===across.length-1;
      face(mesh,edge ? lip : surface,[rows[s-1][j-1],rows[s][j-1],rows[s][j],rows[s-1][j]]);
    }
  }
  for(const end of [0,rows.length-1]) {
    const rim=rows[end], section=profileAt(sections,stations[end]);
    const [,span]=profileAt(profile,stations[end]);
    const base=across.map(u=>mantlePoint(section,[u*span,profileAt(topArc,Math.abs(u)*span)[1]]));
    for(let j=1;j<across.length;j++) {
      const quad=[base[j-1],rim[j-1],rim[j],base[j]];
      face(mesh,lip,end===0 ? quad : quad.reverse());
    }
  }
}

// Each flank island follows the local convexity. Its outer shelf, bevel and
// inset face reflect independently, so its outline survives a change of paint.
export function flankPanel(mesh,sections,profile,surface,lip,lift) {
  const stations=panelStations(sections,profile);
  const bands=[0,0.065,0.15,0.50,0.85,0.935,1];
  for(const side of [-1,1]) {
    const rows=stations.map((z,s)=>{
      const section=profileAt(sections,z);
      const [,bottom,top]=profileAt(profile,z);
      return bands.map((fraction,j)=>{
        const t=bottom+(top-bottom)*fraction;
        const [,width]=profileAt(sideByHeight,t);
        const edge=Math.min(j,bands.length-1-j);
        const relief=[0.001, lift*0.63, lift][Math.min(edge,2)];
        const p=mantlePoint(section,[side*width,t]);
        p[0]+=side*(s===0 || s===stations.length-1 ? 0.001 : relief);
        return p;
      });
    });
    for(let s=1;s<rows.length;s++) {
      for(let j=1;j<bands.length;j++) {
        const band=Math.min(j,bands.length-j);
        const edge=s===1 || s===rows.length-1;
        const color=band===1 ? "inset" : band===2 || edge ? lip : surface;
        const quad=[rows[s-1][j-1],rows[s-1][j],rows[s][j],rows[s][j-1]];
        face(mesh,color,side>0 ? quad : quad.reverse());
      }
    }
  }
}

// Rounded overmold with a sculpted waist. The soft surface and its perimeter
// are part of the volume, so they read in both the hand and the avatar views.
export function mouldedGrip(mesh, sections) {
  const loops=sections.map(([y,zCenter,zRadius,xRadius])=>
    Array.from({length:16},(_,i)=>{
      const angle=(i+0.5)*Math.PI/8;
      const roundSquare = v => Math.sign(v)*Math.abs(v)**0.68;
      return [xRadius*roundSquare(Math.cos(angle)),y,zCenter+zRadius*roundSquare(Math.sin(angle))];
    }));
  face(mesh,"polymer",loops[0]);
  for (let s=1; s<loops.length; s++) {
    const low=loops[s-1], high=loops[s], material=sections[s][4]??"polymer";
    for (let i=0; i<low.length; i++) {
      const j=(i+1)%low.length;
      face(mesh,material,[low[i],high[i],high[j],low[j]]);
    }
  }
  face(mesh,"polymer",[...loops.at(-1)].reverse());
}
