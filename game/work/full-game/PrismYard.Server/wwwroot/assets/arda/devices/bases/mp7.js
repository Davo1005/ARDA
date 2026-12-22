import { face } from "../../../depot/geometry.js";
import { exterior, grip, shape } from "./exterior.js";
import { aperture, bevel, heel, hood, mark, pin, sleeve, steel, stroke, top } from "./service-detail.js";

const art=exterior("mp7",{
  ...steel, skinPanel:"#78694f", skinTrim:"#a08d6b", skinFront:"#5d533f",
  polymer:"#60533e", rubber:"#202227", polymerSand:"#837253", edge:"#988560",
  polymerDark:"#433931", polymerHighlight:"#887656", polymerShade:"#342e29",
  lens:"#26586d", indicator:"#f47843", rim:"#b39a71", graphite:"#1f252b", inset:"#333941",
  oxide:"#2e353b", satin:"#5c646c", blued:"#39424d", nickel:"#a2aaae",
  metal:"#49515b", carbon:"#1a1e21", paintIvory:"#e9e1c2", gripLip:"#505358"
});

// Each raised pad has one proud face and four chamfers. Its foot is
// embedded in the continuous backing, without an extra hidden wall.
function ridge(foot,crest,materials){
  const mesh=art.mesh;
  const ring=row=>row.map(p=>mesh.vertices.push(p.map(v=>v*.008))-1);
  const a=ring(foot),b=ring(crest);
  for(let i=0;i<4;i++){
    const j=(i+1)%4;
    mesh.faces.push({material:materials[i],indices:[a[i],a[j],b[j],b[i]]});
  }
  mesh.faces.push({material:materials[4],indices:b});
}

// Sliding cheek bars sit well apart so the slot remains open from above.
bevel(art,[[-24.21,1.49,10.49,1.77,.63],[-23.7,1.13,11.28,2.23,.69],
  [-22.57,1.39,11.37,2.39,.6]],"rubber","inset");
heel(art,-24.24,1.89,10.17,1.08);
shape(art,[[-22.93,1.47],[-21.51,1.61],[-20.74,2.29],[-20.49,6.72],
  [-19.39,8.43],[-19.38,10.18],[-21.51,11.38],[-22.96,11.16]],
  4.37,"polymer","polymerDark");
mark(art,2.22,"polymerDark",[[-22.38,3.1],[-21.44,3.25],[-21.24,6.67],[-22.18,6.81]]);
pin(art,2.28,-21.74,8.87,.52);
for (const side of [-1,1]) {
  shape(art,[[-21.34,7.86],[-20.77,7.53],[-7.64,7.53],[-7.64,9.72],[-21.29,9.72]],
    .99,"blued","graphite",side*2.27);
  shape(art,[[-13.73,7.37],[-8.42,7.37],[-8.42,9.94],[-13.73,9.94]],
    1.31,"graphite","metal",side*2.25);
}
stroke(art,2.81,"bevel",.18,[[-19.08,9.34],[-13.79,9.34]]);
for (const z of [-18.65,-16.77,-14.89]) stroke(art,2.81,"seam",.27,[[z,8.12],[z+.23,8.97]]);

// A two-tone frame, raised lower moulding and a relieved side plate.
bevel(art,[[-12.67,5.23,11.96,2.51,.58],[-11.52,4.01,12.28,2.84,.61],
  [-9.71,3.32,12.44,3.09,.7],[8.93,3.36,12.44,3.09,.72],
  [20.04,4.16,12.09,3.05,.72],[22.06,4.78,11.96,2.85,.69]],"skinPanel","polymer");
bevel(art,[[-13.12,5.14,11.94,2.69,.49],[-12.04,4.18,12.34,2.78,.56]],"polymerDark","metal");
for (const side of [-1,1]) {
  shape(art,[[-10.86,5.28],[-9.39,3.28],[-7.7,2.21],[-4.31,2.09],[1.77,2.66],
    [5.39,4.21],[8.59,4.21],[8.98,6.4],[-8.94,6.39]],.39,"polymer","polymerSand",side*3.04);
}
mark(art,3.14,"polymerDark",[[-10.51,7.52],[-9.01,8.91],[-1.06,8.91],[-2.36,7.54]]);
stroke(art,3.16,"rim",.16,[[-10.29,7.48],[-2.28,7.48]]);
mark(art,3.17,"seam",[[1.39,8.18],[2.53,10.33],[8.75,10.28],[8.77,8.23]]);
mark(art,3.21,"metal",[[2,8.41],[2.8,10.02],[8.05,10.02],[7.92,8.44]]);
stroke(art,3.23,"brushed",.17,[[2.73,9.84],[7.66,9.84]]);
stroke(art,3.13,"edge",.19,[[-9.53,11.42],[9.37,11.42]]);
stroke(art,3.18,"polymerShade",.23,[[-8.79,6.39],[7.75,6.39]]);
for (const [z,y,r] of [[-11.21,5.66,.51],[-6.95,4.38,.43],[-3.21,5.19,.62],
  [1.72,4.53,.39],[5.74,5.23,.47],[20.94,5.84,.54]]) pin(art,3.32,z,y,r);
for(const side of [-1,1]) {
  shape(art,[[-5.63,3.66],[-5.61,4.47],[-3.38,5.46],[-3.09,4.75]],
    .53,"graphite","metal",side*3.39);
}
for(const z of [-2.42,-1.86,-1.3]) stroke(art,3.36,"indicator",.21,[[z,5.56],[z+.27,6.01]]);
stroke(art,3.29,"worn",.19,[[-4.67,5.92],[-4.04,5.92]]);

// The dark magazine drops below the coyote grip and ends at the thick base.
grip(art,[[-8.89,-2.3,2.96,2.22],[-8.38,-2.31,3.07,2.39,"edge"],
  [-7.82,-2.23,2.84,2.16,"polymerDark"],[-3.13,-1.41,2.62,2.12],
  [.61,-.91,2.49,2.16],[2.49,-1.21,2.82,2.33],[4.37,-2.39,4.21,2.46,"polymerSand"]]);
const magazineStart=art.mesh.faces.length;
shape(art,[[-4.93,-8.1],[-.1,-8.03],[-.89,-15.14],[-5.84,-15.18]],
  3.94,"inset","graphite");
bevel(art,[[-6.09,-15.94,-14.45,2.29,.34],[-.42,-15.94,-14.45,2.29,.34]],"graphite","metal");
for (const z of [-4.51,-1.06]) {
  stroke(art,2,"seam",.34,[[z,-8.91],[z-.68,-14.38]]);
  stroke(art,2.03,"bevel",.12,[[z+.23,-8.91],[z-.45,-14.38]]);
}
// A thick shoe, recessed rails and the witness marks below all leave
// with the magazine. The grip and both hands stay on their own layers.
bevel(art,[[-6.18,-16.17,-15.41,2.31,.18],[-5.85,-16.32,-15.4,2.48,.18],
  [-.38,-16.32,-15.4,2.48,.18],[-.11,-16.17,-15.41,2.31,.18]],"rubber","gripLip");
for(const z of [-4.21,-1.49]){
  stroke(art,2.042,"metal",.24,[[z,-8.9],[z-.66,-14.34]]);
  stroke(art,2.052,"satin",.09,[[z+.09,-8.93],[z-.58,-14.33]]);
}
for(let n=0;n<6;n++){
  const z=-5.74+n*.91;
  stroke(art,2.491,"metal",.11,[[z,-16.13],[z+.18,-15.59]]);
}
for(const f of art.mesh.faces.slice(magazineStart))f.magazine=true;
for (let i=0;i<7;i++) {
  const y=-7.14+i*1.03, z=-3.57+.16*i;
  stroke(art,2.2,"polymerDark",.21,[[z,y],[z+2.91,y+.19]]);
  stroke(art,2.23,"polymerHighlight",.14,[[z,y-.18],[z+2.91,y+.01]]);
}
shape(art,[[.21,-1.29],[5.56,-1.05],[6.72,-.32],[8.07,3.21],[7.01,4.13],
  [10.14,4.19],[7.51,-.68],[6.01,-1.86],[.4,-2.09]],2.39,"polymer","edge");
shape(art,[[2.47,3.74],[3.78,3.74],[3.29,2.18],[3.65,1.01],[4.63,.35],[3.3,.42],
  [2.55,1.23],[2.16,2.43]],.87,"graphite","metal");

// Open sights, rear cocking paddle and a continuous ridged top rail.
bevel(art,[[-13.91,10.54,11.74,3.05,.39],[-13.58,10.37,12.08,3.39,.47],
  [-12.07,10.91,12.08,3.17,.37]],"inset","oxide");
for (let i=0;i<3;i++) {
  const z=-13.57+i*.48;
  top(art,12.12,"seam",[[z,-2.66],[z+.21,-2.66],[z+.21,2.66],[z,2.66]]);
}
bevel(art,[[-11.81,11.86,12.57,1.73,.14],[21.39,11.86,12.57,1.73,.14]],"inset","seam");
for(let i=0;i<20;i++){
  // The rear and front sight blocks cover these sections completely.
  if(i===1 || i===18)continue;
  const z=-11.81+1.66*i;
  const pad=(x,y,a,b)=>[[-x,y,a],[x,y,a],[x,y,b],[-x,y,b]];
  ridge(pad(1.71,12.51,z,z+1.23),pad(1.86,12.99,z+.13,z+1.09),
    ["graphite","oxide","carbon","oxide","metal"]);
  top(art,13.014,i%3===0?"satin":"brushed",[[z+.19,-1.79],[z+.33,-1.79],
    [z+.38,1.79],[z+.18,1.79]]);
}
for (const z of [-9.48,19.21]) {
  bevel(art,[[z-1.84,12.72,13.74,1.94,.31],[z-1.21,12.72,14.13,1.91,.32],
    [z+1.56,12.66,14.09,1.88,.33]],"graphite","metal");
  pin(art,1.96,z-.34,13.49,.35);
}
aperture(art,-9.67,15.09,1.47,.53,1.56);
hood(art,19.37,16.12);
for(let i=0;i<6;i++) {
  const z=9.38+i*1.94;
  mark(art,3.12,"seam",[[z,9.04],[z+.24,10.83],[z+1.47,10.83],[z+1.2,9.04]]);
  stroke(art,3.18,"edge",.14,[[z,8.92],[z+1.24,8.92],[z+1.56,10.81]]);
}
for(const side of [-1,1]) {
  shape(art,[[9.31,7.79],[10.02,5.63],[19.43,5.63],[20.23,7.83]],
    .72,"graphite","inset",3.19*side);
  for(let i=0;i<7;i++) {
    const z=10.31+i*1.31;
    const pad=(x,a,b,y,h)=>[[side*x,y,a],[side*x,y,b],[side*x,h,b],[side*x,h,a]];
    ridge(pad(3.48,z,z+.97,5.71,7.78),pad(3.96,z+.1,z+.85,5.62,7.91),
      ["graphite","blued","satin","oxide","inset"]);
  }
}
pin(art,3.99,10.77,6.74,.29);
pin(art,3.99,18.65,6.74,.29);
bevel(art,[[10.81,2.11,4.71,2.51,.39],[12.12,.87,4.47,2.33,.55],
  [15.91,1.32,4.29,2.54,.59],[17.17,3.53,4.77,2.71,.54]],"polymer","polymerDark");
pin(art,2.57,13.98,2.12,.79);
grip(art,[[-7.69,13.48,2.01,1.71],[-7.13,13.47,2.31,1.93,"polymerDark"],
  [-6.43,13.47,2.16,1.84,"edge"],[-1.35,13.76,1.81,1.78],
  [1.79,13.88,2.26,2.09,"polymerSand"]]);
for (let i=0;i<6;i++) {
  const y=-5.88+i*1.12;
  stroke(art,1.88,"polymerDark",.25,[[12.51,y],[14.63,y+.13]]);
}
sleeve(art,7.96,[[21.66,1.96],[22.97,1.96],[23.21,1.37],[24.14,1.37],
  [24.51,1.64],[26.73,1.64,"bevel"],[27,1.31]],"inset","graphite",12);
for (const z of [23.37,24.84,26.28]) {
  sleeve(art,7.96,[[z,1.68],[z+.27,1.68]],"metal","seam",10);
}
stroke(art,1.66,"seam",.62,[[25.09,7.97],[26.26,7.97]]);


// The sliding rails flank a dark inset. A hex fastener, thumb serrations
// and pressed lip remain readable just above the support hand.
function rear(z,mat,points){
  face(art.mesh,mat,points.map(([x,y])=>[x*.008,y*.008,z*.008]));
}
function disk(z,x,y,r,mat,n=12){
  rear(z,mat,Array.from({length:n},(_,i)=>[x+r*Math.cos(i*2*Math.PI/n),y+r*Math.sin(i*2*Math.PI/n)]));
}
rear(-13.149,"satin",[[-1.69,6.54],[-1.23,6.01],[1.24,6.01],[1.7,6.54],
  [1.7,9.94],[1.41,10.24],[-1.39,10.24],[-1.69,9.94]]);
rear(-13.176,"graphite",[[-1.53,6.62],[-1.09,6.21],[1.11,6.21],[1.55,6.62],
  [1.55,9.88],[1.34,10.12],[-1.29,10.12],[-1.53,9.88]]);
for(const [z,r,mat,n] of [[-13.2,1.13,"oxide",12],[-13.21,.92,"seam",12],
  [-13.23,.7,"bevel",8],[-13.25,.47,"blued",6],[-13.27,.31,"carbon",6]])
  disk(z,0,8.73,r,mat,n);
for(const y of [6.65,7.03,7.41])
  rear(-13.286,"metal",[[-1.28,y],[1.28,y],[1.28,y+.16],[-1.28,y+.16]]);
for(const s of [-1,1]){
  rear(-13.94,"blued",[[s*.64,10.75],[s*2.56,10.75],[s*2.66,11.33],[s*.61,11.55]]);
  for(const x of [1.06,1.47,1.88,2.29]){
    rear(-13.955,"satin",[[s*x,10.89],[s*(x+.12),10.89],[s*(x+.13),11.39],[s*x,11.39]]);
  }
  top(art,9.756,"satin",[[-20.7,s*2.14],[-13.99,s*2.28],[-13.99,s*2.49],[-20.41,s*2.4]]);
  top(art,9.963,"metal",[[-13.51,s*1.79],[-12.89,s*1.79],[-12.97,s*2.68],[-13.61,s*2.68]]);
  top(art,11.389,"gripLip",[[-23.55,s*.96],[-22.74,s*.96],[-22.72,s*1.43],[-23.55,s*1.41]]);
}
stroke(art,2.836,"satin",.14,[[-20.76,7.83],[-13.81,7.81]]);
stroke(art,2.85,"nickel",.085,[[-20.41,9.54],[-18.72,9.52],[-17.28,9.53]]);
for(const z of [-18.65,-16.77,-14.89])
  stroke(art,2.837,"brushed",.101,[[z+.18,8.06],[z+.4,8.87]]);
pin(art,2.95,-13.13,8.57,.41);
for(let i=0;i<6;i++){
  const y=2.23+i*1.44;
  stroke(art,2.401,"gripLip",.16,[[-23.62,y],[-22.87,y+.07]]);
}
stroke(art,2.277,"polymerHighlight",.13,[[-22.53,3.07],[-21.41,2.99],[-21.11,6.67]]);
stroke(art,2.321,"polymerDark",.22,[[-22.56,7.31],[-21.7,7.39],[-20.46,7.15]]);
// Silver index corners sit alongside the open rear aperture.
const arc=(i,r)=>[r*Math.cos((i+.5)*Math.PI/8),15.09+r*Math.sin((i+.5)*Math.PI/8)];
for(let i=0;i<16;i++){
  rear(-10.492,i<7?"nickel":"graphite",[arc(i,1.47),arc(i,1.315),arc(i+1,1.315),arc(i+1,1.47)]);
}
for(const x of [-1.21,1.21]){
  disk(-11.345,x,13.21,.39,"seam");
  disk(-11.362,x,13.21,.26,"bevel",8);
  disk(-11.388,x,13.21,.14,"graphite",6);
}
rear(19.013,"paintIvory",[[-.15,14.91],[.16,14.91],[.15,15.32],[-.14,15.32]]);
// Recessed maker's panel, metal return and sparse wear along the folds.
mark(art,3.186,"polymerShade",[[-9.79,7.74],[-8.86,8.75],[-1.62,8.75],[-2.61,7.74]]);
stroke(art,3.21,"polymerHighlight",.1,[[-9.34,7.85],[-2.88,7.85]]);
for(const [z,w] of [[-8.41,.19],[-8,.33],[-7.41,.16],[-7.04,.37],[-6.47,.24],[-5.94,.33],[-5.38,.16]])
  mark(art,3.217,"edge",[[z,8.07],[z+w,8.07],[z+w+.08,8.5],[z+.08,8.5]]);
stroke(art,3.272,"satin",.19,[[2.27,8.93],[7.67,8.94]]);
stroke(art,3.293,"graphite",.18,[[2.24,8.67],[7.6,8.66]]);
stroke(art,3.187,"polymerDark",.23,[[1.19,8.07],[2.41,10.49],[8.84,10.52]]);
stroke(art,3.195,"rim",.14,[[1.36,7.97],[8.71,8.03]]);
stroke(art,3.208,"polymerShade",.19,[[-9.41,11.13],[6.71,11.07],[8.57,11.16]]);
stroke(art,3.211,"rim",.096,[[-7.71,11.54],[-4.77,11.55],[.47,11.52]]);
stroke(art,3.284,"polymerDark",.22,[[-8.37,3.18],[-7.44,2.64],[-4.41,2.51],[.92,2.99]]);
stroke(art,3.292,"polymerHighlight",.12,[[-7.31,2.49],[-4.29,2.36],[-1.21,2.63]]);
for(const z of [-5.36,-4.98,-4.61,-4.25])
  stroke(art,3.671,"bevel",.14,[[z,3.97+(z+5.36)*.46],[z+.09,4.47+(z+5.36)*.45]]);
for(let i=0;i<6;i++){
  const z=9.38+i*1.94;
  stroke(art,3.15,"polymerDark",.23,[[z+.23,10.96],[z+1.55,10.97]]);
  stroke(art,3.153,"inset",.32,[[z+.29,9.41],[z+.48,10.55]]);
}
stroke(art,3.128,"polymerHighlight",.13,[[10.53,5.31],[19.16,5.33]]);
const magazineDetail=art.mesh.faces.length;
stroke(art,2.326,"satin",.135,[[-5.7,-15.37],[-.94,-15.41]]);
for(const y of [-10.14,-11.78,-13.42]){
  const z=-2.78+(y+10)*.12;
  mark(art,2.073,"graphite",[[z-.39,y-.33],[z+.37,y-.29],[z+.43,y+.29],[z-.33,y+.35]]);
  stroke(art,2.09,"bevel",.095,[[z-.37,y-.42],[z+.4,y-.38]]);
}

for(const f of art.mesh.faces.slice(magazineDetail))f.magazine=true;

// The raised lip turns around the thumb pad. A paired set of exposed
// steel return edges leads the eye towards the two sights.
stroke(art,3.012,"oxide",.25,[[-13.58,7.82],[-12.51,7.82],[-12.06,8.31]]);
stroke(art,3.017,"satin",.119,[[-13.38,9.53],[-12.79,9.53]]);
stroke(art,3.202,"edge",.117,[[-11.59,10.38],[-10.19,10.49],[-9.61,10.76]]);
for(const s of [-1,1]){
  rear(-13.977,"bevel",[[s*.87,11.53],[s*2.44,11.42],[s*2.36,11.53],[s*.94,11.65]]);
  rear(-13.979,"metal",[[s*1.12,10.72],[s*2.54,10.7],[s*2.51,10.8],[s*1.17,10.84]]);
  top(art,12.157,"metal",[[-13.63,s*2.33],[-12.33,s*2.31],[-12.48,s*2.69],[-13.53,s*2.68]]);
}
for(let i=0;i<6;i++){
  const y=-5.88+i*1.12;
  stroke(art,1.901,"polymerHighlight",.137,[[12.6,y-.21],[14.52,y-.04]]);
}
stroke(art,2.282,"rim",.15,[[-4.05,-7.44],[-3.18,-1.42],[-2.69,.21]]);
stroke(art,2.277,"polymerShade",.22,[[-.19,-7.36],[.53,-1.34],[.44,.15]]);
stroke(art,1.247,"rim",.135,[[2.28,-1.77],[5.82,-1.58],[7.16,-.64],[9.05,3.28]]);
stroke(art,1.255,"polymerDark",.18,[[6.13,-1.01],[6.96,-.19],[8.16,2.53]]);
for(let i=1;i<6;i++){
  const z=10.31+i*1.31;
  stroke(art,3.989,"metal",.096,[[z+.17,5.81],[z+.17,7.68]]);
}
pin(art,2.277,-1.18,.61,.38);


// A low tubular sight. The feet straddle the top rail and the two
// diagonal braces leave a window between the base and the housing.
bevel(art,[[-4.37,12.63,13.75,2.22,.29],[-3.91,12.59,13.94,2.43,.35],
  [4.84,12.59,13.94,2.43,.35],[5.35,12.63,13.77,2.18,.29]],"graphite","oxide");
for(const z of [-3.29,3.88]){
  pin(art,2.47,z,13.29,.44);
  const dir=Math.sign(z);
  bevel(art,[[z-1,13.8,15.61,1.79,.29],[z+1,13.8,15.61,1.79,.29]],"oxide","metal");
  stroke(art,1.822,"brushed",.09,[[z-.67*dir,13.97],[z+.36*dir,15.36]]);
}
bevel(art,[[-4.34,15.03,17.29,2.06,.43],[-3.93,14.84,17.51,2.32,.44],
  [4.71,14.84,17.51,2.32,.44],[5.26,15.06,17.26,2.13,.39]],"metal","oxide");
const axis=17.87;
sleeve(art,axis,[[-5.2,2.99,"seam"],[-4.98,3.18,"metal"],[-4.77,3.19,"graphite"],
  [-3.71,3.19,"satin"],[-3.51,2.95,"oxide"],[-2.53,2.95,"polymerDark"],
  [-2.3,3.02,"polymer"],[3.47,3.02,"edge"],[3.73,3.12,"graphite"],
  [5.28,3.12,"metal"],[5.59,2.86]],"graphite","seam",16);
// The dark glass picks up a strip of blue sky. Small crescents keep
// the inner rim legible when the hand is moving through shade.
const ring=(i,r)=>[r*Math.cos(i*Math.PI/12),axis+r*Math.sin(i*Math.PI/12)];
for(let i=0;i<24;i++){
  rear(-5.216,i<11?"bevel":"oxide",[ring(i,2.86),ring(i+1,2.86),ring(i+1,2.58),ring(i,2.58)]);
  rear(-5.237,i<8?"inset":"seam",[ring(i,2.57),ring(i+1,2.57),ring(i+1,2.3),ring(i,2.3)]);
}
disk(-5.252,0,axis,2.27,"glassDark",24);
rear(-5.261,"lens",Array.from({length:13},(_,i)=>ring(i-1,2.25)));
rear(-5.272,"lensLight",[ring(1,2.24),ring(2,2.24),ring(3,2.24),ring(4,2.24),
  ring(5,2.24),ring(6,2.24),ring(7,2.24),ring(8,2.24),[-1.39,axis+1.06],[.58,axis+.77]]);
rear(-5.284,"glint",[ring(3,2.16),ring(4,2.16),ring(5,2.16),ring(6,2.16),
  ring(6,1.99),ring(5,2.02),ring(4,2.03)]);
disk(-5.311,0,axis,.205,"indicator",10);
disk(-5.323,0,axis,.098,"paintIvory",8);
for(const [x,mat] of [[3.08,"oxide"],[3.36,"metal"],[3.56,"graphite"]]){
  const r=x===3.56?1.26:1.42;
  mark(art,x,mat,Array.from({length:16},(_,i)=>[.38+r*Math.cos(i*Math.PI/8),axis+r*Math.sin(i*Math.PI/8)]));
}
pin(art,3.573,.38,axis,.98);
stroke(art,3.69,"indicator",.165,[[.54,18.7],[.68,19.42]]);
bevel(art,[[-.84,20.42,21.48,1.08,.18],[-.49,20.42,21.7,1.46,.25],
  [1.66,20.42,21.7,1.46,.25],[2,20.42,21.48,1.08,.18]],"graphite","metal");
for(let i=0;i<6;i++){
  const z=-.47+i*.387;
  stroke(art,1.472,"satin",.107,[[z,20.93],[z+.08,21.44]]);
}
for(const side of [-1,1]){
  const x=side*2.28;
  for(const z of [-19.3,-17.29,-15.28])
    top(art,9.783,"graphite",[[z,x-.43],[z+.77,x-.43],[z+.63,x+.43],[z-.09,x+.43]]);
  shape(art,[[-21.69,7.46],[-20.76,7.05],[-19.49,7.16],[-19.06,9.78],[-19.58,10.25],
    [-21.88,10.42]],1.13,"polymerDark","metal",x);
}
pin(art,2.88,-20.57,8.61,.78);
for(let i=0;i<6;i++){
  const y=2.42+1.24*i;
  rear(-24.314,"gripLip",[[-1.45,y],[1.45,y],[1.44,y+.165],[-1.45,y+.165]]);
  rear(-24.326,"seam",[[-1.44,y-.26],[1.45,y-.26],[1.45,y-.062],[-1.44,y-.062]]);
}

export default art;
