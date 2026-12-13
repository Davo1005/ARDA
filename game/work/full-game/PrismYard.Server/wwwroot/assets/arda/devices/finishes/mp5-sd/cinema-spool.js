import { cut, line, oval } from "../five-seven/paper.js";

const palette = {
  ground: "#483742",
  film: "#242d38",
  silver: "#b0bdbe",
  paper: "#ead5a5",
  frame: "#bd6753"
};

const patches = [
  cut("film",[[0,3],[13,7],[28,5],[44,10],[59,8],[78,13],[80,19],[61,14],[44,16],[29,11],[14,14],[1,10]]),
  ...[0,1,2,3].map(i=>cut("frame",[[36+i*8,10+(i%2)*2],[40+i*8,10+(i%2)*2],[40+i*8,13+(i%2)*2],[36+i*8,13+(i%2)*2]])),
  oval("silver",23,17,10,9.5,20),oval("film",23,17,2,2),
  ...Array.from({length:5},(_,i)=>{const a=i*2*Math.PI/5+.3;return oval("film",23+5.9*Math.cos(a),17+5.9*Math.sin(a),2.65,2.35)}),
  ...line("paper",[[4,10],[12,12],[15,12]],0.85),
  ...line("paper",[[46,16],[58,14],[73,18]],0.85)
];

const front = [
  oval("silver",50,15,27,12,20),oval("film",50,15,4,2),
  ...Array.from({length:5},(_,i)=>{const a=i*2*Math.PI/5;return oval("film",50+16*Math.cos(a),15+7*Math.sin(a),5,2.7)})
];

export default {
  id: "mp5-sd-cinema-spool",
  name: "Cinema Spool",
  palette, patches, front,
  surfaces: {metal: "#5a5660", bevel: "#aea9a0", polymer: "#4d4652"}
};
