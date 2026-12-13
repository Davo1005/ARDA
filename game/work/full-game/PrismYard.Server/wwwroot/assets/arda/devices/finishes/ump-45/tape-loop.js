import { cut, line, oval } from "../five-seven/paper.js";

// Two label windows anchor a cassette. Its loose ribbon runs across the forward flutes.
const palette = {
  ground: "#594c89",
  shell: "#f7c375",
  label: "#efe3c3",
  spool: "#303148",
  ribbon: "#f88386",
};

const patches = [
cut("shell",[[9,8],[12,23],[43,23],[46,19],[43,7],[13,6]]),
  cut("label",[[12,13],[14,20],[41,20],[40,13]]),
  oval("spool",20,16.5,3.25,3.25), oval("spool",34,16.5,3.25,3.25),
  oval("label",20,16.5,1.22,1.22,6), oval("label",34,16.5,1.22,1.22,6),
  cut("spool",[[17,7],[20,11],[34,11],[37,7]]),
  ...line("ribbon",[[43,10],[51,6],[63,7],[71,17],[66,22],[57,20],[59,13],[75,11],[89,17],[102,16]],1.75),
  ...[9,15,21].map(y=>cut("ribbon",[[1,y],[6,y+2],[6,y+3.2],[1,y+1.2]])),
];

const front = [
oval("label",48,15,24,10), oval("spool",48,15,16,7), oval("shell",48,15,7,3.4,6),
  ...line("ribbon",[[59,11],[73,7],[94,11]],2),
];

export default {
  id: "ump-45-tape-loop", name: "Tape Loop", palette, patches, front,
  surfaces: {metal: "#615767", bevel: "#a99690", seam: "#322d41"}
};
