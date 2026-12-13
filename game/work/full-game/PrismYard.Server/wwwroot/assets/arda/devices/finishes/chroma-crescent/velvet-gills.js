import { cut, line, oval } from "./paper.js";

const palette = { ground: "#403946", cap: "#e37854", stem: "#f4deb2", gill: "#964a51", leaf: "#afbc84" };

function mushroom(x,y,s) {
  const at=(u,v)=>[x+u*s,y+v*s];
  return [
    cut("stem",[[-.55,0],[.78,0],[.47,3.9],[.3,5.4],[-.35,5.2],[-.18,3.5]].map(([u,v])=>at(u,v))),
    cut("gill",[[-2.45,4.4],[2.6,4.5],[1.8,3.8],[.2,3.6],[-1.4,3.9]].map(([u,v])=>at(u,v))),
    cut("cap",[[-2.45,4.4],[-1.85,5.7],[-.5,6.65],[.6,6.5],[1.95,5.65],[2.6,4.5],[1.25,4.7],[0,4.43],[-1.1,4.6]].map(([u,v])=>at(u,v))),
    oval("stem",x-.6*s,y+5.5*s,.36*s,.33*s,8),oval("stem",x+.7*s,y+5.2*s,.27*s,.27*s,6)
  ];
}
const subject=[
  ...line("leaf",[[0,2.4],[4,3.6],[8,3.0],[12,5.5],[17,5.9],[20,8.2]],.55),
  ...mushroom(4.1,3.7,1.21),...mushroom(10.3,4.3,1.66),...mushroom(16.9,6.2,.97),
  oval("leaf",18.4,17,.45,.65,6),oval("stem",1.6,15,.4,.44,8)
];

const border = [
...[12,37,60,82].map((x,i)=>cut("leaf",[[x,2],[x+2.2,4.4+i],[x+4.6,5+i],[x+3,2.8]])),
  ...[9,25,50,75,88].map(x=>cut("cap",[[x-1.8,27],[x+1.2,27],[x+1.8,32],[x-1.4,32]]))
];

export default {
  id: "chroma-crescent-velvet-gills", name: "Velvet Gills",
  along: 68, across: 32, station: 50,
  placement: [0, -0.4, 0.96], palette, subject, border,
  surfaces: { polymer: "#614b50", rubber: "#42353b", bevel: "#b2a389" }
};
