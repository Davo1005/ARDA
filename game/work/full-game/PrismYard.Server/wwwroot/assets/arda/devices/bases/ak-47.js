import { casting, cheeks, exterior, grip, shape } from "./exterior.js";

// UX/UI 06. Descending shoulder and a long crescent below a split, bellied forebody.
const art=exterior("ak-47");
casting(art,[[-40,-1,7,3.5],[-38,-2,10,4.8],[-31,0,11,4.5],[-21,4,10,3.8],[-12,6,11,3.2]],"polymer","inset");
casting(art,[[-15,4,12,3.8],[-12,3,15,4.8],[2,4,16,5.1],[11,7,14,4], [19,8,13,3.7]]);
casting(art,[[10,7,12,3.7],[14,5,13,5.1],[21,5,14,5.3],[28,8,13,4.1],[30,9,12,3.2]],"polymer","inset");
casting(art,[[26,9,13,2.3],[47,9.7,12.5,2],[50,10,12.5,2.1]],"metal","bevel");
shape(art,[[35,11],[38,11],[37,17],[35,16]],3.1,"metal");
grip(art,[[-14,-6,2.9,3.1],[-13,-6,4.2,4],[-7,-3,3.9,4],[4,0,4.3,4.3]]);
shape(art,[[4,6],[12,7],[13,0],[18,-7],[26,-12],[24,-16],[16,-13],[10,-7],[7,-2]],6.4,"inset","metal");
cheeks(art,[[-11,7],[-6,5],[4,6],[8,9],[5,12],[-10,12]],5.05);
cheeks(art,[[14,8.4],[18,7],[23,7.8],[26,10],[22,11],[16,11]],5.22,"rubber");
export default art;
