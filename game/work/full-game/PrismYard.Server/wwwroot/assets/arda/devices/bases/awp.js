import { casting, cheeks, exterior, grip, shape } from "./exterior.js";

// UX/UI 06. A long fine nose above a deep flowing stock and raised lozenge-shaped crest.
const art=exterior("awp");
casting(art,[[-43,-4,4,3.5],[-40,-5,9,5],[-31,-3,12,4.8],[-21,0,9,3.9],
  [-9,4,12,5.3],[10,3,14,5.5],[30,6,11,4.4],[34,7,10,3.2]],"skinPanel","skinTrim");
casting(art,[[-13,10,15,3.3],[10,10,15,3.4],[19,10.5,14.5,2.5],[62,11.3,13.7,1.8]],"metal","bevel");
casting(art,[[-16,19,24,3.8],[-12,19.5,23.5,2.8],[1,19.5,23.5,2.7],
  [7,18,25,4.2],[10,18,25,4.2]],"polymer","inset");
for (const z of [-10,1]) shape(art,[[z,12],[z+3,12],[z+3,21],[z,21]],3.8,"metal");
grip(art,[[-11,-6,2.7,3.4],[-9,-6,4.1,4],[-4,-3,3.8,4.1],[6,0,4.8,4.4]]);
shape(art,[[4,4],[13,5],[12,-5],[4,-5]],7,"inset");
cheeks(art,[[-25,3],[-7,5],[3,6],[7,10],[-8,10],[-22,7]],4.9);
export default art;
