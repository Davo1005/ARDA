import { cheeks, exterior, grip, roundel, shape } from "./exterior.js";

// UX/UI 06 · S-curved palm with an elongated, slightly swept upper silhouette.
const art=exterior("chroma-fold");
grip(art,[[-15,3,2.4,2.7],[-13,2,3.2,3.1],[-8,-0.4,3.3,3.2],[-3,-1,2.7,2.8],[3,1,3.7,3.3]]);
shape(art,[[-2,1],[2.5,1],[5.5,4],[6,7],[3,6],[-2.2,7]],6.5,"polymer","inset");
shape(art,[[-0.8,5],[4,4],[5.8,13],[5.5,23],[2.2,29],[0.6,29.5],[1.5,23],[1.2,16],[-1.8,8]],4,"skinPanel","skinTrim");
cheeks(art,[[1.4,6],[3.6,6.8],[4.7,14.8],[4.4,22.4],[3.1,19]],2.05,"metal");
roundel(art,1.2,2.7,1.25,1.25,7,"inset","bevel");
export default art;
