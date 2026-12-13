import { casting, cheeks, exterior, flutes, grip, shape } from "./exterior.js";

// UX/UI 06. Tall cropped box, short front tab and thin inset rectangular heel.
const art=exterior("mac-10");
shape(art,[[-22,7],[-19,7],[-18,16],[-21,16]],3.5,"inset");
shape(art,[[-20,7],[-9,7],[-9,9],[-20,9]],3,"metal");
shape(art,[[-20,14],[-8,14],[-8,16],[-20,16]],3,"metal");
casting(art,[[-12,2,15,4],[-10,1,18,5.4],[8,1,18,5.7],[13,4,16,5],[14,6,14,4]]);
casting(art,[[12,9,13,2.6],[18,9,13,2.5]],"metal","bevel");
grip(art,[[-18,-1,3,3.2],[-17,-1,4.2,4.1],[-8,0,3.9,4.1],[4,0.8,4.2,4.4]]);
shape(art,[[6,3],[12,5],[11,-6],[8,-7],[7,-4]],4.8,"rubber");
cheeks(art,[[-8,6],[-5,3.5],[7,4.5],[10,8],[7,12],[-7,12.6]],5.75);
flutes(art,-8,13,4,2.1,3,5.4);
export default art;
