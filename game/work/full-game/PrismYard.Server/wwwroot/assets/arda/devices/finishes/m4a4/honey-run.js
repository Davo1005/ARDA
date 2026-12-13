import { cut, line, oval } from "../five-seven/paper.js";

const palette = {ground:"#f3cb62", wax:"#e29a38", pollen:"#f7ae34", ink:"#392d38", wing:"#fcf0cc"};
function comb(x,y) {
  const edge=[[x-4,y],[x-2,y+3],[x+2,y+3],[x+4,y],[x+2,y-3],[x-2,y-3],[x-4,y]];
  return line("wax",edge,0.72);
}
const patches = [
  ...[54,66,78,90].flatMap(x=>[...comb(x,16),...comb(x+6,21)]),
  ...line("wing",[[1,8],[8,11],[15,11]],1.2),
  oval("ink",29,14,9,5.6,14),
  cut("pollen",[[22,16],[24,18.2],[26,19],[24.5,9.5],[22.5,10.8]]),
  cut("pollen",[[29,19.3],[32.5,19],[30.4,8.7],[27.9,8.8]]),
  oval("ink",37.6,15.2,4.1,3.8), oval("wing",38.5,15.8,0.95,1),
  cut("wing",[[28,18],[22,20],[19,24],[21,26],[26,25],[31,19]]),
  cut("wing",[[31,18.7],[29.5,24],[32,27],[35,25.3],[35,22]]),
  ...line("ink",[[39,18],[41,21],[44,21]],0.85),
  ...line("ink",[[23,13],[18,14]],1.1),
  ...line("wax",[[43,11],[50,9],[53,11]],0.9)
];
const front = [oval("ink",49,15,29,7.5),cut("pollen",[[30,20],[39,22],[35,8],[27,10]]),
  cut("pollen",[[46,22],[55,22],[51,8],[43,8]]),oval("wing",68,16,3.5,2)];
export default {id:"m4a4-honey-run",name:"Honey Run",palette,patches,front,
  surfaces:{metal:"#75654f",bevel:"#ae9369",seam:"#403c40"}};
