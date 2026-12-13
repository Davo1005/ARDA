import { casting, exterior, grip, roundel, shape } from "./exterior.js";

// UX/UI 06. The side medallion cuts a circular silhouette beneath a long flat brow.
const art=exterior("r8-revolver");
casting(art,[[-12,6,10,3],[-8,8,14,4.5],[2,9,16,4.8],[17,10,16,4.1],[27,11,15,3.5]]);
casting(art,[[3,7,11,3],[7,5,12,4],[23,6,11,3.4],[26,8,11,2.8]],"metal","bevel");
roundel(art,-1,8,6.4,6.8,11.7,"metal","inset");
roundel(art,-1,8,4.6,4.8,12,"skinPanel","skinTrim");
roundel(art,-1,8,1.35,1.35,12.4,"inset","bevel");
grip(art,[[-15,-9,3.0,3.2,"rubber"],[-13,-8.5,4.9,4.4],[-9,-6,4.4,4.2],
  [-5,-3.4,3.8,4.1],[-1,-2,3.3,3.8],[5,-3.5,5.3,4.2]]);
shape(art,[[-4,-2],[3,-2],[6,-1],[7,2],[7,7.5],[9,7.5],[9,1],
  [7,-3],[3,-4.5],[-4,-4.5]],3.3,"polymer");
shape(art,[[-12,11],[-8,10],[-6,14],[-11,15]],4,"inset");
export default art;
