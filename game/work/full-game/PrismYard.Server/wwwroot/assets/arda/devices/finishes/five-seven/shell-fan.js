import { cut, line, oval } from "./paper.js";

// A seven-panel scallop fan opens over a persimmon ground, with a pearl at its hinge.
const palette={ground:"#c45f43",shadow:"#873d47",pearl:"#fff0cc",rose:"#efb6a0",ink:"#593844"};
const hinge=[54,4];
const rim=[[32,14],[33,20],[37,23],[41,23.5],[44,27],[48,27.5],
  [51,26.5],[54,29],[58,29],[61,26],[65,26.5],[69,24],[70,21],[74,20],[76,15]];
const patches=[
  ...line("shadow",[[0,10],[15,14],[27,13]],1.2),...line("shadow",[[80,22],[92,23],[102,20]],1.2),
  ...rim.slice(1).map((p,i)=>cut(i%4<2?"rose":"pearl",[hinge,rim[i],p])),
  ...[2,4,6,9,12].map(i=>line("shadow",[hinge,rim[i]],0.65)).flat(),
  oval("ink",54,4.4,3.6,2.3,10),oval("pearl",54.3,4.9,2.1,1.5,9),
  oval("rose",22,17,2.1,1.6,8),oval("pearl",84,12,1.6,1.5,8),oval("rose",90,15,1.1,1.1,8)];
const frontRim=[[5,13],[14,22],[32,26],[50,28],[68,26],[86,22],[95,13]];
export default {id:"five-seven-shell-fan",name:"Shell Fan",palette,patches,
  surfaces:{metal:"#94695b",bevel:"#cbaa8e",gripEdge:"#78584e"},
  front:[...frontRim.slice(1).map((p,i)=>cut(i%2?"rose":"pearl",[[50,4],frontRim[i],p])),
    oval("ink",50,4,6,1.5,8)]};
