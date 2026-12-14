import { casting, cheeks, exterior, grip, roundel, shape, turnedSurface } from "./exterior.js";

// UX/UI 06. Deep rear teardrop, open triangular loop and two floating-looking roof pads.
const art=exterior("aug",{skinPanel:"#656a49",skinTrim:"#7a7c5d",skinFront:"#454c36"});
casting(art,[[-33,-7,8,4],[-30,-8,13,5.2],[-20,-5,14,6.1],[-4,1,14,5.8],
  [10,3,15,5],[24,7,14,3.9],[30,8,12,3]]);
turnedSurface(art,11,[[25,2.3],[29,1.65],[41,1.65],[42,2.05],[46,1.85]],"metal","seam");
shape(art,[[-13,11],[-5,12],[0,19],[-3,20],[-8,15]],5,"inset");
casting(art,[[-9,18,22,2.7],[-8,17,23,3],[7,17,22,3],[9,18,21,2.4]],"metal","bevel");
grip(art,[[-13,-3,3.4,3],[-11,-3,4.1,4],[-5,-1,3.5,3.7],[2,1,4,4],[6,1,4.4,4]]);
shape(art,[[0,-12],[4,-11],[15,2],[13,5],[10,3],[3,-7]],4.5,"polymer");
shape(art,[[17,7],[21,7],[22,-8],[19,-9],[17,-5]],5.5,"rubber");
cheeks(art,[[-27,2],[-16,0],[-5,4],[2,10],[-3,12],[-23,10]],6.05);

shape(art,[[-18,0],[-10,2],[-9,-9],[-12,-12],[-17,-10]],6.2,"inset","metal");
for (let z=-16;z< -10;z+=2) cheeks(art,[[z,-1],[z+.5,-1],[z+.3,-8],[z-.2,-8]],3.16,"metal");

turnedSurface(art,20,[[-10,2.65],[-8.2,2.95],[-5.4,2.25],[4.5,2.2],[8,2.9],[10,2.9]],"graphite","metal");
shape(art,[[-3,12],[0,12],[4,18],[2.3,19]],3.6,"metal");
cheeks(art,[[-21,6.6],[-18.5,9.5],[-7,10],[-5.2,8.6],[-7,7.5],[-18.5,7.15]],6.36,"inset");
cheeks(art,[[-17.7,8.8],[-16.3,9.3],[-8.1,9.3],[-8.5,8.8]],6.56,"brushed");
for (const z of [-24,-13,-2,8]) roundel(art,z,z< -15 ? 3.2 : 6,.72,.72,12.4,"graphite","metal");
cheeks(art,[[-29.5,-2.6],[-28,-3.2],[-27.2,8.2],[-28.5,8.8]],5.25,"rubber");
for (const y of [-8,-5.7,-3.4]) cheeks(art,[[-16.8,y],[-10.4,y+.4],[-10.4,y+.8],[-16.8,y+.45]],3.35,"brushed");

export default art;
