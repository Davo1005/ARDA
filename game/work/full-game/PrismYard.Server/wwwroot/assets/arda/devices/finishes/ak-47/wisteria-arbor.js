import { cut, line } from "../p250/illustration.js";

const subject = [
...line("spark",[[1,15],[5,16.4],[10,15.4],[14,16.9],[19.5,16.3]],.86),
  ...[[4.7,14.8,4],[10.2,14.4,6],[15.2,15.4,4]].flatMap(([x,y,n],j)=>
    Array.from({length:n},(_,i)=>{const w=2.15*(1-i/(n+1)),cx=x+Math.sin(i*1.8+j)*.57,cy=y-i*1.76;return cut(i%3===1?"light":"main",[[cx-w,cy],[cx-.3,cy+.6],[cx+w,cy+.15],[cx+.65,cy-1.15],[cx,cy-1.68]]);})),
  cut("spark",[[1.3,14.7],[2.2,18],[5,18.7],[4.1,16]])
];

const border = [
...line("shadow",[[0,20],[17,23],[32,21],[47,23],[62,21],[79,24],[100,23]],1.65),
  ...[7,19,71,84].map((x,i)=>cut("spark",[[x,22],[x+3,19],[x+8,18+i%2],[x+5,21]]))
];

export default {
  id: "ak-47-wisteria-arbor", name: "Wisteria Arbor",
  palette: {ground: "#323f4a", shadow: "#526b67", main: "#9988b5", light: "#e0c6d4", spark: "#9bbb8d"},
  placement: [-9, 1.5, 1.12], subject, border, surfaces: {}
};
