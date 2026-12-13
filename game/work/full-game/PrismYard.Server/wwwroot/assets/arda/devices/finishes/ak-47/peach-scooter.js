import { cut, line, oval } from "../p250/illustration.js";

const subject = [
...[4.1,16.4].flatMap(x=>[oval("shadow",x,5.8,2.6,2.6),oval("light",x,5.8,1.15,1.1)]),
  cut("main",[[.8,7.1],[2.6,10.7],[6.6,10.7],[8.6,9],[9,6.5],[12.8,6.5],[14,11.4],[13.1,14.2],[14.4,15],[16.6,9],[19.4,8.1],[19.9,7],[15.6,7.1],[13.8,5.2],[7.2,5.2],[6.2,7.8]]),
  cut("shadow",[[2.4,11],[6.9,11],[7.8,10],[3,10]]),
  ...line("light",[[12,14.4],[14.9,14.9]],.63),oval("light",15.5,14,.84,.7),
  ...line("light",[[2.6,8.1],[5.8,8.1]],.5)
];

const border = [
...line("spark",[[0,8],[20,8],[25,10],[38,10]],1.3),
  ...[67,78,91].map((x,i)=>cut("light",[[x,18+i%2*2],[x+5,18+i%2*2],[x+6,19.4+i%2*2],[x+1,19.4+i%2*2]]))
];

export default {
  id: "ak-47-peach-scooter", name: "Peach Scooter",
  palette: {ground: "#547471", shadow: "#344853", main: "#e78768", light: "#f6d59d", spark: "#9eb9ac"},
  placement: [-17, -0.5, 1.08], subject, border, surfaces: {}
};
