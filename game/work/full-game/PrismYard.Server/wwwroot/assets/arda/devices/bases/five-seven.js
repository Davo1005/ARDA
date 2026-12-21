import { face } from "../../../depot/geometry.js";
import { exterior, shape } from "./exterior.js";
import { bevel, mark, pin, steel, stroke, top } from "./service-detail.js";
import { lower, muzzle, serrations, sights } from "./pistol-detail.js";

const art=exterior("five-seven",{
  ...steel, tritium:"#d6f2d6", skinPanel:"#525b63", skinTrim:"#707c84", skinFront:"#293137",
  polymer:"#404347", graphite:"#25292f", gripEdge:"#575d63", gripRubber:"#202326",
  polymerHighlight:"#4e5457", polymerShade:"#282d32", rubber:"#181b1f", slate:"#38424b",
  blued:"#28313a", lightSteel:"#a2aaae", silver:"#c4c9c6", darkSteel:"#1c2329",
  nickel:"#818c93", oxide:"#424b56", signal:"#e25030", worn:"#848e96"
});
art.gripCenter=[0,-.041,-.041];
lower(art,{heel:-8.9,waist:-4.8,bottom:-16,nose:24.65,guard:10.45,lip:"graphite"});
bevel(art,[[-14.2,6.05,12.1,3.3,.66],[-12.8,5.94,12.95,3.66,.84],
  [-5.3,5.94,12.95,3.66,.84],[-3.7,5.94,12.44,3.66,.85],
  [20.23,5.94,12.44,3.66,.84],[22.57,5.94,12.34,3.58,.95],
  [24.54,6.14,12.16,3.33,1.05],[25.3,6.67,11.46,3.02,1.09]]);
serrations(art,3.66,-12.73,6.87,11.98,7,1.13,1.07);
mark(art,3.69,"inset",[[-4.4,7.5],[21.35,7.5],[21.65,8],[-3.4,8]]);
stroke(art,3.72,"bevel",.12,[[-3.7,7.5],[21.31,7.5]]);
bevel(art,[[-2.9,11.5,12.58,2.8,.37],[4.99,11.6,12.58,2.8,.37]],"inset","graphite");
bevel(art,[[-2.56,11.8,12.66,2.46,.25],[4.66,11.82,12.66,2.46,.25]],"slate","nickel");
for (let i=0;i<3;i++) {
  const z=14.3+i*3.5;
  shape(art,[[z,3.9],[z+.39,2.8],[z+2.24,2.8],[z+2.47,3.92]],6.45,"graphite","polymer");
}
shape(art,[[-4.7,3.63],[-2.2,3.55],[.9,5.32],[-.4,5.6],[-4.8,4.62]],7.91,"slate","graphite");
sights(art,-14.2,24.79,12.89,3.23,6.05);
muzzle(art,25.3,9.49,1.79);

// Swept cool-grey cover, flared at the rear. The light-catching ribs
// wrap around its shoulder while leaving the painted cheeks exposed.
for(const side of [-1,1]){
  shape(art,[[-14.47,7.07],[-14.58,10.97],[-13.97,12.19],[-13.32,12.36],
    [-12.63,11.91],[-13.28,10.23],[-13.21,7.22],[-13.65,6.61]],
    .81,"oxide","blued",side*3.38);
  shape(art,[[-13.98,7.63],[-13.96,10.79],[-13.42,11.91],[-12.19,12.19],
    [-12.82,9.19],[-12.77,7.07]],.59,"slate","graphite",side*3.39);
  top(art,12.976,"graphite",[[-10.35,side*2.68],[-5.57,side*2.68],
    [-6.09,side*2.28],[-10.19,side*2.24]]);
  top(art,13.001,"nickel",[[-10.33,side*2.66],[-6.02,side*2.68],
    [-6.41,side*2.56],[-9.81,side*2.52]]);
}
stroke(art,3.811,"worn",.16,[[-14.07,7.49],[-14.19,10.81],[-13.73,11.81]]);
for(let i=0;i<7;i++){
  const z=-12.73+i*1.07;
  stroke(art,3.724,"oxide",.21,[[z+.31,6.97],[z+1.39,11.97]]);
  stroke(art,3.729,"lightSteel",.09,[[z+.56,7.07],[z+1.33,10.97]]);
  mark(art,3.732,"blued",[[z+.12,6.87],[z+.51,6.87],[z+.86,8.24],[z+.24,7.77]]);
  const sideZ=-10.16+i*.72;
  top(art,12.981,"slate",[[sideZ,-2.08],[sideZ+.33,-2.08],[sideZ+.46,2.08],[sideZ,2.08]]);
  top(art,12.992,"bevel",[[sideZ,-2.08],[sideZ+.11,-2.08],[sideZ+.15,2.08],[sideZ,2.08]]);
}
stroke(art,3.735,"darkSteel",.19,[[-12.4,6.86],[-5.28,6.86],[-3.73,6.94],[20.82,6.9]]);
stroke(art,3.747,"lightSteel",.11,[[-11.7,6.7],[-5.86,6.7],[-3.49,6.76],[4.44,6.76]]);
stroke(art,3.751,"nickel",.14,[[-4.3,7.49],[-3.4,8.12],[4.78,8.12]]);
stroke(art,3.739,"slate",.25,[[.64,7.85],[19.85,7.85]]);
stroke(art,3.711,"lightSteel",.1,[[-4.18,11.48],[3.72,11.49],[14.41,11.53]]);
stroke(art,3.719,"slate",.17,[[15.12,11.26],[18.96,11.26],[20.29,10.94]]);
for (const z of [17.81,18.52,19.23,19.94])
  stroke(art,3.695,"slate",.24,[[z,8.5],[z+.41,10.07]]);
stroke(art,3.705,"nickel",.1,[[19.97,8.42],[20.44,10.11]]);
// The shoulders rise towards a shallow black central groove. The cover
// tapers into a rounded moulding just below the front sight.
bevel(art,[[5.23,12.04,12.47,2.08,.14],[6.11,12.24,12.84,1.91,.2],
  [19.8,12.24,12.84,1.69,.2],[21.57,12.04,12.51,1.5,.11]],"oxide","slate");
for(const s of [-1,1]){
  top(art,12.867,"blued",[[6.22,s*.47],[19.78,s*.5],[19.72,s*1.43],[6.3,s*1.58]]);
  top(art,12.889,"bevel",[[6.64,s*1.43],[19.6,s*1.28],[19.31,s*1.42],[6.9,s*1.57]]);
  top(art,12.471,"oxide",[[5.52,s*2.24],[20.91,s*2.14],[20.13,s*2.59],[6.17,s*2.65]]);
  top(art,12.703,"silver",[[-2.38,s*1.86],[4.54,s*1.89],[4.25,s*2.12],[-2.27,s*2.06]]);
  top(art,12.698,"slate",[[-2.42,s*1.69],[4.25,s*1.64],[4.51,s*1.46],[-2.17,s*1.45]]);
}
top(art,12.706,"lightSteel",[[-1.88,-1.32],[4.29,-1.16],[4.44,-.35],[-2.03,-.61]]);
top(art,12.711,"bevel",[[-2.09,.09],[3.57,.08],[4.17,.53],[-2.1,.61]]);
top(art,12.731,"darkSteel",[[-2.39,-2.11],[-2.16,-2.04],[-2.14,2.04],[-2.36,2.11]]);
for(const z of [6.88,7.59,8.3,9.01,9.72])
  top(art,12.904,"bevel",[[z,-.33],[z+.29,-.33],[z+.21,.33],[z,.33]]);
// A scalloped rear plate with a stepped annulus and a small enamel witness.
function rear(z,material,points){
  face(art.mesh,material,points.map(([x,y])=>[x*.008,y*.008,z*.008]));
}
function button(z,x,y,r,material){
  rear(z,material,Array.from({length:16},(_,i)=>[x+r*Math.cos(i*Math.PI/8),y+r*Math.sin(i*Math.PI/8)]));
}
rear(-14.312,"nickel",[[-2.24,7.04],[-1.93,6.78],[1.93,6.78],[2.24,7.04],
  [2.24,10.96],[1.91,11.53],[-1.91,11.53],[-2.24,10.96]]);
rear(-14.327,"polymerShade",[[-2.11,7.17],[-1.89,6.93],[1.89,6.93],[2.11,7.17],
  [2.11,10.87],[1.85,11.48],[-1.85,11.48],[-2.11,10.87]]);
for(let i=0;i<5;i++){
  const y=7.18+i*.42;
  rear(-14.348,"recess",[[-1.91,y],[1.91,y],[1.91,y+.27],[-1.91,y+.27]]);
  rear(-14.366,"bevel",[[-1.81,y+.27],[1.84,y+.27],[1.87,y+.38],[-1.89,y+.38]]);
}
for (const [z,r,m] of [[-14.38,1.35,"blued"],[-14.406,1.19,"worn"],[-14.42,.99,"recess"],
  [-14.441,.77,"slate"],[-14.45,.49,"darkSteel"],[-14.47,.31,"signal"]])
  button(z,0,9.99,r,m);
for(const s of [-1,1]){
  rear(-14.34,"bevel",[[s*2.47,7.81],[s*2.68,7.93],[s*2.68,10.77],[s*2.47,11.14]]);
  rear(-14.6,"gripEdge",[[s*3.13,7.4],[s*3.69,7.76],[s*3.71,10.79],[s*3.16,11.33]]);
  for(let i=0;i<4;i++){
    const y=7.9+i*.81;
    rear(-14.622,"polymerShade",[[s*3.17,y],[s*3.57,y+.15],[s*3.58,y+.54],[s*3.19,y+.37]]);
  }
  button(-13.691,s*1.64,13.94,.59,"nickel");
  button(-13.709,s*1.64,13.94,.48,"seam");
  button(-13.725,s*1.64,13.94,.36,"tritium");
  rear(-13.694,"metal",[[s*.82,13.21],[s*.99,13.37],[s*.99,14.52],[s*.82,14.47]]);
  top(art,14.846,"bevel",[[-12.99,s*.92],[-12.8,s*.92],[-12.76,s*2.31],[-12.99,s*2.31]]);
}
stroke(art,2.612,"metal",.13,[[-13.42,14.41],[-12.95,14.69],[-11.54,14.69]]);
// Lower moulding and a separate stippled palm inset.
shape(art,[[-12.76,5.17],[-10.72,3.6],[-8.38,3.57],[-5.24,5.84],[-12.41,5.84]],
  6.3,"polymer","polymerShade");
stroke(art,3.222,"gripEdge",.14,[[-12.14,5.26],[-10.46,3.92],[-8.53,3.91]]);
stroke(art,4.007,"lightSteel",.11,[[-4.36,4.61],[-.62,5.4],[.21,5.32]]);
for(let i=0;i<4;i++){
  const z=-4.24+i*.64;
  stroke(art,4.016,"blued",.29,[[z,3.83],[z+.19,4.54+i*.11]]);
  stroke(art,4.024,"bevel",.104,[[z+.18,3.89],[z+.37,4.5+i*.11]]);
}
pin(art,3.56,6.74,4.73,.54);
shape(art,[[2.92,4.19],[3.14,4.92],[5.47,5.16],[6.48,4.71],[5.73,4.04],[3.47,3.99]],
  7.21,"graphite","gripEdge");
mark(art,3.67,"signal",[[3.47,4.26],[3.88,4.3],[4.13,4.79],[3.58,4.71]]);
stroke(art,3.553,"gripEdge",.19,[[7.8,4.42],[10.93,4.49],[14.02,4.51],[23.37,4.7]]);
for(let i=0;i<3;i++){
  const z=14.3+i*3.5;
  stroke(art,3.258,"gripEdge",.16,[[z+.38,3.07],[z+2.14,3.07]]);
}
stroke(art,1.342,"gripEdge",.19,[[.32,-3.63],[8.34,-3.64],[9.79,-2.53],[10.18,1.64]]);
stroke(art,1.343,"gripRubber",.27,[[7.94,-3.13],[9.58,-1.49],[9.57,1.76]]);
for(let i=0;i<5;i++){
  const y=-2.12+i*.69;
  stroke(art,1.354,"polymerHighlight",.15,[[9.51,y],[9.78+i*.062,y+.13]]);
}
stroke(art,3.691,"gripEdge",.18,[[-12.38,-13.61],[-8.49,-2.26],[-6.81,.47],
  [-3.45,.47],[-2,-1.74],[-5.44,-13.68],[-12.38,-13.61]]);
stroke(art,3.707,"polymerShade",.24,[[-11.73,-13.15],[-8.11,-2.53],[-6.45,.03],[-3.78,.04]]);
pin(art,3.701,-5.19,-1.14,.91);
for(let i=0;i<10;i++){
  const y=-12.96+i*1.04,z=-8.9+i*.39;
  for(const s of [-1,1]){
    mark(art,3.711,"gripEdge",[[z+s*2.61,y],[z+s*2.96,y+.08],[z+s*3.05,y+.63],[z+s*2.71,y+.39]]);
    stroke(art,3.714,"gripRubber",.18,[[z+s*2.48,y-.1],[z+s*2.96,y-.18]]);
  }
}
bevel(art,[[-13.39,-15.91,-15.32,2.16,.17],[-12.25,-16.25,-15.21,3.68,.26],
  [-5.16,-16.32,-15.29,3.75,.25],[-3.34,-15.78,-15.32,1.94,.17]],"polymerShade","gripRubber");
stroke(art,3.797,"gripEdge",.17,[[-11.93,-15.69],[-5.94,-15.8]]);

// A split stamped recess just above the long crease. The lip is
// intentionally broken up, so the bare metal reads against the bluing.
mark(art,3.695,"slate",[[-4.15,11.26],[-3.62,10.42],[1.02,10.42],[1.31,11.26]]);
stroke(art,3.708,"darkSteel",.16,[[-4.12,11.25],[-3.61,10.43],[.95,10.43]]);
stroke(art,3.732,"bevel",.11,[[-3.47,10.33],[-.33,10.33],[.95,10.33]]);
for(const [z,w] of [[-3.43,.19],[-2.98,.32],[-2.47,.14],[-2.15,.32],[-1.63,.16],[-1.22,.37],[-.66,.22]]){
  mark(art,3.73,"worn",[[z,10.66],[z+w,10.66],[z+w+.08,11.07],[z+.08,11.07]]);
}
stroke(art,3.689,"bevel",.095,[[6.29,8.29],[12.49,8.31],[15.8,8.26]]);
stroke(art,3.694,"slate",.23,[[9.98,10.93],[13.27,10.93],[15.61,10.83]]);
for(const z of [14.54,18.04,21.54]){
  stroke(art,3.294,"gripRubber",.22,[[z+.18,3.37],[z+1.46,3.39]]);
  stroke(art,3.298,"gripEdge",.1,[[z+.41,3.61],[z+1.54,3.62]]);
}
for(const s of [-1,1]){
  rear(-14.645,"nickel",[[s*3.23,10.99],[s*3.59,10.77],[s*3.61,10.88],[s*3.24,11.15]]);
  rear(-14.385,"lightSteel",[[s*1.55,10.77],[s*1.93,10.77],[s*1.81,11.16],[s*1.49,11.16]]);
  top(art,14.852,"slate",[[-12.34,s*1.01],[-11.88,s*1.01],[-11.81,s*2.39],[-12.38,s*2.39]]);
}
// Tiny alternating facets follow the bow and the pebbled palm insert.
for(let i=0;i<7;i++){
  const z=-8.48+i*.44,y=-11.79+i*1.32;
  for(const s of [-1,1]){
    mark(art,3.743,"gripEdge",[[z+s*1.16,y],[z+s*1.43,y+.21],[z+s*1.1,y+.4],[z+s*.96,y+.21]]);
    mark(art,3.735,"gripRubber",[[z+s*.31,y+.55],[z+s*.64,y+.79],[z+s*.28,y+.91],[z+s*.16,y+.78]]);
  }
}
stroke(art,.734,"metal",.169,[[1.27,1.33],[.94,.49],[1.04,-.46],[1.97,-1.51]]);

export default art;
