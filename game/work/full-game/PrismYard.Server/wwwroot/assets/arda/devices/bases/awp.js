import { casting, cheeks, exterior, grip, roundel, shape, turnedSurface } from "./exterior.js";

// UX/UI 06. A long fine nose above a deep flowing stock and raised lozenge-shaped crest.
const art=exterior("awp", {skinPanel:"#595e45",skinTrim:"#74765a",skinFront:"#484d3a", lens:"#38535a"});
casting(art,[[-43,-4,4,3.5],[-40,-5,9,5],[-31,-3,12,4.8],[-21,0,9,3.9],
  [-9,4,12,5.3],[10,3,14,5.5],[30,6,11,4.4],[34,7,10,3.2]],"skinPanel","skinTrim");
turnedSurface(art,12.6,[[-13,2.7],[12,2.65],[20,2.35],[56,1.55],[62,1.55]],"metal","seam");
turnedSurface(art,21.6,[[-18,3.4],[-15,3.6],[-12,2.45],[-2,2.1],[3,2.25],[9,4.3],[13,4.3]],"polymer","lens");
for (const z of [-10,1]) shape(art,[[z,12],[z+3,12],[z+3,21],[z,21]],3.8,"metal");
grip(art,[[-11,-6,2.7,3.4],[-9,-6,4.1,4],[-4,-3,3.8,4.1],[6,0,4.8,4.4]]);
shape(art,[[4,4],[13,5],[12,-5],[4,-5]],7,"inset");
cheeks(art,[[-25,3],[-7,5],[3,6],[7,10],[-8,10],[-22,7]],4.9);

for (const z of [-15.8,-10.8,-3.5,10.5]) {
  const r = z>9 ? 4.45 : z< -15 ? 3.7 : 2.6;
  turnedSurface(art,21.6,[[z,r],[z+1.1,r]],"inset","metal");
}
casting(art,[[-43.8,-4.3,4.2,3.7],[-42.6,-4.4,4.5,3.7],[-41.8,-4,4.9,3.65]],"rubber","inset");
cheeks(art,[[-33,7],[-30,10],[-22,10],[-18,8],[-20,6],[-31,5.5]],5.02,"rubber");
shape(art,[[-2,3],[-1,3],[-1,-1],[3,-1],[4.6,3],[5.6,3],[4,-2.2],[-2,-2.2]],1.7,"metal");

// The bridge returns below the grip, leaving a thumb-sized patch of daylight.
shape(art,[[-34,-1],[-28,1],[-21,-3.2],[-12,-8.3],[-7,-8.5],[-6.6,-10.8],[-13,-11],[-24,-6.3]],7.6,"skinPanel","skinTrim");
shape(art,[[-16.5,12],[-16.5,14.7],[-3,15],[1.5,14],[1.5,12]],5.4,"graphite");
cheeks(art,[[7,6],[24,7],[29,8.5],[27,8.7],[11,7.6]],5,"skinTrim");
cheeks(art,[[-13,10],[-8,12],[6,12.2],[10,11.5],[7,10.8],[-8.5,10.7]],5.5,"graphite");
shape(art,[[-4,22],[-2.8,26],[.8,26],[1.8,22]],4.8,"metal","inset");
for (const z of [-32,-19,-9,11,24]) {
  roundel(art,z,z< -26 ? 2.5 : z<0 ? 6.8 : 8.8,.68,.68,z>18 ? 9.6 : 11.2,"graphite","brushed");
}
for (const z of [16,19.1,22.2,25.3]) cheeks(art,[[z,8.6],[z+.7,8.7],[z+1.6,10.4],[z+.95,10.4]],5.3,"graphite");

export default art;
