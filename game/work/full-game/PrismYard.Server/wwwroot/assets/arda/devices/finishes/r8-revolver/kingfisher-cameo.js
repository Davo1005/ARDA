import { cut, line, oval, star } from "../r8-revolver/illustration.js";

// UX/UI 06. Kingfisher Cameo — celestial instruments. Side and front use this editable drawing.
const subject = [
  cut("ink",[[2,7],[6,9.4],[8,14.3],[11.6,16.8],[14.7,16.3],[16,14.2],[19.5,13.2],[15.3,12.4],[14,8.8],[10.4,6.3],[8.7,6.2],[6.6,3.6]]),
  cut("accent",[[4.5,7.2],[8.4,11.5],[13.3,13],[11.1,9.2],[8,7.5]]),
  cut("light",[[9.4,6.5],[13.9,12.9],[15.3,12.3],[13.6,8.6]]),
  oval("ground",13.9,14.6,0.75,0.75),
  ...line("light",[[6.8,4.5],[9.8,4.1],[14.8,5]],0.8),
  ...line("ink",[[3,3.1],[9,4.2],[17.5,4.7]],0.8)
];
const border = [
  ...line("shade",[[1,15],[25,19],[39,23],[56,23],[67,19],[79,19],[97,24]],1.8),
  cut("ink",[[48,24],[52,27],[56,26],[55,23]]),
  cut("light",[[63,20],[71,22],[75,24],[71,24.5],[66,23]]),
  cut("accent",[[79,20],[85,17],[90,17],[87,20]]),
  star("ink",94,24,2,2.5,4)
];

export default {
  secondPlacement:[62,23,22,11],
  id:"r8-revolver-kingfisher-cameo", name:"Kingfisher Cameo",
  palette:{ground:"#923f45",ink:"#f4a977",light:"#f9e6bc",accent:"#91c7a4",shade:"#66384a"},
  subject, border, placement:[-1,0.6,0.96], surfaces:{}
};
