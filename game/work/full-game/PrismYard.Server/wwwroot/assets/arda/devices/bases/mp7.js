import { casting, cheeks, exterior, flutes, grip, shape } from "./exterior.js";

// UX/UI 06. Compact stepped box with two offset vertical masses; rounded cheek bead.
const art=exterior("mp7");
shape(art,[[-24,2],[-21,2],[-19,11],[-22,13],[-24,11]],4.8,"rubber");
shape(art,[[-22,8],[-8,8],[-8,11],[-22,11]],3,"metal");
casting(art,[[-12,2,13,4],[-9,1,15,5.2],[1,1,15.8,5.7],[16,3,14.8,5.2],
  [22,5,13,4.3],[23,7,11,3.7]]);
casting(art,[[21,7,11,2.7],[27,7,11,2.5]],"metal","bevel");
grip(art,[[-15,-3,3,3.1],[-14,-3,4.6,4.1],[-8,-2,4.0,4.2],[2,0,4.4,4.4]]);
shape(art,[[12,5],[17,6],[16,-9],[13,-11],[10,-8]],6.5,"rubber");
cheeks(art,[[-7,7],[-3,3.5],[8,4.5],[15,8],[13,11],[-5,11.7]],5.6);
flutes(art,5,12,4,2.5,1.8,5.2);
export default art;
