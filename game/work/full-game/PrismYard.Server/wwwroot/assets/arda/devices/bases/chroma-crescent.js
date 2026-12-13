import { casting, exterior, grip, roundel, shape } from "./exterior.js";

// UX/UI 06 · unpainted Chroma silhouette study. A rounded inward curl over a tilted palm.
const art=exterior("chroma-crescent");
art.materials.polymer.color="#74766d";
grip(art,[[-13,-3,2.2,2.5],[-11,-2,3.0,3.1],[-4,0,2.7,3.0],[2,1,3.0,3.2],[5,0.5,3.1,3]]);
casting(art,[[-4,4,8,2.2],[-2,3,9,3],[2,3,8,3],[5,4,7,2.1]],"polymer","inset");
shape(art,[[-1,6],[2,7],[1,12],[-2,17],[-8,21],[-13,22],[-14,21],[-8,18],[-4,14],[-2,10]],4.1,"skinPanel","skinTrim");
roundel(art,-1,0,1.2,1.6,6.1,"inset","bevel");
export default art;
