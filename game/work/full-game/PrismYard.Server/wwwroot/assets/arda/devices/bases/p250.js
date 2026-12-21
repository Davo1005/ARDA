import { exterior } from "./exterior.js";
import { bevel, pin, steel, stroke } from "./service-detail.js";
import { lower, muzzle, serrations, sights } from "./pistol-detail.js";

const art=exterior("p250",{...steel,tritium:"#ffefbe",skinPanel:"#535456",skinTrim:"#818384",
  metal:"#535456",polymer:"#3e3b33",graphite:"#282927"});
lower(art,{heel:-5.4,waist:-1.5,bottom:-13.62,nose:18.4,guard:10.77,w:3.32,lip:"graphite"});
bevel(art,[[-11.5,6.01,11.84,3.31,.67],[-10.6,5.92,12.53,3.53,.99],
  [11.4,5.92,12.53,3.53,.99],[18.3,5.92,12.53,3.36,1.16],[20.3,6.46,12.04,3.11,1.09]]);
serrations(art,3.53,-10.45,6.86,11.56,8,.47,.86);
serrations(art,3.51,12.5,6.96,11.33,4,.64,.87);
bevel(art,[[-2,10.46,12.68,2.66,.32],[5,10.45,12.68,2.66,.32]],"seam","seam");
bevel(art,[[-1.64,10.89,12.75,2.35,.29],[4.62,10.89,12.75,2.35,.29]],"metal","graphite");
for (let i=0;i<2;i++) stroke(art,3.55,"bevel",.14,[[-2.81,7.34+i*.34],[10.66,7.34+i*.34]]);
pin(art,3.58,6.2,4.71,.85);
sights(art,-11.5,19.33,12.48,3.31,6);
muzzle(art,20.3,9.49,1.76);
export default art;
