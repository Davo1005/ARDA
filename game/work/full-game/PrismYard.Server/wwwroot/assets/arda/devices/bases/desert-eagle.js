import { exterior, shape } from "./exterior.js";
import { bevel, pin, steel, stroke } from "./service-detail.js";
import { lower, muzzle, serrations, sights } from "./pistol-detail.js";

// Brushed nickel, a dark rubber palm panel and a stepped ribbed roof.
const art=exterior("desert-eagle",{...steel,tritium:"#ead9ba",skinPanel:"#a4a59e",skinTrim:"#bfbdb5",
  skinFront:"#858a88",metal:"#74777a",bevel:"#bcbdbc",brushed:"#d4d3ce",nickel:"#909290"});
lower(art,{heel:-7.21,waist:-2.8,bottom:-17,nose:23.7,guard:12.7,w:3.98,frame:"nickel",lip:"metal"});
bevel(art,[[-13.9,6,13.95,3.69,.91],[-11.85,5.94,14.87,4.04,1.02],
  [1.72,5.94,14.87,4.04,1.18],[5.63,5.94,12.49,4.04,1.14],
  [21.23,6.32,10.16,4.01,.85],[23.1,6.67,9.71,3.87,.64]],"skinPanel","nickel");
bevel(art,[[3.2,10.53,14.29,2.07,.78],[5.4,9.52,14.74,3.62,1.27],
  [21.83,8.5,14.74,3.67,1.6],[30.3,5.73,14.74,3.41,1.31],
  [31.18,6.24,14.06,3.11,1.14]],"skinPanel","nickel");
serrations(art,4.04,-11.86,7.18,13.68,9,1.64,1.11);
stroke(art,4.08,"graphite",.26,[[1.76,13.73],[5.61,11.46],[21.19,9.37]]);
stroke(art,4.08,"brushed",.19,[[1.86,13.39],[5.61,11.09],[21.19,8.98]]);
for (let i=0;i<8;i++) {
  const z=6.71+i*2.55;
  bevel(art,[[z,14.41,15.25,1.99,.24],[z+1.82,14.41,15.25,1.99,.24]],"metal","nickel");
}
shape(art,[[-14.4,8.03],[-16.17,9.37],[-16.04,12],[-15.07,12.72],[-13.55,12.4],[-13.66,7.55]],
  2.49,"metal","graphite");
pin(art,1.29,-14.97,11.39,.74);
shape(art,[[-11.82,10.57],[-9.94,10],[-5.18,12],[-5.48,12.87],[-10.85,12.47]],
  8.87,"graphite","seam");
pin(art,4.51,-10.61,11.31,.92);
pin(art,4.27,8.33,4.94,.69);
sights(art,-13.9,30,14.8,3.59,6);
muzzle(art,31.18,10.99,2.34);
export default art;
