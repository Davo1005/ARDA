import { cut, line, oval } from "../p250/illustration.js";

const subject = [
...line("main",[[5,16],[7,17],[8.5,15],[12,5],[14.6,4],[17,5.8],[16,10]],2.25),
  cut("light",[[13,11],[17,13],[19,12],[17,9],[15,8]]),
  ...line("light",[[8.3,14.7],[11.9,5.9]],.63),
  ...[0,1,2].map(i=>oval("shadow",9.7+i*.9,12.2-i*2,.58,.54)),
  cut("shadow",[[2,16],[5.4,17.2],[5.8,16.2],[2.2,15.2]])
];

const border = [
...[6,10,14].flatMap(y=>line("shadow",[[0,y],[15,y+4],[28,y+3]],.64)),
  ...[73,84,93].flatMap((x,i)=>[oval("light",x,9+i%2*4,1.6,1.1),...line("light",[[x+1,9+i%2*4],[x+1,16+i%2*4]],.6)])
];

export default {
  id: "p90-brass-morning", name: "Brass Morning",
  palette: {ground: "#305354", shadow: "#2b3a47", main: "#c58843", light: "#f4d899", spark: "#91beab"},
  placement: [-6, 1, 1.07], subject, border, surfaces: {}
};
