import { cut, line, oval } from "../r8-revolver/illustration.js";

// UX/UI 06. Reed Heron — a panorama along the river. Side and front use this editable drawing.
const subject = [
  ...line("ink",[[7.3,3],[8.7,7.5],[10,8.5]],0.9),
  ...line("light",[[12.1,3],[11.7,6.1],[12.6,8.4]],0.8),
  cut("ink",[[2.1,7.6],[6.8,11.6],[11.4,12],[13.3,10.5],[14,12.8],[12.9,15.7],[13.3,17.3],[15,18.2],[16.5,17.6],[17,16],[15.4,15.4],[16.1,12.7],[15.4,9.2],[12.9,7.5],[7.1,7.1]]),
  cut("light",[[4.1,8.2],[8.3,10.7],[12.3,10.7],[10,8.8]]),
  cut("accent",[[16.5,16.7],[20,15.6],[16.3,15.6]]),
  oval("ground",15.4,16.7,0.55,0.55),
  ...line("accent",[[3,2.8],[5.4,4.2],[5.2,6.8]],0.7)
];
const border = [
  cut("shade",[[0.5,6],[17,10],[30,5],[47,11],[68,15.5],[84,18],[98,16],[98,4]]),
  ...line("shade",[[37,12],[52,20],[63,24]],1.2),
  ...line("ink",[[56,15],[61,19],[65,25]],0.8),
  cut("accent",[[61.9,21.8],[64.6,25.8],[66.2,25.1],[63.2,21.4]]),
  ...line("ink",[[75,16],[79,21],[85,25]],0.75),
  cut("accent",[[80.3,21.4],[84.5,25.2],[86,24.5],[81.7,20.7]]),
  oval("light",94,24,2.5,2.5)
];

export default {
  id:"xm1014-reed-heron", name:"Reed Heron",
  palette:{ground:"#28584d",ink:"#d2c578",light:"#fbf1be",accent:"#e58e75",shade:"#478375"},
  subject, border, placement:[1.2,0,0.98], surfaces:{}
};
