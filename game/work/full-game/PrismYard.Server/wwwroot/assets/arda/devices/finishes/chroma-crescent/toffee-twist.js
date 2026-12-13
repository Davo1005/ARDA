import { cut, line, oval } from "./paper.js";

const palette = { ground: "#fbddb0", red: "#d66263", caramel: "#a96940", cream: "#fff1c6", pink: "#f2a09a" };

const subject=[];
for(const [i,x] of [-3,2,7,12,17].entries()){
  subject.push(cut("pink",[[x,1.4],[x+2.1,1.1],[x+5.6,17.8],[x+3.8,19.0]]));
  subject.push(cut("red",[[x+1.4,1.2],[x+2.45,1.4],[x+6.0,17.7],[x+5.1,18.3]]));
  subject.push(cut("cream",[[x+2.7,4.1],[x+3.4,6.1],[x+5.3,15.9],[x+4.6,14.7]]));
}

const border = [
...line("caramel",[[0,2.1],[18,2],[40,2],[60,2],[82,2],[100,2.1]],.75),
  ...[8,27,46,65,84].map(x=>oval("cream",x,26,1.2,1.4,6)),
  ...[4,22,40,58,76,94].map(x=>cut("red",[[x-2,26],[x+2,26],[x+4,32],[x,32]]))
];

export default {
  id: "chroma-crescent-toffee-twist", name: "Toffee Twist",
  along: 86, across: 41, station: 50,
  placement: [0, 0, 1], palette, subject, border,
  surfaces: { polymer: "#a77761", rubber: "#7c5351", bevel: "#f2d6b0" }
};
