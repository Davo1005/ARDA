import { cut, line, oval, arc } from "../r8-revolver/illustration.js";

// UX/UI 06. Tide Clock — celestial instruments. Side and front use this editable drawing.
const subject = [
  oval("ink",10,10,9,9,20),
  oval("light",10,10,7.7,7.7,20),
  ...arc("shade",10,10,6.4,6.4,17,160,0.9),
  cut("ink",[[9.6,15.2],[10.4,15.2],[10.4,17],[9.6,17]]),
  cut("ink",[[3.1,9.7],[5.2,9.7],[5.2,10.3],[3.1,10.3]]),
  cut("ink",[[14.7,9.7],[16.9,9.7],[16.9,10.3],[14.7,10.3]]),
  cut("accent",[[10,8.8],[15.4,13.2],[10.9,11.1],[7.6,16.4]]),
  cut("shade",[[3.5,7.5],[6.5,8.3],[10,6.6],[14.7,7.5],[16.4,7],[14.5,4.9],[6.6,4.8]]),
  oval("accent",10,10,1.2,1.2)
];
const border = [
  cut("shade",[[1,10],[14,19],[27,18],[41,15],[56,18],[70,22],[83,21],[97,17],[98,8]]),
  ...line("light",[[46,17],[58,21],[70,24],[83,23],[97,19]],0.85),
  cut("ink",[[60,19],[62,19],[62,23],[60,23]]),
  cut("accent",[[68,20],[70,20],[70,24],[68,24]]),
  cut("ink",[[76,20],[78,20],[78,24],[76,24]]),
  cut("light",[[87,21],[94,17.8],[88,18.5]])
];

export default {
  id:"r8-revolver-tide-clock", name:"Tide Clock",
  palette:{ground:"#efe5cf",ink:"#294b7f",light:"#fff6da",accent:"#c87549",shade:"#9bb4b6"},
  subject, border, placement:[0.2,-0.4,1.03], surfaces:{}
};
