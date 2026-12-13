import { cut, line } from "./paper.js";

// Two folded ribbons cross in alternating order along one raised woven braid.
const palette={ground:"#202955",blue:"#5485df",ice:"#a8dbe1",ivory:"#f7dca4",shadow:"#303b78"};
const upper=[[-10,9],[5,22],[20,22],[34,8],[48,8],[62,22],[76,22],[91,8],[106,8]];
const lower=[[-10,22],[5,8],[20,8],[34,22],[48,22],[62,8],[76,8],[91,22],[106,22]];
const ribbon=(path,edge,body)=>[...line("shadow",path,8),...line(edge,path,6),...line(body,path,3.2)];
const patches=[...ribbon(upper,"blue","ice"),...ribbon(lower,"ivory","ivory"),
  ...ribbon([upper[4],upper[5]],"blue","ice"),...ribbon([upper[0],upper[1]],"blue","ice")];
export default {id:"five-seven-cobalt-weave",name:"Cobalt Weave",palette,patches,
  surfaces:{metal:"#3d4b77",bevel:"#8eacca",gripEdge:"#49536c"},
  front:[cut("blue",[[-3,8],[10,3],[102,23],[86,29]]),cut("ivory",[[-2,22],[12,29],[101,8],[86,2]]),
    cut("ice",[[33,15],[47,11],[68,16],[54,20]])]};
