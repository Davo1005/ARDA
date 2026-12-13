import { cut, line, oval, arc } from "../r8-revolver/illustration.js";

// UX/UI 06. River Otter — a panorama along the river. Side and front use this editable drawing.
const subject = [
  cut("ink",[[1.1,6.9],[4.5,5.5],[7.5,6.3],[11.6,9.9],[12.3,13.5],[14,14.7],[16.8,14.3],[18.9,12.4],[18,11],[15.8,10.8],[15.8,8.8],[11.8,5.9],[6.6,4.1],[2.6,4.8]]),
  oval("ink",13,15,1.2,1.3),
  oval("light",16.9,12,1.65,1.2),
  oval("ground",16.4,13.2,0.55,0.55),
  oval("ground",18,12.3,0.5,0.45),
  cut("accent",[[9.1,6.8],[12.3,9.6],[14.6,9.2],[13,7.4]]),
  ...line("light",[[2,3.2],[7.7,3],[11.5,3.7]],0.6),
  ...arc("light",6,14,2.7,2.2,30,192,0.75)
];
const border = [
  cut("shade",[[1,8],[12,13],[20,11],[32,14],[47,19],[60,22],[73,19],[86,21],[99,20],[99,10],[1,6]]),
  ...arc("light",47,21,7.6,1.8,180,342,0.8),
  ...arc("accent",68,23,6.1,1.4,0,165,0.8),
  ...arc("light",87,21.5,7.2,1.4,185,346,0.8),
  cut("ink",[[73,20],[77,24],[81,24],[79,21]])
];

export default {
  id:"xm1014-river-otter", name:"River Otter",
  palette:{ground:"#224f61",ink:"#83c8b1",light:"#f9e5a8",accent:"#f18663",shade:"#407c87"},
  subject, border, placement:[0.8,0.3,0.97], surfaces:{}
};
