import { top, stroke } from "./service-detail.js";
import { grip, shape } from "./exterior.js";
import { satin, shell, cylinder, blued, matte, rail, guard, paint, pin, hoop } from "./rifle-detail.js";

const art=satin("m4a4",{
  skinPanel:"#41454c",skinTrim:"#535c66",skinFront:"#343a43",
  metal:"#424851",graphite:"#272c34",brushed:"#838891",oxide:"#1c2027",
  polymer:"#2b2e33",polymerEdge:"#494d53",polymerShade:"#191b20",polymerPad:"#32353a",
  gunmetal:"#4c535d",smoke:"#333a44",nickel:"#acaba4",steelLip:"#787f8a",white:"#dddcc2",
  edge:"#969a9e",seam:"#111317",recess:"#0c0e13",rubber:"#191a1d",inset:"#1d2127",
  shadow:"#171a20",worn:"#636a72",oil:"#373b45",pewter:"#656972",mark:"#c1bcb2"
});

// The sliding stock has a distinct triangle of daylight below the cheek rest.
cylinder(art,12,[[-29,1.8],[-12,1.8],[-11.7,2.22],[-10.6,2.22]],blued);
shell(art,[[-39,9,14,2.2],[-37,8.5,14.7,2.85],[-22,8.5,14.7,2.85],[-20,9,14.3,2.55]],
  "polymer","polymerEdge","polymerPad","inset");
shape(art,[[-39.2,-.25],[-36.8,-.5],[-35.1,9.5],[-38.3,13.4]],4.7,"polymer","oxide");
shape(art,[[-37.6,-.2],[-35.8,.7],[-21.1,8.7],[-23.9,9.1],[-36.8,2.1]],4.5,"graphite","inset");
shape(art,[[-36.78,3.4],[-34.22,4.89],[-33.44,6.08],[-33.44,9.48],[-36.78,9.6]],4.25,"polymer");
shape(art,[[-34.75,6.98],[-33.46,6.61],[-26,7.1],[-23.97,8.67],[-33,8.84]],4.05,"polymerPad","inset");
stroke(art,2.07,"polymerEdge",.13,[[-33.75,7.09],[-27.12,7.39],[-25.45,8.39]]);
shape(art,[[-40,.2],[-38.8,-.6],[-37.7,.1],[-38,14.4],[-39.3,14.7],[-40,13.8]],5.5,"rubber","inset");
for(let y=1;y<13;y+=1.4)
  paint(art,2.78,[[-39.95,y],[-38.3,y+.2],[-38.3,y+.55],[-39.95,y+.34]],"graphite");
paint(art,2.89,[[-37.2,10.6],[-36,10],[-22.6,10],[-22.6,10.5]],"seam");
paint(art,2.9,[[-37.2,10.65],[-22.6,10.56],[-22.6,10.72],[-37,10.96]],"bevel");
pin(art,-35.03,6.68,1.1,2.15);
shape(art,[[-28.62,6.93],[-25,7.22],[-22.2,9.2],[-26.88,8.5]],5.35,"inset","metal");
cylinder(art,12,[[-13.6,2.18],[-13.2,2.48],[-11.2,2.48]],matte);

// Slim upper with an offset relief on each side, and stepped lower housing.
shell(art,[[-12.1,9.2,14.3,2.1],[-9.6,8.6,15.25,2.7],[12.6,8.6,15.25,2.7],[14,9.3,14.5,2.35]]);
shape(art,[[-11.4,9.1],[-10.8,8],[-6,7.1],[-3.6,5],[6.4,5],
  [6.1,2.5],[14.65,2],[14.9,3.2],[13.4,9.2]],5.15,"skinPanel","metal");
shape(art,[[-11.45,8.8],[-10,8.6],[13.75,8.65],[13.9,9.1],[-10.95,9.3]],5.78,"inset","bevel");
paint(art,2.76,[[-9.45,13.48],[12.5,13.48],[12.45,13.72],[-9.2,13.8]],"bevel");
paint(art,2.77,[[-3.85,10.7],[-3.1,12.78],[7.45,12.78],[8.3,11.9],[7.8,10.7]],"recess");
paint(art,2.8,[[-2.7,11],[7.35,11],[6.9,12.47],[-2.4,12.47]],"graphite");
paint(art,2.82,[[-2.4,12.15],[6.95,12.1],[6.75,12.39],[-2.35,12.39]],"brushed");
shape(art,[[-4.3,9.6],[8.6,9.6],[8.45,10.16],[-4.3,10.16]],5.83,"metal","bevel");
shape(art,[[-7.2,10.1],[-4,10.5],[-5.2,12.6],[-7.4,12.3]],6.3,"graphite","metal");
paint(art,2.62,[[7,3.25],[14.2,3],[13,7.2],[7.5,7.2]],"graphite");
shape(art,[[5.85,2],[14.86,1.42],[15,2.45],[6,3.06]],5.74,"metal","graphite");
for(const [z,y,r] of [[-8.35,9.8,.6],[-3.65,7.36,.77],[4.8,7.43,.64],[11.9,8,.53]])
  pin(art,z,y,r,2.94);
shape(art,[[-4,6.9],[-1,6.33],[-.8,6.92],[-3.5,7.63]],6.19,"oxide","brushed");
shape(art,[[2.5,9.1],[3.5,9.1],[3.5,7.5],[2.6,7.4]],6.1,"metal","inset");

// Moulded grip, open guard and a swept pressed-metal magazine.
grip(art,[[-12.1,-6,3.15,2.28],[-11.35,-6.1,3.55,2.5,"rubber"],[-5,-3.4,3.22,2.12],
  [1,-1.6,3.04,2.34],[5.8,-1.75,3.65,2.51,"inset"]]);
for(const side of [-1,1]){
  shape(art,[[-8.6,-10.6],[-5.63,-10.39],[-2.08,-2.81],[-5.42,-2.65]],.33,"rubber","polymer",side*2.25);
  for(let i=0;i<6;i++){
    const z=-8+i*.48,y=-9.83+i*1.16;
    paint(art,2.46,[[z,y],[z+2.11,y+.12],[z+2.32,y+.43],[z+.19,y+.32]],"graphite",[side]);
  }
}
guard(art,.08,5.3,6.7);
const magazineStart=art.mesh.faces.length;
shape(art,[[6.7,3],[13.7,2.7],[14.2,-4.4],[15.79,-9.8],[17.51,-13.3],[10.4,-15],
  [8.62,-10.8],[7.42,-5.5]],4.3,"graphite","metal");
for(const z of [7.65,9.38,11.11,12.84]) {
  for(const [offset,color,width] of [[0,"seam",.68],[.67,"metal",.19]]){
    const line=[[z,.83],[z+.67,-5.1],[z+1.93,-10.21],[z+3.08,-13.18+(z-7.65)*.23]];
    for(let i=1;i<line.length;i++){
      const [a,b]=line[i-1],[c,d]=line[i],start=a+offset;
      paint(art,2.18,[[start,b],[start+width,b],[c+offset+width,d],[c+offset,d]],color);
    }
  }
}
shape(art,[[10.02,-14.34],[17.35,-12.55],[17.67,-13.64],[10.42,-15.43]],4.74,"oxide","metal");

for (const face of art.mesh.faces.slice(magazineStart)) face.magazine=true;

// Transverse grooves around a rounded handguard. Separately lit rail teeth
// and two open sight profiles carry the silhouette through steep player views.
shape(art,[[-12.8,13.26],[-12.2,14.53],[-10.46,14.94],[-10.46,13.57]],7.38,"metal","inset");
rail(art,-11,12.9,15.09,4.4,13);
// Offset cheeks leave the central sight open in the hand view.
shell(art,[[-11.94,15.65,17.68,2.34],[-11.26,15.65,18.13,2.62],[-6.83,15.65,17.92,2.24]],
  "smoke","steelLip","inset","metal");
hoop(art,-10.13,19.56,1.92,1.04,1.32);
for(const x of [-2.01,2.01]){
  shape(art,[[-11.77,17.14],[-11.35,20.71],[-10.85,21.18],[-9.34,21.18],[-7.06,17.94],[-7.06,17.33]],
    .64,"metal","graphite",x);
}
stroke(art,2.35,"worn",.22,[[-11.24,20.54],[-10.73,20.97],[-9.42,20.97],[-8.12,19.07]]);
stroke(art,2.35,"inset",.26,[[-10.94,20.06],[-9.67,20.06],[-8.78,18.92]]);
const wheel=Array.from({length:16},(_,i)=>[-9.38+1.63*Math.cos(i*Math.PI/8),17.88+1.63*Math.sin(i*Math.PI/8)]);
shape(art,wheel,6.81,"graphite","inset");
pin(art,-9.38,17.88,1.12,3.42);
for(let i=0;i<18;i++){
  const a=i*Math.PI/9;
  const at=r=>[-9.38+r*Math.sin(a),17.88+r*Math.cos(a)];
  stroke(art,3.43,i%3?"metal":"brushed",.115,[at(1.2),at(1.54)]);
}
cylinder(art,12.1,[[12.85,3.25],[13.8,4.24],[15.5,4.24]],matte);
shell(art,[[14.9,8.75,15.43,2.89],[16,8.72,15.47,3.15],[34,8.72,15.47,3.15],
  [35.2,8.82,15.56,3]],"skinPanel","graphite","polymer","skinFront");
const rib=["metal","worn","polymerEdge","metal","inset","shadow","seam","inset"];
for(let i=0;i<12;i++) {
  const z=16.22+i*1.49;
  cylinder(art,12.1,[[z,4.34],[z+.84,4.34]],rib,"shadow",12);
}
rail(art,15.4,34.45,15.85,4.2,11);
shape(art,[[15,8.78],[15.6,7.8],[33.8,7.8],[34.2,8.78]],3.4,"graphite","oxide");
cylinder(art,12.1,[[34.7,3.5],[36.23,3.45],[36.63,2.15]],blued);
shape(art,[[35.3,13],[36.86,13],[39.65,18.22],[39.76,13.15],[41,13.15],[40.79,20.92],
  [39.22,20.92]],2,"graphite","oxide");
for(const x of [-1.26,1.26])
  shape(art,[[39.35,18.8],[40.94,18.78],[40.8,21.98],[39.85,21.87]],.56,"metal","inset",x);
shape(art,[[36.5,10.5],[36.95,8.71],[38.28,8.71],[38.7,10.7]],2,"oxide");
cylinder(art,12.1,[[36,1.64],[38.6,1.64],[39,1.23],[50.4,1.23],[50.7,1.55],[54.6,1.55]],blued);
cylinder(art,12.1,[[53.8,1.95],[54.37,2.12],[59.42,2.12],[60,1.85]],matte,"metal");
cylinder(art,12.1,[[59.96,1.44],[60.07,1.44]],"inset","recess");
for(const z of [38.47,40.08]) pin(art,z,12.1,.37,1.77);
stroke(art,1.03,"metal",.16,[[36.92,13.37],[39.41,18.42]]);
shape(art,[[36.86,9.76],[39.9,9.76],[40.61,10.91],[36.68,10.91]],3.2,"graphite","oxide");
for(const z of [55.2,56.55,57.9])
  paint(art,2.14,[[z,11.41],[z+.67,11.41],[z+.67,12.8],[z,12.8]],"recess");

// Fine edges on the raised housing.
pin(art,-9.3,11.47,.47,2.78);
paint(art,2.78,[[-9.69,13.8],[-7.66,13.84],[3,13.79],[-8.82,13.69]],"edge");
for (let i=0;i<6;i++) {
  const z=8.54+i*.41;
  paint(art,2.67,[[z,5.9],[z+.18,5.9],[z+.18,6.53],[z,6.53]],"brushed");
}
for (const side of [-1,1])
  shape(art,[[-12,17.11],[-12,17.51],[-11.84,17.51],[-11.84,17.11]],
    .52,"white","white",side*1.33);
// Rounded matte cheek rest with a shallow mould seam, a scalloped
// lower edge and tiny edge glints where the material changes.
const cheek=["polymer","polymerPad","polymerEdge","worn","polymerEdge","polymerPad","polymer",
  "graphite","polymerShade","shadow","shadow","seam","seam","shadow","polymerShade","graphite"];
cylinder(art,12.06,[[-38.56,2.68],[-37.45,3.33],[-23.32,3.33],[-21.2,3.13],[-20.54,2.83]],cheek,"polymer",16);
cylinder(art,12.06,[[-22.61,3.34],[-22.42,3.34]],"graphite","polymerShade",16);
for(const side of [-1,1]){
  shape(art,[[-37.01,8.36],[-36.79,11.24],[-22.82,11.24],[-20.65,10.44],[-20.89,8.91],[-22.28,8.36]],
        .58,"polymerPad","polymerShade",side*2.81);
}
stroke(art,3.12,"polymerEdge",.15,[[-36.55,8.55],[-22.53,8.55],[-21.13,9.07]]);
paint(art,3.13,[[-36.31,9.08],[-35.71,10.82],[-23.41,10.82],[-23.98,9.08]],"polymerShade");
for(let i=0;i<12;i++){
  const z=-35.93+i*.996;
  stroke(art,3.153,"polymerPad",.39,[[z,9.14],[z+.52,10.77]]);
  stroke(art,3.169,"metal",.1,[[z+.18,9.27],[z+.67,10.74]]);
}
pin(art,-22.19,9.86,.57,3.12);
stroke(art,2.34,"polymerEdge",.16,[[-36.52,1.21],[-31.22,4.1],[-27.03,6.42]]);
stroke(art,2.39,"graphite",.21,[[-38.26,1.31],[-37.54,5.85],[-37.33,8.2]]);
// A bevelled lock ring separates the warm polymer from cool smoky steel.
cylinder(art,12,[[-14.84,1.83],[-14.61,2.21],[-14.01,2.21]],matte,"smoke",12);
cylinder(art,17.33,[[-11.81,.45],[-11.67,.45]],"gunmetal","inset",8);
stroke(art,1.827,"steelLip",.09,[[-20.01,12.16],[-19.18,12.24],[-16.36,12.26]]);
stroke(art,1.825,"inset",.17,[[-19.77,11.77],[-15.11,11.79]]);
// Interrupt the polish at the corners. Keep raised detail away from the
// broad painted cheeks so the ten panel illustrations remain legible.
stroke(art,2.77,"smoke",.22,[[-9.53,13.22],[-7.55,13.17],[10.96,13.13]]);
stroke(art,2.81,"nickel",.091,[[-8.32,13.66],[-4.51,13.62],[-2.11,13.69]]);
stroke(art,2.85,"nickel",.09,[[3.19,12.39],[5.39,12.42],[6.39,12.31]]);
stroke(art,2.88,"steelLip",.13,[[-3.91,10.56],[7.97,10.56],[8.52,11.38]]);
stroke(art,3.18,"steelLip",.13,[[-7.15,12.16],[-5.53,12.36],[-4.27,10.61]]);
stroke(art,2.95,"nickel",.079,[[-9.41,9.17],[-4.54,9.12],[-3.54,9.05]]);
stroke(art,2.95,"steelLip",.12,[[6.08,2.81],[10.01,2.44],[14.56,2.19]]);
for (const [from,to,count,y] of [[-11,12.9,13,16.16],[15.4,34.45,11,16.92]]){
  for(let i=0;i<count;i++){
    const z=from+(to-from)*i/count;
    top(art,y,i%4===1?"brushed":"metal",[[z+.13,-1.88],[z+.24,-1.87],[z+.28,1.85],[z+.15,1.88]]);
  }
}
top(art,14.95,"brushed",[[-10.74,-3.42],[-10.54,-3.42],[-10.54,-2.36],[-10.66,-2.36]]);
stroke(art,2.65,"steelLip",.13,[[-11.47,16.12],[-9.21,16.13],[-8.14,16.22]]);
for(const z of [-12.46,-12.13,-11.80,-11.47])
  stroke(art,3.72,"steelLip",.11,[[z,13.72],[z+.08,14.13]]);
// Soft edge highlights on the raised side panel. Preserve the painted
// surfaces and the movable magazine as separate parts.
shape(art,[[-4.34,10.04],[-3.47,9.66],[8.05,9.66],[8.66,10.04],[8.32,11.12],[-4.05,11.12]],
  6.05,"oil","metal");
stroke(art,3.04,"worn",.14,[[-3.99,10.88],[8.14,10.88]]);
stroke(art,3.05,"graphite",.24,[[-3.02,10.29],[7.28,10.29]]);
pin(art,-2.87,10.36,.32,3.07);
pin(art,7.4,10.36,.32,3.07);
cylinder(art,10.01,[[-4.75,.32],[-1.87,.32],[-1.74,.27],[4.71,.27],[4.85,.32],[8.83,.32]],blued,"oxide",8,-3.05);
stroke(art,2.98,"mark",.16,[[-4.27,8.16],[-3.48,8.31]]);
stroke(art,2.98,"mark",.16,[[-5.13,7.55],[-4.69,7.65]]);
stroke(art,2.99,"brushed",.14,[[7.02,2.46],[9.94,2.26],[10.71,2.15]]);
export default art;
