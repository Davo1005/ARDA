import { cut, oval, arc } from "../r8-revolver/illustration.js";

// UX/UI 06. Koi Current — celestial instruments. Side and front use this editable drawing.
const subject = [
  ...arc("light",10,10,8.8,8.7,30,210,0.9),
  cut("ink",[[3,7.5],[5.8,12.2],[9,15.4],[13,16],[16.5,14.7],[14.4,11.4],[11.3,9.5],[7.9,9],[5.7,8.8],[3.7,4.5],[2,3.6]]),
  cut("light",[[6.9,11.9],[9.3,14.2],[11.6,15.2],[11.4,12.6],[9.1,10.6]]),
  cut("accent",[[11.3,15.3],[14.6,15.4],[15.5,14],[13,12.5],[11.4,13]]),
  cut("accent",[[7.1,9.6],[8.3,7.6],[11.1,7.3],[10.2,9.7]]),
  oval("ground",14.4,14.4,0.55,0.55),
  oval("light",16.6,17.4,0.75,0.75)
];
const border = [
  cut("shade",[[1,13],[17,18],[29,17],[45,10],[61,15],[76,21],[98,18],[98,12],[80,16],[70,16],[58,11],[44,7],[26,14],[12,14]]),
  ...arc("light",68,22,8.5,2.5,20,198,0.9),
  cut("accent",[[80,23],[88,25],[85,22],[91,21],[84,20]]),
  cut("light",[[46,21],[50,23.5],[54,22],[52,20]])
];

export default {
  secondPlacement:[58,22.5,25,11],
  id:"r8-revolver-koi-current", name:"Koi Current",
  palette:{ground:"#92bcca",ink:"#36566f",light:"#f9e6c4",accent:"#d77059",shade:"#6ea1af"},
  subject, border, placement:[0.5,-0.3,1.06], surfaces:{}
};
