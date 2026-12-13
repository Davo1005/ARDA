import { cut, line, oval } from "../r8-revolver/illustration.js";

// UX/UI 06. Snail Trail — the glasshouse. Side and front use this editable drawing.
const subject = [
  cut("light",[[1,5.5],[7.2,5.8],[11,6.7],[14,7],[15.1,10.3],[17.2,10.7],[18.4,9.6],[17.8,7.2],[16.1,5.5],[12.2,4.5],[6.4,4.2]]),
  oval("ink",8.5,10.1,5.6,5.6,18),
  ...line("accent",[[4.8,7.8],[3.9,10.1],[4.8,12.6],[6.8,14.1],[9.6,14],[11.6,12.4],[12.1,10.1],[11.1,8.4],[9,7.8],[7.2,8.7],[7.1,10.4],[8.4,11],[9.4,10.1]],1.1),
  ...line("light",[[15.6,10],[15.3,13.3]],0.65),
  ...line("light",[[17,10],[18.6,12.3]],0.65),
  oval("accent",15.3,13.4,0.62,0.62),
  oval("accent",18.8,12.6,0.62,0.62)
];
const border = [
  cut("shade",[[1,6],[1,14],[16,17],[32,12],[45,15.5],[59,14],[76,19],[98,18],[98,6]]),
  ...line("light",[[31,11],[43,14],[55,13.5],[66,19],[77,20.4],[89,19.4],[98,21]],1.2),
  ...line("accent",[[41,17],[52,16.5],[62,20.5],[72,22]],0.65),
  cut("ink",[[69,17],[72,21],[77,23],[76,20]]),
  cut("ink",[[86,19],[90,22],[95,22],[92,19]])
];

export default {
  id:"aug-snail-trail", name:"Snail Trail",
  palette:{ground:"#304d57",ink:"#edb56d",light:"#f9e7c1",accent:"#72b9ad",shade:"#4d727b"},
  subject, border, placement:[0.9,-0.4,1.02], surfaces:{}
};
