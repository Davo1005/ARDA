import { cut, line, arc } from "../r8-revolver/illustration.js";

// UX/UI 06. Copper Watering Can — the glasshouse. Side and front use this editable drawing.
const subject = [
  ...arc("ink",14.7,11.5,3.7,3.9,267,459,1.25),
  cut("ink",[[6,5.2],[5.8,12.7],[13.6,13.5],[15.4,11.5],[16,6.3],[13.4,4.7],[8.3,4.3]]),
  cut("accent",[[2.7,13.9],[3.6,14.3],[7.6,9.8],[7.5,7.4],[5.8,8.9]]),
  cut("light",[[1,14.4],[3.6,16],[4.8,14.3],[2.1,13]]),
  ...line("light",[[7.4,12.6],[12.4,13.1]],1),
  ...line("accent",[[7.5,6.1],[11.8,5.5],[14.6,6.5]],0.75),
  cut("ink",[[1.3,12.1],[2.2,12.8],[2,11.5],[1.1,11.2]])
];
const border = [
  cut("shade",[[1,8],[22,13],[37,12],[53,17],[70,18],[84,21],[98,19],[98,3]]),
  cut("ink",[[42,16],[47,22],[52,25],[49,20]]),
  cut("accent",[[64,18],[66,22],[69,24],[68,20]]),
  cut("light",[[78,18],[80,21],[82,22.5],[81,19]]),
  cut("ink",[[89,21],[92,24],[94,25],[93,21]]),
  ...line("light",[[42,11],[51,12],[59,11],[69,15]],0.8)
];

export default {
  id:"aug-copper-watering-can", name:"Copper Watering Can",
  palette:{ground:"#37497a",ink:"#b9bfde",light:"#f5e7c4",accent:"#ef8b70",shade:"#646d9b"},
  subject, border, placement:[0.8,0.3,0.97], surfaces:{}
};
