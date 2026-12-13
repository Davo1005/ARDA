import { cut, line, oval, arc } from "../r8-revolver/illustration.js";

// UX/UI 06. Fog Bell — a panorama along the river. Side and front use this editable drawing.
const subject = [
  cut("ink",[[2,4.5],[3.8,16.5],[5.2,17.8],[15.5,17.8],[17.3,16.5],[18.8,4.5],[17.2,4.5],[15.6,15.9],[5.6,15.9],[3.7,4.5]]),
  ...line("accent",[[10.5,16.1],[10.5,14.2]],0.95),
  cut("accent",[[5.7,7],[7,8.6],[7.5,11.8],[8.5,13.7],[11.1,14.2],[13,13.2],[14.1,11.3],[14.4,8.7],[15.9,7]]),
  cut("ink",[[6.3,6.8],[15.2,6.8],[14.6,5.8],[7.1,5.8]]),
  oval("light",10.7,5.4,1.4,1.1),
  ...line("light",[[8.3,8.7],[8.8,11.5],[9.7,12.8]],0.65),
  ...arc("ink",13.3,11,4,3,298,389,0.65)
];
const border = [
  cut("shade",[[1,12],[15,15],[27,13],[41,16],[58,18],[73,18],[88,22],[98,20],[98,11],[1,6]]),
  ...line("light",[[42,22],[51,22.3],[55,21.7],[62,22]],1.3),
  ...line("light",[[67,19],[78,19.5],[84,19.2]],1.1),
  ...line("accent",[[79,23.1],[95,24.6]],0.9),
  ...arc("light",45,20,5,5,275,410,0.8)
];

export default {
  id:"xm1014-fog-bell", name:"Fog Bell",
  palette:{ground:"#c5d6d6",ink:"#486174",light:"#fdf1d4",accent:"#c27d61",shade:"#95b0b7"},
  subject, border, placement:[0.2,-0.4,1.03], surfaces:{}
};
