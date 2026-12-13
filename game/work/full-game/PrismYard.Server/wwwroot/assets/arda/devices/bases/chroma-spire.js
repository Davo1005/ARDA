import { cheeks, exterior, grip, shape } from "./exterior.js";

// UX/UI 06 · upright faceted leaf with a rounded crest and narrow graphite waist.
const art=exterior("chroma-spire");
grip(art,[[-14,0,1.8,2.3],[-12,0,2.7,2.8],[-4,0,2.4,2.6],[3,0.4,2.5,2.6]]);
shape(art,[[-4.3,2],[4,2.1],[4.4,4.1],[0,5],[-4.1,4]],5.8,"polymer","inset");
shape(art,[[-2.8,3.7],[2.9,4],[3.2,17],[1.1,25],[-0.1,25.6],[-1,25],[-2.6,19]],3.5,"skinPanel","skinTrim");
cheeks(art,[[0,5],[2.2,5.2],[2.2,16.8],[0.3,22.7]],1.78,"metal");
export default art;
