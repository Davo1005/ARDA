import { stroke } from "./service-detail.js";
import { grip, shape } from "./exterior.js";
import { satin, shell, cylinder, blued, matte, rail, guard, paint, pin } from "./rifle-detail.js";

const art=satin("awp",{
  skinPanel:"#555f3e", skinTrim:"#767f58", skinFront:"#3c4532",
  moss:"#353e28", sage:"#8f9775", under:"#252c21", lens:"#18423f",
  glass:"#0d2028", reflection:"#36665f", glint:"#e5f9ed",
  steel:"#757f86", enamel:"#ded9be", twilight:"#193845",
  graphite:"#282c32", metal:"#424953", bevel:"#69727a", oxide:"#1f2329",
  gunblue:"#303942", gasket:"#121419", rubber:"#1b1b20", rib:"#353840",
  bronze:"#aa8650", olive:"#464f35", shade:"#151a21", bright:"#a7b2b5"
});

// The descending spine, isolated cheek rest and lower return form the stock's
// open thumb silhouette. Its green side planes are the continuous paint field.
shape(art,[[-42,-2.12],[-42,8.6],[-40.9,9.9],[-22.4,9.9],[-18.3,8.7],[-14.6,7.7],
  [-10.5,8.4],[-9,10.2],[26,10.2],[26,4],[17.4,3.69],[1.2,3.2],
  [-3,4.5],[-10.4,4.45],[-13.8,4.29],[-15.8,3.96],[-18.24,2.91],[-19.85,1.5],[-20.6,-.03],[-20.6,-2.91],[-30.7,-2.52],[-33.5,-2.49]],
  5.4,"skinPanel","moss");
shape(art,[[-31.5,-1.8],[-28.82,.22],[-20.3,-.48],[-19.94,-2.14],[-18.9,-3.83],[-17.28,-5.19],
  [-14.83,-5.71],[-12.32,-5.49],[-10.42,-4.64],[-9.04,-2.35],[-5.58,-9.58],
  [-7.4,-10.5],[-14.8,-10.03],[-20.3,-8.76]],5.15,"skinPanel","under");
paint(art,2.63,[[-26.94,-2.11],[-20.07,-5.31],[-14.35,-7.35],[-19.27,-6.61]],"moss");
shell(art,[[-41.9,8.3,9.99,2.84],[-40.7,8.3,10.38,2.93],[-22,8.36,10.38,2.91],[-18.8,7.45,8.63,2.76]],
  "skinTrim","sage","moss","under");
shell(art,[[-38.2,9.68,11.36,2.82],[-36.48,9.77,12.3,3.13],[-25.33,9.71,12.3,3.13],[-23.75,9.9,11.32,2.8]],
  "inset","graphite","polymer","rubber");
shape(art,[[-43.8,-2.42],[-41.24,-2.57],[-41.37,9.6],[-42.86,9.68],[-43.8,8.8]],6.18,"rubber","inset");
paint(art,3.12,[[-42.4,-2],[-42.05,-2.1],[-42.12,9.48],[-42.4,9.43]],"metal");
for(let y=-1.5;y<8.5;y+=1.14)
  paint(art,3.12,[[-43.7,y],[-42.77,y+.1],[-42.77,y+.4],[-43.7,y+.3]],"graphite");
paint(art,2.74,[[-40.85,-1.48],[-34.2,-1.7],[-25.95,-.3],[-22.4,1.41],[-28.8,.14]],"moss");
paint(art,2.77,[[-38.6,7.21],[-23,7.21],[-20,6.48],[-35.2,6.65]],"sage");
for(const z of [-38.1,-24.6,-11.8,2.9,14.45,23.5])
  pin(art,z,z<-32?2.2:5.9,.74,2.81);
for(const z of [-39.1,-37.6])
  paint(art,2.76,[[z,4.78],[z+.59,4.78],[z+.59,6],[z,6]],"under");
grip(art,[[-10.19,-7.7,3.55,2.92],[-8.28,-7.55,3.59,2.9,"moss"],
  [-4.12,-6.61,2.97,2.43,"skinPanel"],[1.28,-5.45,3.41,2.7,"skinPanel"],
  [4.94,-5.76,4.19,2.9,"moss"]]);
guard(art,-2.95,3.92,7.8);
// The foreground renderer separates these faces only during the room's reload.
const magazineStart=art.mesh.faces.length;
shape(art,[[4.16,4],[12.27,4],[12.4,-3.38],[4.78,-3.45]],4.84,"inset","metal");
for(const z of [5.32,6.91,8.5,10.09]) {
  paint(art,2.46,[[z,3.09],[z+.65,3.09],[z+.92,-2.46],[z+.27,-2.46]],"graphite");
}
shape(art,[[4.31,-3.96],[4.26,-3],[12.72,-2.95],[12.77,-3.87]],5.37,"seam","graphite");
for (const face of art.mesh.faces.slice(magazineStart)) face.magazine=true;
shell(art,[[25.6,4,10.35,2.78],[29.96,4.15,10.35,2.81],[30.85,5.13,9.76,2.48]]);
paint(art,2.803,[[.36,8.83],[.73,9.38],[25.63,9.38],[25.63,8.8]],"skinTrim");
paint(art,2.78,[[14,4.56],[15.2,4.13],[25.3,4.43],[25.4,4.83]],"moss");
for (const z of [16.9,18.91,20.92]) paint(art,2.8,[[z,5.5],[z+.58,5.5],[z+.82,6.84],[z+.22,6.84]],"under");

// A short folded rest creates a second thin contour under the fore-end.
shape(art,[[23.18,4.42],[26.2,4.36],[27,2.22],[25.3,1.59],[23.18,2.55]],4.3,"polymer");
for(const x of [-1.4,1.4]) {
  cylinder(art,1.97,[[24,.95],[27,.95],[27.3,.64],[39.34,.64],[39.7,.91],[41.26,.91]],blued,"seam",8,x);
  cylinder(art,.52,[[25.63,.5],[35.5,.5],[35.89,.82],[37.4,.82]],matte,"seam",8,x);
}
pin(art,25.5,2.3,.72,2.46);

// Cool steel above the flat olive chassis.
cylinder(art,11.65,[[-16.9,2.38],[-14,2.38],[-13.6,2.67],[9.12,2.67],[10.52,2.1],
  [16.7,2.1],[17.34,1.55],[30.78,1.55],[57.36,1.07],[58.17,1.07]],blued);
shell(art,[[-12.25,9.89,13.79,2.44],[11.12,9.89,13.79,2.44]],"graphite","metal","oxide","metal");
paint(art,2.54,[[-9,11.24],[-7.33,12.94],[4.42,12.94],[5.16,11.24]],"recess");
paint(art,2.59,[[-8.22,11.69],[-7.52,12.37],[3.6,12.37],[4.87,11.69]],"metal");
shape(art,[[-13.39,11.6],[-11.3,11.41],[-13,7.96],[-14.56,8.18]],1.19,"metal","oxide",3.08);
cylinder(art,7.84,[[-16,1.08],[-15.32,1.62],[-13.68,1.62],[-13.15,1.15]],matte,"inset",10,4.2);
cylinder(art,11.65,[[57.6,1.62],[58.2,2.01],[61.23,2.01],[62,1.64]],matte,"metal");
cylinder(art,11.65,[[61.89,1.12],[62.06,1.12]],"seam","recess");
for(const z of [58.68,59.93])paint(art,2.03,[[z,10.96],[z+.66,10.96],[z+.66,12.34],[z,12.34]],"recess");

// A low bridge with an open gap under the glass. Dark nested rims surround a
// blue-green lens on each end, so the rear face reads in the player's view.
rail(art,-13.78,10.53,14.31,4.25,13);
for(const z of [-9.46,4.2]) {
  shape(art,[[z-2,14.65],[z+1.8,14.65],[z+1.04,16.38],[z+.89,21],[z-.89,21],[z-1.08,16.54]],
    3.86,"oxide","metal");
  pin(art,z,15.72,.7,2.02);
}
const h=21.6;
cylinder(art,h,[[-19.38,3.19],[-18.83,3.52],[-13.63,3.52],[-11,2.12],[6.23,2.12],
  [12.46,4.43],[18.84,4.43],[19.26,4.11]],blued,"oxide",14);
for(const [z,r,len] of [[-18.84,3.57,1.18],[-15.94,3.59,1.47],[-10.48,2.7,1.99],
  [-4.95,2.62,4.31],[3.17,2.7,2.04],[17.73,4.51,1.12]]) {
  cylinder(art,h,[[z,r],[z+len,r]],matte,"graphite",z<0?16:12);
}
// Alternating reflected lines on the eyecup and deeply shaded narrow ribs.
const flutes=Array.from({length:40},(_,i)=>i%2?"shade":i<20?"metal":"graphite");
cylinder(art,h,[[-18.69,3.74],[-16.48,3.74]],flutes,"gasket",40);
cylinder(art,h,[[-16.34,3.67],[-16.13,3.67]],"bronze","oxide",20);
cylinder(art,h,[[-19.73,3.54],[-19.35,3.81],[-18.76,3.81]],matte,"shade",20);
cylinder(art,h,[[12.36,4.5],[12.59,4.5]],"metal","oxide",16);
cylinder(art,h,[[17.21,4.53],[17.49,4.53]],"graphite","oxide",16);
// Split the cap into a recessed base, a fluted edge and a satin crown.
// The near facets pick up alternating sky and shadow as the rifle tilts.
const rings=[[23.25,1.93],[24.4,1.93],[24.69,2.38],[26,2.38],[26.29,2.09]];
const {mesh}=art;
const cap=rings.map(([y,r])=>Array.from({length:12},(_,i)=>{
  const a=(i+.5)*Math.PI/6;
  return mesh.vertices.push([r*Math.cos(a)*.008,y*.008,(-2.6+r*Math.sin(a))*.008])-1;
}));
for(let i=0;i<12;i++){
  const j=(i+1)%12;
  const bands=["inset","seam",i%2?"metal":"polymer","bevel"];
  bands.forEach((material,k)=>mesh.faces.push({
    material,indices:[cap[k][i],cap[k+1][i],cap[k+1][j],cap[k][j]]
  }));
}
mesh.faces.push({material:"graphite",indices:[...cap.at(-1)].reverse()});
for(const [z,y] of [[-9.46,17.5],[4.2,17.5]]){
  paint(art,1.96,[[z-.59,y],[z+.59,y],[z+.59,y+.3],[z-.59,y+.3]],"steel");
}
for(let i=0;i<5;i++){
  const z=-3.86+i*.61;
  paint(art,2.03,[[z,23.41],[z+.19,23.41],[z+.19,i===2?24.27:23.91],[z,i===2?24.27:23.91]],"enamel",[-1]);
}
pin(art,-2.6,h,1.99,2.76);
for(const [z,r,d] of [[-19.74,3.19,-1],[19.26,3.95,1]]) {
  for(const [i,[s,m]] of [[1,"seam"],[.88,"bevel"],[.8,"recess"],[.71,"lens"],[.56,"glass"]].entries()) {
    const edge=z+i*d*.052;
    cylinder(art,h,[[edge-.026,r*s],[edge+.026,r*s]],"oxide",m,d<0?24:14);
  }
  const spec=z+.28*d;
  // Reflected sky across the coated glass. A dark lower crescent remains
  // visible even when the lens is only a few pixels across in first person.
  function reflection(material,depth,points) {
    const indices=points.map(([x,y])=>mesh.vertices.push([x*r*.008,(h+y*r)*.008,(spec+d*depth)*.008])-1);
    mesh.faces.push({material,indices:d<0?indices.reverse():indices});
  }
  reflection("twilight",.01,[[-.61,.02],[-.39,-.27],[.05,-.37],[.53,-.23],[.58,.22],[.22,.49],[-.46,.32]]);
  reflection("reflection",.02,[[-.57,.16],[-.26,.33],[.04,.42],[.4,.39],[.26,.53],[-.02,.6],[-.37,.48]]);
  reflection("sage",.03,[[-.52,.17],[-.17,.32],[.22,.42],[.04,.46],[-.27,.37]]);
  reflection("glint",.04,[[-.43,.24],[-.32,.21],[-.13,.34],[-.22,.36]]);
  reflection("lens",.03,[[-.28,-.4],[.19,-.52],[.46,-.31],[.17,-.36]]);
}
// A reflected point on the objective and the stepped rear cap catch the sky.
cylinder(art,h-.76,[[-20.13,.085],[-20.08,.085]],"glint","glint",6,.86);
cylinder(art,11.65,[[-17.19,2.21],[-16.85,2.21]],"metal","bevel",12);
cylinder(art,11.65,[[-17.29,1.91],[-17.14,1.91]],"graphite","inset",12);
cylinder(art,11.65,[[-17.39,.91],[-17.25,.91]],"seam","metal",10);
cylinder(art,11.65,[[-17.45,.62],[-17.31,.62]],"metal","oxide",8);
// Rounded cheek pad and shallow mould lines catch the light in the close view.
const pad=["graphite","rib","metal","rib","graphite","inset","rubber","rubber","rubber","inset"];
cylinder(art,10.06,[[-39,2.2],[-37.34,3.41],[-25.04,3.41],[-23.48,2.24]],pad,"rubber",16);
for(const z of [-36.94,-25.64])
  cylinder(art,10.06,[[z,3.44],[z+.18,3.44]],"shade","rubber",16);
stroke(art,2.75,"olive",.41,[[-41,7.75],[-23.84,7.75],[-18.96,6.39],[-14.96,6.12]]);
stroke(art,2.77,"sage",.09,[[-39.71,7.86],[-30.16,7.86],[-29.2,7.88]]);
stroke(art,2.79,"under",.26,[[-40.24,-.85],[-31.87,-1.43],[-23.91,-1.22]]);
stroke(art,2.72,"moss",.27,[[-21.62,2.32],[-19.74,3.82],[-17.61,4.62]]);
stroke(art,2.82,"sage",.14,[[3.84,9.75],[15.94,9.76],[16.82,9.72]]);
stroke(art,2.85,"olive",.24,[[10.35,4.1],[17.9,4.43],[23.81,4.55]]);
for(const z of [-33.07,-29.84]){
  pin(art,z,4.68,1.27,2.81);
  stroke(art,2.91,"steel",.12,[[z-.45,5.05],[z+.25,5.29]]);
}
// Dark rings tie both open mounts to the tube.
for(const z of [-9.46,4.2]){
  shape(art,[[z-1.14,19.1],[z-1.02,21.94],[z-.74,22.57],[z+.83,22.57],[z+1.08,21.93],[z+1.1,19.1]],
    5.63,"graphite","gunblue");
  pin(art,z,21.06,.71,2.85);
  stroke(art,2.86,"steel",.12,[[z-.9,22.12],[z-.64,22.39],[z+.6,22.39]]);
}
stroke(art,2.64,"steel",.12,[[-7.65,12.63],[-4.11,12.63],[-3.98,12.68]]);
stroke(art,2.63,"bright",.08,[[.22,12.56],[3.66,12.49]]);
for(const z of [-13.6,-12.39,-11.17])
  stroke(art,2.78,"metal",.14,[[z,11.19],[z+.24,12.31]]);
export default art;
