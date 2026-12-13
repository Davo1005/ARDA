import { cut, line, oval } from "../r8-revolver/illustration.js";

// UX/UI 06. Polder Windmill — celestial instruments. Side and front use this editable drawing.
const subject = [
  cut("ink",[[6,3],[8.4,11.3],[12.3,12],[14.4,3]]),
  cut("light",[[7.7,11.5],[9.7,14.6],[13.2,12.1]]),
  cut("accent",[[10.6,11.5],[3.3,15.7],[3.6,18.2],[8.7,15.5]]),
  cut("ink",[[10.7,11.1],[15.3,18.3],[17.2,17.2],[14.2,12.4]]),
  cut("accent",[[10.7,11.3],[18.3,7.2],[17.1,5.2],[12.4,7.8]]),
  cut("ink",[[10.6,11.5],[6,4],[4.4,5.6],[7,10.1]]),
  oval("light",10.7,11.5,1.5,1.5),
  cut("ground",[[9.4,3.1],[11.8,3.1],[11.8,6],[9.4,6]]),
  ...line("ink",[[1,2.4],[9,2.3],[18.5,3]],0.9)
];
const border = [
  cut("shade",[[1,6],[1,17],[15,18],[29,14],[48,18],[62,24],[77,21],[88,17],[98,19],[98,4]]),
  ...line("accent",[[45,13],[62,20],[75,18],[97,14]],1.2),
  ...line("light",[[52,15],[63,19],[75,17],[96,13]],0.8),
  cut("ink",[[79,25],[82,26.2],[85,25],[82,25.3]]),
  cut("ink",[[87,24],[90,25],[93,24],[90,24.2]])
];

export default {
  secondPlacement:[67,22,17,10],
  id:"r8-revolver-polder-windmill", name:"Polder Windmill",
  palette:{ground:"#f2c065",ink:"#493a49",light:"#fdf2ca",accent:"#c16d41",shade:"#d89b55"},
  subject, border, placement:[-0.3,0.7,1.01], surfaces:{}
};
