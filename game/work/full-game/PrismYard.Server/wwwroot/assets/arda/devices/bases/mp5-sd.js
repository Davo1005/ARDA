import { casting, cheeks, exterior, flutes, grip, shape } from "./exterior.js";

// UX/UI 06. Short wire-like rear outline and an oversized closed cylindrical sleeve.
const art=exterior("mp5-sd");
shape(art,[[-27,-1],[-24,-1],[-20,10],[-22,12],[-26,10]],4,"polymer");
shape(art,[[-24,8],[-6,7],[-6,10],[-23,11]],3.5,"metal");
casting(art,[[-11,5,12,3.6],[-8,4,14,4.8],[4,5,15,5.2],[12,7,13,4.4]]);
casting(art,[[9,5,14,4],[12,3,16,5.5],[27,3,16,5.5],[30,4,15,4.9]],"polymer","inset");
casting(art,[[28,5,14,4.5],[31,4.5,14.5,5],[42,4.5,14.5,5],[43,5.4,13.6,4.3]],"metal","bevel");
grip(art,[[-13,-5,3,3],[-12,-5,4,4,"rubber"],[-5,-2,3.6,3.8],[4,0,4.5,4]]);
shape(art,[[3,6],[8,6],[9,-4],[13,-11],[11,-13],[7,-10],[4,-5]],5.5,"inset");
cheeks(art,[[-7,9],[-3,6],[5,7],[10,10],[7,12],[-5,12]],5.1);
flutes(art,13,6.4,5,2.6,5.5,5.5);
export default art;
