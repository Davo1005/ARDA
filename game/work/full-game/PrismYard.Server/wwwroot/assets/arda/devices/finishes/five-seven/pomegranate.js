import { cut, oval } from "./paper.js";

// UX/UI 06 · Pomegranate Cut. A cut fruit, six irregular arils and two folded leaves.
const palette={ground:"#60263f",rind:"#f16a64",flesh:"#a3234e",pith:"#ffdbac",
  leaf:"#64b8a1",shade:"#28756d",gold:"#f6ac66"};
const crown=cut("rind",[[48,22],[45,30],[50,27],[52,31],[55,26],[59,29],[57,22]]);
const seeds=[[48,16],[54,17],[58,13],[51,11],[46,11],[55,8]].map(([x,y])=>
  cut("pith",[[x-1.9,y],[x-1,y+1.7],[x+1.3,y+1.1],[x+1.7,y-0.8],[x-0.4,y-1.4]]));
const patches=[
  cut("shade",[[0,0],[0,4],[28,13],[39,19],[37,15],[23,7]]),
  cut("leaf",[[13,8],[8,19],[19,17],[28,12],[24,9]]),
  cut("shade",[[13,8],[20,13],[28,12],[24,9]]),
  cut("leaf",[[31,13],[33,24],[45,29],[41,20]]),
  crown,oval("rind",52,14,15.4,11.3,16),oval("pith",52.4,14,12.6,9.5,16),
  oval("flesh",52.4,14,11.7,8.8,14),...seeds,
  cut("shade",[[65,6],[74,12],[100,21],[100,18],[77,10],[68,4]]),
  cut("leaf",[[72,11],[75,20],[90,26],[85,18],[79,13]]),
  cut("leaf",[[82,14],[90,7],[98,7],[92,13]]),
  oval("gold",18,4,1.4,1.3,6),oval("gold",70,24,1.9,1.7,6)
];
export default {id:"five-seven-pomegranate",name:"Pomegranate Cut",palette,patches,
  surfaces:{metal:"#63414a",bevel:"#cc897a",gripEdge:"#685052"},
  front:[oval("rind",50,14,32,12),oval("flesh",50,14,24,9),
    ...[[40,16],[55,17],[48,10]].map(([x,y])=>oval("pith",x,y,4,2,6))]};
