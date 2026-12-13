import { cut, line, oval, arc } from "../r8-revolver/illustration.js";

// UX/UI 06. Willow Basket — a panorama along the river. Side and front use this editable drawing.
const subject = [
  ...arc("ink",10,11.8,5.6,6.1,0,180,1.45),
  cut("ink",[[1.3,12],[18.8,12],[16.5,4.7],[13.7,3.6],[5.1,3.9]]),
  cut("accent",[[3.6,10.7],[16.4,10.7],[15.3,8.8],[4.2,8.4]]),
  ...line("light",[[4.5,7.4],[15.8,7.6]],0.85),
  ...line("light",[[5.4,5.2],[14.7,5.5]],0.7),
  ...line("accent",[[7.2,10.6],[8.2,4.5]],0.75),
  ...line("accent",[[12.6,10.7],[11.4,4.3]],0.75),
  oval("light",8,13.3,2.5,2.1),
  oval("accent",12.3,13.6,2.3,2.3),
  cut("ink",[[12,15.1],[13.7,17.3],[16.9,17.5],[15,15.6]])
];
const border = [
  cut("shade",[[1,6],[25,10],[43,17],[65,18.5],[97,22],[98,13],[2,2]]),
  ...line("light",[[36,17],[95,22]],1.1),
  ...line("accent",[[45,18],[51,23],[58,19],[64,23.8],[70,20],[76,24.5],[82,21],[88,25],[96,22]],0.8),
  ...line("light",[[43,21.8],[51,18.4],[58,23],[65,19],[71,23.8],[78,19.7],[84,24.5],[92,20.8]],0.7)
];

export default {
  id:"xm1014-willow-basket", name:"Willow Basket",
  palette:{ground:"#f2c065",ink:"#493a49",light:"#fdf2ca",accent:"#c16d41",shade:"#d89b55"},
  subject, border, placement:[-0.8,0.4,1.04], surfaces:{}
};
