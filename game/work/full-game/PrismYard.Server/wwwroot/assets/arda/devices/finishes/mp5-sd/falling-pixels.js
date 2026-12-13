import { cut, line } from "../five-seven/paper.js";

const palette = {
  ground: "#292e49",
  mint: "#6fd4b3",
  pink: "#ef87ab",
  ice: "#bfcfec",
  yellow: "#f4c86d"
};

const patches = [
  ...[[5,7],[10,7],[15,7],[15,12],[22,18],[27,18],[27,23],[32,23],[35,6],[40,6],[40,11],[45,11]].map(([x,y],i)=>cut(i<4?"mint":i<8?"pink":"yellow",[[x,y],[x+4.5,y],[x+4.5,y+4],[x,y+4]])),
  ...line("ice",[[4,4],[18,4],[20,6],[27,6]],0.8),
  ...line("mint",[[48,18],[51,21],[57,21],[61,25],[74,25]],1.15),
  cut("ice",[[49,13],[52,13],[52,16],[49,16]]),
  cut("pink",[[10,22],[13,22],[13,25],[10,25]])
];

const front = [
  ...[[19,6],[32,6],[32,12],[45,12],[52,19],[65,19],[65,13]].map(([x,y],i)=>cut(i<4?"mint":"pink",[[x,y],[x+12,y],[x+12,y+5],[x,y+5]]))
];

export default {
  id: "mp5-sd-falling-pixels",
  name: "Falling Pixels",
  palette, patches, front,
  surfaces: {metal: "#45475e", bevel: "#9993a5", polymer: "#393c52"}
};
