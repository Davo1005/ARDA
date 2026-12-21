import { exterior, shape } from "./exterior.js";

// Match the illustration grid in exterior.js. Keep a single vertex at each
// corner of a section, shared by its bevel, side and end faces.
const unit = .008;
export function satin(id, colors = {}) {
  return exterior(id, {
    seam:"#131719", rubber:"#1c2022", polymer:"#2c3031", inset:"#22282b",
    graphite:"#303639", metal:"#464d51", bevel:"#636b6f", brushed:"#7a8284",
    skinPanel:"#3a4043", skinTrim:"#535a5c", skinFront:"#32393c",
    oxide:"#252a2c", recess:"#101416", edge:"#8e9696", ...colors
  });
}

function loft({mesh}, rows, colors, rear, front) {
  const rings = rows.map(row=>row.map(([x,y,z])=>
    mesh.vertices.push([x*unit,y*unit,z*unit])-1));
  const emit=(material,indices)=>mesh.faces.push({material,indices});
  emit(rear,[...rings[0]].reverse());
  for (let r=1;r<rings.length;r++) {
    const a=rings[r-1], b=rings[r];
    for(let i=0;i<a.length;i++) {
      const j=(i+1)%a.length;
      emit(colors[i],[a[i],a[j],b[j],b[i]]);
    }
  }
  emit(front,rings.at(-1));
}

// Longitudinal sections with a narrow light-catching chamfer at the shoulder.
// Each station holds [forward, bottom, top, half-width].
export function shell(art, sections, side="skinPanel", trim="skinTrim", top="graphite", cap="skinFront") {
  const rows=sections.map(([z,b,t,w])=>{
    const h=Math.min((t-b)*.2,w*.34), k=w*.74;
    return [[-k,b,z],[k,b,z],[w,b+h,z],[w,t-h,z],[k,t,z],
            [-k,t,z],[-w,t-h,z],[-w,b+h,z]];
  });
  loft(art,rows,["seam","inset",side,trim,top,trim,side,"inset"],"oxide",cap);
}

export function cylinder(art, height, rings, side="graphite", cap="seam", n=10, x=0) {
  const angles=Array.from({length:n},(_,i)=>2*Math.PI*i/n);
  const rows=rings.map(([z,r])=>angles.map(a=>[x+Math.cos(a)*r,height+Math.sin(a)*r,z]));
  const finish=Array.isArray(side)?angles.map((_,i)=>side[Math.floor((i+.5)*side.length/n)]):angles.map(()=>side);
  loft(art,rows,finish,cap,cap);
}

// Cambered blackened metal, with a lighter reflected line on its upper planes.
export const blued=["graphite","metal","bevel","metal","graphite","oxide","inset","seam","inset","oxide"];
export const matte=["polymer","graphite","metal","graphite","polymer","inset","inset","seam","inset","inset"];

// Convex surface accents have no hidden back wall. Place on a flat cheek only.
export function paint(art, offset, points, material, sides=[-1,1]) {
  const positive=points.reduce((sum,[z,y],i)=>{
    const [b,t]=points[(i+1)%points.length];
    return sum+z*t-y*b;
  },0)>0;
  for(const side of sides) {
    const indices=points.map(([z,y])=>art.mesh.vertices.push([side*offset*unit,y*unit,z*unit])-1);
    art.mesh.faces.push({material,indices:(side>0)===positive?indices.reverse():indices});
  }
}

export function pin(art,z,y,r,x) {
  const disk=radius=>Array.from({length:8},(_,i)=>[z+radius*Math.cos(i*Math.PI/4),y+radius*Math.sin(i*Math.PI/4)]);
  paint(art,x,disk(r),"recess");
  paint(art,x+.035,disk(r*.66),"metal");
  paint(art,x+.06,[[z-r*.45,y],[z-r*.2,y+r*.28],[z+r*.4,y],[z+r*.12,y-r*.26]],"seam");
}

export function rail(art, from, to, base, width, count) {
  shell(art,[[from,base-.6,base+.35,width*.39],[to,base-.6,base+.35,width*.39]],
    "seam","metal","inset","oxide");
  const step=(to-from)/count;
  for(let i=0;i<count;i++){
    const z=from+i*step;
    shape(art,[[z,base+.27],[z+.72*step,base+.27],[z+.66*step,base+1.05],[z+.06*step,base+1.05]],
      width,"metal","graphite");
  }
}

export function guard(art,z,y,length) {
  const end=z+length;
  shape(art,[[z,y],[z+1,y],[z+1.3,y-3.3],[end-1.2,y-3.3],[end-1,y],[end,y],
    [end-.32,y-3.65],[end-1.1,y-4.1],[z+1,y-4.1],[z+.28,y-3.4]],1.7,"graphite","seam");
  shape(art,[[z+2.9,y+.55],[z+3.9,y+.4],[z+3.25,y-1.3],[z+3.9,y-2.6],
    [z+3,y-2.2],[z+2.45,y-1.3]],1,"inset","metal");
}

// Open sight with a real aperture visible from the player's seat.
export function hoop(art,z,y,r,bore,depth) {
  const {mesh}=art, n=12;
  const rings=[[-1,r],[1,r],[1,bore],[-1,bore]].map(([s,radius])=>
    Array.from({length:n},(_,i)=>{
      const a=2*Math.PI*i/n;
      return mesh.vertices.push([radius*Math.cos(a)*unit,(y+radius*Math.sin(a))*unit,(z+s*depth/2)*unit])-1;
    }));
  for (let j=0;j<4;j++) for(let i=0;i<n;i++){
    const k=(i+1)%n, a=rings[j],b=rings[(j+1)%4];
    mesh.faces.push({material:["graphite","oxide","seam","metal"][j],indices:[a[i],a[k],b[k],b[i]]});
  }
}
