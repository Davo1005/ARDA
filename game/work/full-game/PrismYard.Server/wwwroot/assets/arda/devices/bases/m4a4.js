import { casting, cheeks, exterior, flutes, grip, shape } from "./exterior.js";

// UX/UI 06. Long narrow skyline, terraced shoulder and three quietly stepped planes.
const art = exterior("m4a4");
casting(art,[[-39,1,9,3],[-36,1,13,4],[-31,3,13,4],[-19,6,11,3],[-12,6,10,3]],"polymer","inset");
casting(art,[[-15,4,14,4],[-9,3,17,5],[6,4,17,5],[13,8,16,4],[31,9,15,3.6],[36,10,14,2.9]]);
casting(art,[[32,11,14,2],[54,11,14,2],[55,11,15,2.7],[60,11,15,2.7]],"metal","bevel");
shape(art,[[4,6],[13,6],[15,-6],[12,-12],[6,-11],[7,-5]],7,"inset","metal");
grip(art,[[-15,-5,3,3,"rubber"],[-13,-5,4,4,"inset"],[-7,-2,3.8,4],[0,0,3.5,3.8],[6,-1,4.5,4]]);
cheeks(art,[[-11,8],[-8,6],[5,7],[10,12],[7,14],[-6,14]],5.1);
flutes(art,14,10.5,5,3.2,2.6,3.85);
shape(art,[[29,15],[31,15],[30,19],[28,18]],3,"polymer");
export default art;
