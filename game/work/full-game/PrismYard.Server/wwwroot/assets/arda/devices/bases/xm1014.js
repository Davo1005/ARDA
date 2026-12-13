import { casting, cheeks, exterior, flutes, grip } from "./exterior.js";

// UX/UI 06. Twin parallel levels end at different lengths above the long palm field.
const art=exterior("xm1014");
casting(art,[[-43,-3,8,3],[-40,-3,11,4.7],[-33,-1,12,4.8],[-16,5,12,3],[-9,6,11,3]],"polymer","inset");
casting(art,[[-15,5,13,4],[-11,4,16,5],[7,5,16,5.2],[14,7,15,4],[51,11,15,2.7],[58,11,15,2.4]]);
casting(art,[[6,4,11,3.5],[10,2.5,12,5],[22,2,12,5],[32,4,11,4],[35,6,10,3.2]],"polymer","inset");
casting(art,[[30,6,10,2.8],[48,6,10,2.8],[53,6.5,9.5,2.6]],"metal","bevel");
grip(art,[[-11,-7,2.7,3.1,"rubber"],[-10,-7,4,4],[-5,-4,3.7,3.8],[1,-1,4,4.1],[7,-3,5,4]]);
cheeks(art,[[-10,8],[-5,6],[5,7],[8,12],[4,13],[-8,13]],5.25);
flutes(art,11,5,6,2.4,4.5,5);
export default art;
