import { grip, shape } from "./exterior.js";
import { stroke, top } from "./service-detail.js";
import { satin, shell, cylinder, paint, pin } from "./rifle-detail.js";

const art=satin("r8-revolver",{
  skinPanel:"#868e90", skinTrim:"#a6abad", skinFront:"#424951",
  steel:"#60696c", chrome:"#b9c0c2", blue:"#293238", silver:"#99a3a5",
  satinFrame:"#7c878e", ridge:"#939b9f", oxide:"#21272c", tritium:"#dadfc2", light:"#e17a42",
  woodHighlight:"#946442", woodGrain:"#3f281a", brassEdge:"#d3a05e",
  walnut:"#67442d", curl:"#8c6041", umber:"#39261c", brass:"#ae8953", red:"#f08349"
});

// A high steel frame over a short backstrap and faceted dark wood grip.
shape(art,[[-11.93,7.28],[-10.56,10.27],[-7.47,13.01],[-5.63,13.69],
  [5.77,13.72],[7.31,12.46],[7.28,4.23],[5.75,2.44],[.12,1.09],[-4.28,1.43],
  [-6.25,3.67],[-7.43,6.74],[-10.61,6.34],[-11.78,6.55]],5.2,"satinFrame","steel");
shape(art,[[-9.49,12.46],[-11.98,14.71],[-11.59,15.26],[-8.17,14.18],
  [-6.09,12.68],[-6.66,10.28],[-8.46,9.79]],2.72,"blue","metal");
paint(art,2.65,[[-9.41,8.23],[-9.02,9.76],[-6.73,10.95],[-5.67,10.68],
  [-5.51,9.21],[-7.38,7.99]],"oxide");
pin(art,-7.48,9.56,.83,2.74);
for(let i=0;i<6;i++){
  const z=-11.58+.52*i,y=15.18-.164*i;
  shape(art,[[z,y-.06],[z+.29,y-.16],[z+.29,y+.11],[z+.08,y+.2]],2.91,"graphite","silver");
}
// The rear silhouette narrows in two stages into the top of the grip.
shell(art,[[-12.66,6.74,7.57,1.78],[-12.37,6.42,8.39,2.26],
  [-11.18,6.36,10.33,2.66],[-9.58,6.61,11.27,2.79],[-8.44,7.02,11.3,2.66]],
  "steel","ridge","satinFrame","metal");
shell(art,[[-12.45,6.51,7.22,1.84],[-12,6.22,7.31,2.23],
  [-9.37,5.98,7.42,2.58],[-7.15,6.14,7.55,2.42]],"blue","metal","steel","metal");
for (let i=0;i<4;i++) {
  const z=-12.26+i*.29, y=8.63+i*.472;
  shape(art,[[z,y-.22],[z+.1,y-.11],[z+.11,y+.15],[z-.03,y+.03]],3.55,"blue","graphite");
}
for(const x of [-1.55,1.55])
  cylinder(art,15.46,[[-7.39,.27],[-7.1,.27]],"inset","tritium",10,x);
pin(art,1.74,2.47,.51,2.89);
shape(art,[[-8.21,5.85],[-7.04,6.39],[-5.01,6.23],[-4.52,5.37],[-6.35,4.95]],
  6.76,"graphite","bevel");
for(const z of [-7.77,-7.29,-6.81,-6.33])
  paint(art,3.42,[[z,5.83],[z+.04,6.08],[z+.22,6.09],[z+.18,5.73]],"silver");
grip(art,[[-14.95,-8.67,3.63,2.7],[-13.61,-8.72,4.49,3.14,"rubber"],
  [-10.62,-7.19,4.34,3.19],[-5.15,-4.28,3.84,2.97],[-2.41,-3.36,3.89,2.77],
  [1.86,-4.11,4.32,2.71],[4.09,-4.31,3.31,2.41]]);
for(const x of [-2.81,2.81]){
  shape(art,[[-12.37,-12.54],[-11.53,-13.38],[-6.44,-13.19],[-4.91,-11.62],
    [-1.24,-4.02],[-1.01,-1.04],[-1.49,.96],[-3.46,2.13],[-5.97,.96],
    [-6.51,-3.67],[-8.76,-8.25]],1.05,"walnut","umber",x);
}
paint(art,3.37,[[-11.17,-12.41],[-8.36,-10.06],[-5.99,-5.69],[-7.61,-10.08]],"curl");
paint(art,3.38,[[-8.87,-12.37],[-7.76,-11.96],[-3.8,-6.34],[-4.55,-8.73]],"umber");
paint(art,3.39,[[-5.68,-4.54],[-5.69,.33],[-4.08,1.34],[-4.79,-1.67]],"curl");
paint(art,3.39,[[-3.48,-5.27],[-2.24,.2],[-1.91,-1.58],[-2.91,-4.97]],"umber");
pin(art,-4.26,-3.42,.78,3.44);
pin(art,-8.38,-11.74,.57,3.44);
for (let i=0;i<5;i++) {
  const z=-11.03+.61*i;
  stroke(art,3.37,i%2?"woodHighlight":"woodGrain",.14,
    [[z,-12.89],[z+1.67,-10.38],[z+2.49,-8.52],[z+2.97,-6.96]]);
}
stroke(art,3.38,"woodHighlight",.12,[[-5.94,-2.09],[-5.46,.35],[-3.84,1.81],[-2.51,.83]]);

// Keep the guard open under the rotating silhouette.
shape(art,[[-.71,-2.89],[3.77,-3.17],[5.93,-2.28],[7.01,-.44],[6.78,1.53],
  [5.55,2.68],[4.66,3.21],[6.15,3.79],[7.81,2.22],[8.17,.24],[7.41,-2.07],
  [5.76,-3.71],[3.74,-4.2],[-.72,-4.01]],1.64,"steel","graphite");
shape(art,[[1.4,1.89],[2.66,1.72],[2.08,.21],[2.31,-1.33],[3.15,-1.97],
  [1.55,-1.74],[.84,-.17]],1.18,"graphite","metal");

// The flutes run along the prop, with a curved return at the end of each
// groove. The same ring vertices carry the grooves into oblique views.
const axis=8.24;
const rings=[[-5.34,4.63,0],[-5.11,4.95,0],[-3.18,4.95,0],
  [-1.68,4.95,.76],[-.42,4.95,1],[3.99,4.95,1],[4.45,4.68,.78]];
const rows=rings.map(([z,r,depth])=>Array.from({length:40},(_,i)=>{
  const a=i*Math.PI/20, radius=r-depth*[.01,.03,.54,.54,.03][i%5];
  return art.mesh.vertices.push([.008*radius*Math.cos(a),.008*(axis+radius*Math.sin(a)),.008*z])-1;
}));
art.mesh.faces.push({indices:[...rows[0]].reverse(),material:"graphite"},
  {indices:rows.at(-1),material:"metal"});
for(let i=0;i<40;i++){
  const j=(i+1)%40;
  const bright=i>0 && i<19;
  for(let s=1;s<rows.length;s++){
    const a=rows[s-1],b=rows[s];
    const material=s===1 || s===6 ? "chrome" : s===2 ? (bright?"steel":"metal") :
      [bright?"silver":"steel","graphite","blue",bright?"chrome":"bevel","steel"][i%5];
    art.mesh.faces.push({indices:[a[i],a[j],b[j],b[i]],material});
  }
}
for(let i=0;i<8;i++){
  const a=(i+.5)*Math.PI/4;
  const x=3.27*Math.cos(a),y=axis+3.27*Math.sin(a);
  // Flat concentric inlays avoid drawing hidden walls behind each ring.
  for(const [z,r,material] of [[-5.38,1.18,"brassEdge"],[-5.41,.96,"brass"],[-5.45,.43,"umber"]]){
    const indices=Array.from({length:10},(_,j)=>{
      const angle=-j*Math.PI/5;
      return art.mesh.vertices.push([.008*(x+r*Math.cos(angle)),.008*(y+r*Math.sin(angle)),.008*z])-1;
    });
    art.mesh.faces.push({indices,material});
  }
  cylinder(art,y,[[4.42,.83],[4.51,.83]],"oxide","recess",8,x);
}
cylinder(art,axis,[[4.38,1.39],[5.37,1.39]],"bevel","metal");
// Thin lips on the brushed drum catch grazing light in first person.
for(const [z,r,finish] of [[-4.88,4.99,"blue"],[-4.73,4.98,"silver"]])
  cylinder(art,axis,[[z,r],[z+.124,r]],finish,"graphite",28);
for(const y of [6.54,9.94])paint(art,4.82,[[-4.37,y-.34],[-3.35,y-.34],
  [-3.12,y+.41],[-4.13,y+.41]],"inset");

// Broad barrel planes keep the illustrated finish legible beside dark vents.
shell(art,[[4.75,5.32,13.67,2.56],[6.09,4.99,13.93,2.94],[23.43,4.99,13.93,2.94],
  [26.78,7.52,13.65,2.61]]);
paint(art,3.01,[[6.68,10.72],[23.23,10.72],[23.23,11.03],[6.58,11.03]],"graphite");
paint(art,3.03,[[6.55,11.11],[23.2,11.11],[23.1,11.34],[6.55,11.34]],"chrome");
for(let i=0;i<5;i++) {
  const z=12.87+2.12*i;
  paint(art,3.03,[[z,6.42],[z+1.18,6.42],[z+1.7,7.61],[z+.52,7.61]],"inset");
}
pin(art,6.86,8.19,.65,3.05);
shell(art,[[-7.25,12.9,14.68,2.01],[4.91,13.14,15,2.09],[26.21,13.12,14.83,1.81]],
  "graphite","bevel","inset","oxide");
for(let i=0;i<7;i++){
  const z=6.14+2.17*i;
  shape(art,[[z,13.78],[z+1.39,13.78],[z+1.16,15.15],[z+.15,15.15]],4.65,"steel","blue");
  top(art,15.166,"silver",[[z+.17,-2.19],[z+.34,-2.19],[z+.38,2.19],[z+.18,2.19]]);
}
shape(art,[[21.49,14.53],[25.02,14.53],[25.16,16.47],[23.18,16.54]],1.26,"graphite","oxide");
paint(art,.67,[[23.08,15.56],[24.47,15.57],[24.48,16.19],[23.36,16.19]],"red");
for(const x of [-1.53,1.53])
  shape(art,[[-7.25,14.41],[-7.14,16.23],[-4.78,16.17],[-3.54,14.28]],1.34,"inset","metal",x);
cylinder(art,11.17,[[26.52,2.17],[27,2.17]],"metal","graphite",14);
cylinder(art,11.17,[[26.98,1.49],[27.08,1.49]],"inset","recess",14);
// Sight rib and side stamp use separate surfaces so finishes keep their artwork.
paint(art,2.14,[[-6.86,13.83],[4.54,14.16],[4.55,14.39],[-6.74,14.08]],"blue");
top(art,15.02,"ridge",[[4.99,-1.36],[5.81,-1.33],[5.83,1.36],[5,1.36]]);
for(const x of [-1.53,1.53]){
  top(art,16.25,"brushed",[[-7.07,x-.48],[-6.9,x-.48],[-6.88,x+.48],[-7.07,x+.48]]);
}
shape(art,[[22.09,15.12],[22.27,15.12],[23.36,16.41],[23.13,16.41]],.82,"red","light");
for(let i=0;i<5;i++){
  const z=12.87+2.12*i;
  stroke(art,3.068,"chrome",.103,[[z-.04,6.42],[z+1.18,6.42],[z+1.69,7.57]]);
}
stroke(art,3.04,"blue",.18,[[6.66,6.03],[21.17,5.97],[22.61,6.32],[25.37,8.89]]);
for(const [z,w] of [[14,.2],[14.43,.33],[14.94,.18],[15.32,.13],[15.67,.39],[16.2,.18]]){
  paint(art,3.06,[[z,9.35],[z+w,9.35],[z+w,9.91],[z,9.91]],"blue");
}
for(const side of [-1,1]){
  const x=side*1.44;
  top(art,14.93,"chrome",[[8.1,x],[19.12,x],[20.21,x-.18*side],[9.2,x-.11*side]]);
}
export default art;
