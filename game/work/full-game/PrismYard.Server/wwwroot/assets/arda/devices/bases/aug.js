import { casting, cheeks, exterior, grip, shape } from "./exterior.js";

// UX/UI 06. Deep rear teardrop, open triangular loop and two floating-looking roof pads.
const art=exterior("aug");
casting(art,[[-33,-7,8,4],[-30,-8,13,5.2],[-20,-5,14,6.1],[-4,1,14,5.8],
  [10,3,15,5],[24,7,14,3.9],[30,8,12,3]]);
casting(art,[[25,9,13,2.6],[42,9,13,2.4],[45,9.5,12.5,2.0]],"metal","bevel");
shape(art,[[-13,11],[-5,12],[0,19],[-3,20],[-8,15]],5,"inset");
casting(art,[[-9,18,22,2.7],[-8,17,23,3],[7,17,22,3],[9,18,21,2.4]],"metal","bevel");
grip(art,[[-13,-3,3.4,3],[-11,-3,4.1,4],[-5,-1,3.5,3.7],[2,1,4,4],[6,1,4.4,4]]);
shape(art,[[0,-12],[4,-11],[15,2],[13,5],[10,3],[3,-7]],4.5,"polymer");
shape(art,[[17,7],[21,7],[22,-8],[19,-9],[17,-5]],5.5,"rubber");
cheeks(art,[[-27,2],[-16,0],[-5,4],[2,10],[-3,12],[-23,10]],6.05);
export default art;
