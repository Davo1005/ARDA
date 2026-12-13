import { cut, line, oval } from "../r8-revolver/illustration.js";

// UX/UI 06. Nautilus Log — celestial instruments. Side and front use this editable drawing.
const subject = [
  cut("ink",[[2,9],[3,14],[7,17.8],[13,17.8],[17,14.5],[19,10],[16,7],[15,5],[8,2.8],[4,4]]),
  cut("light",[[3.8,9],[4.8,14],[8,16.3],[13.4,16],[16,13.3],[16.7,10.2],[14.8,8.5],[12.4,8.7],[12.4,11],[14,11.4],[13,13.2],[10.3,13.8],[7.8,12.2],[7.3,9],[9.3,6.2],[13.7,5.3],[9,4.3],[6.2,5.5]]),
  ...line("accent",[[5.4,10],[3.2,11]],0.8),
  ...line("accent",[[7.2,14.8],[6,17]],0.85),
  ...line("accent",[[11.5,15.6],[12,17.6]],0.8),
  ...line("accent",[[15.7,13.3],[17.2,14.3]],0.7)
];
const border = [
  cut("shade",[[1,11],[16,17],[27,18],[42,16],[54,18],[65,22],[75,23],[85,19],[98,21],[98,6],[1,4]]),
  ...line("light",[[48,19],[56,21],[62,23],[67,23],[65,21],[73,20]],1),
  ...line("accent",[[73,23],[80,25],[86,24],[89,22],[97,24]],0.9),
  oval("light",90,18,1.1,1.1),
  oval("light",94,19,0.8,0.8)
];

export default {
  secondPlacement:[70,23,18,9],
  id:"r8-revolver-nautilus-log", name:"Nautilus Log",
  palette:{ground:"#304d57",ink:"#edb56d",light:"#f9e7c1",accent:"#72b9ad",shade:"#4d727b"},
  subject, border, placement:[0.8,0.3,0.97], surfaces:{}
};
