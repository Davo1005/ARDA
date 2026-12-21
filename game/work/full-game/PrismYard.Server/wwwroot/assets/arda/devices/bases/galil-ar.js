import { exterior, grip, shape } from "./exterior.js";
import { shell, cylinder } from "./rifle-detail.js";
import { bevel, crescent, fingerLoop, hood, mark, pin, sleeve, steel, stroke, opticGlass, heel, top, aperture } from "./service-detail.js";

const art=exterior("galil-ar",{
  ...steel, skinPanel:"#464b4d", skinTrim:"#646a6c", skinFront:"#353c40",
  polymer:"#282e2e", polymerHighlight:"#414848", polymerEdge:"#4e5453", lens:"#263e47",
  lensLight:"#406774", indicator:"#d1904d", light:"#f2b755",
  fieldPolymer:"#575847", fieldRim:"#737260", fieldShadow:"#303328", fieldEdge:"#918a71",
  cap:"#35404a", gunmetal:"#545c60",
  oxide:"#252a2c", glint:"#c9e6eb"
});

// Open triangular shoulder with a broad cheek pad and a diagonal brace.
bevel(art,[[-39.7,-2.43,9.26,2.36,.64],[-39.34,-2.71,9.52,2.68,.68],
  [-37.78,-2.65,9.39,2.71,.67]],"rubber","graphite");
bevel(art,[[-38.34,-2.28,9.11,2.42,.58],[-36.43,-1.85,9.07,2.38,.56]],
  "polymer","metal");
shape(art,[[-37.69,-2.38],[-37.57,.29],[-17.69,5.49],[-15.92,5.28],
  [-17.12,3.28]],3.32,"inset","polymer");
stroke(art,1.7,"bevel",.22,[[-36.58,-.29],[-17.66,4.76]]);
bevel(art,[[-38.26,6.26,9.19,2.21,.71],[-17.18,6.09,9.46,2.21,.71]],"metal","inset");
bevel(art,[[-37.96,6.29,9.34,2.56,.52],[-36.37,5.91,10.28,2.82,.72],
  [-26.31,5.98,10.33,2.83,.74],[-24.66,6.59,9.67,2.66,.54]],"fieldPolymer","fieldRim");
stroke(art,2.88,"fieldShadow",.34,[[-36.5,6.99],[-25.91,7.07]]);
stroke(art,2.89,"fieldEdge",.11,[[-36.5,7.22],[-25.91,7.25]]);
top(art,10.36,"fieldShadow",[[-35.92,-1.76],[-26.44,-1.76],[-26.72,-1.47],[-36.26,-1.5]]);
top(art,10.37,"fieldEdge",[[-35.64,-1.4],[-26.77,-1.44],[-26.99,-1.34],[-35.82,-1.28]]);
for (let i=0;i<5;i++) {
  const z=-36.07+i*1.87;
  stroke(art,2.89,"fieldShadow",.49,[[z,7.57],[z+1.13,9.16]]);
  stroke(art,2.90,"fieldEdge",.13,[[z+.21,7.37],[z+1.35,8.96]]);
}
shape(art,[[-37.87,.73],[-36.62,1.17],[-31.96,5.92],[-33.77,6.77],[-37.76,3.77]],
  4.21,"metal","graphite");
pin(art,2.49,-37.13,1.88,.63);
bevel(art,[[-18.58,4.1,9.58,2.68,.59],[-17.03,3.63,10.18,3.2,.61],
  [-14.66,3.77,10.16,3.17,.67]],"metal","inset");
for (const y of [3.52,5.84,8.2]) {
  bevel(art,[[-17.42,y,y+2.15,3.33,.48],[-15.53,y,y+2.15,3.33,.43]],"graphite","metal");
}
pin(art,3.36,-16.47,6.91,.66);
// Highlights wrap around the stock shoulder and the worn hinge.
shell(art,[[-21.54,6.14,9.53,2.24],[-21.16,5.89,9.82,2.48],[-20.57,5.9,9.84,2.48]],
  "graphite","metal","gunmetal","inset");
stroke(art,2.25,"inset",.24,[[-24.38,7.46],[-18.76,7.51]]);
stroke(art,2.26,"brushed",.09,[[-24.17,7.67],[-19.26,7.73]]);
top(art,9.48,"inset",[[-24.11,-1.47],[-18.74,-1.47],[-19.08,-1.23],[-23.92,-1.23]]);
top(art,10.39,"brushed",[[-17.25,-2.6],[-17.06,-2.6],[-17.08,2.6],[-17.26,2.6]]);


// Low milled sides, a raised charging handle and stamped relief.
bevel(art,[[-14.95,3.03,10.25,2.83,.54],[-12.98,3.04,10.45,3.02,.43],
  [11.37,3.06,10.44,3.02,.43],[13.61,4.78,10.51,2.91,.49]]);
bevel(art,[[-14.96,9.71,10.22,2.74,.23],[-13.78,9.7,12.52,2.91,1.08],
  [10.83,9.74,12.52,2.9,1.07],[12.15,9.77,11.95,2.81,.75]],"graphite","metal");
mark(art,3.06,"seam",[[-4.68,8.93],[-3.21,9.86],[10.19,9.86],[10.19,8.39],[-3.1,8.39]]);
stroke(art,3.09,"brushed",.2,[[-2.41,9.62],[9.08,9.62]]);
stroke(art,3.07,"bevel",.2,[[-12.84,3.79],[10.63,3.86]]);
mark(art,3.1,"inset",[[-11.65,5.61],[-9.18,7.98],[2.23,7.98],[1.13,6.58]]);
stroke(art,3.15,"metal",.19,[[-11.21,5.57],[1.12,6.51]]);
shape(art,[[-11.44,6.92],[-11.46,7.67],[-4.42,6.14],[-3.72,4.94],
  [-4.53,4.84]],.53,"graphite","metal",3.23);
stroke(art,3.11,"brushed",.12,[[-13.78,9.97],[-11.92,9.95],[-8.32,9.91]]);
stroke(art,3.11,"bevel",.085,[[-11.4,9.66],[-9.1,9.67]]);
stroke(art,3.11,"gunmetal",.1,[[-12.21,8.73],[-11.09,8.96],[-10.08,8.96]]);
stroke(art,3.12,"brushed",.13,[[-7.88,6.29],[-4.64,5.63],[-4.11,5.32]]);
for(let i=0;i<3;i++){
  const z=-1.44+i*.46;
  stroke(art,3.13,i===2?"brushed":"bevel",i%2?.19:.12,[[z,4.53],[z,5.04]]);
}
shape(art,[[6.43,8.55],[6.46,9.96],[6,10.51],[5.65,12.31],[7.51,12.52],
  [7.9,8.55]],1.49,"inset","bevel",3.65);
for (const [z,y,r] of [[-13.7,7.59,.44],[-11.38,7.19,.71],[-9.27,4.86,.38],
  [-3.66,7.17,.4],[4.09,6.28,.59],[10.11,6.89,.39],[10.11,5.27,.39]]) pin(art,3.55,z,y,r);
for (const z of [-9.67,-8.85,-8.03]) stroke(art,3.16,"indicator",.23,[[z,8.28],[z+.18,8.86]]);
grip(art,[[-10.13,-5.96,2.67,2.1],[-9.54,-5.96,2.93,2.31,"graphite"],
  [-8.43,-5.51,2.51,2.21,"metal"],[-5.09,-4.31,2.66,2.24],[-1.44,-3.07,2.47,2.09],
  [1.02,-2.84,2.27,2.03],[3.78,-3.55,3.45,2.25]]);
for (let i=0;i<5;i++) {
  const y=-8.18+i*1.37,z=-6.85+i*.34;
  stroke(art,2.25,"seam",.44,[[z,y],[z+2.89,y+.39]]);
  stroke(art,2.27,"polymerHighlight",.17,[[z,y-.26],[z+2.9,y+.12]]);
}
fingerLoop(art);
// Keep the ribbed shell, folded trim and foot together when the hand moves.
const magazineStart=art.mesh.faces.length;
crescent(art,[[5.99,4.04,6.74,0],[7.29,-4.34,6.49,1.68],
  [10.26,-11.49,5.84,3.31],[12.52,-14.63,5.31,3.91]]);
// The recessed top and polished edges only appear as the glove draws it out.
top(art,4.06,"brushed",[[6.06,-2.21],[12.61,-2.21],[12.61,2.21],[6.06,2.21]]);
top(art,4.08,"recess",[[6.41,-1.87],[12.27,-1.87],[12.27,1.87],[6.41,1.87]]);
top(art,4.09,"metal",[[6.71,-1.54],[11.99,-1.54],[11.99,-.64],[6.71,-.64]]);
top(art,4.1,"worn",[[6.19,-1.81],[6.39,-1.81],[6.39,.73],[6.19,.73]]);
for(const face of art.mesh.faces.slice(magazineStart))face.magazine=true;

// Low daylight optic on a stepped rail. Leave the lens visible at eye height.
bevel(art,[[-13.15,12.16,13.01,1.79,.3],[11.02,12.16,13.01,1.79,.3]],"seam","metal");
for(let z=-12.82;z<10.41;z+=2.62) {
  shape(art,[[z,12.93],[z+.1,13.47],[z+1.17,13.47],[z+1.25,12.93]],4.11,"inset","metal");
  top(art,13.48,"brushed",[[z+.12,-1.91],[z+.29,-1.91],[z+.31,1.91],[z+.14,1.91]]);
}
bevel(art,[[-8.94,13.19,14.1,2.09,.24],[-7.34,13.18,15.27,2.29,.48],
  [1.26,13.18,15.28,2.29,.49],[2.14,13.16,14.21,2.13,.29]],"graphite","metal");
// Two-tone knurled housing, shadowed rim and flared glass.
sleeve(art,16.59,[[-8.31,2.43,"gunmetal"],[-8.11,2.6],[-5.65,2.6,"metal"],
  [-5.39,2.27],[.56,2.27],[1.11,2.81],[3.45,2.81,"metal"],[3.71,2.51]],
  "graphite","recess",12);
aperture(art,-8.5,16.59,2.48,.42,.57);
for(const [z,r,col] of [[-7.14,2.69,"brushed"],[-6.61,2.68,"metal"],[2.54,2.89,"gunmetal"]]){
  sleeve(art,16.59,[[z,r],[z+.22,r]],col,"inset",12);
}
shell(art,[[-3.93,18.22,19.58,1.33],[-3.52,18.18,19.99,1.52],[-1.29,18.18,19.99,1.52],
  [-.91,18.24,19.65,1.33]],"cap","gunmetal","brushed","graphite");
top(art,20.01,"cap",[[ -3.11,-.95],[-2.72,-.95],[-2.13,.95],[-2.52,.95]]);
pin(art,2.39,-2.47,16.59,1.25);
stroke(art,2.54,"indicator",.17,[[-3.43,17.72],[-3.14,17.4]]);


// Individually bevelled vanes separated by slim slots along the fore-end.
bevel(art,[[12.43,4.23,10.93,3.01,.68],[14.27,4.04,11.44,3.24,.71],
  [27.69,4.24,11.42,3.23,.72],[29.46,5.21,11.13,2.83,.71]],"fieldPolymer","fieldRim");
shell(art,[[13.45,11.34,11.64,1.76],[28.37,11.29,11.6,1.77]],
  "fieldShadow","fieldRim","fieldPolymer","fieldShadow");
for (let i=0;i<6;i++) {
  const z=14.04+i*2.3;
  bevel(art,[[z,3.92,8.66,3.54,.61],[z+1.04,3.92,8.66,3.54,.61]],"fieldShadow","fieldPolymer");
  top(art,11.68,"fieldShadow",[[z,-1.34],[z+1.34,-1.34],[z+1.34,1.34],[z,1.34]]);
  top(art,11.7,"fieldEdge",[[z+.03,-1.26],[z+.16,-1.26],[z+.16,1.26],[z+.03,1.26]]);
  mark(art,3.32,"recess",[[z,9.16],[z+.28,10.54],[z+1.41,10.54],[z+1.18,9.16]]);
  stroke(art,3.39,"fieldEdge",.13,[[z,9.12],[z+1.18,9.12]]);
}
bevel(art,[[28.44,4.91,11.36,3.18,.61],[29.53,5.07,11.35,3.03,.59]],"metal","graphite");
sleeve(art,7.81,[[28,1.42],[31.81,1.31],[32.31,1.03],[40.16,1.03],
  [40.27,1.48],[44.67,1.48,"metal"],[45,1.21]],"metal","graphite",10);
sleeve(art,10.62,[[28.87,1.2],[31.37,1.2]],"graphite","bevel",10);
shape(art,[[30.27,7.45],[30.26,11.83],[31.46,13.41],[32.63,13.38],
  [32.92,10.11],[34.45,7.89],[33.78,6.19],[31.11,6.11]],3.11,"inset","metal");
hood(art,32.14,15.97);
pin(art,1.61,31.78,10.89,.46);
for (const z of [40.94,44.31]) {
  sleeve(art,7.81,[[z,1.56],[z+.45,1.56]],"graphite","metal",10);
}
for (let z=41.87;z<44.2;z+=.89) stroke(art,1.54,"seam",.54,[[z,7.08],[z+.36,8.47]]);

opticGlass(art,-8.35,16.59,1.97);
cylinder(art,16.59,[[-8.414,.12],[-8.4,.13]],"indicator","light",8);
cylinder(art,17.57,[[-8.412,.13],[-8.4,.14]],"glint","glint",8,.82);
heel(art,-39.73,-1.84,8.68,1.46);

export default art;
