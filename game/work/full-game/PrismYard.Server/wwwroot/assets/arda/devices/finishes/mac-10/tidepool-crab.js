import { cut, line, oval } from "./illustration.js";

const palette = { ground: "#325969", shadow: "#273e57", shell: "#ee7654", coral: "#ffb370", sand: "#ffe4b8", kelp: "#77ac9b" };

const subject=[
  oval("shadow",10,9,5.5,3.8),
  cut("shell",[[4.5,10],[6.2,12.3],[9,13.1],[13.1,12.5],[15.2,10.4],[14,7.1],[11.4,6.1],[7.1,6.4]]),
  ...line("coral",[[6,11],[8.4,12],[11.4,12.1],[13.8,11.1]],.58)
];
for(const side of [-1,1]){
  const at=(x,y)=>[10+side*x,y];
  for(let j=0;j<3;j++) subject.push(...line("coral",[at(4.5,8.8-j*.7),at(6.2+j*.5,7.9-j*1.2),at(8-j*.55,5.9-j*1.3)],.63));
  subject.push(...line("shell",[at(4.4,10.3),at(6.9,10.6),at(7.7,13.1)],1.1));
  subject.push(cut("coral",[[6.8,12.8],[6.4,15.8],[7.7,17.4],[7.8,15.2],[9.6,16.6],[9.4,14.4],[8.1,12.8]].map(([x,y])=>at(x,y))));
  subject.push(oval("sand",10+side*2.3,13,.6,.64,8));
}

const border = [
...[5,15,77,90].map((x,i)=>oval("kelp",x,5+i%2*4,1.7,1.1,8)),
  ...line("kelp",[[0,23],[8,24],[18,21],[24,21]],.78)
];

export default {
  id: "mac-10-tidepool-crab", name: "Tidepool Crab",
  placement: [2, 0, 0.95], palette, subject, border,
  surfaces: { rubber: "#344850", metal: "#58686a", bevel: "#c4a58b" }
};
