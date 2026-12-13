import { line, oval, star, arc } from "../r8-revolver/illustration.js";

// UX/UI 06. Orrery Dial — celestial instruments. Side and front use this editable drawing.
const subject = [
  oval("ink",10,10,9.3,9.3,18),
  oval("ground",10,10,8.4,8.4,18),
  ...arc("light",10,10,7.5,3.6,5,347,0.7),
  ...arc("accent",10,10,3.6,7.5,10,330,0.7),
  oval("ink",10,10,3.9,3.9),
  oval("accent",16.4,12,1.5,1.5),
  oval("light",7.7,15.6,1.15,1.15),
  star("light",4.4,5.5,1.7,1.9,4)
];
const border = [
  ...line("shade",[[2,21],[22,26],[44,25],[62,21],[77,19],[96,22]],2.5),
  ...arc("light",70,21,11,4,182,350,0.8),
  oval("accent",55,23,2.7,2.7),
  oval("light",83,20,1.4,1.4),
  star("light",92,24,1.6,2.5,4),
  oval("shade",7,19,1.5,1.5)
];

export default {
  id:"r8-revolver-orrery-dial", name:"Orrery Dial",
  palette:{ground:"#302e49",ink:"#93c7c4",light:"#f6dfb6",accent:"#d38179",shade:"#645372"},
  subject, border, placement:[-0.4,0,1], surfaces:{}
};
