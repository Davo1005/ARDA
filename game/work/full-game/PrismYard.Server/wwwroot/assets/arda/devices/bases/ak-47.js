import { face } from "../../../depot/geometry.js";
import { exterior, grip, shape } from "./exterior.js";
import { bevel, crescent, fingerLoop, hood, mark, pin, sleeve, steel, stroke, heel, top } from "./service-detail.js";

const art=exterior("ak-47",{
  ...steel, skinPanel:"#434648", skinTrim:"#66696c", skinFront:"#292c30",
  graphite:"#292a2d", metal:"#47494c", inset:"#35363a", bevel:"#686b6e",
  blued:"#25272b", honed:"#a9a7a1", patina:"#757570", darkSteel:"#1c1d20",
  walnut:"#713f23", woodEdge:"#6a4126", grain:"#492918", woodLacquer:"#7b4a2c",
  heartwood:"#55301a", amber:"#aa7848", gripBakelite:"#633625",
  grainDark:"#512b16", grainLight:"#8e5a33", woodBand:"#5a351e", woodShine:"#b98552"
});

// The shallow comb rolls into a slim wrist. Dark bands along the heel and
// fine sweeping grain follow the changing width of the walnut.
bevel(art,[[-40,-2.3,8.5,2.9,.72],[-38,-2.2,8.6,3.05,.75],[-28,1.8,8.75,3.05,.75],
  [-24,3.25,8.15,2.75,.64],[-22,3.65,8.25,2.5,.58],[-17,3.8,9.65,2.5,.58],
  [-14,3.85,9.75,2.65,.62]],"walnut","woodEdge");
bevel(art,[[-40.8,-2.4,8.44,2.93,.64],[-40.4,-2.5,8.61,3.12,.68],
  [-39.7,-2.33,8.67,3.15,.71]],"rubber","graphite");
for (let i=0;i<7;i++) {
  const y=.32+i*1.04;
  stroke(art,3.08,i%3===1?"woodEdge":"heartwood",.13+i%2*.05,
    [[-39.4,y],[-36.3,y+.26],[-33.7,y+.86],[-31.9,y+1.24],[-28.25,y+2-i*.22]]);
}
mark(art,3.11,"grain",[[-38,3.75],[-34.2,4.37],[-29,5.93],[-34.5,4.66]]);
stroke(art,3.12,"amber",.1,[[-38.7,7.2],[-34.4,7.64],[-30.8,7.5]]);
bevel(art,[[-16.9,3.65,9.75,2.82,.45],[-15.9,3.5,9.82,2.89,.43]],"graphite");

// Stamped upper, shallow rim, rounded dark cover and a recessed rear button.
bevel(art,[[-16,3.35,9.95,2.79,.48],[-14.6,3.22,10.1,2.9,.4],
  [11.5,3.22,10.1,2.9,.4],[13,4.2,9.5,2.82,.39]]);
bevel(art,[[-16,9.18,9.99,2.85,.22],[12.2,9.18,9.99,2.85,.22]],"graphite","seam");
// Roll the top silhouette continuously over the sides. The folded bands
// follow the same curve, so the edge catches light in both cameras.
const arch=[[-1,0],[-1,.35],[-.95,.52],[-.83,.7],[-.63,.84],[-.41,.94],
  [-.19,.99],[0,1],[.19,.99],[.41,.94],[.63,.84],[.83,.7],[.95,.52],[1,.35],[1,0]];
function crown(sections,base,lip) {
  const bands=sections.map(([z,y,r])=>arch.map(([u,t])=>[u*r*.008,(9.96+t*(y-9.96))*.008,z*.008]));
  face(art.mesh,base,bands[0]);
  for(let n=1;n<bands.length;n++){
    const a=bands[n-1],b=bands[n];
    for(let i=0;i<a.length;i++){
      const j=(i+1)%a.length;
      face(art.mesh,sections[n-1][3]??(i===0||i===a.length-2?lip:base),
        [a[i],b[i],b[j],a[j]]);
    }
  }
  face(art.mesh,base,[...bands.at(-1)].reverse());
}
crown([[-16,10.74,2.67],[-15.4,11.76,2.77],[-14.15,12.29,2.82],[-13,12.48,2.82],
  [9.6,12.48,2.82],[10.63,11.62,2.74]],"blued","darkSteel");
bevel(art,[[-16.52,10,10.72,1.43,.17],[-16.18,9.9,10.9,1.68,.22]],"bevel","patina");
for(const z of [-12.6,-8.9,6.35]) {
  crown([[z-.13,12.46,2.84,"darkSteel"],[z,12.65,2.94,"patina"],
    [z+.09,12.69,2.96],[z+.31,12.69,2.96],[z+.49,12.46,2.84]],"metal","graphite");
}
mark(art,2.95,"seam",[[-5,8.55],[-3.55,9.38],[10.6,9.38],[10.6,8.38]]);
stroke(art,2.99,"brushed",.15,[[-13.98,9.95],[5.16,9.95]]);
stroke(art,2.99,"bevel",.15,[[-14,3.83],[10.9,3.83]]);
mark(art,2.99,"inset",[[3.6,5.17],[4.1,6.26],[8.1,6.28],[8.53,5.17]]);
shape(art,[[-11.75,6.57],[-11.36,7.18],[4.19,8.64],[5.45,8.28],[5.3,7.85],
  [-10.9,5.99]],.35,"graphite","bevel",3.08);
stroke(art,3.28,"metal",.17,[[-9.8,6.91],[4.42,8.29]]);
shape(art,[[7.5,8.13],[8,9.6],[9.34,9.62],[9.8,8.3]],2.13,"metal","inset",3.57);
for (const [z,y,r] of [[-14.52,7.65,.38],[-11.37,6.63,.73],[-7.1,4.72,.41],
  [-2.3,5.37,.48],[8.58,7.2,.35],[10.64,5.58,.41],[10.64,7.25,.39]]) pin(art,3.32,z,y,r);
grip(art,[[-9.3,-5.13,2.18,1.85],[-8.78,-5.15,2.52,2.1,"heartwood"],
  [-7.86,-5.16,2.38,2.21,"gripBakelite"],[-1,-3.57,2.26,2.17,"gripBakelite"],
  [2.63,-3.36,2.56,2.09,"gripBakelite"],[3.75,-3.97,3.17,2.23,"grain"]]);
pin(art,2.24,-4.68,-5.6,.46);
fingerLoop(art);
const magazineStart=art.mesh.faces.length;
crescent(art,[[5.56,4.22,6.91,0],[5.63,1.5,6.96,.78],[6.44,-2.2,6.43,2.2],
  [8.01,-5.59,5.88,3.67],[10.59,-9.16,5.12,4.55],[13.33,-11.96,4.6,5.37],
  [16.67,-14.21,3.91,5.75]]);

for (const face of art.mesh.faces.slice(magazineStart)) face.magazine=true;

// Rear notch and ladder. The shoulder and post are split for the held view.
bevel(art,[[9.3,9.4,12.64,2.73,.55],[11.2,9.45,13.12,2.72,.55],
  [15.69,9.4,12.95,2.58,.5]],"graphite");
bevel(art,[[7.54,12.88,13.52,1.8,.19],[14.45,12.52,13.23,1.62,.19]],"metal","bevel");
for (const sign of [-1,1]) {
  shape(art,[[7.3,13.16],[7.2,14.53],[8.18,14.45],[8.4,13.16]],1.42,"metal","graphite",sign*1.22);
  for (let i=0;i<5;i++) {
    const z=9+i*.95, y=13.49-i*.04;
    top(art,y+.05,"worn",[[z,sign*.74],[z+.15,sign*.74],[z+.15,sign*1.46],[z,sign*1.46]]);
  }
}
pin(art,2.76,13.8,11.61,.62);
sleeve(art,7.87,[[12,1.09],[42,.97,"graphite"],[46,.93],[46.34,1.22],
  [49.6,1.22,"bevel"],[50,1.03]],"metal","seam");
sleeve(art,11.04,[[14.15,1.5],[28,1.47],[31,1.18]],"graphite");
sleeve(art,5.92,[[28,.32],[44,.3]],"metal","bevel",8);
bevel(art,[[12.3,4.27,8.94,2.72,.94],[14.75,3.9,8.97,3.19,.92],
  [25.21,4.28,8.97,3.19,.92],[28.19,5.46,8.94,2.71,.89]],"walnut","woodEdge");
bevel(art,[[15.13,9.35,12.63,2.43,.87],[16.2,9.35,12.91,2.74,.85],
  [26.33,9.35,12.91,2.74,.85],[27.1,9.35,12.62,2.43,.87]],"woodLacquer","woodEdge");
for (let i=0;i<4;i++) {
  const z=15.97+i*2.79;
  mark(art,3.23,"grain",[[z,9.17],[z+.38,8.37],[z+1.85,8.37],[z+2.18,9.17]]);
  const y=5.35+i*.62;
  stroke(art,3.24,i%2?"woodEdge":"heartwood",.14,[[14.94,y],[18.11,y+.18],[21,y+.07],[25.14,y+.33]]);
  stroke(art,2.78,i%2?"walnut":"woodEdge",.13,[[16.22,y+4.99],[20.7,y+5.12],[26.15,y+4.98]]);
}
for (const z of [27.18,30.15]) sleeve(art,11.04,[[z,1.63],[z+.85,1.63]],"metal","seam",10);
bevel(art,[[27.91,5.13,9.11,2.89,.6],[28.92,5.21,9.15,2.75,.56]],"graphite");
shape(art,[[30.7,12.54],[31.88,12.56],[35.09,8.86],[35.11,5.4],[33.54,5.4],
  [33.47,8.47],[30.03,9.83]],3.08,"metal","graphite");
stroke(art,1.57,"bevel",.18,[[31.21,12.04],[34.53,8.47]]);
sleeve(art,7.87,[[41.12,1.55],[44.28,1.55]],"graphite","metal");
shape(art,[[40.73,7.93],[42.42,12.57],[43.53,12.57],[44.34,5.54],[42.57,5.54]],3.3,"inset","metal");
hood(art,43.02,15.27);
pin(art,1.72,42.96,10.96,.39);
for (const z of [46.55,47.31,48.95]) sleeve(art,7.87,[[z,1.27],[z+.2,1.27]],"graphite","seam",10);

heel(art,-40.82,-1.94,8.16,1.87);
for (const sign of [-1,1]) {
  top(art,12.96,"walnut",[[16.29,sign*.14],[19,sign*.55],[24,sign*.66],[26,sign*.56]]);
  top(art,12.96,"amber",[[16.89,sign*1.42],[19,sign*1.26],[25.84,sign*1.68],[20.6,sign*1.51]]);
}
for (let i=0;i<4;i++) {
  const y=4.83+i*.78;
  stroke(art,2.54,i%2?"heartwood":"woodEdge",.12,[[-22,y],[-20,y+.17],[-17.22,y+.52]]);
}
stroke(art,3.09,"heartwood",.18,[[-39.32,2.64],[-37,3.1],[-35.1,3],[-31.71,3.81]]);
pin(art,3.19,-38.68,-.29,.36);
for (let i=0;i<5;i++) {
  const z=-6.13+i*.26, y=-7.42+i*1.16;
  stroke(art,2.25,"heartwood",.09,[[z,y],[z+2.7,y+.15]]);
}
// Oiled walnut and the fine polished lip of the cover, close to the camera.
for (let i=0;i<5;i++) {
  const y=5.46+i*.58;
  stroke(art,2.54,i===3?"amber":"grain",.093,
    [[-21.93,y],[-20.64,y+.28],[-19.76,y+.26],[-17.06,y+.79]]);
}
stroke(art,3.02,"worn",.088,[[-13.5,9.97],[-11.1,10.02],[-9.4,9.98]]);
stroke(art,3.02,"metal",.12,[[-8.24,5.61],[-3.59,5.62],[-2.51,6.1]]);
for (const z of [-10,-9.68,-9.37,-8.93,-8.6])
  mark(art,3.01,"brushed",[[z,7.99],[z+.12,7.99],[z+.11,8.39],[z,8.46]]);
for (const side of [-1,1])
  shape(art,[[7.16,13.94],[7.16,14.31],[7.28,14.31],[7.28,13.94]],.45,"worn","worn",side*1.18);
// Laminated stock. Follow each bend of the comb and taper every grain
// stripe independently, so its highlight rolls over the wrist in first person.
const comb=[[-37,8.615],[-29,8.735],[-28,8.75],[-24,8.15],[-22,8.25],
  [-20.7,8.614],[-19.55,8.936],[-18.17,9.322],[-17.1,9.622]];
for (const [material,offset,drift,width] of [
  ["woodShine",-1.72,.08,.072],["woodBand",-1.39,.22,.31],["grainDark",-1.21,.19,.068],
  ["grainLight",-.69,.17,.18],["grainDark",-.16,.35,.079],["woodBand",.04,.29,.3],
  ["grainLight",.81,-.29,.14],["grainDark",1.37,-.16,.064]
]){
  let previous;
  for (const [z,y] of comb){
    const x=offset+drift*Math.sin((z+22)*.57)+.06*Math.cos(z*1.72+offset);
    const w=width*(.73+.41*Math.sin(z+offset*2));
    const row=[x-w*.5,x+w*.5].map(u=>[u*.008,(y+.016)*.008,z*.008]);
    if (previous) face(art.mesh,material,[previous[0],row[0],row[1],previous[1]]);
    previous=row;
  }
}
stroke(art,2.536,"grainLight",.16,[[-21.88,6.64],[-19.88,7.54],[-18.71,7.71],[-17.2,8.34]]);
stroke(art,2.551,"grainDark",.21,[[-21.95,5.22],[-19.82,5.07],[-17.2,5.82]]);
for (const sign of [-1,1]){
  top(art,12.95,"grainLight",[[16.41,sign*.77],[19.19,sign*.51],[25.72,sign*.87],[21.2,sign*.9]]);
  top(art,12.95,"grainDark",[[16.44,sign*1.68],[19.83,sign*1.38],[25.75,sign*1.62],[19.24,sign*1.56]]);
}
// Hairline rub marks follow the worn left shoulder of the curved surface.
for(const [start,end,x,width] of [[-12.4,-10.2,-.79,.044],[-8.14,-5.19,-.74,.033],
  [-5.06,-1.11,-.73,.019],[1.9,4.95,-.76,.025],[7.5,8.67,-.75,.031]]) {
  const point=(s,z)=>[s*2.82*.008,(9.98+2.52*(.7+(s+.83)*.7))*.008,z*.008];
  face(art.mesh,"patina",[point(x,start),point(x,end),point(x+width,end-.3),point(x+width*.1,start+.17)]);
}
stroke(art,2.88,"honed",.064,[[-13.03,11.29],[-7.04,11.29],[-6.09,11.22]]);
stroke(art,2.916,"darkSteel",.13,[[-14.46,9.58],[-7.62,9.55],[-6.13,9.62]]);
stroke(art,2.97,"patina",.13,[[-14.16,4.08],[-12.08,3.99],[-9.29,4.04]]);
stroke(art,2.98,"honed",.084,[[-12.85,4.15],[-11.12,4.07]]);
stroke(art,2.98,"patina",.16,[[-5.51,7.97],[-4.18,8.04],[-2.94,8.69],[1.37,8.78]]);
stroke(art,2.99,"honed",.12,[[-3.06,8.79],[-1.71,8.85]]);
for (const z of [-13.08,-12.66,-12.19])
  stroke(art,2.938,"bevel",.16,[[z,8.85],[z+.09,8.48]]);
// The scalloped catch faces the player, with a bright top return.
for (const x of [-.64,0,.64]){
  shape(art,[[-16.58,10.16],[-16.57,10.55],[-16.49,10.59],[-16.46,10.18]],
    .16,"metal","darkSteel",x);
}
export default art;
