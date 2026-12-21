import { grip, shape } from "./exterior.js";
import { satin, shell, cylinder, blued, matte, guard, pin, paint, hoop } from "./rifle-detail.js";

const art=satin("mp5-sd",{skinPanel:"#343b3f",skinTrim:"#61696c",signal:"#a64a39"});

// Paired flat arms leave the centre of the sliding stock open to the camera.
for(const x of [-2.54,2.54]) {
  shape(art,[[-25.68,8.7],[-24.08,11.13],[-4.1,10.87],[-3.9,8.79]],.74,"graphite","oxide",x);
}
paint(art,2.95,[[-24,10.43],[-12,10.3],[-12,10.64],[-23.82,10.89]],"metal");
shape(art,[[-27,-1],[-24.38,-1.46],[-23,2.7],[-22.64,8.8],
  [-21.28,10.76],[-22.05,12.22],[-26,12.36],[-26.62,7.13]],5.13,"polymer","rubber");
shape(art,[[-27.24,-1.04],[-26.32,-1.04],[-25.5,12.59],[-26.61,12.79]],
  5.78,"rubber","inset");
paint(art,2.62,[[-25.93,1.39],[-24.65,1.47],[-23.65,7.42],[-25.56,6.32]],"seam");
pin(art,-24.42,9.44,.89,2.98);
// Soft rubber ribs wrap across the face towards the player.
for(let i=0;i<13;i++){
  const y=-.47+i*.98, z=-27.24+(y+1.04)*.0455;
  shape(art,[[z-.09,y],[z+.17,y],[z+.19,y+.44],[z-.07,y+.37]],4.92,"polymer","graphite");
}
for(const x of [-2.53,2.53])
  shape(art,[[-27.36,-.66],[-27.19,-.71],[-26.54,12.44],[-26.74,12.43]],.3,"polymer","metal",x);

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
shape(art,[[-5,5.1],[-4.52,6.2],[-2.11,5.66],[-2.23,4.99]],6.16,"oxide","metal");
for(const z of [-3,-2.44,-1.88])
  paint(art,2.99,[[z,6.47],[z+.33,6.47],[z+.46,7.06],[z+.11,7.06]],"signal");
paint(art,2.99,[[-5,6.94],[-4.18,6.94],[-4.18,7.33],[-5,7.33]],"stamp");

grip(art,[[-11.78,-6.25,3.38,2.2],[-10.9,-6.36,3.65,2.44,"rubber"],
  [-8.79,-5.6,3.28,2.23],[-2.8,-3.23,2.91,2.25],[1.82,-2.52,2.97,2.39],[5.36,-2.94,3.83,2.45]]);
guard(art,-.66,5.16,6.28);
shape(art,[[4.63,6.58],[9.57,6.68],[9.92,2.54],[10.85,-3.55],[13.12,-8.43],
  [16.03,-12.35],[11.69,-15.05],[8.43,-10.19],[5.98,-4.18],[4.81,2.18]],3.77,"graphite","inset");
for(const k of [0,1.91]){
  const arc=[[5.95+k,1],[7.02+k,-3.99],[9.45+k,-9.24],[12.24+k,-13.09+1.18*k]];
  for(let i=1;i<arc.length;i++){
    const [a,b]=arc[i-1],[c,d]=arc[i];
    paint(art,1.93,[[a,b],[a+.67,b],[c+.67,d],[c,d]],"inset");
    paint(art,1.95,[[a+.67,b],[a+.88,b],[c+.88,d],[c+.67,d]],"bevel");
  }
}
shape(art,[[11.1,-14.55],[11.61,-15.55],[16.6,-12.36],[16,-11.39]],4.24,"rubber","metal");
shape(art,[[4.25,1.33],[10.47,.97],[10.21,6.23],[4.14,6.04]],4.63,"metal","oxide");
paint(art,2.38,[[5.22,2.12],[9.5,1.89],[9.47,5.13],[5.1,5.13]],"graphite");

// Ribbed polymer grip above a straight, dark cylinder. Its ribs are individual
// bands so their opposite edges catch light in the moving first-person view.
cylinder(art,9.62,[[10.5,4.07],[11.48,4.65],[24.33,4.65],[25.47,4.16]],matte);
for(let i=0;i<13;i++){
  const z=11.72+i*.961;
  cylinder(art,9.62,[[z,4.91],[z+.5,4.91]],matte,"seam",10);
}
cylinder(art,14.27,[[10.4,1.04],[11.28,1.35],[22.68,1.35],[24.66,1.11]],blued);
shape(art,[[12.36,14.11],[12.95,15.56],[16,15.88],[15.9,14.36]],5.88,"graphite","oxide");
cylinder(art,9.62,[[24.88,3.32],[25.82,3.65],[27,3.65],[27.64,3.72],[41.8,3.72],
  [42.39,3.66],[43,3.47]],matte,"graphite",14);
for(const z of [26.6,41.47])
  cylinder(art,9.62,[[z,3.81],[z+.5,3.81]],"oxide","metal",14);
cylinder(art,9.62,[[42.9,2.91],[43.14,2.91]],"oxide","skinFront",14);
cylinder(art,9.62,[[43.1,1.56],[43.24,1.56]],"graphite","recess",12);

// Shadowed rear drum and a separate hood above the handguard.
shape(art,[[-10.78,13.81],[-9.83,16.41],[-6.3,16.41],[-5.2,13.4]],4.42,"inset","graphite");
hoop(art,-8.38,16.54,1.88,.81,2.19);
shape(art,[[23.66,12.64],[24.51,16.24],[25.83,16.24],[26.78,12.54]],3.35,"oxide","graphite");
hoop(art,25.14,17.48,2.2,1.56,1.54);
shape(art,[[24.79,15.89],[25.37,15.89],[25.18,17.57],[24.96,17.57]],.5,"metal","graphite");
export default art;
