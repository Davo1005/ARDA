import { cut, line, oval } from "../five-seven/paper.js";

const palette = {
  ground: "#294f46",
  leaf: "#71aa75",
  petal: "#f4dbc0",
  berry: "#e66762",
  gold: "#f4bb68"
};

const patches = [
  ...line("leaf",[[-2,4],[13,11],[24,19],[38,21],[53,17],[74,17]],1.75),
  cut("leaf",[[13,11],[8,17],[11,22],[16,20],[17,15]]),
  cut("leaf",[[40,21],[44,27],[51,28],[48,22]]),
  cut("berry",[[20,18],[25,20],[30,17],[30,13],[25,8],[22,7],[17,12],[17,16]]),
  cut("leaf",[[18,19],[21,20],[23,23],[24,20],[29,20],[25,17],[23,18],[21,16]]),
  ...[[20,15],[24,16],[27,14],[22,12],[24,10]].map(([x,y])=>oval("gold",x,y,.65,.85,8)),
  ...Array.from({length:5},(_,i)=>{const a=i*2*Math.PI/5;return oval("petal",47+3.3*Math.cos(a),12+3*Math.sin(a),2.4,2.2)}),
  oval("gold",47,12,1.9,1.7)
];

const front = [
  cut("berry",[[21,19],[32,24],[47,23],[57,25],[74,21],[76,15],[49,4],[27,11]]),
  cut("leaf",[[32,23],[43,22],[49,27],[52,23],[66,24],[55,19],[47,21],[43,18]]),
  ...[[38,16],[49,13],[60,17]].map(([x,y])=>oval("gold",x,y,2,1.4))
];

export default {
  id: "mp5-sd-woodland-berry",
  name: "Woodland Berry",
  palette, patches, front,
  surfaces: {metal: "#48675c", bevel: "#a2b297", polymer: "#375949"}
};
