import { cut, oval } from "./paper.js";

// A waning moon lights two jagged ridgelines. A narrow pale path breaks the nearer slope.
const palette={ground:"#302b53",moon:"#ffe5a5",ridge:"#8074ad",night:"#474169",path:"#88c3cc"};
const crescent=(x,y,rx,ry)=>[oval("moon",x,y,rx,ry,18),oval("ground",x+rx*0.42,y+ry*0.22,rx*0.86,ry*0.85,18)];
const star=(x,y,r)=>cut("moon",[[x-r,y],[x-.25*r,y+.25*r],[x,y+r],[x+.25*r,y+.25*r],
  [x+r,y],[x+.25*r,y-.25*r],[x,y-r],[x-.25*r,y-.25*r]]);
const patches=[...crescent(48,19,9.5,9.5),star(23,22,1.9),star(72,24,1.4),star(89,18,1.0),
  cut("ridge",[[0,3],[0,10],[11,15],[18,10],[30,18],[47,5],[58,11],[70,7],[83,17],[100,7],[100,0],[0,0]]),
  cut("night",[[0,0],[0,4],[16,9],[24,7],[38,12],[51,3],[64,8],[77,4],[97,13],[100,10],[100,0]]),
  cut("path",[[68,0],[67,2],[73,3.5],[77,4],[75,3],[71,2],[74,0]])];
export default {id:"five-seven-moon-passage",name:"Moon Passage",palette,patches,
  surfaces:{metal:"#514b67",bevel:"#928daa",gripEdge:"#514b65"},
  front:[...crescent(50,17,24,10.5),cut("ridge",[[0,0],[0,6],[26,11],[56,4],[83,10],[100,6],[100,0]])]};
