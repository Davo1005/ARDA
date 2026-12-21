import { face } from "../../../depot/geometry.js";
import { exterior, shape } from "./exterior.js";
import { bevel, mark, pin, steel, stroke, top } from "./service-detail.js";
import { lower, muzzle, serrations, sights } from "./pistol-detail.js";

const art=exterior("p250",{
  ...steel, tritium:"#fff2cb", skinPanel:"#50545a", skinTrim:"#909397", skinFront:"#3b4044",
  metal:"#555b61", graphite:"#22262b", oxide:"#2a2d32", flint:"#40444b", blued:"#343940",
  brushed:"#95989c", satin:"#72767c", steelLip:"#9fa2a3", glint:"#cbc9c0", bluedDark:"#171b21",
  polymer:"#877458", polymerEdge:"#ae9674", polymerShade:"#564731", polymerHighlight:"#6b5943",
  gripEdge:"#806a4d", gripShade:"#3e3327", gripRubber:"#4d402f", rubber:"#302a24",
  inset:"#2e3136", indicator:"#d98746", brass:"#cdaf70"
});
lower(art,{heel:-5.4,waist:-1.5,bottom:-13.62,nose:18.4,guard:10.77,w:3.32,lip:"polymerShade"});
bevel(art,[[-11.5,6.01,11.53,3.2,.83],[-10.6,5.92,12.53,3.53,.99],
  [10.95,5.92,12.53,3.53,.99],[16.84,5.92,12.53,3.48,1.16],
  [19.23,6.21,12.32,3.17,1.21],[20.3,6.91,11.73,2.9,1.13]]);
serrations(art,3.53,-10.45,6.86,11.56,8,.47,.86);
serrations(art,3.51,12.5,6.96,11.33,4,.64,.87);
bevel(art,[[-2,10.46,12.68,2.66,.32],[5,10.45,12.68,2.66,.32]],"seam","seam");
bevel(art,[[-1.64,10.89,12.75,2.35,.29],[4.62,10.89,12.75,2.35,.29]],"satin","oxide");
for (let i=0;i<2;i++) stroke(art,3.55,"bevel",.14,[[-2.81,7.34+i*.34],[10.66,7.34+i*.34]]);
pin(art,3.58,6.2,4.71,.85);
sights(art,-11.5,19.33,12.48,3.31,6);
muzzle(art,20.3,9.49,1.76);

// The shortened cover meets a low rounded tail. A blue-black insert and
// pale rubbed edges distinguish the metal from the ochre moulding below.
bevel(art,[[-12.39,4.86,5.68,1.67,.32],[-11.08,4.07,6.18,2.74,.51],
  [-8.63,3.41,6.04,3.21,.48],[-5.63,3.39,5.98,3.29,.41]],"polymer","polymerShade");
stroke(art,3.329,"gripShade",.29,[[-8.36,5.28],[-6.16,5.17],[-5.24,5.21]]);
stroke(art,3.338,"polymerEdge",.15,[[-8.7,4.88],[-6.19,4.93],[-5.23,4.92]]);
stroke(art,3.56,"bluedDark",.23,[[-10.52,6.99],[-3.43,6.93],[-2.47,6.86],[11.05,6.89]]);
stroke(art,3.573,"steelLip",.1,[[-10.41,6.83],[-3.68,6.79],[-2.29,6.72],[9.87,6.75]]);
stroke(art,3.575,"satin",.15,[[-10.04,11.54],[-3.27,11.47],[-.8,11.52],[8.66,11.42]]);
stroke(art,3.582,"glint",.092,[[-8.19,11.6],[-5.76,11.55],[-4.31,11.54]]);
stroke(art,3.556,"oxide",.34,[[-2.73,7.61],[10.59,7.61]]);
stroke(art,3.572,"brushed",.09,[[-2.08,7.81],[5.43,7.81],[6.84,7.78]]);
// Offset leading edges give each recess a cool, rounded lip against its
// shaded bottom. Carry the reflected light across the top of the cover.
for(const [count,left,step,lean,y,x] of [[8,-10.45,.86,.47,11.56,3.53],[4,12.5,.87,.64,11.33,3.51]]){
  for(let i=0;i<count;i++){
    const z=left+step*i;
    stroke(art,x+.075,"flint",.19,[[z+.18,7.09],[z+.19+lean,y-.12]]);
    stroke(art,x+.078,"steelLip",.11,[[z+.62,7.21],[z+.61+lean,y-.15]]);
    mark(art,x+.083,"bluedDark",[[z+.08,7.04],[z+.48,7.04],[z+.53,7.98],[z+.17,8.27]]);
  }
}
for(const s of [-1,1]){
  top(art,12.552,"metal",[[-9.99,s*1.99],[-2.18,s*1.99],[-2.41,s*2.35],[-9.74,s*2.33]]);
  top(art,12.573,"glint",[[-9.31,s*2.14],[-2.46,s*2.08],[-3.78,s*2.23],[-9.19,s*2.24]]);
  top(art,12.562,"satin",[[5.16,s*2.24],[16.71,s*2.18],[16.04,s*1.89],[5.78,s*1.92]]);
  top(art,12.587,"glint",[[6.44,s*2.18],[15.38,s*2.12],[14.79,s*2.05],[6.92,s*2.08]]);
}
bevel(art,[[5.5,12.31,12.59,1.48,.07],[6.71,12.31,12.71,1.39,.13],
  [14.97,12.27,12.71,1.11,.14],[16.59,12.21,12.59,.96,.08]],"blued","flint");
for(const x of [-.82,-.46,-.11,.25,.61])
  top(art,12.731,"metal",[[6.78,x],[14.93,x],[14.63,x+.13],[7.08,x+.19]]);
top(art,12.791,"satin",[[-1.51,-1.66],[4.28,-1.81],[4.52,-1.16],[4.52,1.41],[-1.51,1.64]]);
top(art,12.821,"brushed",[[-1.43,-1.32],[4.23,-1.18],[4.39,-.28],[-1.04,-.32]]);
top(art,12.833,"glint",[[-1.42,-1.34],[4.26,-1.22],[3.59,-1.04],[-1.38,-1.09]]);
top(art,12.843,"metal",[[-1.31,.39],[4.45,.19],[4.44,1.09],[-1.29,1.18]]);
top(art,12.85,"oxide",[[-1.61,-1.83],[-1.4,-1.81],[-1.41,1.84],[-1.63,1.87]]);
for(const z of [-.61,-.22,.12,.81,1.25,1.74]){
  top(art,12.87,"flint",[[z,.44],[z+.14,.44],[z+.16,.91],[z,.99]]);
}
for(const z of [-6.99,-6.21,-5.43,-4.65,-3.87,-3.09]){
  top(art,12.585,"oxide",[[z,-1.74],[z+.32,-1.74],[z+.32,1.74],[z,1.74]]);
  top(art,12.598,"satin",[[z+.23,-1.74],[z+.46,-1.74],[z+.46,1.74],[z+.23,1.74]]);
}
// The curved heel and the surrounding frame have separate silhouettes.
// A shallow round thumb pad catches the light in the player's view.
function rear(z,material,points){
  face(art.mesh,material,points.map(([x,y])=>[x*.008,y*.008,z*.008]));
}
function disk(z,x,y,r,material){
  rear(z,material,Array.from({length:12},(_,i)=>[x+r*Math.cos(i*Math.PI/6),y+r*Math.sin(i*Math.PI/6)]));
}
shape(art,[[-11.42,6.46],[-11.94,6.49],[-12.71,6.92],[-13.05,7.76],[-13.13,9.12],
  [-12.97,9.79],[-12.5,10.52],[-11.89,10.91],[-11.09,10.88],[-10.91,7.22]],
  2.86,"flint","blued");
bevel(art,[[-13.37,7.74,9.36,.99,.23],[-13.23,7.16,9.96,1.21,.29],
  [-12.74,7.06,10.34,1.33,.31]],"satin","flint");
pin(art,1.469,-12.17,8.1,.61);
stroke(art,1.474,"satin",.14,[[-12.92,8.53],[-12.8,9.71],[-12.37,10.34],[-11.73,10.73]]);
for(const y of [7.95,8.34,8.73,9.12]){
  rear(-13.395,"seam",[[-.87,y],[.87,y],[.86,y+.21],[-.84,y+.21]]);
  rear(-13.411,"steelLip",[[-.86,y+.24],[.85,y+.24],[.86,y+.34],[-.84,y+.34]]);
}
for(const s of [-1,1]){
  rear(-11.617,"flint",[[s*1.43,6.97],[s*2.42,6.96],[s*2.45,10.89],[s*1.45,11.02]]);
  rear(-11.629,"satin",[[s*2.29,7.04],[s*2.46,7.04],[s*2.47,10.91],[s*2.28,10.89]]);
  for(let i=0;i<7;i++){
    const y=7.18+i*.49;
    rear(-11.641,"bluedDark",[[s*1.53,y],[s*2.17,y],[s*2.16,y+.26],[s*1.53,y+.26]]);
  }
  disk(-11.653,s*1.88,10.64,.39,"seam");
  disk(-11.68,s*1.88,10.64,.23,"steelLip");
  disk(-11.021,s*1.64,13.53,.57,"satin");
  disk(-11.035,s*1.64,13.53,.48,"bluedDark");
  disk(-11.043,s*1.64,13.53,.33,"tritium");
  rear(-11.059,"steelLip",[[s*.88,12.86],[s*1.04,12.87],[s*1.02,14.08],[s*.89,14.05]]);
  top(art,14.443,"satin",[[-10.18,s*.91],[-9.98,s*.89],[-9.99,s*2.46],[-10.17,s*2.46]]);
}
stroke(art,2.56,"bevel",.124,[[-10.86,13.81],[-10.24,14.29],[-8.84,14.29]]);
rear(-11.644,"metal",[[-2.14,11.13],[2.14,11.13],[2.08,11.33],[-2.12,11.33]]);
// A dark takedown lever sits against the warm moulding, with a polished
// upper return, fine ribbing and an inset pivot.
shape(art,[[1.91,3.87],[2.13,4.9],[4.02,5.44],[6.34,5.53],[6.74,4.64],[5.51,3.83],[2.49,3.65]],
  6.91,"oxide","flint");
stroke(art,3.512,"metal",.15,[[2.35,4.86],[4.76,5.32],[5.47,5.34]]);
stroke(art,3.519,"recess",.27,[[2.51,4.08],[4.91,4.13]]);
for(const z of [2.61,3.14,3.67,4.2,4.73])
  stroke(art,3.547,"satin",.21,[[z,4.14],[z+.13,4.84]]);
stroke(art,3.448,"polymerEdge",.14,[[1.93,3.37],[5.66,3.32],[6.77,3.82]]);
stroke(art,3.373,"polymerShade",.32,[[7.51,4.65],[9.67,4.73],[11.01,5.01]]);
stroke(art,3.38,"polymerEdge",.14,[[7.44,4.41],[9.81,4.48],[11.04,4.8]]);
bevel(art,[[11.81,3.02,4.31,2.81,.28],[12.62,2.7,4.21,3.08,.33],
  [16.84,2.71,4.64,3.09,.36],[18.29,3.38,4.4,2.78,.28]],"polymerShade","gripShade");
for(const z of [12.71,14.65,16.59]){
  shape(art,[[z,3.56],[z+.24,2.43],[z+1.43,2.49],[z+1.49,3.62]],6.38,"polymer","gripEdge");
  stroke(art,3.21,"polymerEdge",.15,[[z+.21,3.37],[z+1.31,3.39]]);
}
stroke(art,1.37,"polymerEdge",.19,[[2.51,-3.62],[8.93,-3.67],[10.15,-2.6],[10.43,1.84]]);
stroke(art,1.369,"gripShade",.22,[[4.12,-3.12],[8.53,-3.17],[9.81,-1.76]]);
for(const y of [-2.34,-1.72,-1.1,-.48,.14,.76,1.38])
  stroke(art,1.39,"polymerShade",.2,[[10.11,y],[10.56+.073*y,y+.02]]);
stroke(art,.763,"satin",.105,[[4.41,1.29],[4.23,.51],[4.35,-.47],[5.32,-1.51]]);
// A softly rolled, pebble-textured insert with a recessed perimeter.
stroke(art,3.559,"polymerEdge",.22,[[-8.85,-11.32],[-5.11,-1.83],[-3.36,.49],
  [-.13,.46],[1.17,-1.51],[-1.96,-11.29],[-8.85,-11.32]]);
stroke(art,3.582,"gripShade",.31,[[-8.45,-11.03],[-4.86,-1.84],[-3.2,.16],[-.31,.18],[.91,-1.66],[-2.18,-10.99],[-8.45,-11.03]]);
pin(art,3.663,-1.79,-1.27,.83);
for(let i=0;i<8;i++){
  const z=-5.42+.387*i,y=-10.87+i*1.01;
  for (const s of [-1,1]){
    stroke(art,3.591,"gripEdge",.15,[[z+s*2.21,y],[z+s*2.44,y+.25]]);
    mark(art,3.601,"gripRubber",[[z+s*1.72,y+.36],[z+s*1.88,y+.52],
      [z+s*1.74,y+.74],[z+s*1.51,y+.52]]);
  }
}
shape(art,[[-10.62,-12.43],[-9.88,-13.56],[-7.62,-13.97],[-1.19,-13.97],[.49,-13.17],
  [.26,-12.49],[-1.46,-12.56],[-9.19,-12.12]],6.41,"graphite","gripShade");
stroke(art,3.714,"gripEdge",.18,[[-9.11,-12.67],[-6.46,-12.84],[-1.74,-12.83]]);

// Fine interrupted stamps follow the bottom edge of the two flats,
// leaving the middle open for the hand-painted skin collection.
for(const [z,w] of [[-2.31,.28],[-1.87,.36],[-1.24,.17],[-.86,.33],[-.27,.12],[.16,.36],[.83,.17]]){
  mark(art,3.589,"bluedDark",[[z,8.35],[z+w,8.35],[z+w,8.94],[z,8.94]]);
  stroke(art,3.607,"bevel",.08,[[z,8.35],[z+w,8.35]]);
}
mark(art,3.586,"flint",[[6.73,10.81],[7.12,11.1],[11.02,11.08],[10.81,10.79]]);
stroke(art,3.591,"steelLip",.1,[[7.11,11.13],[10.69,11.13]]);
stroke(art,3.541,"blued",.19,[[16.99,7.34],[17.37,7.54],[17.91,9.72]]);
stroke(art,3.548,"steelLip",.08,[[17.25,7.34],[17.57,7.55],[18.03,9.51]]);
for(const z of [12.72,13.48,14.32,15.19]){
  stroke(art,3.603,"metal",.16,[[z,7.24],[z+.28,9.15]]);
}
for(let i=0;i<5;i++){
  const y=-10.52+i*1.51,z=-5.45+i*.56;
  for(const s of [-1,1]){
    mark(art,3.631,"gripEdge",[[z+s*.4,y],[z+s*.64,y+.19],[z+s*.45,y+.36],[z+s*.19,y+.16]]);
    mark(art,3.631,"gripShade",[[z+s*1.08,y+.69],[z+s*1.29,y+.9],[z+s*1.09,y+1.06],[z+s*.88,y+.88]]);
  }
}
rear(-12.432,"gripShade",[[-1.29,5.29],[-1.03,5.06],[1.02,5.06],[1.29,5.31],[1,5.51],[-1.07,5.51]]);
rear(-12.45,"polymerEdge",[[-1.24,5.47],[1.21,5.47],[1.16,5.58],[-1.22,5.58]]);
for(const s of [-1,1]){
  top(art,14.451,"bevel",[[-10.15,s*.98],[-9.93,s*.96],[-9.89,s*2.21],[-10.17,s*2.21]]);
  top(art,14.452,"flint",[[-9.43,s*.92],[-9.2,s*.89],[-9.2,s*2.37],[-9.43,s*2.36]]);
}

export default art;
