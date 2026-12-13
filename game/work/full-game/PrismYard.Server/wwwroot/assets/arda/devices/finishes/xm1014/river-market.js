import { cut, line, oval } from "../r8-revolver/illustration.js";

// UX/UI 06. River Market — a panorama along the river. Side and front use this editable drawing.
const subject = [
  cut("ink",[[3.9,4.1],[5,4.1],[5,12.7],[3.9,12.7]]),
  cut("ink",[[15.5,4.2],[16.7,4.2],[16.7,12.7],[15.5,12.7]]),
  cut("ink",[[1.4,12.3],[4.3,17],[15.8,17],[18.9,12.3]]),
  cut("light",[[4.2,12.3],[6.4,17],[8.7,17],[7.6,12.3]]),
  cut("accent",[[8,12.3],[8.9,17],[11.3,17],[11.8,12.3]]),
  cut("light",[[12.2,12.3],[11.9,17],[14.5,17],[16,12.3]]),
  cut("ink",[[2.3,7],[18.2,7],[18.2,8.7],[2.3,8.7]]),
  cut("accent",[[4.4,6.7],[16.5,6.7],[15.7,3.7],[5.1,3.7]]),
  oval("light",7.2,9.6,1.35,1.3),
  oval("accent",10.1,9.5,1.45,1.3),
  oval("light",13.3,9.6,1.45,1.3)
];
const border = [
  ...line("shade",[[1,22],[23,26],[49,23],[75,21],[98,23]],1.2),
  cut("ink",[[47,23],[55,22.6],[52,18.9]]),
  cut("light",[[56,22.5],[64,21.8],[60,18.2]]),
  cut("accent",[[65,21.7],[74,21],[70,17.8]]),
  cut("ink",[[76,21],[84,21.7],[80,18]]),
  cut("light",[[86,22],[94,22.7],[89.9,19]])
];

export default {
  id:"xm1014-river-market", name:"River Market",
  palette:{ground:"#de9a99",ink:"#57465c",light:"#faebce",accent:"#608b91",shade:"#bf828c"},
  subject, border, placement:[0.5,-0.3,1.06], surfaces:{}
};
