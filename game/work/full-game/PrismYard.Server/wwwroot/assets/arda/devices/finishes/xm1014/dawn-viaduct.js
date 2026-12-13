import { cut, line, oval } from "../r8-revolver/illustration.js";

// UX/UI 06. Dawn Viaduct — a panorama along the river. Side and front use this editable drawing.
const subject = [
  oval("light",13.6,15.9,3.3,3.3),
  cut("shade",[[0.5,9.3],[5.2,13],[8.5,10.3],[13.8,14],[19.3,10.2],[19.3,5],[1,5]]),
  cut("ink",[[1,6],[1,13],[19,13.5],[19,6],[17,6],[16.8,9.4],[15.9,10.8],[14.7,11],[13.7,10.5],[13.1,9.2],[13.1,6],[11,6],[11,9.2],[10.2,10.6],[9.1,10.9],[7.8,10.4],[7.1,9.1],[7,6],[5,6],[5,9],[4.2,10.2],[3.2,10.1],[2.5,9],[2.5,6]]),
  ...line("light",[[1,13.5],[19,14]],0.65),
  ...line("accent",[[2,4.5],[6.5,4.1],[12,5],[17.8,4.4]],1.1)
];
const border = [
  cut("shade",[[1,12],[12,17],[31,13],[47,18],[63,20],[72,17],[96,20],[98,6],[1,4]]),
  ...line("ink",[[26,20],[97,24]],1.6),
  ...line("ink",[[43,20.5],[43.3,16]],1.05),
  ...line("ink",[[58,21.7],[58.3,17.4]],1.05),
  ...line("ink",[[73,22.5],[73.3,18.6]],1.05),
  ...line("ink",[[88,23.2],[88.3,19]],1.05),
  oval("light",69,26,2.1,2.1)
];

export default {
  id:"xm1014-dawn-viaduct", name:"Dawn Viaduct",
  palette:{ground:"#d18c67",ink:"#573d48",light:"#f5e2b8",accent:"#4e777c",shade:"#b47256"},
  subject, border, placement:[-0.4,0,1], surfaces:{}
};
