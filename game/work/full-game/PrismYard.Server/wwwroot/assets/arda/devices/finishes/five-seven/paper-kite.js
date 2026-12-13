import { cut, line } from "./paper.js";

// Four folded paper facets form a kite. The undulating string carries three tied bows.
const palette={ground:"#c74f78",berry:"#762e64",orange:"#ff9753",cream:"#ffe6a5",aqua:"#8bd6cb",string:"#f6c6a7"};
const bow=(x,y)=>[cut("aqua",[[x,y],[x-3,y+2],[x-3,y-1.4]]),
  cut("orange",[[x,y],[x+3,y-2],[x+3,y+1.7]])];
const patches=[
  ...line("string",[[-2,14],[10,8],[22,7],[34,13],[46,13],[53,9],[60,7]],1.2),
  ...bow(11,8),...bow(28,10),...bow(45,13),
  cut("berry",[[46,21],[64,30],[81,17],[62,2]]),
  cut("aqua",[[47,21],[61,17],[64,29]]),cut("cream",[[64,29],[61,17],[80,17]]),
  cut("orange",[[47,21],[61,17],[62,3]]),cut("berry",[[61,17],[80,17],[62,3]]),
  ...line("string",[[64,28.5],[61,17],[62,3]],0.75),
  ...line("string",[[84,8],[92,11],[101,11]],0.8)
];
export default {id:"five-seven-paper-kite",name:"Paper Kite",palette,patches,
  surfaces:{metal:"#865b70",bevel:"#cea99d",gripEdge:"#735564"},
  front:[cut("cream",[[12,16],[55,28],[87,16],[52,3]]),cut("aqua",[[12,16],[55,28],[49,16]]),
    cut("orange",[[12,16],[49,16],[52,3]]),cut("berry",[[49,16],[87,16],[52,3]])]};
