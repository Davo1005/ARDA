import { cut, line, oval, star } from "./paper.js";

const palette = { ground: "#2f3359", rope: "#ffe2a4", red: "#f07270", orange: "#f3af58", blue: "#7ecbd0" };

const subject=[
  ...line("rope",[[0,16],[4,13.8],[8,12.8],[12,13.6],[16,15.2],[20,16.3]],.55)
];
const knots=[[.8,15.6],[4.7,13.6],[8.6,13],[12.5,13.8],[16.4,15.4]];
for(const [i,[x,y]] of knots.entries()){
  const ink=["red","orange","blue","red","orange"][i];
  subject.push(cut(ink,[[x,y],[x+3.2,y+(i<2?-.9:.6)],[x+1.6,y-6.8+(i%2)*1.4]]));
}
subject.push(star("blue",11,18,.95,1.45,4));

const border = [
...[10,29,50,72,92].map((x,i)=>oval("rope",x,4+i%3,1,.85,8)),
  ...line("orange",[[0,30],[18,29],[38,30],[60,29],[82,30],[100,29]],3.3)
];

export default {
  id: "chroma-crescent-festival-thread", name: "Festival Thread",
  along: 85, across: 37, station: 49,
  placement: [0, 0, 0.94], palette, subject, border,
  surfaces: { polymer: "#514761", rubber: "#383244", bevel: "#a99d9b" }
};
