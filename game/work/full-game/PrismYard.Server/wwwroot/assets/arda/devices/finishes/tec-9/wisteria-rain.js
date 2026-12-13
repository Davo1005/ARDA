import { cut, line, oval } from "../five-seven/paper.js";

const palette = {
  ground: "#ede1c6",
  branch: "#66765c",
  leaf: "#8eaa77",
  violet: "#85729f",
  lilac: "#b6a6c9",
  deep: "#65547f"
};

const patches = [
  ...line("branch",[[-3,24],[12,22],[28,24],[46,20],[63,22],[81,24],[102,20]],1.45),
  ...[[8,21],[38,21],[69,23],[87,23]].map(([x,y])=>cut("leaf",[[x,y],[x+4,y+4],[x+11,y+5],[x+8,y+1]])),
  ...[[20,22,1],[48,19,.78],[76,22,.9]].flatMap(([x,y,s])=>[
  ...line("branch",[[x,y+1],[x-1,y-6*s],[x+1,y-12*s]],.7),
  ...[[0,0,3.4],[-3,-3,3.2],[2,-3,3.2],[-2,-6,2.9],[2,-7,2.5],[0,-10,2.2],[1,-13,1.5]].map(([dx,dy,r],i)=>
  oval(i<2?"deep":i%2?"violet":"lilac",x+dx*s,y+dy*s,r*s,2.3*s,8))]),
  cut("leaf",[[53,20],[58,17],[67,15],[64,19],[59,21]])
];

const front = [
  ...line("branch",[[0,23],[36,24],[62,21],[101,25]],1.4),
  ...[[34,21],[64,18]].flatMap(([x,y])=>[[0,0,9],[-4,-4,7],[3,-7,6],[0,-10,4]].map(([dx,dy,r],i)=>oval(i%2?"lilac":"violet",x+dx,y+dy,r,2.7,8)))
];

export default {
  id: "tec-9-wisteria-rain",
  name: "Wisteria Rain",
  palette, patches, front,
  surfaces: {metal: "#727465", bevel: "#b7b29a", polymer: "#646c60"}
};
