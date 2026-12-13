import { cut, line, oval } from "./illustration.js";

const palette = { ground: "#edd2c6", mint: "#72c6b4", cherry: "#cf4657", cone: "#bd7749", sugar: "#fff4da", choc: "#6f494c" };

const subject=[
  cut("cone",[[6.3,9],[14,9.1],[10.8,1.3]]),
  ...line("sugar",[[7.6,7.8],[12,5.7]],.36),
  ...line("sugar",[[9,5.2],[12.6,7.7]],.36),
  cut("mint",[[5.3,9],[5.3,10.2],[6.2,11.5],[6.2,13.3],[7.8,15],[9.6,15.3],[9.4,17.1],[10.7,18.4],[11.6,16.9],[13.8,15.4],[14.1,13.8],[13.8,13.2],[15.2,11.7],[15.3,9.2],[14.1,8.2],[12.9,8.8],[11.5,8],[9.9,8.9],[8.4,8.1],[7,9]]),
  ...line("sugar",[[6.8,10.4],[8.1,11.4],[12.2,11.6],[13.6,12.3]],.7),
  ...line("sugar",[[7.5,13.45],[9.2,14.1],[11.6,14.3]],.55),
  oval("cherry",12.2,17.4,1.15,1.16),
  ...line("choc",[[12.5,18.2],[12.7,19.4],[13.6,20]],.34)
];

const border = [
...[4,14,23,73,84,94].flatMap((x,i)=>line(i%2?"cherry":"mint",[[x,4+i%3*7],[x+2.4,5.5+i%3*7]],1.5))
];

export default {
  id: "mac-10-sugar-cone", name: "Sugar Cone",
  placement: [-6, 1, 0.95], palette, subject, border,
  surfaces: { rubber: "#70565c", metal: "#9d8983", bevel: "#d9b7a6" }
};
