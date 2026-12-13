import { cut, line, oval } from "./paper.js";

const palette = { ground: "#343955", glass: "#7dcace", lime: "#bfd990", iris: "#8a9bd5", lead: "#525574" };

const subject=[];
const stations=[
  [0,7,14,9],[3.8,4,17,11],[8.2,3.2,18.6,8.6],
  [12.2,4.2,17.8,12.2],[16.5,7.1,16.6,11.5],[20,11,13.4,12]
];
for(let i=1;i<stations.length;i++){
  const [a,lo,hi,sp]=stations[i-1],[b,low,high,spine]=stations[i];
  subject.push(cut(i%2?"glass":"iris",[[a,sp+.36],[a,hi-.35],[b-.3,high-.38],[b-.3,spine+.38]]));
  subject.push(cut(i%2?"lime":"glass",[[a,lo+.45],[a,sp-.35],[b-.32,spine-.4],[b-.32,low+.44]]));
}
subject.push(...line("lead",stations.map(([x,l,h,s])=>[x,s]),.42));

const border = [
...[4,23,47,69,94].map((x,i)=>oval("glass",x,3+i%2*22,1.05,1,8)),
  ...line("iris",[[0,30],[25,29],[50,30],[75,28],[100,30]],3.6)
];

export default {
  id: "chroma-crescent-leaded-wing", name: "Leaded Wing",
  along: 93, across: 38, station: 50,
  placement: [0, 0, 0.98], palette, subject, border,
  surfaces: { polymer: "#51546c", rubber: "#353c52", bevel: "#a8b8ba" }
};
