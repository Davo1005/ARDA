import { cut, line, oval } from "./paper.js";

const palette = { ground: "#f2dcb1", plum: "#76324c", gold: "#d69742", blue: "#35576a", cream: "#fff3d1" };

const subject=[];
for(let col=0;col<7;col++){
  for(let row=0;row<3;row++){
    const x=col*3.05+(row%2)*1.5,y=row*6.1+3.6;
    const ink=["plum","blue","gold"][(col+row)%3];
    subject.push(cut(ink,[[x-1.45,y],[x,y+3.05],[x+1.45,y],[x,y-3.05]]));
    if((row+col)%3===0)subject.push(oval("cream",x,y,.38,.63,6));
  }
}

const border = [
...line("gold",[[0,2],[20,2],[40,2],[60,2],[80,2],[100,2]],.9),
  ...line("plum",[[0,28],[20,28],[40,28],[60,28],[80,28],[100,28]],.8),
  ...line("gold",[[0,30],[25,30],[50,30],[75,30],[100,30]],4.5)
];

export default {
  id: "chroma-crescent-court-diamonds", name: "Court Diamonds",
  along: 93, across: 42, station: 50,
  placement: [0, 0, 0.96], palette, subject, border,
  surfaces: { polymer: "#6e514e", rubber: "#523846", bevel: "#d3b486" }
};
