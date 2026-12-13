import { casting, cheeks, exterior, grip, roundel, shape } from "./exterior.js";

// UX/UI 06. An asymmetric closed capsule balances a long offset blade-shaped counterweight.
const art=exterior("tec-9");
casting(art,[[-12,6,12,3],[-9,4.5,15,4.8],[3,5,15,5],[9,7,13,3.6]]);
casting(art,[[6,7,14,3.4],[8,6,15,4.6],[21,6,15,4.6],[24,7.5,13.5,3.7]],"metal","bevel");
casting(art,[[-12,2,7,3.8],[-9,1,8,4.5],[5,2,8,4],[10,4,8,3]],"polymer","inset");
grip(art,[[-14,-6,3.0,3],[-13,-6,4.0,4],[-5,-3,3.5,3.8],[4,-1,4.2,4.2]]);
shape(art,[[5,5],[10,5],[14,-17],[13,-20],[8,-18]],5.5,"inset","metal");
cheeks(art,[[-9,8],[-4,6],[3,8],[4,11],[-8,12]],4.95);
for (const z of [10,14.5,19]) roundel(art,z,10.5,1.05,1.25,9.25,"inset","metal");
export default art;
