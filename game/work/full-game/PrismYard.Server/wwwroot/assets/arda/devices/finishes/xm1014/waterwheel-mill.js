import { cut, line, oval } from "../r8-revolver/illustration.js";

// UX/UI 06. Waterwheel Mill — a panorama along the river. Side and front use this editable drawing.
const subject = [
  cut("ink",[[2.6,5],[2.6,13.1],[8.7,16.6],[13.5,13.2],[13.5,5]]),
  cut("light",[[1.3,12.3],[8.7,18],[15.8,13.4],[14.3,12.2],[8.7,16]]),
  cut("ground",[[4.7,8.9],[7.2,8.9],[7.2,11.7],[4.7,11.7]]),
  cut("ground",[[6.1,5],[8.5,5],[8.5,7.8],[6.1,7.8]]),
  oval("accent",13.4,7.8,5.4,5.4,16),
  oval("ground",13.4,7.8,4.3,4.3),
  ...line("light",[[9.6,5.6],[17.2,10]],0.72),
  ...line("light",[[9.9,10.4],[16.9,5.1]],0.72),
  ...line("light",[[13.4,3.4],[13.4,12.1]],0.72),
  oval("ink",13.4,7.8,1.3,1.3)
];
const border = [
  cut("shade",[[1,6],[22,11],[35,9],[48,16],[64,18],[79,16],[98,20],[98,4]]),
  cut("ink",[[46,19],[54,24],[61,20.7],[55,21.5],[53.5,20.3]]),
  cut("ink",[[49.2,16.8],[51,16.8],[51,21],[49.2,21]]),
  cut("ink",[[57,18],[58.5,18],[58.5,21],[57,21]]),
  ...line("light",[[60,20],[68,21],[74,20.2],[82.5,22]],0.9),
  ...line("accent",[[78,18],[87,20],[96,19]],0.8)
];

export default {
  id:"xm1014-waterwheel-mill", name:"Waterwheel Mill",
  palette:{ground:"#69473f",ink:"#e9b460",light:"#f2e1bd",accent:"#8fbb9e",shade:"#906953"},
  subject, border, placement:[-1,0.6,0.96], surfaces:{}
};
