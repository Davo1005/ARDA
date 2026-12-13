import { cut, oval } from "../p250/illustration.js";

const subject = [
cut("light",[[.2,15],[5,12],[5,8],[.3,5],[1,9],[0,11],[1.2,12]]),
  cut("light",[[15,12],[19.9,15],[18.9,12],[20,10.4],[19.1,9],[19.9,5],[15,8]]),
  oval("spark",10,10,5.7,6.3,16),
  ...[0,1,2,3,4].map(i=>{const a=i*Math.PI*2/5;const p=(r,t)=>[10+r*Math.cos(a+t),10+r*Math.sin(a+t)];return cut("light",[[10,10],p(3,.1),p(5.6,.55),p(5.6,.97),p(2.6,.49)]);})
];

const border = [
...[4,11,18,76,83,90].map((x,i)=>cut(i%2?"main":"spark",[[x,4],[x+2,4],[x+8,11],[x+6,11]]))
];

export default {
  id: "p90-peppermint-twist", name: "Peppermint Twist",
  palette: {ground: "#356765", shadow: "#417e78", main: "#e3b991", light: "#f7e9bc", spark: "#c75c5c"},
  placement: [0, 0.5, 1.08], subject, border, surfaces: {}
};
