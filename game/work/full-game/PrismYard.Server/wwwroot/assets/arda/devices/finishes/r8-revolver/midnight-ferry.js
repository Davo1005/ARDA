import { cut, line, oval } from "../r8-revolver/illustration.js";

// UX/UI 06. Midnight Ferry — celestial instruments. Side and front use this editable drawing.
const subject = [
  oval("ink",10.3,10.1,9.4,8.5,18),
  oval("ground",10.2,10.9,8.5,7.5,18),
  oval("light",13.8,14.5,2.1,2.1),
  cut("ink",[[1.8,8.8],[17.5,8.8],[15.3,5.5],[5.2,5.5]]),
  cut("light",[[5.1,9],[14.5,9],[14.5,11.7],[5.1,11.7]]),
  cut("accent",[[5.3,12],[7.7,14.6],[11.4,14.6],[13.3,12]]),
  cut("ground",[[6.3,9.8],[8.1,9.8],[8.1,11],[6.3,11]]),
  cut("ground",[[9.2,9.8],[11,9.8],[11,11],[9.2,11]]),
  cut("ground",[[12,9.8],[13.5,9.8],[13.5,11],[12,11]]),
  ...line("light",[[4.3,4.2],[8.5,4.7],[12.1,4],[16.3,4.7]],0.7)
];
const border = [
  cut("shade",[[1,6],[1,14],[15,16],[28,12],[40,14],[56,16],[69,13],[80,18],[98,16],[98,6]]),
  oval("light",74,23,3.3,3.3),
  cut("shade",[[45,21],[52,25],[58,22],[63,22],[69,19],[49,19]]),
  ...line("accent",[[58,17],[68,16],[77,19],[90,18]],0.8),
  ...line("light",[[72,16],[83,18],[94,17]],0.65)
];

export default {
  secondPlacement:[62,22,21,10],
  id:"r8-revolver-midnight-ferry", name:"Midnight Ferry",
  palette:{ground:"#37497a",ink:"#b9bfde",light:"#f5e7c4",accent:"#ef8b70",shade:"#646d9b"},
  subject, border, placement:[1.5,0.4,1], surfaces:{}
};
