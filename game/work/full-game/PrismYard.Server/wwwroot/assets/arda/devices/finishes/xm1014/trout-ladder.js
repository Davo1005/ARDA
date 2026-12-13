import { cut, line, oval } from "../r8-revolver/illustration.js";

// UX/UI 06. Trout Ladder — a panorama along the river. Side and front use this editable drawing.
const subject = [
  cut("ink",[[1.2,8.4],[5.3,10.4],[7.1,13.9],[11.2,15.7],[15.7,14.8],[19.4,12.3],[17.2,10],[13.5,8.5],[9.4,8],[6.1,9.3],[1.4,5.6]]),
  cut("accent",[[8,13.3],[10.7,17.8],[13.6,17.8],[13,15.1]]),
  cut("light",[[6.8,9.9],[12.6,10.2],[17.4,12.1],[15.2,10.1],[12,8.9],[8.2,8.8]]),
  oval("accent",9.7,13.2,0.95,0.85),
  oval("accent",12.2,13.6,0.8,0.75),
  oval("ground",16.3,13.1,0.65,0.65),
  ...line("light",[[2,4.6],[6.7,5.6],[11.6,4.8],[16.9,6.3]],0.7)
];
const border = [
  cut("shade",[[1,7],[15,14],[32,13],[42,19],[57,21],[69,18],[87,23],[98,21],[98,7]]),
  ...line("light",[[39,18],[49,20],[56,19.5]],0.9),
  cut("ink",[[58,22],[64,25],[68,25.1],[66,23.2],[69,21.6],[65,22.2],[61,21]]),
  cut("accent",[[77,19.2],[83,22],[88,22.2],[85,20.5],[87.7,19],[83,19.7],[80,18.9]]),
  oval("light",95,23,1.3,1.3)
];

export default {
  id:"xm1014-trout-ladder", name:"Trout Ladder",
  palette:{ground:"#286176",ink:"#86cbc4",light:"#fce3a4",accent:"#dc8479",shade:"#418da0"},
  subject, border, placement:[-0.3,0.7,1.01], surfaces:{}
};
