import { cut, line, oval } from "../five-seven/paper.js";

// The fold through each wing points back to the moth's pale spine.
const palette = {ground:"#352c47", fern:"#7ab991", silk:"#cfebad", eye:"#e4a273", dusk:"#704566"};
const wings = [
  [[32,15],[26,22],[14,25],[12,20],[17,14],[25,12],[19,10],[21,5],[27,7]],
  [[32,15],[39,22],[50,25],[51,20],[47,15],[40,12],[44,10],[42,5],[36,7]]
];
const patches = [
  ...line("dusk",[[1,8],[10,15],[22,19],[36,17],[55,14],[74,17],[93,23],[102,23]],3),
  ...wings.map(points => cut("fern",points)),
  cut("silk",[[13,23],[18,22],[28,18],[30,15],[20,17]]),
  cut("silk",[[50,23],[46,22],[36,18],[34,15],[43,17]]),
  ...[22.5,41.7].flatMap(x=>[oval("dusk",x,15.8,3,2.8),oval("eye",x,16,1.55,1.5)]),
  oval("silk",32,14,1.45,6), oval("eye",32,20.2,1.5,1.4),
  ...line("silk",[[30.8,21],[28,24],[25,25]],0.7),
  ...line("silk",[[33.2,21],[36,24],[39,25]],0.7),
  ...[60,73,86].map((x,i)=>cut("fern",[[x,15+i],[x+1,19+i],[x+8,23+i],[x+6,18+i]])),
  ...[54,69,83,95].map((x,i)=>oval("eye",x,24-i%2*3,1,1,6))
];
const front = [cut("fern",[[8,24],[45,17],[51,9],[30,11]]),
  cut("silk",[[52,9],[58,18],[94,24],[73,11]]), oval("eye",50,15,3,5)];
export default {id:"m4a4-atlas-moth",name:"Atlas Moth",palette,patches,front,
  surfaces:{metal:"#515363",bevel:"#8a9691",seam:"#302f3d"}};
