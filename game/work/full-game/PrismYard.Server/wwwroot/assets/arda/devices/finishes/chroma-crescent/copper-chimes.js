import { cut, line, oval } from "./paper.js";

const palette = { ground: "#364757", wire: "#bed6bd", copper: "#e3915f", brass: "#f3c982", shadow: "#805a57" };

const subject=[
  ...line("wire",[[.5,14],[10,17.6],[19.5,18.3]],.46)
];
for(const [i,length] of [6.8,10.3,12.8,8.9,5.8].entries()){
  const x=2+i*3.55,top=14.5+Math.min(i*1.0,2.85);
  subject.push(...line("wire",[[x,top],[x,top-2]],.30));
  subject.push(cut(i%2?"brass":"copper",[[x-.78,top-2],[x+.78,top-2],[x+.78,top-length],[x-.78,top-length-.6]]));
  subject.push(...line("wire",[[x-.38,top-2.8],[x-.38,top-length+.8]],.21));
}
subject.push(oval("brass",11.1,2.9,.9,1.1));

const border = [
...[8,31,55,77,95].map((x,i)=>oval("shadow",x,5+i%2*16,1.5,.95,8)),
  ...line("copper",[[0,30],[26,28],[47,31],[71,29],[100,31]],5)
];

export default {
  id: "chroma-crescent-copper-chimes", name: "Copper Chimes",
  along: 80, across: 38, station: 50,
  placement: [0, -0.3, 0.92], palette, subject, border,
  surfaces: { polymer: "#495352", rubber: "#343f45", bevel: "#c0a889" }
};
