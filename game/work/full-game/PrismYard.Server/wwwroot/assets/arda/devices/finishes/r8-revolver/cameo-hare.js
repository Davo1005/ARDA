import { cut, line, oval, arc } from "../r8-revolver/illustration.js";

// UX/UI 06. Cameo Hare — celestial instruments. Side and front use this editable drawing.
const subject = [
  ...arc("light",10,10,8.8,8.8,32,316,0.75),
  cut("ink",[[4,6],[6.5,8.3],[8.4,9.5],[8.7,12.1],[6.5,17.3],[7.1,19.3],[9.1,17.6],[11,13.6],[11.4,18.7],[12.7,19],[13.8,16.5],[13.1,12.7],[16.2,10.7],[17.2,8.7],[14.5,7.4],[12.1,7.4],[10,4.2],[5.4,3.6]]),
  cut("accent",[[8.2,16.8],[8.7,16.1],[10.2,12.9],[9.3,13.5]]),
  oval("light",13.6,10.4,0.9,0.9),
  cut("light",[[10.1,8],[12.3,7.2],[10.1,4.9],[8.3,4.7]])
];
const border = [
  cut("shade",[[1,4],[1,14],[12,17],[23,11],[38,16],[57,19],[83,16],[98,22],[98,3]]),
  ...line("accent",[[46,19],[57,21.3],[75,21.5],[97,24]],1),
  cut("ink",[[65,21],[70,25],[75,26],[72,22]]),
  cut("light",[[77,21.5],[84,18],[87,19],[82,22]]),
  cut("ink",[[86,23],[90,26.6],[97,27],[93,24]])
];

export default {
  secondPlacement:[66,23,16,10],
  id:"r8-revolver-cameo-hare", name:"Cameo Hare",
  palette:{ground:"#396459",ink:"#eea36c",light:"#fde4bb",accent:"#9ccabb",shade:"#4f8578"},
  subject, border, placement:[1.2,0,0.98], surfaces:{}
};
