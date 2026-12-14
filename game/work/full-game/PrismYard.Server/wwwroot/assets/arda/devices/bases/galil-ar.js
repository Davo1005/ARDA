import { casting, cheeks, exterior, flutes, grip, roundel, shape } from "./exterior.js";

// UX/UI 06. Tapered slab shoulder, pronounced hanging arc and a low ribbed forebody.
const art=exterior("galil-ar");
casting(art,[[-39,-3,8,3.7],[-36,-3,10,4.7],[-27,1,10,4.2],[-12,6,10,3]],"polymer","inset");
casting(art,[[-14,4,12,3.8],[-10,3,16,5],[7,3,16,5.1],[11,7,14,4.4],
  [27,7,13,4.2],[33,9,12,3]]);
casting(art,[[28,9,13,2.4],[42,9,13,2.4],[45,9,13,2.6]],"metal","bevel");
grip(art,[[-15,-5,2.8,3.2],[-13,-5,4.2,4.1],[-7,-3,3.7,3.9],[4,0,4.4,4.2]]);
shape(art,[[3,6],[11,6],[13,-1],[18,-8],[24,-12],[22,-15],[16,-12],[10,-7],[6,-2]],6.8,"inset","metal");
cheeks(art,[[-9,6],[-6,5],[6,6],[9,10],[5,13],[-8,12]],5.15);
flutes(art,14,8,5,2.5,3.7,4.35);
cheeks(art,[[-35,0],[-34,6.8],[-18,8],[-18.6,6.7],[-31,2.1]],4.77,"graphite");
cheeks(art,[[-10,10],[-7.8,13.2],[3.6,13.3],[6.1,12],[4.1,11],[-6,10.7]],5.55,"graphite");
cheeks(art,[[-7.5,12.5],[-5.7,13.1],[3.6,13],[4.3,12.6]],5.75,"brushed");
for (const z of [-11,-5,5]) roundel(art,z,7.8,.7,.7,11.35,"inset","brushed");
for (const offset of [0,2.1]) {
  cheeks(art,[[5.2+offset,3.6],[6+offset,3.8],[9.7+offset,-3],[15.4+offset,-9.3],[20+offset,-12.5],[15+offset,-10.1],[9+offset,-3.9]],3.56,"metal");
}
shape(art,[[27,11],[30.8,18.8],[33,18.8],[33,11],[31.7,11],[31.6,16],[29,11]],3,"metal","brushed");
shape(art,[[-4,3],[-3,3],[-2.8,-1],[2,-1],[4.4,3.4],[5.3,3.4],[2.9,-2.2],[-3.9,-2.2]],2,"metal");

export default art;
