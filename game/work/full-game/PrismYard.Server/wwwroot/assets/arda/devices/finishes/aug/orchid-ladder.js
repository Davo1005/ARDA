import { cut, line, oval } from "../r8-revolver/illustration.js";

// UX/UI 06. Orchid Ladder — the glasshouse. Side and front use this editable drawing.
const subject = [
  ...line("ink",[[4.6,2.4],[8.2,7.3],[10.4,11.6],[14.8,17.8]],1.1),
  cut("ink",[[5.3,3.4],[1.7,6.9],[2,8.6],[5.3,7.7],[7,5.4]]),
  cut("ink",[[7.3,6.3],[10.9,7.4],[14.3,6.7],[11.9,5.3],[8.2,5]]),
  oval("light",7,11.6,3.1,2.1),
  oval("light",12,12.8,2.9,2.2),
  cut("accent",[[5.9,14.5],[6.1,16.7],[9,16.2],[10.2,13.1],[9.2,11.5]]),
  cut("accent",[[8.7,11.6],[10.5,12.4],[12.9,10.3],[12,7.9],[9.7,8.7]]),
  oval("ink",9.6,11.6,1.55,1.4),
  oval("light",14.7,16.9,1.5,1.6),
  oval("accent",16.6,18.2,1.15,1.25)
];
const border = [
  ...line("shade",[[1,8],[17,10],[32,13],[50,16],[65,19],[79,21],[97,26]],1.6),
  cut("ink",[[50,15.7],[55,21.2],[61,22],[58,18.4]]),
  cut("accent",[[66,19],[68,23.7],[70,25],[70,21]]),
  cut("light",[[79,21],[85,19],[89,19],[85,22]]),
  oval("accent",93,25.1,2.1,1.8),
  oval("light",87,23.5,1.1,1.1)
];

export default {
  id:"aug-orchid-ladder", name:"Orchid Ladder",
  palette:{ground:"#554266",ink:"#e0a8bd",light:"#fae5c3",accent:"#83cabd",shade:"#81678d"},
  subject, border, placement:[1.5,0.4,1], surfaces:{}
};
