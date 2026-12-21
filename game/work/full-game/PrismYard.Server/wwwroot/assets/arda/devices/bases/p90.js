import { face } from "../../../depot/geometry.js";
import { stroke, top, heel } from "./service-detail.js";
import { shape } from "./exterior.js";
import { satin, shell, cylinder, blued, paint, pin, rail, hoop } from "./rifle-detail.js";

const art=satin("p90",{
  skinPanel:"#444a4b", skinTrim:"#626869", skinFront:"#404748",
  shell:"#313738", smoked:"#3f3429", amber:"#95744d", light:"#a7855e",
  tint:"#68503a", highlight:"#b89769", bronze:"#785337", umber:"#4c3b2b",
  resin:"#655643", resinLip:"#998368", gold:"#d5af75", ink:"#181f21",
  graphite:"#202527", polymer:"#34393a", polymerEdge:"#575d5d", polymerShade:"#1d2326",
  rubberLip:"#464b4c", steelBlue:"#485158", slate:"#363e43", brushed:"#868f92",
  nickel:"#a0a5a3", optic:"#1b292e", lens:"#345662", dot:"#fc9049", glint:"#9ad9d7"
});
art.gripCenter=[0,0,-.035];

// Swept lower web and broad rear pad, with two open, asymmetric hand spaces.
shell(art,[[-30,-4.91,11.24,3.54],[-29.42,-5.43,11.98,3.96],[-28,-5.6,12.09,4.1]],
  "rubber","oxide","inset","inset");
for(let y=-4;y<11;y+=1.28)
  paint(art,4.02,[[-29.55,y],[-28.42,y+.06],[-28.42,y+.42],[-29.55,y+.32]],"graphite");
shell(art,[[-28.3,-5.33,12.03,3.9],[-26,-5.79,12.36,4.31],[-22.26,-5.5,12.31,4.39],
  [-18.66,-2.57,11.76,4.01],[-17.06,1.47,11.2,3.86],[-14.66,4.95,11.25,3.74]],
  "shell","graphite","polymer","inset");
shape(art,[[-24.71,-5.39],[-17.61,-6.82],[8.47,-6.86],[12.61,-6.11],
  [15.81,-4.05],[16.82,-2.51],[12.3,-2.02],[8.8,-3.26],[5.48,-3.93],
  [-13.92,-4.02],[-16.08,-3.74],[-18.1,-2.29],[-19.17,.22],[-23.16,-2.18]],
  6.26,"polymer","inset");
paint(art,3.19,[[-15.8,-5.26],[6.64,-5.38],[9.71,-4.96],[8.74,-5.68],[-11.85,-5.81]],"inset");
shape(art,[[-11.86,-4.53],[-3.63,-4.22],[-2.2,-2.13],[1.11,3.84],
  [3.25,5.37],[-6.41,5.95],[-7.39,3.75],[-8.36,.83],[-10.24,-2.57]],
  5.67,"rubber","oxide");
paint(art,2.91,[[-9.38,-2.91],[-5.09,-3.26],[-1.63,3.03],[-5.78,3.22]],"polymer");
for(let i=0;i<5;i++){
  const z=-8.62+.66*i,y=-2.46+1.09*i;
  paint(art,2.96,[[z,y],[z+3.33,y-.08],[z+3.58,y+.31],[z+.19,y+.42]],"graphite");
}
shape(art,[[.24,4.77],[1.47,4.63],[1.23,2.48],[1.5,.89],[2.43,-.24],[2.42,-.83],
  [.92,-.52],[-.06,.51],[-.74,1.85]],1.21,"metal","oxide");
shape(art,[[7.12,5.21],[9.34,2.52],[10.17,.26],[9.86,-1.64],[8.77,-3.16],
  [10.21,-4.77],[14.56,-4.28],[17.74,-1.94],[19.36,1.13],[20.31,4.35],
  [22.56,5.18],[22.48,8.11],[17.01,7.74]],6.87,"polymer","inset");
paint(art,3.51,[[10.34,-2.96],[13.34,-3.39],[16.91,-1.26],[18.71,2.52],[13.08,2.07]],"rubber");
paint(art,3.56,[[12.49,-2.79],[14.7,-2.07],[17.57,.91],[16.13,-1.45]],"metal");
pin(art,12.42,.63,.81,3.56);
pin(art,-24.15,2.32,1.05,4.41);

// Carry the artwork across a broad uninterrupted strip below the feed window.
shell(art,[[-19.14,3.53,11.65,3.57],[-12.07,4.14,11.81,3.95],
  [12.46,4.18,11.91,3.95],[19.56,3.71,11.57,3.68],[23.32,5.4,10.98,3.22]]);
paint(art,4.01,[[-11.8,10.11],[12.12,10.16],[12.16,10.52],[-11.7,10.48]],"inset");
paint(art,4.04,[[-11.58,10.55],[12.25,10.59],[12.21,10.81],[-11.28,10.76]],"bevel");
pin(art,-11.27,6.02,.63,4.02);
pin(art,10.49,7.47,.71,4.04);
shape(art,[[18.41,4.57],[20.41,1.75],[22.95,-2.75],[23.8,-2.49],[23.74,4.62],
  [25.73,7.73],[25.73,10.41],[23.15,10.82],[21.53,6.47]],5.98,"shell","inset");
for(let i=0;i<4;i++){
  const z=16.34+i*1.24;
  paint(art,3.91,[[z,6.57],[z+.63,6.57],[z+.81,7.91],[z+.15,7.91]],"inset");
}
cylinder(art,9.27,[[23.88,1.89],[26.46,1.89],[26.6,1.61],[28.12,1.61],[28.51,1.86],[30.9,1.86]],blued);
cylinder(art,9.27,[[30.72,1.49],[31,1.49]],"metal","recess");

// Smoke-tinted top magazine. A sparse brass rhythm is visible through the
// darker flank and the player's elevated view of the spine.
shell(art,[[-24.12,11.77,13.46,2.86],[-22.53,11.48,14.94,3.26],[8.91,11.5,14.94,3.26],
  [11.83,11.57,14.03,3.17]],"smoked","tint","smoked","inset");
for(let i=0;i<21;i++){
  const z=-21.84+i*1.42, shade=i%4===0?"light":"amber";
  paint(art,3.28,[[z,12.41],[z+.9,12.41],[z+1.14,13.75],[z+.19,13.75]],shade);
  paint(art,3.31,[[z+.12,13.14],[z+.71,13.1],[z+.85,13.56],[z+.24,13.58]],"highlight");
  // Overlapping translucent-looking layers, with the thin bright edge
  // turning over the shoulder of each form in the smoked top window.
  top(art,14.963,"umber",[[z,-2.14],[z+1.16,-2.14],[z+1.2,1.64],[z+.21,1.95]]);
  top(art,14.98,shade,[[z+.18,-1.97],[z+1.02,-1.97],[z+1.07,1.37],[z+.78,1.88],
    [z+.39,1.84],[z+.16,1.32]]);
  top(art,14.998,"bronze",[[z+.18,1.16],[z+1.05,1.17],[z+.74,1.97],[z+.43,1.92]]);
  top(art,15.012,"highlight",[[z+.33,-1.67],[z+.56,-1.69],[z+.68,1.14],[z+.44,1.09]]);
  top(art,15.026,"gold",[[z+.13,-1.98],[z+1.08,-1.99],[z+1.15,-1.78],[z+.13,-1.79]]);
  top(art,15.031,"tint",[[z+.16,-1.79],[z+1.12,-1.78],[z+1.08,-1.58],[z+.17,-1.56]]);
  paint(art,3.328,[[z+.14,12.36],[z+.91,12.36],[z+.97,12.57],[z+.19,12.55]],"bronze");
}
for (const z of [-23.22,-16.1,-6.02,3.93,8.88])
  shell(art,[[z,11.72,15.08,3.42],[z+.64,11.72,15.08,3.42]],"oxide","metal","graphite","inset");
cylinder(art,12.47,[[-25.86,1.14],[-23.27,1.14]],blued);

// Elevated optical bridge leaves a visible channel under its hood.
for(const x of [-3.32,3.32]){
  shape(art,[[3.72,10.13],[4.97,14.94],[8.27,17.66],[18.68,17.66],[20.03,11.19],
    [17.18,10.94],[16.46,15.76],[9.11,15.76],[8.13,12.94],[8.12,10.37]],1.05,"graphite","oxide",x);
  shape(art,[[11.61,10.31],[12.79,10.77],[13.37,13.03],[12.19,13.25]],3.02,"graphite","inset",x);
}
rail(art,4.54,19.46,17.12,6.43,10);
shell(art,[[5.41,17.92,20.24,2.67],[6.38,17.92,21.75,2.74],[13.43,17.92,21.75,2.74],
  [14.64,17.92,21.37,2.64],[16.67,17.89,20.34,2.34]],"inset","metal","graphite","oxide");
hoop(art,6.08,20.13,2.14,1.64,1.67);
cylinder(art,20.13,[[5.13,1.65],[5.9,1.65]],"oxide","lens");
paint(art,2.82,[[7.54,19.32],[13.55,19.32],[13.69,20.56],[7.56,20.56]],"recess");
pin(art,10.63,19.93,1.07,2.85);


// Broad moulded heel with an inset shoulder pad and scalloped flank.
// The upper latch and narrow centre seam are closest to the camera.
heel(art,-30.036,-4.1,10.2,2.27);
shell(art,[[-28.19,11.73,12.14,2.32],[-27.39,11.61,12.72,2.59],
  [-25.97,11.75,12.81,2.52],[-24.19,11.86,12.21,2.02]],
  "polymerShade","rubberLip","polymer","inset");
for(const s of [-1,1]){
  top(art,12.83,"polymerShade",[[-27.21,s*.84],[-26.04,s*.82],[-26.08,s*1.61],[-27.3,s*1.64]]);
  top(art,12.842,"polymerEdge",[[-27.26,s*1.46],[-26.09,s*1.41],[-26.14,s*1.57],[-27.23,s*1.62]]);
  top(art,15.06,"resin",[[-22.29,s*2.21],[8.65,s*2.21],[8.51,s*2.39],[-22.19,s*2.4]]);
  top(art,15.067,"resinLip",[[-21.76,s*2.06],[7.78,s*2.06],[7.32,s*2.16],[-21.68,s*2.18]]);
  top(art,15.075,"highlight",[[-16.02,s*1.57],[-6.19,s*1.41],[-7.47,s*1.54],[-14.62,s*1.68]]);
}
for(const z of [-27.11,-26.79,-26.47,-26.15])
  top(art,12.836,"inset",[[z,-.7],[z+.12,-.7],[z+.09,.7],[z,.7]]);
paint(art,4.424,[[-25.78,5.42],[-24.12,4.35],[-22.54,4.49],[-22.32,9.29],[-25.68,9.29]],"polymerShade");
paint(art,4.445,[[-25.49,5.62],[-24.05,4.7],[-22.89,4.76],[-22.67,8.97],[-25.52,8.97]],"polymer");
stroke(art,4.461,"rubberLip",.19,[[-25.78,5.32],[-24.18,4.14],[-22.52,4.27]]);
for(let i=0;i<5;i++){
  const y=5.6+i*.68;
  stroke(art,4.473,"graphite",.28,[[-25.16,y],[-23.26,y+.24]]);
}
stroke(art,4.428,"rubberLip",.18,[[-25.94,10.59],[-23.01,10.57],[-22.21,10.12]]);
pin(art,-24.18,9.96,.47,4.471);
stroke(art,3.197,"polymerShade",.22,[[-17.44,-5.85],[-11.6,-6.16],[7.24,-6.19],[11.57,-5.61]]);
stroke(art,3.203,"rubberLip",.13,[[-17.13,-5.06],[-13.63,-4.52],[6.48,-4.56]]);
stroke(art,2.988,"polymerEdge",.124,[[-9.61,-3.13],[-5.89,3.54],[-1.39,3.36]]);
for(let i=0;i<5;i++){
  const z=-8.62+.66*i,y=-2.46+1.09*i;
  stroke(art,2.987,"rubberLip",.117,[[z+.27,y+.42],[z+3.41,y+.32]]);
}
stroke(art,3.606,"rubberLip",.18,[[10.61,-3.16],[13.51,-3.64],[17.19,-1.28],[18.99,2.51]]);
stroke(art,3.611,"polymerShade",.24,[[13.47,2.62],[18.04,3.25]]);
pin(art,16.39,1.21,.56,3.61);
// Front and rear lips separate the tinted cap from the metal shim.
stroke(art,3.353,"resinLip",.135,[[-22.07,14.11],[-8.96,14.08],[3.91,14.11]]);
stroke(art,3.349,"umber",.23,[[-22.01,12.26],[-8.66,12.26],[3.96,12.23]]);
for(const z of [-23.22,-16.1,-6.02,3.93,8.88]){
  top(art,15.111,"slate",[[z+.09,-2.47],[z+.52,-2.48],[z+.53,2.47],[z+.08,2.46]]);
  top(art,15.133,"bevel",[[z+.09,-2.46],[z+.19,-2.44],[z+.21,2.46],[z+.07,2.46]]);
  stroke(art,3.449,"metal",.11,[[z+.16,12.51],[z+.16,14.32]]);
}
stroke(art,4.071,"inset",.24,[[-10.16,6.44],[-9.14,5.81],[10.24,5.89],[11.75,6.75]]);
stroke(art,4.081,"polymerEdge",.108,[[-9.56,5.75],[-9.1,5.58],[9.72,5.61]]);
stroke(art,4.054,"metal",.106,[[-10.93,9.83],[-6.59,9.84],[-2.84,9.87]]);
for(const [z,w] of [[-9.29,.18],[-8.88,.41],[-8.26,.16],[-7.85,.29],[-7.41,.32],[-6.92,.15],[-6.48,.41]])
  paint(art,4.063,[[z,8.39],[z+w,8.39],[z+w,8.93],[z,8.93]],"bevel");
for(const z of [27.03,28.82])
  cylinder(art,9.27,[[z,1.92],[z+.31,1.92]],"slate","metal",10);
// Step the rim of the hood around the blue-green glass. The off-centre
// glint is reflected light, independent of the actual aiming reticle.
function rear(z,material,points){
  face(art.mesh,material,points.map(([x,y])=>[x*.008,y*.008,z*.008]));
}
const arc=(r,i)=>[r*Math.cos(i*Math.PI/8),20.13+r*Math.sin(i*Math.PI/8)];
for(let i=0;i<16;i++){
  for(const [z,outer,inner,mat] of [[5.119,1.71,1.51,i<8?"brushed":"oxide"],
    [5.103,1.51,1.34,i<8?"inset":"bevel"],[5.097,1.34,1.24,"ink"]]){
    rear(z,mat,[arc(outer,i),arc(inner,i),arc(inner,i+1),arc(outer,i+1)]);
  }
  if(i<5)rear(5.09,"glint",[arc(1.08,i),arc(.94,i),arc(.94,i+1),arc(1.08,i+1)]);
}
for(const [z,r,m] of [[-25.88,.93,"metal"],[-25.91,.77,"ink"],[-25.93,.54,"bevel"]])
  rear(z,m,Array.from({length:10},(_,i)=>[r*Math.cos(i*Math.PI/5),12.47+r*Math.sin(i*Math.PI/5)]));
rear(-25.95,"seam",[[-.44,12.44],[.39,12.19],[.46,12.42],[-.39,12.68]]);
rear(5.074,"dot",[[-.12,20.13],[0,20.25],[.12,20.13],[0,20.01]]);
for(const s of [-1,1]){
  top(art,21.783,"metal",[[6.49,s*1.52],[13.28,s*1.56],[12.41,s*1.73],[7.28,s*1.76]]);
  rear(5.395,"steelBlue",[[s*1.89,18.43],[s*2.28,18.43],[s*2.28,19.41],[s*1.89,19.84]]);
}
for(let i=0;i<10;i++){
  const z=4.54+i*1.492;
  top(art,18.199,"metal",[[z+.25,-3.13],[z+.36,-3.12],[z+.41,3.13],[z+.28,3.09]]);
}
stroke(art,2.875,"steelBlue",.17,[[6.79,21.03],[13.26,21.04],[14.73,20.57]]);
stroke(art,2.893,"oxide",.24,[[7.41,19.03],[13.48,19.05]]);
stroke(art,3.901,"metal",.17,[[4.28,11.74],[5.22,14.93],[8.49,17.39],[18.21,17.39]]);
stroke(art,3.898,"inset",.32,[[5.42,12.19],[6.13,14.21],[8.71,16.43]]);
pin(art,6.65,12.74,.67,3.917);
pin(art,18.27,13.14,.57,3.917);

// Shallow hand-scallops echo the silhouette of the forward web.
stroke(art,3.589,"polymerEdge",.14,[[9.77,3.97],[11.28,2.94],[15.75,3.43],[18.8,4.17]]);
stroke(art,3.61,"polymerShade",.24,[[10.76,3.78],[11.54,3.29],[15.5,3.77]]);
for(let i=0;i<4;i++){
  const z=16.34+i*1.24;
  stroke(art,3.934,"polymerEdge",.11,[[z,6.42],[z+.73,6.43],[z+.93,7.83]]);
}
for(let i=0;i<4;i++){
  const z=8.18+i*1.24;
  top(art,21.797,"inset",[[z,-1.23],[z+.42,-1.24],[z+.36,1.22],[z,1.19]]);
}
stroke(art,4.465,"polymerShade",.25,[[-25.91,3.16],[-25.62,3.83],[-22.76,3.93]]);
stroke(art,4.476,"polymerEdge",.17,[[-25.83,1.41],[-24.93,.66],[-22.64,.72]]);
for(const z of [-21.69,-21.26,-20.83]){
  stroke(art,4.423,"rubberLip",.16,[[z,6.68],[z+.37,8.46]]);
}
pin(art,-14.71,8.08,.41,3.982);
stroke(art,3.991,"polymerEdge",.126,[[-15.32,9.34],[-13.33,9.45],[-12.69,9.18]]);
stroke(art,4.023,"polymerShade",.19,[[-15.61,6.91],[-13.67,6.83],[-13.01,7.13]]);

export default art;
