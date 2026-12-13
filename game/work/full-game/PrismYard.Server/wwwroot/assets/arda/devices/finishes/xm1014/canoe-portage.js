import { cut, line, oval } from "../r8-revolver/illustration.js";

// UX/UI 06. Canoe Portage — a panorama along the river. Side and front use this editable drawing.
const subject = [
  cut("ink",[[0.8,9.1],[3.8,7.8],[8.6,7.2],[15.9,8.1],[19.2,10],[17.8,6.6],[14.5,4.9],[6.1,4.7],[2.5,6.3]]),
  ...line("light",[[1.6,8.9],[6.7,7.9],[14.1,8.2],[18.5,9.4]],0.8),
  ...line("accent",[[5.7,5.7],[13.8,15.9]],1.15),
  cut("accent",[[12.1,14.3],[14.7,18.5],[17,18.2],[17.1,16.6],[14,13.8]]),
  ...line("ink",[[8.5,3.9],[12,2.7],[16.5,3.8]],0.8),
  oval("light",4.2,14.8,2.3,2.3)
];
const border = [
  ...line("shade",[[1,23],[18,19],[28,18.5],[44,23],[62,20],[77,22],[98,19]],2.2),
  cut("ink",[[49,20],[54,23.5],[58,24],[54,21.1]]),
  ...line("ink",[[55,23],[60,26]],0.7),
  cut("accent",[[69,20],[75,23.6],[79,23.6],[75,21]]),
  ...line("accent",[[76,23],[81,26]],0.7),
  cut("light",[[86,18.3],[92,21.6],[96,22],[93,19.4]])
];

export default {
  id:"xm1014-canoe-portage", name:"Canoe Portage",
  palette:{ground:"#a4c8ac",ink:"#315d5e",light:"#faedbf",accent:"#db825b",shade:"#79a49a"},
  subject, border, placement:[1.5,0.4,1], surfaces:{}
};
