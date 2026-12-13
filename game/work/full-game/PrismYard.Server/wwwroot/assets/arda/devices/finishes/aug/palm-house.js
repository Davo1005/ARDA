import { cut, line } from "../r8-revolver/illustration.js";

// UX/UI 06. Palm House — the glasshouse. Side and front use this editable drawing.
const subject = [
  cut("ink",[[1.8,4.1],[1.8,11.2],[4.4,14],[6.4,14.2],[7.2,16.1],[10.4,18.1],[13.3,15.9],[14.1,14],[16.1,13.8],[18.5,11.2],[18.5,4.1]]),
  cut("light",[[3.2,6.1],[3.2,10.5],[5.6,12.6],[5.6,6.1]]),
  cut("accent",[[7,6.1],[7,13.3],[9.6,16],[9.6,6.1]]),
  cut("light",[[11,6.1],[11,16],[13.2,13.4],[13.2,6.1]]),
  cut("accent",[[14.5,6.1],[14.5,12.5],[17,10.5],[17,6.1]]),
  ...line("ink",[[3.1,9],[17.5,9]],0.72),
  cut("ink",[[8.6,4],[11.8,4],[11.8,9.7],[8.6,9.7]]),
  ...line("light",[[1.3,3.4],[19,3.4]],0.7)
];
const border = [
  cut("shade",[[1,6],[1,13],[17,14],[32,11],[52,12],[65,17],[84,18],[98,24],[98,5]]),
  ...line("ink",[[41,17],[51,21],[65,23],[82,24],[96,23]],0.95),
  ...line("ink",[[51,21],[52,14]],0.75),
  ...line("ink",[[65,23],[67,16]],0.75),
  ...line("ink",[[82,24],[84,19]],0.75),
  cut("light",[[56,23.1],[65,24.6],[70,24],[61,23.8]])
];

export default {
  id:"aug-palm-house", name:"Palm House",
  palette:{ground:"#396459",ink:"#eea36c",light:"#fde4bb",accent:"#9ccabb",shade:"#4f8578"},
  subject, border, placement:[-0.4,0,1], surfaces:{}
};
