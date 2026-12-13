import { cut, line, oval, arc } from "../r8-revolver/illustration.js";

// UX/UI 06. Ferris Lights — celestial instruments. Side and front use this editable drawing.
const subject = [
  ...arc("ink",10,11,8.4,7.4,0,360,1.15),
  ...line("light",[[3.2,15.2],[16.8,6.8]],0.72),
  ...line("light",[[4.2,6],[15.8,16]],0.72),
  ...line("light",[[10,18.4],[10,3.7]],0.8),
  ...line("accent",[[5.8,1.5],[10,11],[14.3,1.5]],1.2),
  cut("ink",[[3,0.8],[17,0.8],[17,2],[3,2]]),
  oval("accent",10,18.2,2,1.55),
  oval("light",2.2,10.8,1.7,1.3),
  oval("accent",16.4,6.1,1.8,1.4),
  oval("light",10,10.9,1.8,1.8)
];
const border = [
  ...line("shade",[[2,20],[19,24],[38,25],[56,22],[73,20],[98,25]],2.2),
  cut("ink",[[49,23],[56,22],[53,18]]),
  cut("accent",[[61,21.5],[68,20.5],[65,16.8]]),
  cut("light",[[74,20.7],[81,22],[77.5,17.8]]),
  cut("accent",[[88,23],[94,24],[91,19]]),
  oval("light",42,24,1,1),
  oval("light",98,25,0.8,0.8)
];

export default {
  id:"r8-revolver-ferris-lights", name:"Ferris Lights",
  palette:{ground:"#554266",ink:"#e0a8bd",light:"#fae5c3",accent:"#83cabd",shade:"#81678d"},
  subject, border, placement:[-0.8,0.4,1.04], surfaces:{}
};
