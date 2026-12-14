import { casting, cheeks, exterior, flutes, grip, roundel, shape, turnedSurface } from "./exterior.js";

// UX/UI 06. A single trapezoid of daylight above a long, low body.
const art=exterior("famas");
casting(art,[[-35,-4,8,3.8],[-31,-5,12,5.4],[-20,-2,13,5.8],[-11,1,12,4.8],
  [6,3,13,5.4],[21,6,12,4],[27,7,11,3.4]]);
turnedSurface(art,10,[[22,2.1],[31,1.65],[40,1.45],[41,1.95],[45,1.95]],"metal","seam");
shape(art,[[-23,9],[-16,10],[-13,18],[-17,20],[-19,18]],5.4,"polymer");
shape(art,[[-18,17],[-15,21],[15,21],[19,18],[16,17]],5,"polymer","inset");
shape(art,[[11,18],[17,18],[20,10],[15,10]],5,"polymer");
grip(art,[[-13,-4,3.1,3],[-11,-4,4.1,4],[-6,-2,3.7,4],[5,0,4.3,4.2]]);
shape(art,[[-19,2],[-13,3],[-11,-9],[-12,-11],[-18,-10]],6.6,"inset");
cheeks(art,[[-26,4],[-17,3],[-4,6],[0,9],[-5,10],[-23,9]],5.7);
flutes(art,9,6,4,2.4,3,4.9);

shape(art,[[-3,3],[-2,3],[-1.4,-3],[7,-3],[9.6,4],[10.6,4],[8,-4.2],[-2.8,-4.2]],2,"polymer");

cheeks(art,[[-30,0],[-28,1],[-27.8,8.6],[-29.5,9.1]],5.48,"rubber");
cheeks(art,[[-18,6.5],[-16,9.1],[-5.6,9.7],[-3.8,8.7],[-6,7.2]],5.98,"graphite");
cheeks(art,[[-15.8,8.35],[-14.4,9],[-6.8,9.05],[-7,8.55]],6.18,"brushed");
for (const z of [-24,-9,4]) roundel(art,z,5.9,.7,.7,11.95,"inset","brushed");
for (const z of [-17.3,-15.2,-13.1]) cheeks(art,[[z,0],[z+.5,.1],[z+1,-8.6],[z+.5,-8.7]],3.42,"metal");
for (let z=7;z<20;z+=2.65) cheeks(art,[[z,8],[z+1.4,8.2],[z+1.5,9.3],[z+.3,9.2]],5.38,"graphite");
shape(art,[[-9,18],[-9,21.4],[4,21.4],[4,20.65],[-7.5,20.65],[-7.5,18]],3.8,"brushed");

export default art;
