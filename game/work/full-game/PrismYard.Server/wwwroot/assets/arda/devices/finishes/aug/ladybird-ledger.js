import { cut, line, oval } from "../r8-revolver/illustration.js";

// UX/UI 06. Ladybird Ledger — the glasshouse. Side and front use this editable drawing.
const subject = [
  cut("shade",[[1.1,5.5],[4.1,13.2],[10.3,16.4],[18.6,16.9],[16,11.1],[9.7,6.3]]),
  ...line("ink",[[1.3,4.5],[7.2,9.4],[15.7,14.6]],0.75),
  oval("ink",12.2,13.8,2.6,2.3),
  oval("accent",9.3,10,5.6,5.3,16),
  ...line("ink",[[6.1,6.1],[12.3,13.6]],0.85),
  oval("ink",7.3,11.5,1.1,1),
  oval("ink",10.7,8.7,1,1.1),
  oval("ink",8.7,13.1,0.65,0.75),
  oval("ink",12.6,10.1,0.7,0.7),
  oval("light",12.5,14.5,0.65,0.65)
];
const border = [
  cut("shade",[[1,5],[21,12],[37,11],[51,17],[68,18],[81,23],[98,20],[98,3]]),
  cut("ink",[[37,13],[42,16],[49,17],[46,14]]),
  oval("ink",59,21.4,3.3,2.4),
  oval("light",58.4,21.8,0.7,0.7),
  oval("light",60.6,20.8,0.5,0.5),
  oval("accent",77,23.4,2.1,2.1),
  ...line("accent",[[44,11],[58,14],[74,15],[92,19]],0.75)
];

export default {
  id:"aug-ladybird-ledger", name:"Ladybird Ledger",
  palette:{ground:"#f2c065",ink:"#493a49",light:"#fdf2ca",accent:"#c16d41",shade:"#d89b55"},
  subject, border, placement:[0.2,-0.4,1.03], surfaces:{}
};
