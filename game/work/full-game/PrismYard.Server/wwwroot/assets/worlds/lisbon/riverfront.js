import { box, face, instance, mesh, strut } from "../../depot/geometry.js";

// Lisbon, the south-facing quay. Coordinates and boat moorings are in server metres.
const waterLevel = -.51;
const tau = 2 * Math.PI;
const boatSites = [
  { name: "gaivota", x: -23, z: -69, yaw: .42, length: 8.3, beam: 2.24, mast: 6.9,
    paint: "hullGarnet", rail: "bootCream", cloth: "flax", shade: "flaxFold" },
  { name: "mare", x: 17, z: -81, yaw: -.59, length: 8.9, beam: 2.49, mast: 6.2,
    paint: "hullPetrol", rail: "bootOchre", cloth: "russet", shade: "russetFold" }
];

const pigments = {
  estuary: "#638f95", tideLow: "#6b7973", bankRock: "#9e9784", bankCap: "#c3b6a1",
  rush: "#89917f", hullGarnet: "#ac5546", hullPetrol: "#336573", caulk: "#283e42",
  bootCream: "#f3d9a2", bootOchre: "#d49554", thwart: "#a9754c", spar: "#94704b",
  flax: "#f6e4bc", flaxFold: "#ebd5a8", russet: "#d99a6c", russetFold: "#cb875f",
  jib: "#f1ece0", jibFold: "#e9dfca", seam: "#bca47e", cord: "#665e52",
  cork: "#875638", ironWet: "#465655", quayBlue: "#476b7d", quayWhite: "#eee0c8",
  limewash: "#d8c9ad", fadedCoral: "#c6a592", shoreRoof: "#bc927c", shoreDoor: "#828e89"
};

// A periodic height field is differentiated along the light direction. Narrow
// capillary ridges break up where two families of wind waves cross.
let rippleUrl;
function rippleTile() {
  if (rippleUrl || typeof document === "undefined") return rippleUrl;
  const canvas = document.createElement("canvas");
  const side = 256;
  canvas.width = canvas.height = side;
  const context = canvas.getContext("2d");
  const pixels = context.createImageData(side, side);
  for (let row = 0; row < side; row++) {
    for (let col = 0; col < side; col++) {
      const u = tau * col / side, v = tau * row / side;
      const bend = 2.7*Math.sin(3*u + 2*v) + 1.8*Math.sin(6*u - 3*v);
      const swell = Math.sin(11*v + 3*u + bend + 1.2*Math.sin(5*u+v));
      const capillary = Math.sin(35*v - 5*u + 3.4*Math.sin(7*u-2*v) + bend);
      const cross = Math.sin(23*v + 8*u - 2.8*Math.sin(5*v+6*u));
      const facet = Math.sin(42*v+9*u+3*Math.sin(8*u+2*v));
      const patches = .5+.5*Math.sin(2*u-v+.8*Math.cos(5*u+3*v));
      const slope = .22*swell + (.19+.19*patches)*capillary + .31*cross + .20*facet;
      const light = 123 + 37*slope + 90*Math.max(0,slope-.24)**1.40;
      const p = 4*(row*side + col);
      pixels.data[p] = pixels.data[p+1] = pixels.data[p+2] = light;
      pixels.data[p+3] = 255;
    }
  }
  context.putImageData(pixels, 0, 0);
  rippleUrl = canvas.toDataURL("image/png");
  return rippleUrl;
}

function quadrilateral(model, material, x0, x1, z0, z1, y) {
  face(model, material, [[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}

function basin() {
  const result = mesh("lisbon-tejo-waterline");
  quadrilateral(result, "estuary", -186, 186, -165, -37.97, waterLevel);
  const coast = x => {
    const z = -153 + 5*Math.sin(x*.049) + 3.4*Math.sin(.084*x+.7);
    const y = 1.33 + .49*Math.sin(.042*x) + .19*Math.sin(.17*x);
    return [[x,waterLevel-.035,z+1.4],[x,-.20,z+.8],[x,.29,z+.54],
      [x,y,z-.9],[x,y+.19,z-1.34],[x,y+.26,z-2.2]];
  };
  for (let x = -174; x < 174; x += 3) {
    const next = coast(x+3), here = coast(x);
    ["tideLow","bankRock","bankRock","bankCap","rush"].forEach((color, i) =>
      face(result, color, [here[i],next[i],next[i+1],here[i+1]]));
  }
  // One-storey workshops nestle into the painted neighbourhood. Clusters open
  // onto slips so the land-water joint changes in depth as the player climbs.
  for(let group=-5;group<=5;group++){
    let x=group*27+1.7*Math.sin(group);
    const count=group%2===0 ? 4 : 3;
    for(let i=0;i<count;i++){
      const foot=coast(x)[5], w=3.4+1.20*Math.sin(group+i*1.7);
      const z=foot[2]-.48, sill=foot[1]-.14, roof=sill+1.06+.53*(1+Math.sin(i+group));
      face(result,i%3===0?"fadedCoral":"limewash",[[x,sill,z],[x+w,sill,z],[x+w,roof,z],[x,roof,z]]);
      face(result,"shoreRoof",[[x-.14,roof,z+.14],[x+w+.14,roof,z+.14],
        [x+w+.02,roof+.59,z-.86],[x+.07,roof+.59,z-.86]]);
      for(let bay=.48;bay<w-.65;bay+=1.15){
        face(result,"shoreDoor",[[x+bay,sill,z+.025],[x+bay+.48,sill,z+.025],
          [x+bay+.48,sill+.85,z+.025],[x+bay,sill+.85,z+.025]]);
      }
      x+=w+.30;
    }
  }
  return result;
}

// From stern to lifted bow: half-beam, sheer, and keel rocker at each frame.
const offsets = [
  [-.50,.26,.66,-.36],[-.44,.69,.51,-.53],[-.29,.94,.34,-.77],
  [-.07,1,.29,-.91],[.16,.98,.31,-.87],[.33,.77,.46,-.70],
  [.44,.36,.73,-.42],[.50,.06,.99,-.14]
];
function hullFrame(site, [station, fullness, sheer, keel], side) {
  const x = station*site.length, w = side*fullness*site.beam/2;
  return [[x,keel,0],[x,keel+.12,w*.56],[x,-.29+sheer*.12,w*.90],
    [x,-.17+sheer*.13,w*.95],[x,sheer-.14,w],[x,sheer-.07,w*1.015],
    [x,sheer+.005,w*1.015],[x,sheer+.025,w*.88]];
}

function hull(model, site) {
  const planks = ["caulk","caulk",site.rail,site.paint,site.rail,"caulk","thwart"];
  let deck = [];
  for (const side of [1,-1]) {
    const frames = offsets.map(o => hullFrame(site,o,side));
    for (let i=1; i<frames.length; i++) {
      const a=frames[i-1], b=frames[i];
      planks.forEach((mat,k) => {
        const panel = [a[k],b[k],b[k+1],a[k+1]];
        face(model,mat,side===1 ? panel : panel.reverse());
      });
    }
    deck.push(frames.map(frame => frame[7]));
  }
  for (let i=1;i<offsets.length;i++) {
    face(model,"thwart",[deck[0][i-1],deck[0][i],deck[1][i],deck[1][i-1]]);
  }
  for (const station of [0,offsets.length-1]) {
    const a=hullFrame(site,offsets[station],1), b=hullFrame(site,offsets[station],-1);
    for(let k=1;k<a.length-1;k++) face(model,site.paint,[a[k],a[k+1],b[k+1],b[k]]);
  }
  box(model,"caulk",-site.length*.16,.39,0,1.72,.18,site.beam*.63);
  for(const t of [-.24,-.09]) box(model,"thwart",site.length*t,.53,0,.20,.12,site.beam*.73);
}

// Loft each canvas panel between three corners. Its belly rises off the plane
// of the rigging. The seam ribbons follow that same curved surface.
function jib(model, corners) {
  const [clew,tack,head] = corners;
  function point(u,v) {
    const w=1-u-v;
    return [clew[0]*w+tack[0]*u+head[0]*v, clew[1]*w+tack[1]*u+head[1]*v,
      clew[2]*w+tack[2]*u+head[2]*v+.22*27*u*v*w];
  }
  const count=6;
  for (let row=0;row<count;row++) {
    for (let col=0;col<count-row;col++) {
      const u=col/count,v=row/count,step=1/count;
      const a=point(u,v), b=point(u+step,v), c=point(u,v+step);
      face(model,"jib",[c,b,a]);
      if (col+row<count-1) face(model,"jib",[c,point(u+step,v+step),b]);
    }
  }
  for (const v of [.28,.57]) {
    for(let k=0;k<4;k++) {
      const a=(1-v)*k/4, b=(1-v)*(k+1)/4;
      const raised = (u,t) => { const p=point(u,t); p[2]+=.018; return p; };
      face(model,"jibFold",[raised(a,v),raised(b,v),raised(b*.987,v+.009),raised(a*.987,v+.009)].reverse());
    }
  }
}

function mainCanvas(model,site) {
  const l=site.length,h=site.mast;
  function point(u,v) {
    const aft=(-.425+.073*v)*l, fore=(.085+.033*v)*l;
    const foot=1.37-.31*u-.16*Math.sin(Math.PI*u);
    const yard=h*(.675+.315*u);
    const belly=.46*Math.sin(Math.PI*u)*Math.sin(Math.PI*v);
    return [aft+(fore-aft)*u,foot+(yard-foot)*v,.11+belly+.12*(1-u)*v];
  }
  const across=8, high=5;
  for(let j=0;j<high;j++) for(let i=0;i<across;i++){
    const u=i/across,v=j/high,uu=(i+1)/across,vv=(j+1)/high;
    face(model,site.cloth,[point(u,vv),point(uu,vv),point(uu,v),point(u,v)]);
  }
  for(const u of [.18,.38,.58,.78]){
    const seam=(a,v)=>{const p=point(a,v);p[2]+=.012;return p;};
    for(let j=0;j<high;j++)face(model,site.shade,[seam(u,j/high),seam(u,(j+1)/high),
      seam(u+.005,(j+1)/high),seam(u+.005,j/high)]);
  }
  strut(model,"spar",point(-.025,1),point(1.035,1),.086);
  strut(model,"cord",point(0,0),[-.46*l,.66,.41],.039);
}

function lugger(site) {
  const boat=mesh("lisbon-boat-"+site.name);
  hull(boat,site);
  const h=site.mast, l=site.length, top=[.3,h,0];
  strut(boat,"spar",[.56,.36,0],top,.11);
  mainCanvas(boat,site);
  jib(boat,[[.13*l,1.06,-.11],[.45*l,1.30,-.06],[.43,h*.83,-.04]]);
  for (const end of [[l*.47,.83,0],[-l*.46,.61,0],[.14,.37,.93]]) strut(boat,"cord",top,end,.031);
  strut(boat,"spar",[l*.36,.60,0],[l*.54,1.14,0],.075);
  face(boat,site.rail,[[.30,h+.03,0],[.30,h+.34,0],[-.70,h+.20,.10]]);
  return boat;
}

function roundPost(model,material,x,z,base,profile) {
  const p=(height,radius,i)=>[x+radius*Math.cos(tau*i/10),base+height,z+radius*Math.sin(tau*i/10)];
  for(let j=1;j<profile.length;j++) {
    const [h0,r0]=profile[j-1], [h1,r1]=profile[j];
    for(let i=0;i<10;i++) face(model,material,[p(h0,r0,i),p(h1,r1,i),p(h1,r1,i+1),p(h0,r0,i+1)]);
  }
  const [h,r]=profile.at(-1);
  face(model,material,Array.from({length:10},(_,i)=>p(h,r,9-i)));
}

function quay() {
  const quay=mesh("lisbon-cais-landing");
  for(let i=-15;i<15;i++){
    const x=i*2.5;
    box(quay,i%3===0?"wornStone":"paleStone",x,.015,-38.10,2.47,.24,.47);
    box(quay,"granite",x,-.41,-38.10,2.49,.66,.37);
  }
  for(const x of [-13.8,-6.3,8.0,19.5]) {
    roundPost(quay,"ironWet",x,-38.18,.12,[[0,.24],[.08,.24],[.13,.13],[.49,.12],[.55,.19],[.62,.17]]);
  }
  // The floating landing sits below street level, across a strip of open water.
  box(quay,"caulk",-8.9,-.38,-44.4,2.18,.36,6.25);
  for(let i=0;i<17;i++) box(quay,i%3===0?"spar":"thwart",-8.9,-.15,-47.31+i*.365,2.22,.13,.35);
  for(const z of [-46.9,-42.1]) {
    roundPost(quay,"cork",-10.33,z,-.68,[[0,.16],[1.40,.16],[1.46,.14]]);
    roundPost(quay,"bootCream",-10.33,z,.78,[[0,.144],[.14,.144]]);
  }
  const rope=[[-6.3,.54,-38.18],[-7.01,.20,-39.02],[-7.67,-.02,-39.99],[-8.24,-.1,-41.37]];
  for(let k=1;k<rope.length;k++) strut(quay,"cord",rope[k-1],rope[k],.045);
  return quay;
}

// Small glazed compass flowers set into the paving on either side of each
// threshold, echoing the mariner's compass already in the upper square.
function windRose(model,x,y,z,r) {
  const at=(radius,angle,h)=>[x+radius*Math.cos(angle),y+h,z+radius*Math.sin(angle)];
  const octagon=Array.from({length:8},(_,i)=>at(r,tau*(7-i)/8,0));
  face(model,"quayBlue",octagon);
  face(model,"quayWhite",Array.from({length:8},(_,i)=>at(r*.87,tau*(7-i)/8,.004)));
  for(let k=0;k<4;k++) {
    const a=tau*k/4;
    face(model,"quayBlue",[[x,y+.008,z],at(r*.31,a-.52,.008),at(r*.75,a,.008),at(r*.31,a+.52,.008)].reverse());
  }
}
function thresholdTiles() {
  const tiles=mesh("lisbon-quay-market-escadinhas-inlay");
  for(const x of [-4.48,-1.52]) {
    windRose(tiles,x,.083,-20.87,.29);
    windRose(tiles,x,.084,-14.25,.20);
  }
  for(const z of [-13.49,-10.51]) windRose(tiles,6.58,.088,z,.26);
  for(const step of [0,6,12,18,23]) {
    for(const x of [9.82,16.18]) windRose(tiles,x,(step+.5)*.15+.014,-1+(step+.5)*.75,.17);
  }
  return tiles;
}

const seeded = n => {const value=Math.sin(n*91.37+.43)*43758.545;return value-Math.floor(value);};
function wavelet(x,z,width,depth) {
  const y=waterLevel+.02;
  return [[x-width*.5,y,z],[x-width*.19,y,z+depth*.6],[x+width*.22,y,z+depth*.52],
    [x+width*.5,y,z-depth*.25],[x+width*.12,y,z-depth*.10],[x-width*.2,y,z+depth*.04]];
}
const glints = Array.from({length:185},(_,i)=>{
  const z=-39-66*seeded(i+340), x=-64+128*seeded(i+862);
  return {points:wavelet(x,z,.32+2.15*seeded(i+157),.047+.10*seeded(i+99)),
    color:x>6 && x<27?[232,201,155]:[196,221,214],phase:tau*seeded(i),rate:.44+.34*seeded(i+27)};
});
// Broken reflections extend from each boat toward the near water. Their width
// falls from the hull's beam to the end of the reflected mast.
const reflections = boatSites.flatMap((site,b)=>Array.from({length:34},(_,i)=>{
  const t=i/34, z=site.z+.78+15*t;
  const x=site.x+(seeded(63*b+i)-.5)*(.53+1.1*t)+.36*Math.sin(t*11);
  const width=(1-t)**1.2*(i<5?site.length*.84:site.length*.60)+.23;
  const color=i<5?[42,70,72]:b===0?[212,197,161]:[193,151,119];
  return {points:wavelet(x,z,width,.17+.21*(1-t)),color,phase:i*.51,rate:.55};
}));

function attach(scene) {
  const riverId="lisbon-tejo-horizon";
  const river=scene.meshes.find(item=>item.id===riverId);
  if(!river) throw new Error("Lisbon riverfront requires the Tejo horizon mesh.");
  const keep=river.faces.filter(f=>{
    const vertices=f.indices.map(i=>river.vertices[i]);
    if(vertices.some(p=>p[2]>=-38.3)) return true;
    // The third mooring lies around the outer bend, outside the two-boat vista.
    return vertices.every(([x,,z])=>x>45 && x<53 && z>-67 && z<-63);
  });
  const materials={...scene.materials};
  for(const [name,color] of Object.entries(pigments)) materials[name]={color};
  materials.estuary.surface={kind:"wet-tile",metres:12.4,strength:.72,roughness:.58,specular:.11,tileUrl:rippleTile()};
  const sculptures=[basin(),quay(),thresholdTiles(),...boatSites.map(lugger)];
  const instances=sculptures.map((item,i)=>{
    const site=boatSites[i-3];
    return site ? instance(item.id,site.x,0,site.z,site.yaw) : instance(item.id,0,0,0);
  });
  return {...scene,materials,
    meshes:[...scene.meshes.map(m=>m===river?{...m,faces:keep}:m),...sculptures],
    instances:[...scene.instances,...instances],
    viewFaces(camera,eye,frame){
      const inherited=scene.viewFaces?.(camera,eye,frame) ?? [];
      if(Math.cos(frame.yaw)>.2 || camera.z>28) return inherited;
      const t=frame.now*.001;
      const light=(s,base,gain)=>({points:s.points,color:s.color,opacity:base+gain*(.5+.5*Math.sin(t*s.rate+s.phase))});
      return inherited.concat(glints.map(s=>light(s,.04,.25)),reflections.map(s=>light(s,.23,.37)));
    }
  };
}

// F02 may compose the route either before or after loading the painted bank.
export function riverfront(scene) {
  const route=attach(scene);
  if(!scene.prepareBackground) return route;
  let ready;
  return {...route,prepareBackground(){
    ready ??= Promise.resolve(scene.prepareBackground()).then(prepared=>prepared===scene ? route : attach(prepared));
    return ready;
  }};
}
