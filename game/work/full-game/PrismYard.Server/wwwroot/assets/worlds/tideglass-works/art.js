import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

// Fit-out only. The map's doors, two-room shell, collision and clear floor come from scene.js.
const instruments=mesh("tg-tide-instruments"), archive=mesh("tg-chart-archive");
const roof=mesh("tg-sawtooth-daylights"), waterfront=mesh("tg-outer-waterfront");
const palette={tgBrass:"#c39960",tgBronze:"#8c755a",tgPaint:"#477d7e",tgTeal:"#799b98",
  tgInk:"#526e72",tgLinen:"#d8ceac",tgPine:"#a88b68",tgGlass:"#a9c8c0",
  tgIron:"#455f66",tgWater:"#57858a",tgFoam:"#a0b9ac",tgStone:"#9caa9e",tgZinc:"#849d9b"};
const materials=Object.fromEntries(Object.entries(palette).map(([id,color])=>[id,{color}]));

function dial(model,x,y,z,radius,phase){
  const sides=32;
  for(let i=0;i<sides;i++){
    const a=i*2*Math.PI/sides,b=(i+1)*2*Math.PI/sides;
    const at=(t,r)=>[x+r*Math.cos(t),y+r*Math.sin(t),z];
    strut(model,"tgBrass",at(a,radius),at(b,radius),.054);
    if(i%4===0)strut(model,"tgBronze",at(a,radius*.78),at(a,radius*.92),.038);
  }
  strut(model,"tgPaint",[x,y,z-.035],[x+.68*radius*Math.cos(phase),y+.68*radius*Math.sin(phase),z-.035],.065);
}
// Mounted over the quiet wall band, the three independent instrument faces can be seen from the hall.
for (const [i,x] of [-11.4,-7.7,-4.0].entries()){
  box(instruments,"tgPine",x,3.30,9.71,2.18,2.03,.13);
  box(instruments,"tgLinen",x,3.30,9.625,2.00,1.86,.055);
  dial(instruments,x,3.30,9.56,.80,.76+i*.66);
}
// An archive of horizontally drawn charts sits above shoulder height; its three curves differ.
for (const [i,x] of [3.2,7.3,11.3].entries()){
  box(archive,"tgTeal",x,3.33,9.52,3.36,1.48,.10);
  box(archive,"tgLinen",x,3.33,9.45,3.16,1.28,.05);
  for(let k=0;k<15;k++){
    const t=k/15,u=(k+1)/15;
    const curve=n=>3.34+.22*Math.sin(n*7.4+i)+.12*Math.sin(n*12.3-i);
    strut(archive,"tgInk",[x-1.41+t*2.82,curve(t),9.40],[x-1.41+u*2.82,curve(u),9.40],.024);
  }
}
// Raised northlight housings make the workshop legible from the ferry apron.
// Their exterior profiles sit above the roof installed by the shared builder.
for(const z of [-7.5,-2.5,2.5,7.5]){
  for(const x of [-9,-3,3,9]){
    const a=x-2.62,b=x+2.62,near=z-1.45,far=z+1.48;
    face(roof,"tgZinc",[[a,4.81,near],[a,6.32,far],[b,6.32,far],[b,4.81,near]]);
    face(roof,"tgGlass",[[a,4.81,far],[a,6.32,far],[b,6.32,far],[b,4.81,far]]);
    for(const side of [a,b])face(roof,"tgTeal",[[side,4.81,near],[side,6.32,far],[side,4.81,far]]);
    strut(roof,"tgIron",[a,6.34,far],[b,6.34,far],.075);
  }
}
face(waterfront,"tgWater",[[-108,-1.52,-94],[-108,-1.52,94],[-48.12,-1.52,94],[-48.12,-1.52,-94]]);
for(let j=-12;j<=12;j++)for(let i=0;i<6;i++){
  const x=-52-i*5.8+.66*Math.sin(i+j),z=j*4.0+Math.cos(i*1.33+j);
  face(waterfront,"tgFoam",[[x-1.4,-1.49,z],[x-.46,-1.49,z+.12],[x+1.75,-1.49,z+.17],[x+.40,-1.49,z-.025]]);
}
// The vessel and tide masts are beyond the western playable boundary.
for(const z of [-35,-19,-3,13,29,44]){
  box(waterfront,"tgStone",-48.45,-.56,z,.54,1.28,8.3);
  strut(waterfront,"tgIron",[-50.1,-1.65,z],[-50.1,4.18,z],.16);
  for(let j=0;j<6;j++)box(waterfront,"tgLinen",-49.99,.15+j*.51,z,.09,.10,.28);
}
const ship=mesh("tg-gauge-tender");
const stations=[[-5.6,.07,.95],[-4.5,1.26,.68],[-2,1.81,.58],[1.8,1.77,.61],[4.45,1.38,.72]];
for(let i=1;i<stations.length;i++){
  const [z0,w0,y0]=stations[i-1],[z1,w1,y1]=stations[i];
  for(const side of [-1,1]){
    const a=[side*w0,y0,z0],b=[side*w1,y1,z1];
    face(ship,"tgPaint",[a,b,[side*w1*.67,-.64,z1],[side*w0*.67,-.64,z0]]);
    strut(ship,"tgLinen",a,b,.10);
  }
  face(ship,"tgPine",[[-w0,y0,z0],[-w1,y1,z1],[w1,y1,z1],[w0,y0,z0]]);
}
box(ship,"tgLinen",0,1.36,.25,2.40,1.53,2.9);
for(const x of [-1.21,1.21])for(const z of [-.42,.83])box(ship,"tgInk",x,1.76,z,.045,.51,.93);
box(ship,"tgTeal",0,2.17,.25,2.64,.14,3.13);
strut(ship,"tgBronze",[0,.68,-2.31],[0,4.8,-2.59],.12);
for(const side of [-1,1])strut(ship,"tgLinen",[side*1.52,.68,-1.22],[0,4.62,-2.57],.027);
// The quay path follows the published exterior route and turns under the suspended gauge.
// The stone, joints and access covers are flush. Only the building supports the jib.
const yard = mesh("tg-calibration-yard");
function panel(material, x0, x1, z0, z1, y) {
  face(yard, material, [[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}
const pavingY = -.020, inlayY = -.012;
panel("tgStone", -7.55,21.55,-17.55,-14.45,pavingY);
panel("tgStone", 18.45,21.55,-14.45,5.55,pavingY);
panel("tgStone", 14.18,18.45,2.45,5.55,pavingY);
panel("tgStone", -7.55,-4.45,-14.45,-10.20,pavingY);
// A dark edge reads at a shallow angle. Cross-joints change direction with the walk.
for (const z of [-17.46,-14.61]) panel("tgInk",-4.45,18.45,z,z+.11,inlayY);
for (const x of [18.56,21.33]) panel("tgInk",x,x+.11,-14.45,2.45,inlayY);
for (let x=-3;x<18;x+=2.7) panel("tgBronze",x,x+.055,-17.46,-14.50,inlayY);
for (let z=-13.25;z<3;z+=2.7) panel("tgBronze",18.55,21.44,z,z+.055,inlayY);
for (const z of [-13.95,-12.60,-11.25]) panel("tgLinen",-7.44,-4.56,z,z+.105,inlayY);
for (const x of [15.2,16.55,17.9]) panel("tgLinen",x,x+.105,2.55,5.45,inlayY);

function stillingWell(x,z,radius) {
  // A removable bronze grate for tide calibration. The circular rim marks the court's bend.
  const points = [];
  for (let i=0;i<32;i++) {
    const angle=-2*Math.PI*i/32;
    points.push([x+radius*Math.cos(angle),-.008,z+radius*Math.sin(angle)]);
  }
  face(yard,"tgBronze",points);
  for (let i=-4;i<=4;i++) {
    const offset=i*radius*.18, halfChord=Math.sqrt((.86*radius)**2-offset**2);
    panel("tgIron",x-halfChord,x+halfChord,z+offset-.04,z+offset+.04,-.004);
  }
}
stillingWell(20,-16,1.12);
for (const z of [-5,0,5]) stillingWell(28,z,1.62);

const jib = mesh("tg-calibration-jib");
const head = [20,4.15,-16];
for (const foot of [[14.12,4.43,-8.5],[12.2,4.43,-10.12],[14.12,3.00,-9.65]]) {
  strut(jib,"tgIron",foot,head,.14);
}
strut(jib,"tgBrass",head,[20,3.64,-16],.075);
// An open dial can be recognised end-on from the south apron. The matching fin faces the return walk.
for (let i=0;i<24;i++) {
  const rim=t=>[20,3.10+.54*Math.cos(t),-16+.54*Math.sin(t)];
  strut(jib,"tgBrass",rim(i*Math.PI/12),rim((i+1)*Math.PI/12),.115);
}
strut(jib,"tgLinen",[20,3.10,-16],[20,3.45,-15.76],.105);
strut(jib,"tgIron",[14.16,3.82,4],[15.58,3.82,4],.11);
box(jib,"tgPaint",15.28,3.34,4,.92,.79,.11);
for (const z of [3.925,4.075]) dial(jib,15.28,3.34,z,.29,.94);
const fixed=[instruments,archive,roof,waterfront,yard,jib];
export const authoredArt={materials,meshes:[...fixed,ship],
  instances:[...fixed.map(m=>instance(m.id,0,0,0)),instance(ship.id,-54.1,-.97,-12.8,.28)]};
