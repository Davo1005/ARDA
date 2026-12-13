import { cut, line, oval } from "../five-seven/paper.js";

const palette = {
  ground: "#eed5a3",
  track: "#bd624d",
  rim: "#34495e",
  hub: "#e8aa53",
  jersey: "#63978e"
};

const patches = [
  ...line("track",[[-4,3],[17,5],[45,4],[66,7],[82,6],[103,10]],1.65),
  ...[31,52].flatMap(x=>[oval("rim",x,11,6.3,6,18),oval("ground",x,11,5.15,4.85,18),oval("hub",x,11,1,1)]),
  ...line("track",[[31,11],[37,19],[42,11],[31,11]],1.3),
  ...line("jersey",[[42,11],[49,19],[52,11]],1.45),
  ...line("rim",[[35,20],[39,20]],1.1),
  cut("jersey",[[38,20],[43,25],[48,23],[45,20],[42,18]]),
  oval("hub",48.5,25,2.15,2),...line("rim",[[43,21],[48,18],[51,19]],1),
  ...[[4,13,21],[7,17,25],[15,21,31],[64,13,83],[71,16,95]].map(([x,y,end])=>cut("jersey",[[x,y],[end,y+.8],[end-3,y-0.8]]))
];

const front = [
  oval("rim",48,15,28,12,20),oval("ground",48,15,23,9,20),
  ...[[25,15],[47,23],[69,15],[47,7]].flatMap(p=>line("jersey",[[48,15],p],.9)),
  oval("hub",48,15,5,2.8)
];

export default {
  id: "tec-9-velodrome",
  name: "Velodrome",
  palette, patches, front,
  surfaces: {metal: "#75655d", bevel: "#c6ac84", polymer: "#5b625f"}
};
