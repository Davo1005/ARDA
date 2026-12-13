import { cut, line, oval, star } from "./illustration.js";

const palette = { ground: "#24434a", paper: "#f0b861", edge: "#e87753", ink: "#324850", cream: "#fff0c9" };

const subject=[
  cut("edge",[[.6,4.4],[18.6,1.9],[20,14.2],[2,17.4]]),
  cut("paper",[[1.3,5.1],[18,2.8],[19.2,13.8],[2.45,16.6]]),
  ...[.21,.46,.71].map(t=>oval("ground",1.5+t*.95,5+t*11,.67,.88,8)),
  ...[.18,.43,.68].map(t=>oval("ground",18.25+t*.9,3.4+t*10.8,.62,.85,8)),
  ...line("ink",[[3.6,7.0],[11.8,5.8]],.52),
  ...line("ink",[[3.8,14.4],[12.2,13.1]],.52),
  star("edge",8.35,10.0,2.75,2.55),
  ...[5.6,7.3,9.0,10.7,12.4].map((y,i)=>oval("ink",14.3+i*.17,y,.27,.30,6)),
  ...line("cream",[[16.8,5.7],[17.3,11.8]],.65)
];

const border = [
cut("edge",[[0,18],[0,24],[17,30],[26,30]]),
  ...line("cream",[[75,1],[85,4],[100,10]],.65)
];

export default {
  id: "mac-10-sideshow-stub", name: "Sideshow Stub",
  placement: [4, 0.3, 1], palette, subject, border,
  surfaces: { rubber: "#33474b", metal: "#667579", seam: "#36394b" }
};
