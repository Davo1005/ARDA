import { face } from "../../../depot/geometry.js";
import { blued, cylinder } from "./rifle-detail.js";
import { exterior, grip, shape } from "./exterior.js";
import { bevel, mark, pin, sleeve, steel, stroke, heel, top } from "./service-detail.js";

const art=exterior("aug",{
  ...steel, skinPanel:"#5a6045", skinTrim:"#777c5d", skinFront:"#474e37",
  polymer:"#464d3a", polymerOlive:"#3c4231", polymerResin:"#565d43", edge:"#8d9274",
  polymerDark:"#25291e", polymerShade:"#333728", polymerHighlight:"#81866a",
  polymerSmoked:"#837865", rib:"#3d3932", rim:"#ae9f85", lens:"#112829", sky:"#669490",
  graphite:"#1c2025", gunmetal:"#30373f", resinDark:"#383530", resinShade:"#625847",
  resinGold:"#bba47a", lensLight:"#30535d", glint:"#ecfffc", brushed:"#939a9d",
  oxide:"#212629", midnight:"#0b161e", haze:"#27413d", fog:"#a4b598",
  lacquer:"#171c21", barrel:"#40474e", ridge:"#515861", dry:"#bfc4ad"
});

// A long cheek rest and a rising, concave lower edge in olive composite.
bevel(art,[[-33,-6.55,9.1,2.77,.87],[-30.9,-6.47,9.77,3.26,1.01],
  [-28.6,-6.31,9.92,3.33,1.05],[-27.1,-4.68,9.95,3.34,1.07],[-23,-3.83,10,3.39,1.08],[-18.3,-2.26,10.09,3.41,1.12],[-7,1.18,10.09,3.41,1.12],
  [-5.49,2.18,10,3.4,1.1],[-3,3.14,10,3.35,1.16],[3.58,3.45,10,3.24,1.1],[6.31,3.62,10,3.21,1.12],
  [14,3.84,10.07,3.09,.95],[18.43,5.67,9.74,2.84,.72]],"skinPanel","polymerOlive");
bevel(art,[[-34.16,-6.22,8.12,2.71,.77],[-33.71,-6.78,9.28,3.11,.83],[-33.04,-6.94,9.51,3.17,.85],
  [-32.4,-6.75,9.58,3.17,.84]],"rubber","graphite");
for (let i=0;i<8;i++) stroke(art,3.18,"metal",.15,[[-33.64,-5.34+1.8*i],[-32.7,-5.14+1.8*i]]);
bevel(art,[[-29.2,8.65,9.66,2.78,.46],[-26.92,8.53,10.86,3.17,.64],
  [-10.4,8.57,10.86,3.17,.64],[-7.41,8.61,9.91,2.99,.47]],"polymerOlive","polymerResin");
mark(art,3.46,"polymerOlive",[[-22.52,7.5],[-21.28,8.39],[-10.4,8.39],[-9.42,6.6],
  [-11.09,5.89],[-21.29,5.89]]);
mark(art,3.49,"graphite",[[-20.84,6.47],[-20.25,7.84],[-10.93,7.84],[-11.5,6.47]]);
stroke(art,3.52,"gunmetal",.43,[[-19.47,7.24],[-11.87,7.24]]);
stroke(art,3.46,"polymerHighlight",.14,[[-28,-2.59],[-23.1,-.96],[-15,1.42],[-8.2,3.15],[-2.1,3.74]]);
stroke(art,3.43,"polymerShade",.17,[[-25,-1.82],[-15,.99],[-8.2,2.86],[-2.1,3.52]]);
for (const [z,y,r] of [[-27.67,1.2,.62],[-24.51,5,.41],[-6.68,5.68,.77],[5.88,6.03,.53],
  [11.84,5.91,.45]]) pin(art,3.43,z,y,r);

const magazineStart=art.mesh.faces.length;
// Smoked translucent-look polymer. Recessed cells taper into the dark shoe.
shape(art,[[-18.53,-.85],[-10.2,1.1],[-9,-5.74],[-6.22,-14.37],[-13.65,-16.72],
  [-15.94,-9.04]],4.69,"polymerSmoked","rib");
shape(art,[[-13.99,-16.3],[-6.17,-13.93],[-5.87,-15.17],[-13.61,-17.69]],5.12,"rib","resinDark");
for (let i=0;i<6;i++) {
  const y=-2.31-2*i, z=-17.62+.46*i+Math.max(0,i-3)*.35;
  for(let j=0;j<3;j++) {
    const u=z+2.37*j, v=y+.66*j;
    mark(art,2.38,"rib",[[u,v],[u+1.83,v+.52],[u+2.2,v-.97],[u+.37,v-1.49]]);
    mark(art,2.4,"polymerSmoked",[[u+.19,v-.21],[u+1.78,v+.25],[u+2.1,v-.96],[u+.51,v-1.38]]);
    stroke(art,2.43,"rim",.11,[[u+.49,v-1.38],[u+2.1,v-.96]]);
  }
}
stroke(art,2.42,"rim",.14,[[-17.91,-2.68],[-16.34,-8.8],[-14.1,-15.48]]);
stroke(art,2.45,"resinDark",.34,[[-13.93,-15.74],[-6.75,-13.47]]);
for(let i=0;i<6;i++){
  const y=-2.31-2*i,z=-17.62+.46*i+Math.max(0,i-3)*.35;
  for(let j=0;j<3;j++){
    const u=z+2.37*j,v=y+.66*j;
    mark(art,2.422,i<2?"resinGold":"resinShade",[[u+.21,v-.28],[u+1.74,v+.16],
      [u+1.89,v-.28],[u+.28,v-.81]]);
  }
}
stroke(art,2.59,"resinShade",.21,[[-13.61,-17.31],[-6.2,-14.94]]);
for(const face of art.mesh.faces.slice(magazineStart))face.magazine=true;
bevel(art,[[-19.05,-2.28,1.5,3.1,.49],[-9.5,.6,2.55,3.11,.49]],"polymerOlive","polymerDark");

// Broad swept guard, open below the receiver. Forward hand meets the
// separate hanging grip at the existing support contact.
grip(art,[[-11.54,-3.99,2.28,2.23],[-10.7,-4.12,2.46,2.35,"polymerOlive"],
  [-6.58,-2.82,2.02,2.06,"polymerResin"],[.69,-.59,2.47,2.18,"polymerResin"],
  [3.93,-.38,3.43,2.61,"polymerOlive"]]);
shape(art,[[-5.43,-10.99],[-2.27,-10.72],[1.46,-10.39],[2.44,-10.07],[3.6,-9.07],[10.61,.89],[10.95,1.89],[10.41,2.92],
  [9.48,4.35],[14.8,4.6],[14.24,2.04],[4.84,-10.74],[3.9,-11.59],[2.85,-11.93],[-2.5,-12.43],[-4.25,-12.3]],
  3.11,"polymerOlive","polymerDark");
stroke(art,1.6,"edge",.21,[[-1.3,-11.35],[2,-11.21],[3.94,-9.82],[12.83,2.53]]);
shape(art,[[2.65,3.64],[4.1,3.61],[3.52,1.55],[3.95,.55],[4.88,.13],[4.19,-.45],
  [2.99,.05],[2.43,1.22]],1.04,"metal","inset");
grip(art,[[-8.17,21.28,1.97,1.61],[-7.72,21.36,2.35,1.99,"polymerOlive"],
  [-6.54,21.2,2.05,1.79,"edge"],[2.78,20.69,1.91,1.68,"polymerResin"],
  [4.33,20.59,1.9,1.77,"polymerOlive"],[6.57,20.44,1.61,1.73,"graphite"]]);


// Contrast the light moulding with a cast black top and a ringed optic.
bevel(art,[[-5.62,8.17,10.52,2.82,.53],[-4.19,8.14,11.88,2.85,.61],
  [19.33,8.14,11.88,2.85,.62],[21.93,7.61,10.32,2.85,.61]],"inset","metal");
bevel(art,[[15.22,6,9.41,2.93,.47],[24.77,6.16,9.52,2.83,.47],
  [26.12,7.08,9.55,2.29,.49]],"graphite","metal");
pin(art,2.99,20.57,7.02,.71);
stroke(art,2.94,"seam",1.01,[[1.79,10.2],[18.64,10.2]]);
stroke(art,2.96,"bevel",.22,[[2.28,10.7],[18.26,10.7]]);
shape(art,[[12.55,10.05],[14.72,10.02],[14.18,11.26],[12.92,11.73],[11.18,11.51]],
  8.06,"graphite","metal");
sleeve(art,8.56,[[24.3,1.73],[26.8,1.64],[27.3,1.14],[28,1.14],[28.4,.91],[41.87,.91],
  [42,1.43],[45.6,1.43,"bevel"],[46,1.13]],"metal","graphite",12);
for(const z of [28.46,40.49,41.36,42.42]) sleeve(art,8.56,[[z,1.42],[z+.35,1.42]],"inset","bevel",10);
for (const dy of [-.61,.61]) stroke(art,1.47,"seam",.38,[[43.48,8.56+dy],[45.85,8.56+dy]]);
shape(art,[[-5.42,11],[.07,11],[3.22,15.84],[.15,16.4]],4.31,"graphite","metal");
shape(art,[[4.42,11.1],[8.26,11],[9.06,15.97],[6.54,16.15]],4.04,"inset","metal");
bevel(art,[[-3.28,14.64,15.76,2.1,.36],[9.35,14.54,15.82,2.05,.39]],"graphite");
sleeve(art,17.16,[[-10.33,2.21,"graphite"],[-10.06,2.42],[-7.86,2.42,"metal"],
  [-7.55,2.17],[-5.63,2.17],[-5.31,1.86],[4.21,1.86],[6.55,2.45],
  [10,2.45,"metal"],[10.24,2.25]],"graphite","lens",16);
for (const [z,r] of [[-9.64,2.5],[-8.11,2.49],[-4.26,2.03],[3.4,2.02],[8.64,2.53]]) {
  sleeve(art,17.16,[[z,r],[z+.31,r]],"metal","seam",10);
}
sleeve(art,17.16,[[-10.38,1.44],[-10.33,1.51]],"sky","graphite",12);
sleeve(art,17.16,[[-10.41,1.17],[-10.38,1.2]],"lens","lens",12);
bevel(art,[[-1.41,18.11,19.87,1.42,.37],[1.42,18.11,19.87,1.42,.37]],"metal","inset");
for (let i=0;i<4;i++) {
  const z=-1.17+i*.67;
  shape(art,[[z,18.75],[z+.24,18.75],[z+.24,19.97],[z,19.97]],2.67,"graphite","bevel");
}
pin(art,2.29,0,17.04,1.14);

heel(art,-34.2,-5.84,7.83,1.74);
for (const sign of [-1,1]) {
  top(art,10.91,"polymerHighlight",[[-26,sign*1.55],[-15,sign*1.55],[-12,sign*1.43],[-25,sign*1.43]]);
  top(art,10.91,"polymerOlive",[[-26.4,sign*1.12],[-11,sign*1.12],[-11,sign*.92],[-26.4,sign*.92]]);
}
top(art,19.91,"seam",[[-.8,-.16],[.84,-.16],[.84,.16],[-.8,.16]]);


// A two-tone moulding rolls into a recessed steel lip in the shoulder.
// Keep the broad central panel clear for printed finishes.
stroke(art,3.443,"polymerDark",.23,[[-31,8.38],[-26.7,8.23],[-22.54,8.25]]);
stroke(art,3.46,"edge",.11,[[-30.6,8.52],[-26.69,8.41],[-23.09,8.42]]);
stroke(art,3.5,"polymerDark",.23,[[-22.8,7.42],[-21.55,5.76],[-10.85,5.76],[-9.13,6.48]]);
stroke(art,3.54,"edge",.12,[[-21.61,5.62],[-10.82,5.62],[-9.16,6.28]]);
stroke(art,3.55,"brushed",.15,[[-20.16,7.75],[-17.41,7.75],[-12.14,7.69]]);
stroke(art,3.55,"metal",.32,[[-20.19,6.86],[-11.66,6.86]]);
for (const z of [-19.8,-19.31,-18.82,-18.33])
  stroke(art,3.56,"seam",.2,[[z,6.75],[z+.12,7.54]]);
pin(art,3.46,-23.05,6.5,.45);
stroke(art,3.44,"polymerShade",.28,[[-5.22,8.87],[-3.75,7.94],[4.97,7.91]]);
stroke(art,3.45,"edge",.14,[[-5.22,8.63],[-3.88,7.73],[.27,7.74]]);
for (const side of [-1,1]) {
  top(art,10.923,"polymerShade",[[-25.9,side*1.85],[-11.4,side*1.85],
    [-11.87,side*1.64],[-25.33,side*1.64]]);
  top(art,11.913,"brushed",[[-4.15,side*2.04],[12.83,side*2.04],
    [11.62,side*1.91],[-3.9,side*1.91]]);
  top(art,11.922,"inset",[[-3.91,side*1.84],[13.52,side*1.84],
    [13.42,side*1.58],[-3.42,side*1.58]]);
}
for(let i=0;i<7;i++){
  const z=-25.7+i*1.12;
  top(art,10.93,"polymerOlive",[[z,-.99],[z+.38,-.99],[z+.77,.99],[z+.35,.99]]);
}
top(art,10.944,"polymerHighlight",[[-15.91,-.14],[-10.89,-.12],[-11.36,.11],[-16.3,.12]]);
bevel(art,[[-5.32,10.71,11.07,1.41,.11],[-4.12,11.34,12.1,1.79,.27],
  [1.68,11.33,12.14,1.81,.27]],"gunmetal","graphite");
for(const z of [-4.21,-3.89,-3.58])
  top(art,12.147,"bevel",[[z,-1.43],[z+.12,-1.43],[z+.12,1.43],[z,1.43]]);
// Interrupted polished edges on the bow, and shadows through the smoked resin.
stroke(art,1.61,"polymerShade",.22,[[2.21,-11.57],[4.24,-10.31],[13.85,2.52]]);
stroke(art,1.62,"polymerHighlight",.12,[[4.07,-9.13],[11.62,1.76]]);
// A rubber eyecup, overlapping glass and a pale horizon reflected in the optic.
const h=17.16;
const ring=["graphite","gunmetal","ridge","gunmetal","graphite","lacquer","seam","inset","seam","lacquer"];
cylinder(art,h,[[-11.48,2.36],[-11.27,2.63],[-10.67,2.63],[-10.14,2.44]],ring,"graphite",20);
for(const z of [-10.73,-9.6,-9.14,-8.68])
  cylinder(art,h,[[z,2.55],[z+.16,2.55]],blued,"graphite",16);
for(const [z,r,material] of [[-11.51,2.16,"barrel"],[-11.55,2.05,"seam"],
  [-11.6,1.83,"midnight"],[-11.64,1.59,"lens"],[-11.67,1.45,"glassDark"]])
  cylinder(art,h,[[z,r],[z+.05,r]],"lacquer",material,20);
function reflection(z,material,outline){
  face(art.mesh,material,outline.map(([x,y])=>[x*.008,(h+y)*.008,z*.008]));
}
reflection(-11.71,"midnight",[[-1.32,.33],[-.77,.7],[.23,.77],[1.23,.43],[1.32,-.42],[.3,-.77],[-.84,-.52]]);
reflection(-11.73,"haze",[[-1.28,.49],[-.76,1.03],[.36,1.31],[1.16,.76],[.13,.59],[-.94,.32]]);
reflection(-11.75,"fog",[[-1.1,.46],[-.41,1.04],[.32,1.14],[-.26,.96]]);
reflection(-11.77,"lensLight",[[-.88,-.67],[.35,-.88],[1.16,-.49],[.72,-.97],[.03,-1.26]]);
reflection(-11.79,"glint",[[-.84,.79],[-.37,1.04],[-.51,.79]]);
cylinder(art,h-.55,[[-11.76,.085],[-11.69,.085]],"glint","glint",6,.93);
// Twin lugs and cast edges on the raised rail catch the light from above.
bevel(art,[[7.77,19.24,19.98,1.25,.19],[9.92,19.24,20.11,1.16,.18]],"gunmetal","barrel");
bevel(art,[[-7.51,18.77,19.88,1.1,.16],[-5.81,18.72,19.88,1.14,.16]],"graphite","barrel");
for(const z of [11.54,12.62,13.7,14.78,15.86,16.94,18.02]){
  bevel(art,[[z,11.75,12.46,2.6,.17],[z+.76,11.75,12.46,2.6,.17]],"graphite","metal");
  top(art,12.47,"ridge",[[z,-2.33],[z+.16,-2.33],[z+.16,2.33],[z,2.33]]);
}
mark(art,2.177,"brushed",[[-7.12,17.45],[-6.85,17.48],[-6.84,18.31],[-7.12,18.24]]);
stroke(art,2.42,"worn",.18,[[-.47,17.14],[.29,17.59]]);
stroke(art,2.21,"brushed",.18,[[-4.47,11.64],[-.23,15.93]]);
stroke(art,2.22,"seam",.38,[[-3.81,11.68],[-.27,15.27]]);

// Dark cast ribs run up the angled pedestal. The feet flare into a
// single shoe with a thin burnished edge at the front.
shape(art,[[-5.28,11.83],[-.12,11.72],[1.84,13.73],[1.03,13.91],[-.85,12.56],[-4.85,12.56]],
  4.56,"gunmetal","inset");
stroke(art,2.31,"brushed",.13,[[-4.83,12.46],[-.88,12.46],[1.08,13.82]]);
stroke(art,2.16,"gunmetal",.42,[[5.57,11.65],[7.16,15.08]]);
stroke(art,2.17,"brushed",.11,[[5.31,11.65],[6.9,15.08]]);
for(let i=0;i<5;i++){
  const z=-9.14+i*.19;
  stroke(art,2.434,"metal",.09,[[z,16.52],[z,17.79]]);
}
// Split the satin highlights at the thumb and around the forward grip.
for (let i=0;i<5;i++){
  const y=-4.95+i*1.45,z=21.12-i*.08;
  stroke(art,1.84-i*.024,"polymerShade",.29,[[z-.87,y],[z+.93,y]]);
  stroke(art,1.85-i*.024,"polymerHighlight",.12,[[z-.71,y-.2],[z+.82,y-.2]]);
}
stroke(art,2.376,"polymerDark",.19,[[-4.77,-10.94],[-1.95,-10.92]]);
stroke(art,2.117,"polymerHighlight",.13,[[-3.06,-7.82],[-1.28,-1.91]]);
stroke(art,2.13,"polymerShade",.23,[[-4.09,-8.74],[-1.99,-1.48]]);

// Narrow moulded shoulder, stock release and recessed fasteners.
bevel(art,[[-32.5,7.08,9.58,2.91,.35],[-31.26,7.72,10.03,3.09,.47],
  [-28.32,8.28,10.28,3.16,.42]],"polymerResin","polymerOlive");
mark(art,3.47,"polymerDark",[[-31.3,7.55],[-30.81,8.42],[-24.15,8.42],[-23.86,7.66]]);
stroke(art,3.48,"edge",.115,[[-30.72,8.48],[-24.81,8.48]]);
pin(art,3.51,-28.73,-2.46,.69);
pin(art,3.5,-10.3,3.3,.4);
stroke(art,3.47,"polymerDark",.19,[[-11.74,8.72],[-6.52,8.74],[-4.87,7.31]]);
stroke(art,3.48,"edge",.086,[[-10.42,8.82],[-6.33,8.8],[-5.21,7.64]]);
for(const side of [-1,1]){
  top(art,10.96,"polymerShade",[[-24.64,side*1.37],[-16.63,side*1.37],
    [-15.84,side*1.11],[-24.55,side*1.11]]);
  for (const z of [-26,-18.84,-16.6])
    top(art,10.98,"edge",[[z,side*1.08],[z+.26,side*1.09],[z+.57,side*1.75],[z+.42,side*1.76]]);
}
stroke(art,2.96,"ridge",.17,[[-3.71,11.31],[6.88,11.37],[9.74,11.28]]);
stroke(art,2.96,"brushed",.1,[[-3.43,11.38],[1.41,11.41]]);
pin(art,3.01,-2.52,10.16,.66);
stroke(art,3.69,"dry",.12,[[-2.83,10.23],[-2.32,10.3]]);
export default art;
