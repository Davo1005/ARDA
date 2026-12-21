import { face } from "../../../depot/geometry.js";
import { stroke, top } from "./service-detail.js";
import { grip, shape } from "./exterior.js";
import { satin, shell, cylinder, blued, matte, guard, rail, pin, paint, hoop } from "./rifle-detail.js";

const art=satin("xm1014",{
  skinPanel:"#5b6368", skinTrim:"#80888a", skinFront:"#474e50",
  carbon:"#222627", nickel:"#a1abad", marker:"#dc925a", polished:"#c1c6c0",
  graphite:"#22262b", rubber:"#191c20", polymer:"#34383b", gripRubber:"#23272a",
  polymerEdge:"#565b5f", gripEdge:"#464c50", bluedDark:"#21272c", bluedGrey:"#353d45",
  satin:"#6b7379", paleSteel:"#8e989f", edgeDark:"#3d4448", red:"#df7953"
});

// Adjustable shoulder with an angled pad and a high cheekpiece.
shape(art,[[-41.88,-4.34],[-39.78,-4.7],[-36.1,8.2],[-38.56,9.9]],5.7,"rubber","polymer");
shape(art,[[-40.18,-3.6],[-37.83,-3.35],[-30.54,3],[-23.43,6.15],[-21.51,9.18],
  [-26.39,11.41],[-37.99,9.18]],5.23,"graphite","inset");
shape(art,[[-43,-4.32],[-41.78,-4.73],[-38.36,10.28],[-39.86,10.35]],6.49,"rubber","graphite");
for(let i=0;i<10;i++){
  const z=-42.69+i*.29,y=-3.82+i*1.4;
  paint(art,3.28,[[z,y],[z+.87,y-.18],[z+.99,y+.07],[z+.08,y+.35]],"graphite");
}
paint(art,2.69,[[-38.76,-1.92],[-34.84,1.5],[-32.45,6.9],[-37.04,6.51]],"carbon");
paint(art,2.7,[[-34.57,2.16],[-26.17,6.38],[-27.5,6.77],[-32.76,6.16]],"inset");
pin(art,-35.79,4.26,1.03,2.77);
shell(art,[[-38.59,7.39,10.22,3.02],[-36.75,7.72,11.94,3.22],
  [-24.87,8.29,12.65,3.22],[-21.56,8.64,11.42,2.46]],"polymer","graphite","polymer","inset");
paint(art,3.26,[[-36.55,9.17],[-25.13,9.76],[-24.95,10.02],[-36.21,9.56]],"metal");
cylinder(art,10.05,[[-22.58,1.47],[-11.42,1.47],[-10.69,1.97]],blued);
for(const z of [-21.16,-13.35])
  cylinder(art,10.05,[[z,1.73],[z+.98,1.73]],"inset","metal");
shape(art,[[-23.58,4.88],[-18.08,6.92],[-17.74,8.51],[-22,8.17]],3.9,"seam","graphite");

// Wide, satin receiver with a contrast inset, side handle and open guard.
shell(art,[[-12.23,7.33,11.95,2.04],[-9.44,5.34,14.66,2.92],
  [-6.47,5.14,15.41,3.1],[11.54,5.14,15.41,3.1],[13.88,6.49,14.22,2.54]],"skinPanel","skinTrim","graphite","graphite");
paint(art,3.17,[[-5.56,11.39],[-3.91,13.25],[9.98,13.25],[10.77,11.07],
  [9.84,9.57],[-4.82,9.57]],"recess");
paint(art,3.2,[[-5.1,11.54],[-3.81,12.89],[5.11,12.89],[5.11,9.85],[-4.71,9.85]],"metal");
paint(art,3.23,[[-4.28,11.73],[-3.74,12.62],[4.96,12.62],[4.96,11.82]],"nickel");
paint(art,3.21,[[6.1,9.96],[9.37,9.96],[9.26,10.81],[6.1,10.81]],"oxide");
paint(art,3.16,[[-2.65,7.57],[9.84,7.57],[11.31,8.31],[-2.32,8.31]],"graphite");
paint(art,3.18,[[-2.56,6.73],[9.84,6.73],[10.65,7.17],[-2.27,7.17]],"bevel");
shape(art,[[-4,10.12],[-3.51,11.6],[-1.77,11.62],[-1.44,10.18]],
  3.17,"graphite","inset",4.05);
shape(art,[[-4.41,9.98],[-4.02,11.94],[-1.38,11.94],[-.99,9.98]],.71,"oxide","metal",5.42);
for(const [z,y,r] of [[-8.3,7.71,.66],[7.9,7.94,.63],[10.53,12.32,.62]])
  pin(art,z,y,r,3.34);
shape(art,[[-10.71,7.38],[-4.91,7.02],[4.34,5.72],[3.61,4.22],[-7.61,4.13]],5.53,"oxide","rubber");
guard(art,-1.36,4.76,7.56);
grip(art,[[-11.36,-7.72,3.42,2.38],[-10.54,-7.96,3.68,2.57,"rubber"],
  [-7.56,-6.22,3.59,2.46],[-1.77,-4.11,3.09,2.52],[4.44,-3.31,3.45,2.7],[6.1,-4.89,4.35,2.61]]);
rail(art,-7.05,9.82,15.28,4.44,11);
shell(art,[[-9.13,14.4,17.19,2.15],[-8.13,14.84,17.67,2.32],[-5.77,14.91,17.26,2.14]],
  "graphite","metal","oxide","seam");
hoop(art,-7.61,18.66,1.79,1.06,1.86);
pin(art,-7.61,16.31,.8,2.52);

// Two staggered dark tubes distinguish the long profile from the rifles.
cylinder(art,12.66,[[12.24,2.1],[16,2.1],[16.62,1.8],[33.92,1.8],[34.82,1.54],
  [56.45,1.54],[58,1.46]],blued,"graphite");
cylinder(art,12.66,[[57.96,1.17],[58.08,1.17]],"oxide","recess");
cylinder(art,7.19,[[10.19,1.98],[31.34,1.98],[32.27,1.86],[50.75,1.86]],matte,"metal");
for (const z of [36.27,48.25]){
  cylinder(art,7.19,[[z,2.17],[z+1.46,2.17]],"graphite","inset");
  cylinder(art,12.66,[[z,1.81],[z+1.46,1.81]],"graphite","inset");
  shape(art,[[z,7.89],[z+1.46,7.89],[z+1.46,12.4],[z,12.4]],2.06,"metal","graphite");
}
cylinder(art,7.19,[[49.86,2.11],[52.84,2.11],[53.69,1.65]],blued,"inset");
for(const z of [50.13,50.92,51.69,52.44])
  cylinder(art,7.19,[[z,2.16],[z+.22,2.16]],"inset","metal");
shape(art,[[50.35,13.82],[54.1,13.82],[53.98,17.71],[52.92,17.71]],2.2,"oxide","metal");
for(const x of [-1.15,1.15])
  shape(art,[[52.61,16.85],[54.08,16.8],[53.85,20.12],[53.21,19.99]],.47,"graphite","bevel",x);
shape(art,[[53,17.41],[53.73,17.41],[53.55,19.43],[53.21,19.43]],.45,"marker","graphite");

// Ribbed palm rest with a pronounced lip below the lower contour.
shell(art,[[11.28,5.16,11.88,2.67],[13.1,3.63,11.93,3.66],[27,3.63,11.93,3.66],
  [32.68,4.49,11.4,3.45],[34.22,5.68,11.01,3.16]],"polymer","graphite","oxide","skinFront");
for(let i=0;i<10;i++){
  const z=13.5+1.33*i;
  paint(art,3.71,[[z,5],[z+.79,5],[z+1.96,9.94],[z+1.21,9.94]],"seam");
  paint(art,3.73,[[z+.75,5.13],[z+.94,5.13],[z+2.11,9.78],[z+1.97,9.78]],"metal");
}
paint(art,3.73,[[13.52,10.17],[26.01,10.17],[26.38,10.49],[13.87,10.52]],"metal");
shape(art,[[27.14,4.79],[30.69,3.61],[33.89,5.87],[33.77,9.55],[31.04,9.78]],
  7.53,"graphite","inset");
pin(art,31.46,7.08,.66,3.85);

// Raised cheekpiece. Carry soft moulded ribs across the tilted comb and
// retain an exposed rim of the dark support at both ends of the stock.
shell(art,[[-37.52,10.41,11.41,2.34],[-35.87,10.97,12.31,2.69],
  [-26.33,11.32,12.86,2.79],[-24.46,11.46,12.62,2.26]],
  "gripRubber","polymerEdge","polymer","carbon");
function strip(z0,z1,x0,x1,base,slope,delta,material){
  const row=[[z0,x0],[z1,x0],[z1,x1],[z0,x1]].map(([z,x])=>
    [x*.008,(base+z*slope+delta)*.008,z*.008]);
  face(art.mesh,material,row);
}
const rise=.55/9.54, intercept=12.31+35.87*rise;
for(const s of [-1,1]){
  strip(-35.69,-26.42,1.35*s,1.83*s,intercept,rise,.02,"gripRubber");
  strip(-35.64,-26.52,1.6*s,1.73*s,intercept,rise,.04,"polymerEdge");
}
for(let i=0;i<7;i++){
  const z=-35.51+1.36*i;
  strip(z,z+.41,-1.22,1.22,intercept,rise,.04,"gripRubber");
  strip(z+.4,z+.51,-1.08,1.06,intercept,rise,.059,"gripEdge");
}
stroke(art,3.274,"gripRubber",.33,[[-36.37,10.42],[-26.21,10.92],[-25.02,10.75]]);
stroke(art,3.287,"polymerEdge",.118,[[-35.62,10.67],[-26.17,11.17]]);
stroke(art,3.29,"gripEdge",.19,[[-36.66,8.81],[-25.49,9.34]]);
stroke(art,2.735,"gripEdge",.17,[[-38.56,-2.11],[-34.63,1.37],[-32.25,6.94]]);
for (let i=0;i<5;i++){
  const z=-36.42+i*1.42;
  stroke(art,3.31,"gripRubber",.16,[[z,9.69+i*.06],[z+.27,10.21+i*.06]]);
}
pin(art,-26.21,10.27,.5,3.324);
// Short collars, blue shadows and a lock ring on the visible support.
for(const [z,r,w,mat] of [[-19.96,1.53,.18,"satin"],[-19.39,1.55,.21,"bluedDark"],
  [-14.59,1.59,.28,"edgeDark"],[-14.08,1.59,.19,"paleSteel"],[-12.31,1.95,.24,"bluedDark"]])
  cylinder(art,10.05,[[z,r],[z+w,r]],mat,"oxide",10);
for(const s of [-1,1]){
  top(art,11.478,"bluedGrey",[[-19.16,s*.13],[-14.82,s*.14],[-14.88,s*.38],[-19.11,s*.41]]);
  top(art,11.5,"satin",[[-18.91,s*.17],[-15.26,s*.22],[-15.39,s*.35],[-18.83,s*.31]]);
}
shell(art,[[-12.41,8.34,11.41,1.86],[-11.86,8.01,12.19,2.16],[-10.79,7.94,12.57,2.24]],
  "bluedGrey","metal","graphite","oxide");
// Recessed rear shoulder, visible between the two chamfered flats.
const pitch=2.71/2.79, base=11.95+12.23*pitch;
for(const s of [-1,1]){
  strip(-12.06,-9.52,s*.98,s*1.31,base,pitch,.024,"edgeDark");
  strip(-11.93,-9.58,s*1.18,s*1.29,base,pitch,.05,"paleSteel");
}
for(let i=0;i<4;i++){
  const z=-11.71+i*.51;
  strip(z,z+.23,-.83,.83,base,pitch,.046,"inset");
  strip(z+.22,z+.31,-.82,.82,base,pitch,.059,"bevel");
}
// A dark back plate, round insets and a burnished edge catch sky light
// under the open sight. The centre remains hollow in both camera views.
function rear(z,material,points) {
  face(art.mesh,material,points.map(([x,y])=>[x*.008,y*.008,z*.008]));
}
function disk(z,x,y,r,mat){
  rear(z,mat,Array.from({length:12},(_,i)=>
    [x+r*Math.cos(i*Math.PI/6),y+r*Math.sin(i*Math.PI/6)]));
}
rear(-9.158,"bluedGrey",[[-1.63,15.08],[-1.39,14.87],[1.31,14.87],[1.61,15.03],
  [1.61,16.34],[1.24,16.68],[-1.23,16.68],[-1.63,16.36]]);
for (const x of [-.91,.91]){
  disk(-9.175,x,15.81,.58,"bluedDark");
  disk(-9.186,x,15.81,.45,"paleSteel");
  disk(-9.196,x,15.81,.31,"metal");
  rear(-9.21,"seam",[[x-.31,15.87],[x+.29,15.61],[x+.34,15.75],[x-.26,16.02]]);
}
const arc=(r,i)=>[r*Math.cos(i*Math.PI/6),18.66+r*Math.sin(i*Math.PI/6)];
for(let i=0;i<12;i++){
  const rim=(z,r1,r2,mat)=>rear(z,mat,[arc(r1,i),arc(r2,i),arc(r2,i+1),arc(r1,i+1)]);
  rim(-8.571,1.79,1.6,i<6?"paleSteel":"oxide");
  rim(-8.58,1.61,1.26,i%2?"graphite":"bluedDark");
  rim(-8.59,1.26,1.06,i<6?"seam":"satin");
}
for(const s of [-1,1]){
  rear(52.571,"polished",[[s*.97,19.11],[s*1.31,19.13],[s*1.29,19.71],[s*.99,19.64]]);
}
rear(53.136,"red",[[-.155,18.57],[.155,18.57],[.145,19.39],[-.16,19.39]]);
// Polished lower lip, short tool lines and a warm copper reflection
// in the shadowed well. Preserve the broad surrounding finish panels.
stroke(art,3.212,"satin",.195,[[-5.74,11.54],[-4.96,9.39],[9.89,9.39],[11.02,11.03]]);
stroke(art,3.237,"nickel",.11,[[-4.92,9.27],[-2.13,9.25],[1.13,9.28]]);
stroke(art,3.258,"polished",.15,[[-3.78,12.71],[4.92,12.72]]);
stroke(art,3.268,"bluedGrey",.37,[[-4.29,10.43],[4.88,10.47]]);
stroke(art,3.283,"brushed",.13,[[-4.29,10.67],[4.97,10.69]]);
paint(art,3.26,[[5.98,10.11],[7.21,10.14],[7.51,10.91],[6.01,10.91]],"marker");
paint(art,3.273,[[6.14,10.56],[7.11,10.59],[7.14,10.79],[6.13,10.76]],"nickel");
for(const z of [3.18,3.59,4,4.41])
  stroke(art,3.279,"edgeDark",.16,[[z,10.83],[z+.19,11.74]]);
for(const z of [-3.79,-3.34,-2.89,-2.44,-1.99])
  stroke(art,5.802,"bevel",.16,[[z,10.24],[z+.21,11.59]]);
stroke(art,3.17,"bluedGrey",.32,[[-6.16,13.66],[9.74,13.64],[11.17,13.12]]);
stroke(art,3.182,"paleSteel",.109,[[-6.19,13.94],[-3.66,13.92],[6.02,13.96]]);
stroke(art,3.218,"bluedDark",.14,[[-4.44,6.42],[9.86,6.42],[11.13,6.92]]);
stroke(art,3.28,"paleSteel",.12,[[-2.37,8.43],[9.61,8.42]]);
for(const [z,w] of [[-6.19,.18],[-5.8,.35],[-5.32,.21],[-4.93,.31],[-4.28,.22],[-3.79,.13]])
  paint(art,3.28,[[z,7.71],[z+w,7.71],[z+w,8.19],[z,8.19]],"bluedDark");
pin(art,-5.67,5.18,.43,2.821);
stroke(art,2.807,"bevel",.168,[[-6.82,4.54],[-1.49,4.52],[3.27,4.69]]);
stroke(art,.88,"satin",.127,[[-.21,.87],[5.04,.88],[5.65,1.54]]);
for(let i=0;i<7;i++){
  const z=-8.16+i*.51,y=-9.57+i*1.37;
  stroke(art,2.51,"gripEdge",.195,[[z-.66,y],[z+1.22,y+.06]]);
  stroke(art,2.53,"gripRubber",.33,[[z-.7,y-.27],[z+1.22,y-.21]]);
}
// Low rounded scallops under the fore-end and separate top teeth.
for(let i=0;i<10;i++) {
  const z=13.5+1.33*i;
  stroke(art,3.766,"gripEdge",.28,[[z+.27,5.14],[z+1.43,9.8]]);
  stroke(art,3.787,"polymerEdge",.117,[[z+.08,4.87],[z+.79,4.87]]);
}
for(let i=0;i<11;i++){
  const z=-7.05+i*16.87/11;
  top(art,16.352,"satin",[[z+.14,-2.1],[z+.34,-2.09],[z+.41,2.11],[z+.2,2.11]]);
  top(art,16.373,"bluedGrey",[[z+.61,-2.07],[z+.94,-2.1],[z+.93,2.04],[z+.63,2.08]]);
}
stroke(art,3.805,"gripEdge",.21,[[27.66,4.93],[30.42,3.98],[33.69,6.01]]);
stroke(art,3.812,"polymerEdge",.145,[[31.19,9.47],[33.39,9.24]]);
for(const z of [36.27,48.25]){
  pin(art,z+.74,10.06,.5,1.076);
  cylinder(art,12.66,[[z+.18,1.85],[z+.37,1.85]],"metal","bevel",10);
  cylinder(art,7.19,[[z+.21,2.19],[z+.43,2.19]],"oxide","bevel",10);
}
for(const s of [-1,1])
  top(art,14.157,"satin",[[38.11,s*.25],[47.87,s*.22],[46.66,s*.34],[38.26,s*.41]]);

stroke(art,2.54,"gripRubber",.28,[[-9.21,-10.2],[-6.74,-5.47],[-4.57,.46]]);
stroke(art,2.558,"gripEdge",.14,[[-9.42,-10.02],[-6.96,-5.39],[-4.72,.59]]);
pin(art,-3.43,1.3,.62,2.67);
stroke(art,2.729,"gripRubber",.25,[[-37.36,7.09],[-33.26,7.04],[-28.11,7.31]]);
stroke(art,2.752,"polymerEdge",.12,[[-37.61,7.29],[-34.94,7.37]]);
for(const z of [-35.31,-34.87,-34.42]){
  stroke(art,2.791,"gripEdge",.13,[[z,5.74],[z+.17,6.81]]);
}

export default art;
