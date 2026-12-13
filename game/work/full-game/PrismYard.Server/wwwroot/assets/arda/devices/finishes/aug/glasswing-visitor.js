import { cut, line, oval, star } from "../r8-revolver/illustration.js";

// UX/UI 06. Glasswing Visitor — the glasshouse. Side and front use this editable drawing.
const subject = [
  cut("ink",[[10,9.4],[7.5,15.4],[1.5,18.1],[1.1,13.4],[4.3,10],[3.1,7.9],[4.4,4.5],[7.7,5.2]]),
  cut("ink",[[10,9.4],[13,15.5],[19,17.6],[19.1,13.2],[15.8,10],[17.3,7.8],[15.5,4.7],[12.2,5.4]]),
  cut("light",[[2.6,16],[6.6,14],[8.6,10.8],[5.2,11.3],[2.8,13.1]]),
  cut("light",[[17.5,15.7],[13.7,14.1],[11.7,10.8],[15,11.7],[17.4,13.4]]),
  cut("accent",[[4.2,8.4],[8.7,9.6],[7.4,6.5],[5.4,5.7]]),
  cut("accent",[[12,9.1],[15.9,8.6],[14.6,5.9],[12.8,6.4]]),
  oval("ground",10.1,9.6,0.8,4.2),
  ...line("ink",[[10,13.1],[8.5,15.8],[7.4,16.7]],0.65),
  ...line("ink",[[10.2,13],[11.2,15.8],[12.7,16.8]],0.65)
];
const border = [
  cut("shade",[[1,4],[1,12],[15,17],[35,12],[49,18],[63,17],[75,21],[87,20],[98,24],[98,3]]),
  ...line("ink",[[40,19],[51,22],[60,19],[71,24],[84,23],[98,26]],0.9),
  ...line("accent",[[60,19],[67,16],[72,17],[71,24]],0.8),
  ...line("ink",[[82,18],[84,23]],0.7),
  star("light",94,21.5,1.6,1.9,4)
];

export default {
  id:"aug-glasswing-visitor", name:"Glasswing Visitor",
  palette:{ground:"#286176",ink:"#86cbc4",light:"#fce3a4",accent:"#dc8479",shade:"#418da0"},
  subject, border, placement:[1.2,0,0.98], surfaces:{}
};
