import { cut, line, oval, star, arc } from "../r8-revolver/illustration.js";

// UX/UI 06. North by Amber — celestial instruments. Side and front use this editable drawing.
const subject = [
  ...arc("ink",10,10,9.1,9.1,0,360,1.4),
  star("light",10,10,7.8,7.8,4,0.32),
  cut("ink",[[10,18.1],[10,10],[7.9,12]]),
  cut("accent",[[17.7,10],[10,10],[12.3,12]]),
  cut("ink",[[10,2.1],[10,10],[12.1,7.6]]),
  cut("accent",[[2.2,10],[10,10],[7.7,7.9]]),
  oval("ground",10,10,2,2),
  oval("light",10,10,0.8,0.8)
];
const border = [
  ...line("shade",[[1,17],[17,25],[35,22],[53,25],[67,19],[78,22],[97,21]],1.5),
  cut("light",[[53,23],[54.2,23],[54.2,26],[53,26]]),
  cut("accent",[[62,20],[63,20],[63,22.5],[62,22.5]]),
  cut("light",[[72,20],[73,20],[73,23.5],[72,23.5]]),
  cut("accent",[[84,21],[85.2,21],[85.2,24],[84,24]]),
  cut("light",[[90,21.5],[97,25],[95,21],[93,21],[91,18]])
];

export default {
  id:"r8-revolver-north-by-amber", name:"North by Amber",
  palette:{ground:"#224f61",ink:"#83c8b1",light:"#f9e5a8",accent:"#f18663",shade:"#407c87"},
  subject, border, placement:[0.9,-0.4,1.02], surfaces:{}
};
