import { exterior, shape } from "./exterior.js";
import { bevel, mark, steel, stroke } from "./service-detail.js";
import { lower, muzzle, serrations, sights } from "./pistol-detail.js";

const art=exterior("five-seven",{...steel, tritium:"#f3f1c8", skinPanel:"#434951",
  skinTrim:"#5b626b", polymer:"#37383a", gripEdge:"#4c5054", gripRubber:"#202123"});
art.gripCenter=[0,-.041,-.041];
lower(art,{heel:-8.9,waist:-4.8,bottom:-16,nose:24.65,guard:10.45,lip:"graphite"});
bevel(art,[[-14.2,6.05,12.1,3.3,.66],[-12.8,5.94,12.95,3.66,.84],
  [-5.3,5.94,12.95,3.66,.84],[-3.7,5.94,12.44,3.66,.85],
  [21.9,5.94,12.44,3.66,.84],[24.7,6.1,12.44,3.36,.91],[25.3,6.44,11.86,3.11,.9]]);
serrations(art,3.66,-12.73,6.87,11.98,7,1.13,1.07);
mark(art,3.69,"inset",[[-4.4,7.5],[21.35,7.5],[21.65,8],[-3.4,8]]);
stroke(art,3.72,"bevel",.12,[[-3.7,7.5],[21.31,7.5]]);
bevel(art,[[-2.9,11.5,12.58,2.8,.37],[4.99,11.6,12.58,2.8,.37]],"inset","graphite");
bevel(art,[[-2.56,11.8,12.63,2.46,.25],[4.66,11.82,12.63,2.46,.25]],"bevel","brushed");
for (let i=0;i<3;i++) {
  const z=14.3+i*3.5;
  shape(art,[[z,3.9],[z+.39,2.8],[z+2.24,2.8],[z+2.47,3.92]],6.45,"graphite","polymer");
}
shape(art,[[-4.7,3.63],[-2.2,3.55],[.9,5.32],[-.4,5.6],[-4.8,4.62]],7.91,"metal","bevel");
sights(art,-14.2,24.79,12.89,3.23,6.05);
muzzle(art,25.3,9.49,1.79);
export default art;
