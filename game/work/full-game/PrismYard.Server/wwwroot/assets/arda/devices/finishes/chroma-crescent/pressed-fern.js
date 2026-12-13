import { cut, line, oval } from "./paper.js";

const palette = { ground: "#173f3d", shadow: "#245953", leaf: "#87b781", bud: "#f2d18c", fern: "#a8dcb8" };

const subject=[
  ...line("bud",[[.2,8],[5,10.5],[10,11.1],[14.8,11.5],[19.8,14]],.53)
];
for(let i=0;i<6;i++){
  const x=1.2+i*2.5, base=9.1+i*.55;
  subject.push(cut("leaf",[[x,base],[x-.4,base+3.3],[x+.25,base+7.3-i*.64],[x+1.5,base+4],[x+.8,base+.9]]));
  subject.push(cut("fern",[[x+.7,base],[x+.1,base-3],[x+1.3,base-6.1+i*.46],[x+2,base-3.3],[x+1.1,base-.9]]));
}
subject.push(oval("bud",19.3,14,.78,.9));

const border = [
...line("shadow",[[0,3],[20,4],[38,3],[60,5],[79,4],[100,6]],1.9),
  ...line("leaf",[[1,29],[19,27],[40,28],[65,29],[88,27],[99,28]],3.2)
];

export default {
  id: "chroma-crescent-pressed-fern", name: "Pressed Fern",
  along: 91, across: 32, station: 50,
  placement: [0, 0, 0.91], palette, subject, border,
  surfaces: { polymer: "#3a5752", rubber: "#293d39", bevel: "#a3a890" }
};
