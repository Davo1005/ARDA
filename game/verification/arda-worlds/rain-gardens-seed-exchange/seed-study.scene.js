// Prototype for the seed exchange east of the nursery. Intercept only the query-free scene import.
import {worldScene as garden} from "/assets/worlds/rain-gardens/scene.js?base-scene";
import {box, face, instance, mesh, solid, strut} from "/assets/depot/geometry.js";

const exchange=mesh("rain-gardens-seed-exchange-study");
const finishes={
  darkOak:"#67513e", oiledOak:"#a18057", endGrain:"#d0aa77", shelterGreen:"#556d62",
  printInk:"#364a43", seedPaper:"#ddc696", seedFlap:"#f2dbaf", pottingSoil:"#665143",
  stalk:"#627c52", leaf:"#779461", leafShade:"#4f705d", calendula:"#e9a039",
  cornflower:"#667ebe", cosmos:"#d88998", pollen:"#e2b453", darkSeed:"#684e43", goldLight:"#f9ba58", cornflowerLight:"#8b9eda", cosmosLight:"#eca2b1", seedVein:"#8b784d"
};
const names=["calendula","cornflower","cosmos"];
const petals=[12,7,8], heads=[.108,.091,.129], bedZ=[12.6,16.65,20.7];
const highlights=["goldLight","cornflowerLight","cosmosLight"];
const circle=Math.PI*2;

function flower(kind,project,colour,phase) {
  // Each silhouette is shared with the embossing on its seed packet.
  const blade=kind===1 ? [[-.19,.13],[-.40,.78],[-.22,.72],[-.23,.98],[-.055,.87],[.03,1.04],[.22,.83],[.35,.94],[.31,.67],[.14,.12]]
    : kind===2 ? [[-.12,.09],[-.34,.52],[-.38,.85],[-.22,1.02],[0,.93],[.23,1.02],[.39,.83],[.32,.49],[.12,.09]]
    : [[-.10,.14],[-.23,.69],[-.17,.95],[.01,1.03],[.18,.91],[.2,.63],[.10,.14]];
  for(let k=0;k<petals[kind];k++){
    const a=phase+circle*k/petals[kind], c=Math.cos(a), s=Math.sin(a);
    const points=blade.map(([u,v])=>project(c*u-s*v,s*u+c*v,.04*(1-v)));
    // Triangles fan from an interior point so the woodcut notches stay visible.
    const centre=project(-.5*s,.5*c,.021);
    for(let j=0;j<points.length;j++)
      face(exchange,j<=1 ? highlights[kind] : colour,[centre,points[j],points[(j+1)%points.length]]);
  }
  const centreSize=kind===0?.29:.24;
  const hub=Array.from({length:12},(_,k)=>project(centreSize*Math.sin(circle*k/12),centreSize*Math.cos(circle*k/12),.06));
  face(exchange,kind===1?"darkSeed":"pollen",hub);
}

function packet(x,kind) {
  const z=17.36,y=1.34,w=.56,h=.74;
  box(exchange,"seedPaper",x,y,z,w,h,.049);
  face(exchange,"seedFlap",[[x-w/2,y+h/2,z-.027],[x+w/2,y+h/2,z-.027],[x,y+.215,z-.029]]);
  box(exchange,"printInk",x,y-.254,z-.028,.42,.012,.008);
  const printed=(u,v)=>[x+u,y+v,z-.041];
  strut(exchange,"seedVein",printed(-.035,-.213),printed(.015,.043),.012);
  face(exchange,"leafShade",[printed(-.015,-.137),printed(-.105,-.102),printed(-.16,-.026),printed(-.065,-.083)]);
  face(exchange,"leaf",[printed(-.022,-.179),printed(.071,-.164),printed(.126,-.103),printed(.047,-.123)]);
  flower(kind,(u,v,lift)=>[x+.172*u,y+.067+.172*v,z-.045-lift*.055],names[kind],kind*.23);
  for(let i=0;i<=kind;i++) box(exchange,"printInk",x+(i-kind*.5)*.045,y-.3,z-.029,.018,.049,.009);
  box(exchange,"endGrain",x,y+.348,z-.021,.088,.085,.067);
}

box(exchange,"darkOak",27.75,.58,17.82,4,1.16,.69);
box(exchange,"oiledOak",27.75,1.39,18.10,4,.86,.12);
for(const side of [-1,1]){
  box(exchange,"darkOak",27.75+side*1.925,1.45,17.84,.15,1.13,.55);
  strut(exchange,"shelterGreen",[27.75+side*1.91,1.64,17.54],[27.75+side*1.91,1.94,17.09],.095);
}
box(exchange,"endGrain",27.75,.98,17.67,4,.12,.50);
for(let i=0;i<3;i++){
  const x=26.59+1.16*i;
  box(exchange,"oiledOak",x,.608,17.456,1.03,.52,.041);
  box(exchange,"darkOak",x,.666,17.413,.18,.043,.054);
  packet(x,i);
}
solid(exchange,"shelterGreen",[
  [25.64,1.94,17.00],[29.86,1.94,17.00],[29.86,2.02,17.00],[25.64,2.02,17.00],
  [25.64,2.20,18.22],[29.86,2.20,18.22],[29.86,2.27,18.22],[25.64,2.27,18.22]
]);
for(let i=0;i<8;i++) strut(exchange,"darkOak",[25.7+i*.587,2.025,17.00],[25.7+i*.587,2.275,18.22],.024);
box(exchange,"endGrain",27.75,1.935,17.0,4.22,.040,.102);
box(exchange,"darkOak",27.75,1.955,17.01,4.22,.07,.092);

function plant(x,z,idx,i) {
  const sway=Math.sin(i*1.79+idx), height=.86+.18*Math.cos(i*2.71+idx), dx=.075*sway;
  const top=[x+dx,height,z+.045*Math.cos(i*3.84)];
  strut(exchange,"stalk",[x,.39,z],top,.017);
  for(const side of [-1,1]){
    const y=.54+(side+1)*.046;
    face(exchange,"leaf",[[x,y,z],[x+side*.103,y+.025,z-.027],[x+side*.215,y+.139,z+.030],[x+side*.096,y+.091,z+.054]]);
  }
  // Bloom faces are inclined so the planting remains legible from either approach.
  const a=(i*.81+idx*.4),ca=Math.cos(a),sa=Math.sin(a),s=heads[idx];
  flower(idx,(u,v,lift)=>[top[0]+s*(ca*u-.54*sa*v),top[1]+s*(.81*v+lift),top[2]+s*(sa*u+.54*ca*v)],names[idx],i*.18);
}

for(let idx=0;idx<bedZ.length;idx++){
  const z=bedZ[idx];
  box(exchange,"pottingSoil",33,.211,z,4.33,.42,1.27);
  for(const side of [-1,1]){
    box(exchange,"oiledOak",33,.246,z+side*.64,4.4,.492,.071);
    box(exchange,"endGrain",33+side*2.155,.246,z,.09,.492,1.25);
  }
  for(let i=0;i<10;i++) plant(31.10+i*.417,z+(i%2?.245:-.228),idx,i);
  const labelX=31.15;
  strut(exchange,"darkOak",[labelX,.38,z-.47],[labelX,.699,z-.54],.051);
  box(exchange,"seedFlap",labelX,.718,z-.548,.30,.20,.035);
  for(let j=0;j<=idx;j++) box(exchange,"printInk",labelX+(j-idx*.5)*.045,.716,z-.57,.013,.094,.008);
}

export const worldScene={
  ...garden,materials:{...garden.materials,...Object.fromEntries(Object.entries(finishes).map(([id,color])=>[id,{color}]))},
  meshes:[...garden.meshes,exchange],instances:[...garden.instances,instance(exchange.id,0,0,0)]
};
