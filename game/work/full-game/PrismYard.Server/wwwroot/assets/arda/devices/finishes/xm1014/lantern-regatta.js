import { cut, line, oval } from "../r8-revolver/illustration.js";

// UX/UI 06. Lantern Regatta — a panorama along the river. Side and front use this editable drawing.
const subject = [
  cut("ink",[[1,6.6],[18.8,6.9],[16.5,4.4],[5.1,4.3]]),
  ...line("light",[[10.9,7.1],[10.9,18.6]],0.75),
  cut("accent",[[2.3,8],[10.2,17.5],[10.1,8.2]]),
  cut("light",[[11.6,16.1],[17.5,8.6],[11.6,8.3]]),
  ...line("ink",[[2.5,3.3],[7.2,3],[13.9,3.2],[18.2,3.8]],0.75),
  oval("light",15.9,16.3,1.55,1.55),
  cut("accent",[[4.4,6],[6.2,6],[6.2,6.6],[4.4,6.6]])
];
const border = [
  cut("shade",[[1,9],[15,12],[33,11],[48,18.6],[64,17.8],[79,20],[98,18.6],[98,9]]),
  cut("ink",[[44,19],[49,24.6],[49,19]]),
  cut("light",[[51,19.5],[50,23.7],[53.5,20]]),
  ...line("accent",[[43,18],[53,18.5]],1),
  cut("accent",[[69,20.6],[75,26],[74.5,20.5]]),
  cut("light",[[76.3,20.3],[76,24.6],[80,21]]),
  ...line("light",[[69,19.3],[80.6,19.7]],0.9),
  oval("accent",91,24.8,2,2)
];

export default {
  id:"xm1014-lantern-regatta", name:"Lantern Regatta",
  palette:{ground:"#56364e",ink:"#dea071",light:"#f8e0ae",accent:"#88b1aa",shade:"#805575"},
  subject, border, placement:[0.9,-0.4,1.02], surfaces:{}
};
