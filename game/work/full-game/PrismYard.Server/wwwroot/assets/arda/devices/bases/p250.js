import { casting, cheeks, exterior, flutes, grip, shape } from "./exterior.js";

// UX/UI 06. A short, low trapezoidal crown over a forward-leaning matte cheek.
const art=exterior("p250");
casting(art,[[-13,7,12,3.5],[-10,5.5,14,4.8],[-4,6,14.5,5.0],[14,6,13.5,4.8],[19,7.5,12,4.2]]);
casting(art,[[-14,3,8,3.4],[-9,2,8.5,4.5],[5,2,8.5,4.5],[16,4.5,8,3.8]],"polymer","inset");
grip(art,[[-14,-6.5,3.4,3.2],[-13,-6.5,4.8,4.5],[-10,-5.3,4.2,4.5],[-3,-2,3.7,4.1],
  [2,-1.5,4.3,4.1],[5,-2,5.2,4.1]]);
shape(art,[[0,-3],[6,-3],[9,0],[9,4],[7,4],[7,1],[5,-1],[0,-1]],3.8,"polymer");
cheeks(art,[[-3,9],[0,7.5],[13,8],[15,10],[13,11.5],[-2,11.5]],4.96);
flutes(art,-10,8,3,1.9,3.2,4.95);
export default art;
