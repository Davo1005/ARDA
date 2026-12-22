import { face } from "../../../depot/geometry.js";
import { mark, stroke, top } from "./service-detail.js";
import { grip, shape } from "./exterior.js";
import { satin, shell, cylinder, blued, matte, guard, pin, paint, hoop } from "./rifle-detail.js";

const art=satin("mp5-sd",{
  skinPanel:"#424a53", skinTrim:"#69757c", signal:"#ea573a", stamp:"#e2ceb3",
  graphite:"#22272e", oxide:"#2a3036", metal:"#4c555f", brushed:"#90989e",
  rubber:"#191c21", polymer:"#34373b", polymerLip:"#5b5d5f", polymerShade:"#25282d",
  steelLip:"#747e8a", silver:"#abb5b7", flint:"#353e48", blue:"#212832"
});

// Paired flat arms leave the centre of the sliding stock open to the camera.
for(const x of [-2.54,2.54]) {
  shape(art,[[-25.68,8.7],[-24.08,11.13],[-4.5,10.87],[-3.91,10.57],[-3.77,9.2],[-4.15,8.79]],.74,"flint","oxide",x);
}
paint(art,2.95,[[-24,10.51],[-12,10.39],[-12,10.64],[-23.82,10.89]],"metal");
shape(art,[[-27,-1],[-24.38,-1.46],[-23,2.7],[-22.64,8.8],
  [-21.28,10.76],[-22.05,12.22],[-26,12.36],[-26.62,7.13]],5.13,"polymer","rubber");
// The pad is visible almost head on. Roll the sides into the rubber,
// leaving a raised shoulder and heel around the inset traction panel.
function pad(x,y,lip=0){
  return [x*.008,y*.008,(-27.24+(y+1.04)*.0455-lip)*.008];
}
const outline=[[-1.86,-1.36],[1.86,-1.36],[2.5,-1.03],[2.95,-.34],[2.95,11.72],
  [2.57,12.46],[1.94,12.83],[-1.94,12.83],[-2.57,12.46],[-2.95,11.72],[-2.95,-.34],[-2.5,-1.03]];
const rim=outline.map(([x,y])=>pad(x*.89,5.74+(y-5.74)*.96,.11));
const wall=outline.map(([x,y])=>pad(x,y,-.2));
const seat=outline.map(([x,y])=>pad(x*.94,5.74+(y-5.74)*.99,-1.27));
face(art.mesh,"rubber",rim);
face(art.mesh,"seam",[...seat].reverse());
for(let i=0;i<rim.length;i++){
  const j=(i+1)%rim.length;
  face(art.mesh,"polymer",[rim[i],rim[j],wall[j],wall[i]]);
  face(art.mesh,"graphite",[wall[i],wall[j],seat[j],seat[i]]);
}
paint(art,2.62,[[-25.93,1.39],[-24.65,1.47],[-23.65,7.42],[-25.56,6.32]],"seam");
pin(art,-24.42,9.44,.89,2.98);
stroke(art,2.68,"metal",.12,[[-25.49,1.31],[-24.59,1.39],[-23.57,7.38]]);
for(let i=0;i<17;i++){
  const y=-.53+i*.769,w=i===0||i===16?1.96:2.31;
  for(const side of [-1,1]){
    const a=.13*side, b=w*side;
    const bevel=[pad(a,y+.13,.19),pad(b,y+.42,.19),pad(b,y+.55,.12),pad(a,y+.26,.12)];
    face(art.mesh,i%5===0?"metal":"polymerLip",bevel);
    face(art.mesh,"polymer",[pad(a,y-.13,.19),pad(b,y+.16,.19),bevel[1],bevel[0]]);
  }
}

// Rolled upper and pressed side grooves on the lighter lower shell.
shell(art,[[-12,6.14,13.05,2.62],[-10.42,5.48,13.62,2.85],[9.57,5.48,13.62,2.85],
  [12,6.87,13.09,2.7]],"skinPanel","skinTrim","graphite","oxide");
cylinder(art,12.72,[[-11.19,1.55],[-9.41,1.96],[10.49,1.96],[11.65,1.64]],blued);
shape(art,[[-11.75,5.03],[-9.07,3.9],[-5.26,3.89],[-2.85,4.8],[4.81,4.8],
  [5.69,6.82],[-10.18,7.36]],5.1,"polymer","oxide");
paint(art,2.9,[[-3.68,8.57],[4.26,8.57],[5.96,9.43],[5.62,9.76],[-3.68,9.76]],"inset");
paint(art,2.95,[[-3.61,8.77],[-3.4,9.24],[4.58,9.24],[3.61,8.91]],"metal");
paint(art,2.91,[[-2.74,11.21],[-1.79,12.68],[6.29,12.68],[7,11.58],[6.2,11.1]],"recess");
paint(art,2.98,[[-1.11,11.46],[.06,12.33],[5.67,12.33],[6,11.46]],"metal");
paint(art,2.99,[[.1,12.05],[5.48,12.05],[5.42,12.23],[.14,12.24]],"brushed");
for(const [z,y,r] of [[-10.4,7.92,.65],[-4.66,5.74,.9],[7.95,7.14,.64],[9.48,9.3,.46]])
  pin(art,z,y,r,2.94);
shape(art,[[-5,5.1],[-4.52,6.2],[-2.13,5.74],[-1.96,5.06],[-2.16,4.86]],6.16,"oxide","metal");
for(const z of [-3,-2.44,-1.88])
  paint(art,2.99,[[z,6.47],[z+.33,6.47],[z+.46,7.06],[z+.11,7.06]],"signal");
paint(art,2.99,[[-5,6.94],[-4.18,6.94],[-4.18,7.33],[-5,7.33]],"stamp");

grip(art,[[-11.78,-6.25,3.38,2.2],[-10.9,-6.36,3.65,2.44,"rubber"],
  [-8.79,-5.6,3.28,2.23],[-2.8,-3.23,2.91,2.25],[1.82,-2.52,2.97,2.39],[5.36,-2.94,3.83,2.45]]);
guard(art,-.66,5.16,6.28);
const magazineStart=art.mesh.faces.length;
shape(art,[[4.63,6.58],[9.57,6.68],[9.92,2.54],[10.85,-3.55],[13.12,-8.43],
  [16.03,-12.35],[11.69,-15.05],[8.43,-10.19],[5.98,-4.18],[4.81,2.18]],3.77,"graphite","inset");
// Taper the pressed flutes with the curve of the magazine. All highlights
// and the rolled lip travel with this layer through the whole reload.
for(const k of [0,1.89]){
  const arc=[[5.76+k,.84],[6.88+k,-3.95],[9.32+k,-9.08],[12.12+k,-13.11+1.18*k]];
  for(let i=1;i<arc.length;i++){
    const [a,b]=arc[i-1],[c,d]=arc[i];
    for(const [l,r,m] of [[0,.16,"steelLip"],[.16,.71,"oxide"],[.71,.9,"seam"]])
      paint(art,1.94,[[a+l,b],[a+r,b],[c+r,d],[c+l,d]],m);
  }
}
shape(art,[[11.1,-14.55],[11.61,-15.55],[16.6,-12.36],[16,-11.39]],4.24,"rubber","metal");
stroke(art,2.14,"metal",.2,[[11.41,-14.37],[15.87,-11.53]]);
for(let i=0;i<4;i++){
  const z=11.98+.9*i, y=-14.49+.575*i;
  stroke(art,2.16,"flint",.19,[[z,y],[z+.16,y-.28]]);
}
stroke(art,1.98,"flint",.32,[[5.51,.57],[6.48,-4.1],[8.98,-9.29],[11.93,-13.58]]);
for (const face of art.mesh.faces.slice(magazineStart)) face.magazine=true;
shape(art,[[4.25,1.33],[10.47,.97],[10.21,6.23],[4.14,6.04]],4.63,"metal","oxide");
paint(art,2.38,[[5.22,2.12],[9.5,1.89],[9.47,5.13],[5.1,5.13]],"graphite");

// Ribbed polymer grip above a straight, dark cylinder. Its ribs are individual
// bands so their opposite edges catch light in the moving first-person view.
cylinder(art,9.62,[[10.5,4.07],[11.48,4.65],[24.33,4.65],[25.47,4.16]],matte);
const rib=["polymerShade","polymer","polymerLip","polymer","polymerShade",
  "inset","graphite","seam","graphite","inset"];
for(let i=0;i<13;i++){
  const z=11.72+i*.961;
  cylinder(art,9.62,[[z,4.91],[z+.57,4.91]],rib,"seam",10);
}
cylinder(art,14.27,[[10.4,1.04],[11.28,1.35],[22.68,1.35],[24.66,1.11]],blued);
shape(art,[[12.36,14.11],[12.95,15.56],[16,15.88],[15.9,14.36]],5.88,"graphite","oxide");
// Break up the straight reflection across the suppressor with a dark
// collar and a pair of narrow worn edges.
cylinder(art,9.62,[[27.68,3.76],[28.02,3.94],[28.69,3.94],[28.98,3.74]],blued,"oxide",16);
cylinder(art,9.62,[[40.34,3.79],[40.61,3.79]],"oxide","metal",16);
const satinBlue=["oxide","flint","metal","bevel","metal","flint","oxide",
  "blue","graphite","seam","seam","seam","graphite","blue"];
cylinder(art,9.62,[[24.88,3.32],[25.82,3.65],[27,3.65],[27.64,3.72],[41.8,3.72],
  [42.39,3.66],[43,3.47]],satinBlue,"graphite",14);
for(const z of [26.6,41.47])
  cylinder(art,9.62,[[z,3.81],[z+.4,3.81]],"blue","steelLip",14);
cylinder(art,9.62,[[42.9,2.91],[43.14,2.91]],"oxide","skinFront",14);
cylinder(art,9.62,[[43.1,1.56],[43.24,1.56]],"graphite","recess",12);

// Shadowed rear drum and a separate hood above the handguard.
shape(art,[[-10.78,13.48],[-10.26,15.32],[-9.45,15.54],[-7.33,15.54],
  [-6.52,15.21],[-5.2,13.4]],4.42,"oxide","flint");
// A flared rotary sight. Keep the aperture hollow from either end and
// cut a scalloped lower rim that catches the light as the arm moves.
const dial=(y,r,i)=>{
  const angle=i*Math.PI/18;
  return [Math.sin(angle)*r*.008,y*.008,(-8.38+Math.cos(angle)*r)*.008];
};
for(let i=0;i<36;i++){
  const r=i%2?1.99:2.17, t=i%2?2.17:1.99;
  for(const [y0,y1,a,b,c,d,color] of [
    [15.18,15.46,1.88,1.88,r,t,"oxide"],
    [15.46,16.14,r,t,r,t,i%2?"flint":"graphite"],
    [16.14,16.44,r,t,1.84,1.84,"metal"],
    [16.44,16.51,1.84,1.84,1.35,1.35,"oxide"]])
    face(art.mesh,color,[dial(y0,a,i),dial(y0,b,i+1),dial(y1,d,i+1),dial(y1,c,i)]);
}
hoop(art,-8.38,17.28,1.46,.66,2.92);
for(const x of [-1.36,1.36]){
  shape(art,[[-9.52,16.31],[-9.35,17.38],[-8.93,17.95],[-7.79,17.95],
    [-7.4,17.39],[-7.15,16.31]],.32,"oxide","graphite",x);
}
pin(art,-8.36,17.19,.55,1.542);
shape(art,[[23.66,12.64],[24.51,16.24],[25.83,16.24],[26.78,12.54]],3.35,"oxide","graphite");
hoop(art,25.14,17.48,2.2,1.56,1.54);
shape(art,[[24.79,15.89],[25.37,15.89],[25.18,17.57],[24.96,17.57]],.5,"metal","graphite");

// Follow the rubber pad's slight lean. The corners of its steel cap and
// the embossed upper lip are close to the player's eye in the held view.
function rear(z,material,points){
  face(art.mesh,material,points.map(([x,y])=>[x*.008,y*.008,z*.008]));
}
function disk(z,x,y,r,mat){
  rear(z,mat,Array.from({length:10},(_,i)=>
    [x+r*Math.cos(i*Math.PI/5),y+r*Math.sin(i*Math.PI/5)]));
}
for(const y of [1.55,9.79]){
  for(const [r,lip,mat] of [[.68,.22,"graphite"],[.54,.24,"seam"],[.34,.26,"metal"],[.2,.28,"recess"]])
    face(art.mesh,mat,Array.from({length:10},(_,i)=>pad(r*Math.cos(i*Math.PI/5),y+r*Math.sin(i*Math.PI/5),lip)));
}
for(const side of [-1,1]){
  top(art,12.388,"graphite",[[-25.31,side*2.26],[-22.49,side*2.26],
    [-22.82,side*1.26],[-25.16,side*1.14]]);
  top(art,12.404,"metal",[[-25.24,side*2.16],[-22.59,side*2.14],
    [-22.67,side*2],[-25.21,side*2.05]]);
}
top(art,12.813,"metal",[[-26.58,-2.56],[-26.41,-2.56],[-26.41,2.56],[-26.58,2.56]]);
mark(art,2.621,"polymerLip",[[-25.93,1.41],[-25.79,1.63],[-25.4,6.41],[-25.56,6.33]]);
stroke(art,2.64,"polymerShade",.22,[[-25.17,11.31],[-22.46,11.3],[-22.26,10.81]]);
for(const [z,y] of [[-24.42,9.44],[-10.4,7.92],[7.95,7.14]]){
  const x=z<-15?3.07:3.02;
  stroke(art,x,"brushed",.14,[[z-.36,y+.25],[z-.17,y+.41],[z+.17,y+.41]]);
}
stroke(art,2.969,"seam",.4,[[-22.68,9.37],[-8.02,9.39],[-6.54,9.46]]);
stroke(art,2.97,"metal",.18,[[-22.69,9.11],[-12.02,9.19]]);
stroke(art,2.978,"steelLip",.12,[[-22.17,10.88],[-17.2,10.83],[-8.16,10.66]]);
stroke(art,2.979,"brushed",.075,[[-19.77,10.83],[-17.67,10.8]]);
for(let i=0;i<4;i++){
  const z=-21.91+i*.88;
  mark(art,2.981,"blue",[[z,9.91],[z+.54,9.92],[z+.61,10.34],[z+.17,10.38]]);
}
for(const x of [-2.54,2.54]){
  shape(art,[[-13.29,8.63],[-13.34,11.29],[-12.56,11.69],[-10.23,11.16],
    [-10.11,8.38],[-12.69,8.29]],1.12,"oxide","metal",x);
}
stroke(art,3.138,"flint",.72,[[-12.82,9.88],[-10.38,9.83]]);
stroke(art,3.14,"steelLip",.13,[[-12.79,10.32],[-10.37,10.31]]);
pin(art,-11.82,9.64,.56,3.151);

// A recessed rear plate with a silver-edged inset between the two rails.
rear(-12.018,"graphite",[[-1.91,7.49],[-1.61,7.09],[1.61,7.09],[1.91,7.49],
  [1.91,11.42],[1.49,12.08],[-1.49,12.08],[-1.91,11.42]]);
for(const [z,r,mat] of [[-12.03,1.62,"steelLip"],[-12.05,1.47,"recess"],
  [-12.07,1.25,"flint"],[-12.09,.71,"graphite"],[-12.11,.55,"brushed"]])
  disk(z,0,10.12,r,mat);
rear(-12.13,"blue",[[-.44,10.03],[-.42,9.86],[.44,10.17],[.45,10.33]]);
for(const y of [7.57,7.98])
  rear(-12.05,"metal",[[-1.47,y],[1.47,y],[1.47,y+.18],[-1.47,y+.18]]);
// Thin annular lip with a pale index line at the base.
for(let i=0;i<12;i++){
  const arc=(r,n)=>[r*Math.cos(n*Math.PI/6),17.28+r*Math.sin(n*Math.PI/6)];
  rear(-9.847,i<6?"steelLip":"blue",[arc(1.46,i),arc(1.46,i+1),arc(1.31,i+1),arc(1.31,i)]);
  rear(-9.85,i<6?"recess":"brushed",[arc(.79,i),arc(.79,i+1),arc(.66,i+1),arc(.66,i)]);
}
rear(-10.6,"stamp",[[-.105,15.56],[.105,15.56],[.105,16.21],[-.105,16.21]]);
for(const x of [-1.56,1.56]){
  cylinder(art,14.29,[[-10.87,.58],[-10.29,.58]],"oxide","steelLip",8,x);
  disk(-10.91,x,14.29,.34,"seam");
}
stroke(art,2.239,"metal",.16,[[-10.19,15.16],[-9.39,15.38],[-7.29,15.38],[-6.52,15.06]]);
pin(art,-8.48,14.48,.72,2.251);
for(const z of [-10.09,-9.72,-7.45,-7.08])
  stroke(art,2.255,"seam",.14,[[z,13.83],[z+.09,14.61]]);
// Polished corners of the stamping and a series of very fine wear marks.
stroke(art,2.93,"steelLip",.14,[[-3.66,8.38],[4.33,8.41],[6.16,9.31]]);
stroke(art,2.963,"blue",.29,[[-3.68,9.91],[4.99,9.93]]);
stroke(art,2.992,"brushed",.12,[[-1.97,10.91],[6.18,10.94],[7.15,11.49]]);
stroke(art,2.999,"seam",.24,[[-.62,11.66],[5.68,11.66]]);
stroke(art,2.931,"flint",.34,[[-9.49,7.18],[1.91,7.31],[6.18,7.82]]);
stroke(art,2.932,"steelLip",.12,[[-9.38,6.92],[-5.47,7],[2.02,7.14]]);
for (const z of [-3.69,-3.31,-2.93,-2.55])
  stroke(art,3.101,"steelLip",.119,[[z,5.24],[z+.06,5.68]]);
for(const z of [-4.09,-1.95,.49,4.64,6.91])
  top(art,14.614,"metal",[[z,-.48],[z+.15,-.48],[z+.19,.49],[z,.49]]);
for(const side of [-1,1]){
  top(art,14.598,"steelLip",[[-5.04,side*.39],[9.71,side*.43],[8.97,side*.59],[-4.51,side*.55]]);
  top(art,13.645,"blue",[[-4.89,side*1.98],[9.39,side*1.99],[9.45,side*1.75],[-4.21,side*1.73]]);
}
for(let i=0;i<13;i++){
  const z=11.72+i*.961;
  top(art,14.313,"polymerShade",[[z+.15,-1.4],[z+.32,-1.42],[z+.37,1.44],[z+.13,1.43]]);
}
for(const z of [27.57,40.92])
  cylinder(art,9.62,[[z,3.762],[z+.17,3.762]],"flint","steelLip",14);
top(art,13.31,"steelLip",[[28.04,-.57],[40.39,-.59],[39.77,-.38],[29.71,-.42]]);
top(art,13.32,"metal",[[29.01,.24],[39.31,.33],[40.29,.57],[29.11,.47]]);
stroke(art,2.968,"steelLip",.14,[[12.95,15.43],[15.92,15.7]]);
for(let i=0;i<4;i++){
  const z=13.01+i*.67;
  stroke(art,2.959,"metal",.19,[[z,14.53],[z+.16,15.24]]);
}
stroke(art,2.358,"brushed",.12,[[4.74,1.83],[9.71,1.56]]);
const magazineEdges=art.mesh.faces.length;
stroke(art,1.97,"steelLip",.127,[[5.61,.78],[6.86,-4.01],[9.15,-9.38],[12.07,-13.68]]);
stroke(art,1.97,"oxide",.24,[[9.11,.18],[9.84,-3.69],[12.21,-8.4],[14.94,-11.96]]);
for (const face of art.mesh.faces.slice(magazineEdges)) face.magazine=true;
for(let i=0;i<7;i++){
  const y=-9.66+i*1.15,z=-6.57+i*.43;
  stroke(art,2.32,"polymerLip",.16,[[z-.73,y],[z+.94,y+.01]]);
}

// A semicircular collar, a worn locking tab and raised rails catch
// the grazing light seen down the stock in the player's view.
cylinder(art,12.72,[[-5.54,2.06],[-5.25,2.06]],blued,"oxide",10);
cylinder(art,12.72,[[8.41,2.05],[8.71,2.05]],blued,"oxide",10);
for(const x of [-2.54,2.54]){
  shape(art,[[-25.21,11.93],[-24.96,12.41],[-24.49,12.64],[-22.59,12.64],
    [-22.13,12.04],[-22.79,11.84]],.64,"flint","oxide",x*.77);
  top(art,12.666,"steelLip",[[-24.41,x*.77-.23],[-24.27,x*.77-.23],
    [-24.27,x*.77+.23],[-24.41,x*.77+.23]]);
}
stroke(art,2.991,"brushed",.09,[[-10.31,12.56],[-8.44,12.52],[-5.28,12.51]]);
stroke(art,2.983,"steelLip",.11,[[1.58,12.74],[5.62,12.74],[6.19,12.73]]);
stroke(art,3.001,"metal",.12,[[-10.29,9.01],[-8.61,9.03]]);
for(const z of [-25.31,-24.71,-24.11,-23.51])
  top(art,12.397,"metal",[[z,-1.2],[z+.27,-1.21],[z+.37,1.23],[z+.14,1.23]]);
for(let i=0;i<7;i++){
  const y=-9.66+i*1.15,z=-6.57+i*.43;
  stroke(art,2.324,"polymerShade",.29,[[z-.72,y-.22],[z+1.07,y-.19]]);
}
stroke(art,2.277,"flint",.19,[[-7.01,-10.54],[-4.32,-3.48],[-3.57,-.42]]);
stroke(art,2.285,"polymerShade",.36,[[-4.97,-10.43],[-2.21,-3.19],[-1.76,-.51]]);
pin(art,-2.98,.47,.47,2.441);

// Raised folded edge under the port and broken reflections on the guide.
stroke(art,3.015,"flint",.35,[[-2.66,10.72],[6.44,10.75],[7.22,11.39]]);
stroke(art,3.033,"steelLip",.09,[[-1.79,10.82],[5.68,10.83]]);
for(const [z,len] of [[-20.42,1.96],[-17.95,.73],[-16.59,2.87]])
  stroke(art,2.984,"metal",.11,[[z,9.62],[z+len,9.66]]);
export default art;
