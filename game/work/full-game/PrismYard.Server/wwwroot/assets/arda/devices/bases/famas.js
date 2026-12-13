import { casting, cheeks, exterior, flutes, grip, shape } from "./exterior.js";

// UX/UI 06. A single trapezoid of daylight above a long, low body.
const art=exterior("famas");
casting(art,[[-35,-4,8,3.8],[-31,-5,12,5.4],[-20,-2,13,5.8],[-11,1,12,4.8],
  [6,3,13,5.4],[21,6,12,4],[27,7,11,3.4]]);
casting(art,[[22,8,12,2.4],[42,8,12,2.4],[45,8,12,2.7]],"metal","bevel");
shape(art,[[-23,9],[-16,10],[-13,18],[-17,20],[-19,18]],5.4,"polymer");
shape(art,[[-18,17],[-15,21],[15,21],[19,18],[16,17]],5,"polymer","inset");
shape(art,[[11,18],[17,18],[20,10],[15,10]],5,"polymer");
grip(art,[[-13,-4,3.1,3],[-11,-4,4.1,4],[-6,-2,3.7,4],[5,0,4.3,4.2]]);
shape(art,[[-19,2],[-13,3],[-11,-9],[-12,-11],[-18,-10]],6.6,"inset");
cheeks(art,[[-26,4],[-17,3],[-4,6],[0,9],[-5,10],[-23,9]],5.7);
flutes(art,9,6,4,2.4,3,4.9);
export default art;
