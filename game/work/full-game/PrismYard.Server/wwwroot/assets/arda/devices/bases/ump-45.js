import { casting, cheeks, exterior, flutes, grip, shape } from "./exterior.js";

// UX/UI 06. A shallow roof with a triangular open heel and square hanging block.
const art=exterior("ump-45");
shape(art,[[-32,-2],[-29,-2],[-26,9],[-29,13],[-32,12]],4.8,"rubber");
shape(art,[[-30,9],[-9,8],[-7,12],[-30,13]],4.3,"polymer");
shape(art,[[-29,-2],[-26,-1],[-9,7],[-10,9]],3.8,"inset");
casting(art,[[-13,3,13,4],[-10,3,16,5],[8,4,16,5.2],[21,6,14,4.7],[24,7,12,3.6]]);
casting(art,[[22,8,12,2.6],[30,8,12,2.5]],"metal","bevel");
grip(art,[[-14,-5,3,3],[-13,-5,4,4],[-6,-2,3.8,3.7],[5,0,4.5,4.1]]);
shape(art,[[5,6],[11,7],[12,-15],[10,-17],[6,-16]],6.4,"inset","metal");
cheeks(art,[[-9,7],[-6,5],[9,6],[13,11],[10,13],[-8,13]],5.35);
flutes(art,14,8,3,2.4,3,4.85);
export default art;
