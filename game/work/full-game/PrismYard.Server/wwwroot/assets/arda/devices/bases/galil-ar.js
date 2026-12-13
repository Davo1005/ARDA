import { casting, cheeks, exterior, flutes, grip, shape } from "./exterior.js";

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
export default art;
