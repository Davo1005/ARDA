import { face } from "../../../depot/geometry.js";
import { stroke, top } from "./service-detail.js";
import { grip, shape } from "./exterior.js";
import { satin, shell, cylinder, blued, matte, guard, paint, pin } from "./rifle-detail.js";

const art=satin("tec-9",{
  skinPanel:"#43494e", skinTrim:"#626a71", skinFront:"#42494c",
  bright:"#9fa7a9", brick:"#bf5840", slate:"#38414a", jet:"#1a2027",
  brushed:"#81898e", nickel:"#b2bab9", steelBlue:"#545e68", satin:"#676e74",
  graphite:"#25292f", oxide:"#2e353b", polymer:"#393b3d", polymerEdge:"#515557",
  gripShade:"#1d2124", rubber:"#191d1e", gripLip:"#494e50", paintIvory:"#dedbd1"
});

// Rounded upper with a shallow pressed recess above the polymer waist.
shell(art,[[-11.76,7.19,13.44,2.74],[-10.95,6.54,14.09,3.14],
  [7.64,6.54,14.09,3.14],[9.7,6.93,13.55,2.81]],"skinPanel","skinTrim","graphite","inset");
cylinder(art,10.28,[[-12.24,3.15],[-11.94,3.75],[-10.33,3.75]],blued,"inset",16);
cylinder(art,10.28,[[-12.58,2.49],[-12.25,2.83],[-12.1,2.83]],blued,"graphite",16);
paint(art,3.18,[[-4.1,10.21],[-3.28,11.96],[3.93,11.96],[4.76,11.23],
  [4.57,9.71],[-3.22,9.71]],"recess");
paint(art,3.21,[[-3.14,10.17],[-2.5,11.42],[1.49,11.42],[1.51,10.17]],"metal");
paint(art,3.25,[[-2.5,11.18],[-2.34,11.44],[1.33,11.44],[1.42,11.18]],"bright");
for(const z of [-8.7,-7.61,-6.52])
  paint(art,3.21,[[z,9.62],[z+.55,9.62],[z+1.23,11.97],[z+.68,11.97]],"inset");
pin(art,-9.22,8.19,.66,3.21);
pin(art,6.55,8.24,.6,3.21);
shape(art,[[-6.66,12.03],[-5.53,14.11],[-4.31,14.1],[-4.59,12.29]],3.08,"graphite","metal",-3.36);
cylinder(art,13.46,[[-6.31,1.05],[-4.31,1.05]],matte,"inset",10,-4.8);
shape(art,[[-10.21,13.31],[-10.09,15.46],[-9.79,15.71],[-8.79,15.71],
  [-7.94,14.31],[-7.38,13.87]],4.25,"oxide","metal");
for(const x of [-1.43,1.43])
  shape(art,[[-9.99,15.31],[-9.96,16.51],[-9.63,16.76],[-8.82,16.76],[-8.57,15.37]],
    1.04,"jet","slate",x);

shape(art,[[-11.92,6.68],[-11.82,5.52],[-7.02,3.75],[-5.58,2.54],[-.14,3.28],
  [5.44,3.48],[10.45,4.66],[10.46,7.3],[-10.86,7.46]],5.41,"polymer","rubber");
paint(art,2.79,[[-8.61,6.14],[-7.97,5.65],[8.72,5.73],[9.57,6.25]],"graphite");
pin(art,-4.97,5.09,.53,2.83);
pin(art,2.89,5.01,.55,2.8);
paint(art,2.84,[[.89,4.59],[1.55,4.59],[1.55,5.09],[.89,5.09]],"brick");

// The offset palm and straight forward magazine leave an open guard.
grip(art,[[-13.92,-6.12,3.37,2.4],[-13.12,-6.23,3.88,2.66,"rubber"],
  [-11.72,-5.94,3.41,2.45],[-2.17,-3.05,3.12,2.25],[2.9,-2.5,3.65,2.44],
  [4.79,-3.02,4.33,2.65]]);
for(const x of [-2.35,2.35])
  shape(art,[[-8.7,-12],[-3.58,-12],[-.52,-1.34],[-5.27,-1.34]],.43,"inset","rubber",x);
for(let n=0;n<9;n++){
  const z=-7.98+.31*n,y=-11.11+1.05*n;
  paint(art,2.59,[[z,y],[z+3.78,y],[z+3.98,y+.45],[z+.16,y+.45]],"graphite");
}
guard(art,-.57,3.71,6.16);
// All three groups of faces move together, leaving the well on the frame.
const magazineStart=art.mesh.faces.length;
shape(art,[[4.92,5.69],[10.02,5.51],[12.58,-18.74],[7.67,-18.28]],
  3.92,"graphite","inset");
shape(art,[[7.21,-17.86],[13,-18.32],[12.94,-19.68],[7.18,-19.33]],4.55,"oxide","metal");
// A brushed border and shadow follow the sloping top. The housing hides
// these surfaces until the hand lowers the magazine into view.
function rim(material,offset,outline) {
  face(art.mesh,material,outline.map(([z,x])=>
    [x*.008,(5.69-(z-4.92)*.0353+offset)*.008,z*.008]));
}
rim("satin",.025,[[5.06,-1.89],[9.87,-1.89],[9.87,1.89],[5.06,1.89]]);
rim("recess",.05,[[5.4,-1.5],[9.54,-1.5],[9.54,1.5],[5.4,1.5]]);
rim("steelBlue",.075,[[5.71,-1.26],[9.26,-1.26],[9.26,-.52],[5.71,-.52]]);
rim("bright",.1,[[5.14,-1.56],[5.29,-1.56],[5.29,.83],[5.14,.83]]);
for (const face of art.mesh.faces.slice(magazineStart)) face.magazine=true;
shape(art,[[4.19,.24],[11.16,-.32],[10.96,6.16],[4.05,6.31]],5.22,"polymer","oxide");
shape(art,[[3.98,-.38],[11.63,-.73],[11.52,.48],[3.96,.92]],5.59,"inset","graphite");
const magazineDetails=art.mesh.faces.length;
for(const z of [5.74,8.8]){
  paint(art,2.01,[[z,-1.13],[z+.42,-1.13],[z+2.22,-17.86],[z+1.8,-17.86]],"metal");
}
for(let i=0;i<6;i++)pin(art,8.07+i*.28,-2.17-i*2.57,.39,2.04);
for (const face of art.mesh.faces.slice(magazineDetails)) face.magazine=true;

// The elliptical windows have a dark return behind each opening. The inner
// silhouette is visible through them when the artwork turns in the player's view.
const h=10.31;
cylinder(art,h,[[8.44,1.72],[23.92,1.72]],"seam","graphite");
cylinder(art,h,[[8.34,3.82],[9.09,4.09],[10.09,4.09]],blued);
cylinder(art,h,[[21.54,3.81],[22.1,3.81],[22.76,3.2]],blued,"skinFront");
cylinder(art,h,[[22.6,2.12],[23.95,2.12]],"oxide","graphite");
cylinder(art,h,[[23.82,1.34],[24.05,1.34]],"oxide","recess");
const corners=[[-.5,-.5],[0,-.5],[.5,-.5],[.5,0],[.5,.5],[0,.5],[-.5,.5],[-.5,0]];
const sleeve=["slate","metal","bevel","steelBlue","slate","oxide","inset","oxide"];
for(let i=0;i<8;i++){
  for(let j=0;j<4;j++){
    const point=(u,v,r)=>{
      const angle=(i+u)*Math.PI/4;
      return art.mesh.vertices.push([.008*r*Math.cos(angle),.008*(h+r*Math.sin(angle)),
        .008*(10.02+2.9*(j+.5+v))])-1;
    };
    const border=corners.map(([u,v])=>point(u,v,3.67));
    const aperture=r=>corners.map(([u,v])=>{
      const length=Math.hypot(u,v);
      return point(.364*u/length,.373*v/length,r);
    });
    const edge=aperture(3.67), shadow=aperture(3.19);
    for(let a=0;a<8;a++){
      const b=(a+1)%8;
      art.mesh.faces.push({material:sleeve[i],indices:[border[a],border[b],edge[b],edge[a]]},
        {material:a===0||a===1?"brushed":a===7?"metal":"recess",indices:[edge[a],edge[b],shadow[b],shadow[a]]});
    }
  }
}
shape(art,[[19.51,13.46],[20.49,15.91],[21.22,15.92],[21.63,13.56]],1.23,"jet","metal");

// Rear-facing concentric chamfers and a single recessed cap. Varying
// the finish along each arc breaks up the reflections at hand scale.
function back(z,material,points) {
  face(art.mesh,material,points.map(([x,y])=>[x*.008,y*.008,z*.008]));
}
const axis=10.28;
function polar(radius,index){
  const a=index*Math.PI/8;
  return [radius*Math.cos(a),axis+radius*Math.sin(a)];
}
for (let i=0;i<16;i++){
  const rim=(z,outer,inner,material)=>back(z,material,[
    polar(outer,i),polar(inner,i),polar(inner,i+1),polar(outer,i+1)]);
  rim(-12.603,2.49,2.24,i<6?"brushed":i<9?"satin":"jet");
  rim(-12.622,2.24,2.02,i%2?"gripShade":"recess");
  rim(-12.639,1.99,1.78,i<8?"slate":"satin");
  if(i%2===0)rim(-12.264,3.11,2.88,i<8?"metal":"seam");
}
for(const [z,r,mat] of [[-12.65,1.79,"seam"],[-12.667,1.52,"oxide"],[-12.688,.93,"recess"],
  [-12.701,.75,"satin"],[-12.719,.61,"metal"]])
  back(z,mat,Array.from({length:16},(_,i)=>polar(r,i)));
back(-12.74,"recess",[[-.66,10.36],[.52,9.94],[.64,10.22],[-.56,10.61]]);
back(-12.756,"bright",[[-.62,10.31],[.47,9.91],[.55,9.97],[-.65,10.4]]);
for(const s of [-1,1]){
  back(-12.69,"jet",[[s*.86,9.83],[s*1.34,9.82],[s*1.45,10.27],[s*1.32,10.72],[s*.88,10.67]]);
  back(-9.999,"paintIvory",[[s*1.24,15.91],[s*1.62,15.91],[s*1.62,16.37],[s*1.24,16.37]]);
  top(art,16.782,"satin",[[-9.59,s*.99],[-9.44,s*1.01],[-9.38,s*1.86],[-9.61,s*1.86]]);
}
back(-10.24,"jet",[[-1.92,14.38],[1.92,14.38],[1.91,15.41],[-1.94,15.41]]);
for(const y of [14.49,14.85,15.21])
  back(-10.26,"metal",[[-1.78,y],[1.75,y],[1.73,y+.13],[-1.75,y+.13]]);
face(art.mesh,"paintIvory",[[-.24,15.19],[.24,15.19],[.24,15.86],[-.24,15.86]].map(
  ([x,y])=>[x*.008,y*.008,(19.47+(y-13.46)*.4)*.008]));
// A rounded pressed spine and alternating rubbed lands across the upper.
// None of the strips cover the printed side panels or perforations.
cylinder(art,11.97,[[-9.86,2.43],[7.69,2.43],[8.74,2.21]],blued,"oxide",12);
for(const side of [-1,1]){
  top(art,14.421,"slate",[[-7.29,side*.18],[7.21,side*.16],[7.39,side*.32],[-7.1,side*.31]]);
  top(art,14.127,"steelBlue",[[-9.71,side*1.43],[7.68,side*1.41],[7.22,side*1.86],[-9.24,side*1.81]]);
  top(art,14.14,"bright",[[-7.04,side*1.48],[4.54,side*1.59],[3.27,side*1.72],[-6.13,side*1.62]]);
}
for(const z of [-11.42,-10.94])
  cylinder(art,10.28,[[z,3.79],[z+.14,3.79]],"slate","metal",16);
cylinder(art,13.46,[[-6.49,1.13],[-6.04,1.13]],blued,"jet",10,-4.8);
for(const [z,r,mat] of [[-6.52,.91,"satin"],[-6.54,.73,"slate"],[-6.57,.43,"jet"]])
  back(z,mat,Array.from({length:10},(_,i)=>[-4.8+r*Math.cos(i*Math.PI/5),13.46+r*Math.sin(i*Math.PI/5)]));
stroke(art,3.219,"satin",.16,[[-4.18,10.03],[-3.31,9.55],[4.7,9.55],[4.91,10.59]]);
stroke(art,3.223,"steelBlue",.17,[[-3.19,12.16],[3.71,12.16],[4.41,11.75]]);
stroke(art,3.231,"nickel",.106,[[-2.14,11.51],[-.88,11.54],[1.33,11.49]]);
for(const z of [-2.29,-1.84,-1.39,-.94])
  stroke(art,3.256,"slate",.23,[[z,10.17],[z+.16,10.93]]);
for(const z of [-8.7,-7.61,-6.52]){
  stroke(art,3.227,"brushed",.125,[[z+.58,9.62],[z+1.27,11.98]]);
  stroke(art,3.241,"seam",.19,[[z+.24,9.88],[z+.82,11.95]]);
}
stroke(art,3.227,"slate",.27,[[-10.08,8.92],[-3.71,8.91],[1.43,8.61],[6.04,8.72]]);
stroke(art,3.23,"satin",.08,[[-9.22,9.11],[-3.72,9.11],[-.61,8.91]]);
stroke(art,3.231,"metal",.14,[[5.41,12.41],[6.55,12.39],[7.26,11.62],[7.4,9.38]]);
for(const [z,width] of [[.7,.29],[1.14,.12],[1.53,.31],[2.16,.17],[2.61,.34],[3.29,.15],[3.68,.31]])
  paint(art,3.241,[[z,7.89],[z+width,7.89],[z+width,8.25],[z,8.25]],"brushed");
// Soft moulded lower, steel catch, and a lip around the offset magazine.
stroke(art,2.85,"polymerEdge",.15,[[-11.43,5.62],[-7.39,4.22],[-5.35,3.69],[3.97,3.91]]);
stroke(art,2.86,"gripShade",.22,[[-10.96,6.78],[-7.1,6.63],[8.42,6.61]]);
stroke(art,2.865,"gripLip",.11,[[-10.18,6.57],[-5.31,6.44],[5.48,6.44]]);
shape(art,[[-4.86,4.75],[-5.43,5.43],[-6.97,5.64],[-7.41,5.12],[-6.91,4.83]],
  5.97,"oxide","graphite");
for(const z of [-6.81,-6.39,-5.97])
  stroke(art,3.01,"brushed",.11,[[z,5.03],[z+.14,5.4]]);
stroke(art,2.675,"gripShade",.21,[[4.82,.88],[5.27,3.98],[9.72,4.14],[10.36,.63]]);
stroke(art,2.686,"polymerEdge",.12,[[5.3,.98],[5.63,3.72],[9.36,3.87],[9.92,.76]]);
for(const y of [1.38,2.15,2.92])
  stroke(art,2.71,"gripShade",.31,[[5.9,y],[9.16,y+.09]]);
stroke(art,2.834,"satin",.12,[[4.26,.1],[10.98,-.31]]);
const magazineEdges=art.mesh.faces.length;
stroke(art,2.058,"slate",.19,[[6.46,-1.13],[8.21,-17.71]]);
stroke(art,2.063,"brushed",.09,[[6.28,-1.41],[8.06,-17.52]]);
stroke(art,2.327,"steelBlue",.19,[[7.61,-18.97],[12.69,-19.26]]);
for (const face of art.mesh.faces.slice(magazineEdges)) face.magazine=true;
stroke(art,2.617,"gripLip",.16,[[-8.32,-11.78],[-5.11,-1.63],[-.91,-1.63],[-3.71,-11.91]]);
for(let i=0;i<9;i++){
  const z=-7.98+.31*i,y=-11.11+1.05*i;
  stroke(art,2.608,"gripLip",.12,[[z+.09,y+.41],[z+3.83,y+.41]]);
}
pin(art,-3.11,-.41,.53,2.47);
stroke(art,.883,"satin",.12,[[.33,-.17],[4.29,-.18],[4.95,.33]]);

// The sleeve's slim rolled lips stop short of the vent openings.
cylinder(art,h,[[9.71,4.148],[9.91,4.148]],blued,"metal",10);
cylinder(art,h,[[21.92,3.87],[22.08,3.87]],blued,"oxide",10);
stroke(art,3.241,"nickel",.094,[[-9.63,12.86],[-6.27,12.94],[-4.31,12.87]]);
stroke(art,3.238,"brushed",.113,[[-3.49,7.57],[-.67,7.6],[1.71,7.57]]);
stroke(art,2.843,"gripLip",.125,[[4.51,.75],[10.99,.33]]);
stroke(art,2.666,"gripShade",.22,[[-8.44,-11.64],[-3.9,-11.63]]);

export default art;
