import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

// Original plant studies and furniture for the approved two-room conservatory.
// F02 supplies the walls and portals from B02's map; no free-standing props in shared circulation.
const seedCabinets=mesh("rl-seed-cabinets"), leafStudies=mesh("rl-leaf-studies");
const lantern=mesh("rl-ridge-lantern"), fen=mesh("rl-sedge-pools"), shelter=mesh("rl-seed-drying-shelter");
const colors={rlOak:"#9b805d",rlBirch:"#c1ac87",rlClay:"#ae886b",rlPaper:"#e0d4b1",rlIron:"#5f766d",
  rlSage:"#91ac92",rlGreen:"#6d8b78",rlGlass:"#b8cdbd",rlRib:"#d0c9a9",rlSeed:"#96774d",
  rlWater:"#779f96",rlWave:"#a0bca9",rlDark:"#516859",rlLime:"#ccc7ab"};
const materials=Object.fromEntries(Object.entries(colors).map(([id,color])=>[id,{color}]));

// Continuous limewashed linings keep the darker uniforms legible in the side light.
// A change of finish at the threshold preserves the separate colour of each room.
box(seedCabinets,"rlPaper",9.767,1.19,-7.5,.045,2.34,14.9);
box(leafStudies,"rlLime",9.767,1.19,7.5,.045,2.34,14.9);

for(const x of [-6.65,0,6.65]){
  // Flush drawer fronts and inset paper labels keep the walker against a plain mid-height wall.
  box(seedCabinets,"rlOak",x,.42,-14.72,4.83,.83,.14);
  for(let tier=0;tier<2;tier++)for(let i=0;i<7;i++){
    const cx=x-1.99+i*.66,cy=.21+tier*.37;
    box(seedCabinets,"rlBirch",cx,cy,-14.62,.62,.33,.06);
    box(seedCabinets,"rlPaper",cx,cy+.052,-14.575,.18,.06,.025);
    box(seedCabinets,"rlIron",cx,cy-.035,-14.566,.10,.035,.024);
  }
}
function leaf(model,x,y,z,scale,lean){
  const root=[x,y,z],tip=[x+lean*scale,y+1.38*scale,z-.035];
  const left=[x+(.44*lean-.33)*scale,y+.57*scale,z],right=[x+(.44*lean+.32)*scale,y+.72*scale,z];
  const ridge=[x+.47*lean*scale,y+.65*scale,z-.14*scale];
  face(model,"rlGreen",[root,left,ridge]);face(model,"rlSage",[root,ridge,right]);
  face(model,"rlGreen",[left,tip,ridge]);face(model,"rlSage",[ridge,tip,right]);
  strut(model,"rlRib",root,ridge,.027);strut(model,"rlRib",ridge,tip,.022);
}
// Above eye level on the north wall, fan-shaped leaves frame the boardwalk portal.
for(const [i,x] of [-8.5,-6.8,-4.4,-2.5,6.2,8.2].entries()){
  leaf(leafStudies,x,2.65,14.71,.79+.12*(i%3),Math.cos(i*1.6)*.65);
}
for(const z of [2.4,5.8,9.2,12.6]){
  box(leafStudies,"rlLime",9.71,3.41,z,.07,1.08,2.25);
  box(leafStudies,"rlGlass",9.65,3.41,z,.045,.92,2.08);
  box(leafStudies,"rlIron",9.60,3.41,z,.033,.91,.047);
}
// The opaque south room and lifted glazed ridge over the north room read differently from the meadow.
for(const side of [-1,1]){
  const eave=side*3.05;
  face(lantern,"rlGlass",[[eave,5.44,.04],[eave,5.44,15.05],[0,7.13,15.05],[0,7.13,.04]]);
  face(lantern,"rlIron",[[eave,4.95,.04],[eave,5.44,.04],[0,7.13,.04],[0,5.45,.04]]);
  for(let z=.12;z<15.12;z+=2.13)strut(lantern,"rlRib",[eave,5.48,z],[0,7.16,z],.105);
}
strut(lantern,"rlIron",[0,7.18,0],[0,7.18,15.1],.12);
face(fen,"rlWater",[[-72,-.66,48.1],[-72,-.66,80],[72,-.66,80],[72,-.66,48.1]]);
for(let i=0;i<39;i++){
  const x=-47+i*2.5,z=52+2.3*Math.cos(i*1.8);
  for(let j=0;j<6;j++){
    const dx=.54*Math.cos(j*2.7+i),dz=.52*Math.sin(i+1.9*j),h=1.02+.48*Math.sin(i+j);
    strut(fen,"rlGreen",[x+dx,-.67,z+dz],[x+dx+.16,h,z+dz+.18],.038);
    box(fen,"rlSeed",x+dx+.16,h+.10,z+dz+.18,.095,.30,.10);
  }
  face(fen,"rlWave",[[x-1.12,-.641,z-1.11],[x-.53,-.641,z-.99],[x+.82,-.641,z-1.02],[x+.44,-.641,z-1.12]]);
}
for(const x of [-2.22,2.22])for(const z of [-2.04,2.04])box(shelter,"rlOak",x,1.41,z,.17,2.82,.17);
for(const side of [-1,1]){
  const x=side*2.68;
  face(shelter,"rlClay",[[x,2.90,-2.46],[x,2.90,2.46],[0,4.22,2.46],[0,4.22,-2.46]]);
  for(const z of [-2.45,-.82,.82,2.45])strut(shelter,"rlBirch",[x,2.91,z],[0,4.24,z],.073);
}
box(shelter,"rlBirch",0,1.11,0,4.03,.11,2.16);
for(const z of [-.64,.64])for(const x of [-1.37,-.46,.46,1.37])box(shelter,"rlSeed",x,1.23,z,.64,.13,.44);
// A clay-and-shell garden walk links the western porch to the boardwalk around the north corner.
const path = mesh("rl-garden-walk");
function bed(material,x0,x1,z0,z1,y) {
  face(path,material,[[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}
const gravelY=-.024, pavingY=-.015;
bed("rlBirch",-17.5,-14.5,-10.5,22.5,gravelY);
bed("rlBirch",-14.5,3.5,19.5,22.5,gravelY);
bed("rlBirch",-14.5,-10.18,-10.5,-7.5,gravelY);
bed("rlBirch",.5,3.5,15.18,19.5,gravelY);
// Paired clay flags sit in the gravel. The elongated end points turn with the path.
function seedStone(x,z,alongX,material) {
  const outline=[[-.78,-.32],[-.63,.35],[.24,.47],[.85,.13],[.63,-.32],[-.12,-.45]];
  const points=outline.map(([u,v])=>alongX?[x+u,pavingY,z+v]:[x-v,pavingY,z+u]);
  face(path,material,points);
}
for (let z=-8;z<20;z+=2) {
  seedStone(-16.55,z,false,"rlLime");
  seedStone(-15.45,z+.48,false,"rlOak");
}
for (let x=-14;x<2;x+=2) {
  seedStone(x,20.45,true,"rlOak");
  seedStone(x+.42,21.55,true,"rlLime");
}
for (const x of [-13.8,-11.9]) seedStone(x,-9,true,"rlLime");
for (const z of [16.4,18.2]) seedStone(2,z,false,"rlLime");
// The planted margins are thin groundcover, with cutouts for both doors and the full width of the turn.
for (const x of [-21,-18.7]) {
  bed("rlGreen",x-1.0,x+.9,-5.3,15.4,-.034);
  for (let z=-4.5;z<15;z+=1.55) {
    face(path,"rlSage",[[x-.67,.025,z-.42],[x-.37,.09,z+.44],[x+.42,.085,z+.55],[x+.07,.034,z-.16]]);
  }
}

const trellis = mesh("rl-reed-fan-turn");
// A suspended fan marks the turn at (-16,21). Tension rods meet the structure above head height.
const hub=[-16,2.70,21];
for(const anchor of [[-9.85,4.72,14.76],[-7.7,4.80,15.14],[-10.10,4.64,11.9]]){
  strut(trellis,"rlOak",anchor,[-16,4.32,21],.105);
}
strut(trellis,"rlIron",[-16,4.32,21],hub,.046);
function fanBlade(model,base,across,side,scale) {
  // A raised central rib separates the bright and shaded halves of each blade.
  const point=(offset,height,depth)=>[base[0]+across[0]*offset+side[0]*depth,
    base[1]+height,base[2]+across[1]*offset+side[1]*depth];
  for(const lean of [-.78,0,.78]){
    const middle=point(lean*.55*scale,.63*scale,.07*scale);
    const tip=point(lean*scale,(1.25-.21*Math.abs(lean))*scale,0);
    const left=point((lean*.53-.19)*scale,.55*scale,0);
    const right=point((lean*.53+.19)*scale,.55*scale,0);
    face(model,"rlGreen",[base,left,tip,middle]);face(model,"rlBirch",[base,middle,tip,right]);
    strut(model,"rlRib",base,middle,.036*scale);strut(model,"rlRib",middle,tip,.032*scale);
  }
}
fanBlade(trellis,hub,[1,0],[0,1],1.05);
// A second fan faces the approach along +X and projects from the north doorway.
strut(trellis,"rlOak",[2,4.43,15.16],[2,4.43,16.66],.10);
strut(trellis,"rlIron",[2,4.43,16.45],[2,3.34,16.45],.04);
fanBlade(trellis,[2,3.34,16.45],[0,1],[1,0],.77);
const fixed=[seedCabinets,leafStudies,lantern,fen,path,trellis];
export const authoredArt={materials,meshes:[...fixed,shelter],
  instances:[...fixed.map(m=>instance(m.id,0,0,0)),instance(shelter.id,-51.8,0,-12,.23),instance(shelter.id,-52.4,0,-22,-.18)]};
