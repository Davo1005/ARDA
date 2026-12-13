import { cut, line, oval } from "../five-seven/paper.js";

const palette = {ground:"#9cc1c8", paper:"#fff0c9", post:"#c95c54", blue:"#416584", mark:"#536472"};
const patches = [
  ...Array.from({length:9},(_,i)=>{
    const x=4+i*11.3;
    return cut(i%2?"blue":"post",[[x,23],[x+4.4,23],[x+9,28],[x+4.6,28]]);
  }),
  cut("blue",[[14,7],[16.5,21.4],[43,23],[41,7.6]]),
  cut("paper",[[15.5,8],[18,20.4],[41.5,22],[39.7,8.8]]),
  ...line("post",[[17.8,19.6],[28.9,12.6],[41,21]],1.2),
  ...line("blue",[[16.4,8.7],[25.1,14.6]],0.72),
  ...line("blue",[[31.9,15.1],[39.5,9.2]],0.72),
  oval("mark",53,18,5.4,5,14),oval("ground",53,18,4.6,4.2,14),
  cut("paper",[[51,16],[50,19],[56,20],[55,17]]),
  ...[0,3,6].flatMap(d=>line("mark",[[57,14+d],[66,15+d],[74,14+d],[84,17+d],[94,16+d],[102,18+d]],0.78))
];
const front = [cut("paper",[[12,7],[12,23],[88,23],[88,7]]),
  ...line("post",[[14,21],[50,12],[86,21]],1.65),
  ...line("blue",[[15,8],[36,14]],1.0),...line("blue",[[65,14],[85,8]],1.0)];
export default {id:"m4a4-air-letter",name:"Air Letter",palette,patches,front,
  surfaces:{metal:"#627780",bevel:"#acb6b1",seam:"#394954"}};
