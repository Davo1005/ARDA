import { casting, cheeks, exterior, roundel, shape } from "./exterior.js";

// UX/UI 06. Full rear pad, long pooled underside and two distinct negative spaces.
const art=exterior("p90");
casting(art,[[-30,-4,7,4.1],[-27,-6,12,5.9],[-21,-4,13,6.7],[-12,4,13,6.1],[-8,7,12,5.3]],"polymer","inset");
casting(art,[[-21,7.5,14,4.7],[-15,5,15,5.8],[4,6,16,6.2],[19,7,15,5.2],[26,8.5,13.5,3.7]]);
casting(art,[[-8,14,16,3],[1,14,18,4.4],[15,14,18,4.2],[21,14,16.5,3.2]],"metal","bevel");
casting(art,[[23,9,13,2.3],[31,9.5,12.5,2]],"metal","bevel");
shape(art,[[-25,-5],[-17,-7],[10,-7],[15,-4],[12,-2],[-15,-3],[-23,0]],8.6,"polymer");
shape(art,[[-10,-4],[-6,-5],[1,7],[-2,9],[-5,7]],7.8,"rubber");
shape(art,[[10,-5],[15,-4],[22,8],[17,10],[13,6]],8.1,"polymer");
cheeks(art,[[-18,9],[-7,7],[7,8],[13,12],[9,13],[-16,12]],6.1);
roundel(art,-23,2,2,2,12.0,"inset","metal");
art.gripCenter=[0,0,-0.035];
export default art;
