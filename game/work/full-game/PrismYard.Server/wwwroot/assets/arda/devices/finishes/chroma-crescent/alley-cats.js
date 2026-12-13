import { cut, line, oval, star } from "./paper.js";

const palette = { ground: "#414767", fur: "#e3a764", light: "#f9ddb2", ink: "#382f46", mint: "#a6dbcb" };

const subject=[
  cut("fur",[[5.8,8.1],[5.1,13],[4.9,17.3],[8.1,15.4],[11.1,15.6],[13.5,18.2],[14.0,13.4],[14.1,10.7],[12.5,8.3],[9.4,7.0]]),
  cut("light",[[6.4,9.7],[8.7,10.2],[9.6,9.1],[10.2,10.2],[13.0,10.6],[12.4,8.7],[9.5,7.7],[7.5,8.6]]),
  oval("ink",7.7,12.1,.55,.67,8),oval("ink",11.8,12.6,.56,.65,8),
  cut("ink",[[8.95,10.7],[10.4,10.75],[9.65,9.8]]),
  ...line("light",[[4,10.5],[7,10.0]],.34),...line("light",[[12.2,10.4],[15.5,11.4]],.34),
  star("mint",17.2,16.2,1,1.55,4)
];
for(const [x,y] of [[1.6,4],[4.9,5.4],[16.2,7.4],[19,9]]){
  subject.push(oval("mint",x,y,.58,.69,8),oval("light",x-.45,y+.88,.21,.28,6),oval("light",x+.18,y+1.03,.22,.28,6));
}

const border = [
...line("ink",[[0,23],[10,25],[20,24],[30,26]],.8),
  ...[77,87,94].map((x,i)=>oval("light",x,23-i%2*3,.64,.73,6)),
  ...[4,15,28,74,85,95].map((x,i)=>cut(i%2?"mint":"fur",[[x-2,29],[x+1.1,25],[x+2.3,30],[x,32]]))
];

export default {
  id: "chroma-crescent-alley-cats", name: "Alley Cats",
  along: 52, across: 31, station: 49,
  placement: [-2, 0.2, 0.94], palette, subject, border,
  surfaces: { polymer: "#57506b", rubber: "#39364b", bevel: "#ad9c97" }
};
