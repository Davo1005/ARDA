import { cut, oval } from "./paper.js";

// Morning light moves through three arches. The sun is seen only through the central bay.
const palette={ground:"#e8ba9c",wall:"#c76a53",shade:"#87505b",sky:"#77aab1",sun:"#ffdd82",floor:"#f3d5b3"};
const arch=(ink,x,w,top)=>cut(ink,[[x-w,4],[x+w,4],[x+w,top-6],[x+w*0.75,top-2.2],
  [x+w*0.35,top],[x-w*0.35,top],[x-w*0.75,top-2.2],[x-w,top-6]]);
const patches=[cut("wall",[[-2,-2],[102,-2],[102,32],[-2,32]]),
  arch("shade",16,10,24),arch("sky",17.7,7.5,22.5),arch("shade",51,14,29),arch("sky",53,11,27),
  oval("sun",54.4,15,7.7,7.6,16),arch("shade",85,10,23.5),arch("sky",86.5,7.6,22),
  cut("floor",[[0,0],[100,0],[100,4.3],[0,4.3]]),
  ...[16,51,85].map(x=>cut("shade",[[x-9,4.3],[x+7,4.3],[x+1,0],[x-18,0]]))];
export default {id:"five-seven-sunroom",name:"Sunroom",palette,patches,
  surfaces:{metal:"#9b776c",bevel:"#d4ab90",gripEdge:"#785e59"},
  front:[arch("shade",50,37,27),arch("sky",54,30,25),oval("sun",53,14,17,6.5,16)]};
