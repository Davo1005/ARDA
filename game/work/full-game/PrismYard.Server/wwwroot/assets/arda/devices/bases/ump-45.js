import { face } from "../../../depot/geometry.js";
import { exterior, grip, shape } from "./exterior.js";
import { aperture, bevel, fingerLoop, heel, mark, pin, rail, sleeve, steel, stroke, top } from "./service-detail.js";

const art=exterior("ump-45",{
  ...steel, polymer:"#2d3235", graphite:"#1c2125", inset:"#363d42",
  skinPanel:"#464f54", skinFront:"#2c3439", skinTrim:"#586369",
  polymerShade:"#1e2327", polymerHighlight:"#535c60", indicator:"#df6441",
  pad:"#34393d", padEdge:"#666f72", padInset:"#23282c", nickel:"#9ea7a8",
  blued:"#303941", oxide:"#47515a", darkSteel:"#24292d", steelLip:"#6e797f",
  gripRubber:"#282d30", rubberLip:"#515558", lens:"#284859", light:"#ff6333", indexPaint:"#ebcaa4"
});

// Broad, slightly raked folding frame. The heavy cheek rest arcs into
// the shoulder with a deep negative triangle above the bottom brace.
bevel(art,[[-32.11,-1.23,10.28,1.91,.59],[-31.77,-1.62,10.93,2.18,.54],
  [-30.37,-1.56,10.97,2.36,.62]],"rubber","graphite");
heel(art,-32.15,-.86,10.01,1.17);
shape(art,[[-30.74,-1.47],[-29.02,-1.33],[-27.77,.5],[-27.52,4.21],
  [-26.38,8.94],[-27.36,10.75],[-30.85,10.76]],4.54,"polymer","inset");
bevel(art,[[-30.88,7.48,10.88,2.29,.48],[-28.63,7.8,11.19,2.47,.59],
  [-15.44,7.81,11.29,2.48,.63],[-12.51,6.6,11.27,2.52,.49]],"polymer","graphite");
shape(art,[[-30.04,-1.52],[-27.42,-1.26],[-16.16,3.44],[-11.82,5.47],[-12.55,8.12],
  [-15.62,7.92],[-26.11,2.53],[-28.16,1.51]],3.8,"polymer","inset");
stroke(art,1.93,"polymerHighlight",.19,[[-27.74,-.34],[-15.2,5.37]]);
stroke(art,2.51,"metal",.13,[[-28.48,8.58],[-16.8,8.6],[-14.51,8.39]]);
mark(art,2.33,"seam",[[-29.97,3.21],[-28.86,3.4],[-28.17,7.11],[-29.84,7.34]]);
pin(art,2.36,-29.57,.77,.51);
for (const y of [4.07,6.7,9.32]) {
  bevel(art,[[-13.74,y,y+2.37,2.79,.51],[-11.46,y,y+2.37,2.76,.54]],
    y===6.7?"oxide":"inset","graphite");
}
top(art,11.74,"bevel",[[-13.2,-.31],[-12.54,-.68],[-11.97,-.28],
  [-11.99,.32],[-12.57,.68],[-13.21,.31]]);

// Rounded graphite grip shell under a nearly flat upper. The selector,
// latch recesses and witness marks stand clear of the printed side.
bevel(art,[[-11.86,4.18,11.41,2.91,.6],[-10.69,3.55,12.68,3.11,.66],
  [-8.67,3.34,13.08,3.19,.71],[11.28,3.29,13.08,3.19,.71],
  [21.84,4.37,12.93,3,.69],[23.38,4.86,11.81,2.74,.62]]);
bevel(art,[[-11.19,3.51,6.57,2.92,.48],[-9.05,2.89,6.52,3.29,.48],
  [-5.84,2.61,6.58,3.3,.49],[5.83,2.79,6.59,3.3,.52],
  [12.07,2.99,6.53,3.28,.48]],"polymer","inset");
stroke(art,3.39,"seam",.25,[[-9.14,6.72],[11.66,6.73]]);
stroke(art,3.25,"metal",.14,[[-10.12,11.84],[-8.04,12.12],[15.24,12.09]]);
mark(art,3.24,"polymerShade",[[.33,8.35],[.91,10.48],[9.95,10.44],[10.46,8.62],[9.79,8.21]]);
mark(art,3.27,"metal",[[1.04,8.74],[1.31,10.11],[8.27,10.11],[8.82,8.7]]);
stroke(art,3.29,"brushed",.15,[[1.53,9.88],[8.17,9.88]]);
stroke(art,3.32,"graphite",.23,[[1.88,8.72],[8.39,8.72]]);
for (const [z,y,r] of [[-10.16,7.47,.46],[-7.69,4.57,.49],[-3.5,5.22,.73],
  [2.22,4.93,.41],[10.61,5.28,.43],[21.41,6.22,.41]]) pin(art,3.4,z,y,r);
for (const side of [-1,1]) {
  shape(art,[[-3.54,4.79],[-3.66,5.54],[-6.29,6.24],[-6.59,5.31]],
    .37,"graphite","metal",3.42*side);
}
for (const z of [-3.28,-2.76,-2.24]) stroke(art,3.4,"indicator",.23,[[z,6.08],[z+.22,6.39]]);
stroke(art,3.4,"worn",.16,[[-5.6,4.42],[-5.12,4.48]]);
grip(art,[[-9.73,-5.04,2.56,2.18],[-9.27,-5.12,2.72,2.27,"inset"],
  [-8.64,-4.81,2.56,2.19],[-4.42,-3.27,2.49,2.21],[-.81,-2.66,2.36,2.21],
  [1.23,-2.92,2.67,2.28],[3.64,-3.74,3.58,2.22]]);
for (let i=0;i<8;i++) {
  const z=-6.43+Math.min(i,5)*.38, y=-8.46+i*1.08;
  stroke(art,2.21,"polymerHighlight",.17,[[z,y],[z+2.95,y+.18]]);
}
fingerLoop(art);
const magazineStart=art.mesh.faces.length;
shape(art,[[6.35,2.45],[12.07,2.69],[13.42,-14.84],[7.73,-15.21]],
  4.19,"polymer","inset");
for (const z of [6.95,10.99]) {
  stroke(art,2.12,"seam",.36,[[z,.31],[z+1.22,-14.48]]);
  stroke(art,2.14,"polymerHighlight",.16,[[z+.29,.31],[z+1.51,-14.48]]);
}
for (let i=0;i<5;i++) {
  const y=-2.77-2.37*i,z=9.58+.2*i;
  mark(art,2.16,"seam",[[z-.26,y+.33],[z+.34,y+.33],[z+.48,y-.33],[z-.13,y-.33]]);
}
shape(art,[[7.41,-14.61],[13.68,-14.19],[13.74,-15.69],[7.51,-16.13]],4.76,"inset","graphite");
// The straight box magazine has a narrow raised spine and a stepped
// baseplate. Keep the pressed ridges on the moving mesh.
for(const z of [7.13,11.39]){
  shape(art,[[z,.12],[z+.32,.12],[z+1.47,-13.81],[z+1.14,-13.84]],4.41,"polymerShade","blued");
  stroke(art,2.224,"padEdge",.093,[[z+.09,-.69],[z+1.18,-13.46]]);
}
for(let i=0;i<5;i++){
  const y=-2.77-2.37*i,z=9.58+.2*i;
  mark(art,2.195,"darkSteel",[[z-.21,y+.22],[z+.29,y+.22],[z+.36,y-.23],[z-.14,y-.23]]);
  stroke(art,2.205,"oxide",.12,[[z-.21,y+.27],[z+.26,y+.27]]);
}
shape(art,[[7.21,-14.58],[13.8,-14.12],[13.74,-14.73],[7.24,-15.13]],4.95,"graphite","metal");
stroke(art,2.49,"steelLip",.11,[[7.37,-14.71],[13.39,-14.31]]);
for(let i=0;i<6;i++){
  const z=8.11+i*.91, y=-15.89+i*.065;
  stroke(art,2.42,"padEdge",.19,[[z,y],[z+.13,y+.42]]);
}
for (const face of art.mesh.faces.slice(magazineStart)) face.magazine=true;
shape(art,[[5.21,4.34],[13.18,4.19],[12.69,.18],[11.55,-.51],[5.71,-.72]],
  5.95,"polymer","inset");
stroke(art,3.09,"metal",.2,[[6.16,-.18],[11.58,.03],[12.44,.56]]);
shape(art,[[4.52,2.76],[5.94,3.41],[5.86,.13],[5.12,-.86],[4.78,-.39]],
  2.64,"graphite","metal");

// A ribbed forward pad and separate rail with an open ring at each end.
bevel(art,[[12.24,3.18,7.79,3.27,.54],[13.97,3.01,7.92,3.39,.62],
  [21.96,3.27,7.92,3.39,.59],[23.96,4.46,7.79,2.95,.51]],"polymer","inset");
for(let i=0;i<5;i++) {
  const z=13.72+i*1.67;
  shape(art,[[z,6.64],[z+.16,7.26],[z+.71,7.26],[z+.66,4.14],
    [z+.32,3.38],[z,3.46]],6.95,"inset","metal");
  mark(art,3.23,"seam",[[z,8.86],[z+.26,10.12],[z+1.36,10.12],[z+1.15,8.86]]);
  stroke(art,3.26,"bevel",.12,[[z,8.84],[z+1.19,8.84]]);
}
rail(art,-6.71,14.4,13.37,14);
for(const [z,r] of [[-8.51,1.56],[21.29,1.87]]) {
  bevel(art,[[z-1.53,12.41,13.41,2.25,.43],[z-1.11,12.57,14.56,2.11,.42],
    [z+.88,12.56,14.53,2.08,.44],[z+1.54,12.41,13.39,2.25,.4]],"graphite","metal");
  aperture(art,z,15.47,r,z>0?.43:.56,1.57,z>0);
  pin(art,2.16,z,13.81,.35);
}
shape(art,[[13.46,11.02],[14.11,12.34],[15.33,12.84],[16.47,12.19],[16.46,11.13]],
  8.53,"graphite","metal");
sleeve(art,8.85,[[22.59,1.92],[24.48,1.92,"bevel"],[24.81,1.28],
  [27.61,1.28],[27.67,1.57],[29.72,1.57,"bevel"],[30,1.3]],"inset","seam");
for (const z of [25.36,26.27,28.48]) {
  sleeve(art,8.85,[[z,1.65],[z+.44,1.65]],"metal","graphite",10);
}

// A soft moulded cheek pad wraps over the straight upper beam. Taper
// the lip before the hinge so the open triangular brace stays distinct.
bevel(art,[[-30.44,10.38,10.99,2.03,.21],[-28.07,10.27,11.78,2.54,.48],
  [-18.61,10.31,11.78,2.57,.49],[-17.03,10.35,11.51,2.48,.36],
  [-15.17,10.52,11.29,2.15,.22]],"polymer","pad");
for(const s of [-1,1]){
  top(art,11.809,"padInset",[[-27.86,s*1.86],[-18.76,s*1.86],
    [-18.86,s*1.36],[-27.73,s*1.38]]);
  top(art,11.83,"padEdge",[[-27.79,s*1.91],[-18.85,s*1.94],
    [-19.41,s*2.06],[-27.19,s*2.02]]);
  top(art,11.838,"gripRubber",[[-27.55,s*.78],[-18.79,s*.78],
    [-19.22,s*.51],[-27.24,s*.51]]);
}
for(let i=0;i<7;i++){
  const z=-27.42+1.29*i;
  top(art,11.856,"gripRubber",[[z,-1.31],[z+.53,-1.31],[z+.32,1.32],[z-.18,1.31]]);
  top(art,11.877,"polymerHighlight",[[z+.54,-1.29],[z+.66,-1.3],[z+.43,1.31],[z+.33,1.31]]);
}
stroke(art,2.585,"padInset",.2,[[-28.09,10.54],[-18.97,10.54],[-17.33,10.61]]);
stroke(art,2.591,"polymerHighlight",.108,[[-27.41,10.72],[-20.33,10.72],[-18.11,10.78]]);
stroke(art,2.538,"polymerShade",.39,[[-27.1,9.67],[-17.87,9.64],[-15.71,9.23]]);
stroke(art,2.548,"polymerHighlight",.121,[[-27.04,9.43],[-17.89,9.38],[-15.93,9.01]]);
stroke(art,1.962,"graphite",.47,[[-27.62,.62],[-25.78,1.31],[-15.41,6.31]]);
stroke(art,1.971,"polymerHighlight",.135,[[-27.31,.96],[-25.84,1.56],[-15.16,6.77]]);
pin(art,2.532,-27.93,9.41,.68);
mark(art,2.336,"gripRubber",[[-29.68,3.72],[-29.14,3.86],[-28.47,6.75],[-29.61,6.86]]);
stroke(art,2.346,"rubberLip",.14,[[-29.98,3.13],[-28.78,3.27],[-28.02,7.03]]);
for(let i=0;i<7;i++){
  const y=-.73+i*1.44;
  stroke(art,2.389,"rubberLip",.18,[[-31.71,y],[-30.59,y+.15]]);
}
// Beaded steel pin between the blocky knuckles of the folding frame.
for(const [r,y,material] of [[.92,11.769,"graphite"],[.74,11.799,"steelLip"],
  [.56,11.823,"oxide"],[.31,11.845,"darkSteel"]]){
  top(art,y,material,Array.from({length:10},(_,i)=>[-12.57+r*Math.cos(i*Math.PI/5),r*Math.sin(i*Math.PI/5)]));
}
for(const y of [4.07,6.7,9.32]){
  stroke(art,2.824,"metal",.16,[[-13.51,y+1.69],[-11.68,y+1.69]]);
  stroke(art,2.826,"graphite",.25,[[-13.51,y+.63],[-11.68,y+.63]]);
}
pin(art,2.84,-12.6,7.9,.51);
// Open circular sight with a contrasting inner lip. Retain the existing
// line of sight and interrupt the polished rim at its lower edge.
const arc=(i,r)=>[r*Math.cos((i+.5)*Math.PI/8),15.47+r*Math.sin((i+.5)*Math.PI/8)];
for(let i=0;i<16;i++){
  for(const [r1,r2,material] of [[1.56,1.4,i<7?"nickel":"oxide"],[1.17,1,i<7?"graphite":"bevel"]]){
    const points=[arc(i,r1),arc(i,r2),arc(i+1,r2),arc(i+1,r1)];
    face(art.mesh,material,points.map(([x,y])=>[x*.008,y*.008,-9.33*.008]));
  }
}
for(const side of [-1,1]){
  const x=side*1.53;
  for(const [r,z,material] of [[.355,-10.065,"darkSteel"],[.26,-10.077,"brushed"],[.14,-10.09,"seam"]]){
    face(art.mesh,material,Array.from({length:8},(_,i)=>[
      (x+r*Math.cos(i*Math.PI/4))*.008,(13.31+r*Math.sin(i*Math.PI/4))*.008,z*.008]));
  }
}
for(let i=0;i<14;i++){
  const z=-6.71+(14.4+6.71)/14*i;
  top(art,13.955,i%3===1?"steelLip":"metal",[[z+.54,-1.74],[z+.71,-1.73],[z+.77,1.72],[z+.61,1.74]]);
}
stroke(art,3.269,"nickel",.093,[[-7.91,12.23],[-3.71,12.24],[3.42,12.26]]);
stroke(art,3.289,"graphite",.31,[[-9.31,11.43],[-7.83,11.74],[11.83,11.69]]);
stroke(art,3.294,"oxide",.23,[[-8.94,7.69],[-2.43,7.51],[10.32,7.51]]);
stroke(art,3.298,"steelLip",.11,[[-8.41,7.52],[-2.56,7.36],[9.49,7.36]]);
stroke(art,3.312,"steelLip",.128,[[.27,8.22],[1.64,8.09],[9.87,8.06],[10.57,8.57]]);
stroke(art,3.328,"nickel",.115,[[1.44,10.08],[6.16,10.11]]);
for(const z of [6.43,6.93,7.43,7.93])
  stroke(art,3.337,"blued",.19,[[z,8.92],[z+.11,9.71]]);
for(const z of [-6.34,-5.8,-5.33,-4.87])
  stroke(art,3.649,"steelLip",.149,[[z,5.55],[z+.12,5.94-(z+6.34)*.19]]);
for(const [z,w] of [[-8.24,.24],[-7.77,.41],[-7.13,.17],[-6.74,.33],[-6.2,.16],[-5.83,.37],[-5.12,.21]])
  mark(art,3.302,"steelLip",[[z,8.75],[z+w,8.75],[z+w,9.2],[z,9.2]]);
stroke(art,3.455,"polymerHighlight",.13,[[-8.69,6.34],[-2.63,6.29],[1.83,6.37]]);
// Thin edges along the fore-end, witness apertures and the magazine shoe.
for(let i=0;i<5;i++){
  const z=13.72+i*1.67;
  stroke(art,3.506,"polymerHighlight",.126,[[z+.47,4.33],[z+.57,7.03]]);
  stroke(art,3.282,"oxide",.21,[[z+.24,10.28],[z+1.22,10.27]]);
}
const magazineEdges=art.mesh.faces.length;
for(let i=0;i<5;i++){
  const y=-2.77-2.37*i,u=9.58+.2*i;
  stroke(art,2.186,"steelLip",.113,[[u-.12,y-.43],[u+.53,y-.43]]);
}
stroke(art,2.18,"gripRubber",.42,[[7.8,-.84],[8.93,-14.43]]);
stroke(art,2.189,"polymerHighlight",.133,[[8.07,-1.08],[9.21,-14.32]]);
stroke(art,2.421,"padEdge",.14,[[7.77,-14.96],[13.07,-14.61]]);
for (const face of art.mesh.faces.slice(magazineEdges)) face.magazine=true;
stroke(art,3.13,"padInset",.28,[[6.27,.59],[11.23,.81],[11.97,1.32]]);
stroke(art,3.281,"steelLip",.091,[[1.13,10.72],[3.25,10.79],[6.49,10.69]]);
stroke(art,3.452,"polymerShade",.24,[[6.07,4.27],[8.83,4.22]]);

// Folded reflex hood with chamfered shoulders. Model both rims and
// the interior separately so the smoked lens sits behind the near lip.
bevel(art,[[-3.69,13.74,14.36,1.81,.21],[-3.03,13.46,15.66,2.68,.37],
  [4.86,13.46,15.84,2.68,.34],[5.68,13.67,14.97,2.34,.32]],"darkSteel","oxide");
bevel(art,[[-2.82,15.11,16.05,2.21,.26],[-2.26,15.08,16.43,2.48,.34],
  [4.31,15.06,16.32,2.49,.3],[5.06,14.88,15.85,2.25,.21]],"polymer","metal");
const outline=[[-2.87,15.67],[-2.87,19.7],[-2.7,20.52],[-2.19,21.23],[-1.48,21.54],
  [1.48,21.54],[2.19,21.23],[2.7,20.52],[2.87,19.7],[2.87,15.67]];
function rim(z,k){
  return outline.map(([x,y])=>[x*k*.008,(18.53+(y-18.53)*k)*.008,(z+(y-18.53)*.105)*.008]);
}
const rings=[rim(.38,.79),rim(.06,.84),rim(.06,.935),rim(.29,1),rim(3.27,1),
  rim(3.48,.937),rim(3.48,.79)];
for(let j=0;j<rings.length;j++){
  const a=rings[j],b=rings[(j+1)%rings.length];
  for(let i=0;i<a.length;i++){
    const n=(i+1)%a.length;
    const finish=["seam","darkSteel",i<6?"steelLip":"oxide","graphite","metal","blued","recess"][j];
    face(art.mesh,finish,[a[i],a[n],b[n],b[i]]);
  }
}
face(art.mesh,"lens",rim(.93,.81));
function windowDetail(mat,points){
  face(art.mesh,mat,points.map(([x,y])=>[x*.008,y*.008,(.89+(y-18.53)*.105)*.008]));
}
windowDetail("glint",[[-1.91,19.75],[-1.74,20.1],[-.92,20.66],[-1.27,20.23]]);
windowDetail("light",Array.from({length:10},(_,i)=>[.142*Math.cos(i*Math.PI/5),18.47+.142*Math.sin(i*Math.PI/5)]));
for(const z of [-1.48,3.95]){
  pin(art,2.743,z,14.56,.59);
  stroke(art,2.89,"steelLip",.118,[[z-.21,14.91],[z+.17,14.94]]);
}
for(const side of [-1,1]){
  shape(art,[[-2.72,15.47],[-2.22,16.67],[-.38,17.2],[.58,18.94],[.89,16.04],[.24,15.65]],
    .51,"blued","metal",side*2.49);
  shape(art,[[.32,16.81],[.66,19.48],[2.61,19.51],[2.85,16.78]],
    .28,"darkSteel","blued",side*2.89);
}
pin(art,3.062,1.62,18.12,.85);
stroke(art,2.74,"padEdge",.14,[[-2.84,15.26],[4.43,15.33]]);
stroke(art,2.743,"indexPaint",.15,[[.6,14.66],[1.39,14.66]]);
for(let i=0;i<5;i++){
  const z=-2.47+i*.43;
  stroke(art,2.79,"polymerHighlight",.16,[[z,15.88],[z+.23,16.44]]);
}

// Two nested cheeks around the fold joint and a recessed latch give the
// stock a distinct silhouette over the sleeve in the first-person view.
for(const side of [-1,1]){
  const x=2.61*side;
  for(const y of [5.16,8.32]){
    shape(art,[[-14.61,y],[-13.84,y+2.34],[-11.53,y+2.38],[-11.12,y+1.73],
      [-11.39,y+.36],[-12.22,y-.06]],.94,"polymerShade","oxide",x);
    stroke(art,3.1,"metal",.16,[[-13.74,y+2.13],[-11.79,y+2.15]]);
    stroke(art,3.11,"seam",.27,[[-13.82,y+.47],[-11.85,y+.54]]);
  }
}
pin(art,3.13,-12.62,9.58,.75);
mark(art,2.605,"seam",[[-23.65,9.09],[-23.07,9.96],[-19.68,9.98],[-19.18,9.16]]);
stroke(art,2.62,"padEdge",.14,[[-23.36,9.01],[-19.34,9.08]]);
stroke(art,2.622,"polymerHighlight",.12,[[-22.98,9.74],[-20.13,9.74]]);
stroke(art,3.332,"metal",.17,[[.68,10.64],[9.91,10.61],[10.68,8.62]]);
stroke(art,3.344,"nickel",.081,[[2.08,10.67],[6.99,10.65]]);
for(const z of [24.97,27.24]){
  sleeve(art,8.85,[[z,1.39,"steelLip"],[z+.16,1.39]],"oxide","seam",12);
}

export default art;
