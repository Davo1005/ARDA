import { cut, line, oval } from "../five-seven/paper.js";

const palette = {ground:"#285a49", leaf:"#7fa85c", rind:"#f29a2e", pith:"#ffe4a7", flesh:"#e77630"};
const wedges = Array.from({length:7},(_,i)=>{
  const start=(i/7)*Math.PI*2+0.08,end=((i+1)/7)*Math.PI*2-0.08;
  const arc=Array.from({length:4},(_,j)=>{
    const a=start+(end-start)*j/3;
    return [28.8+9*Math.cos(a),15+7.5*Math.sin(a)];
  });
  return cut(i%2?"rind":"flesh",[[28.8,15],...arc]);
});
const patches = [
  cut("leaf",[[3,10],[8,18],[20,22],[16,15]]),
  ...line("rind",[[28,7],[44,8],[53,14],[61,21],[67,22],[72,19],[74,15],[80,13],[88,14],[101,22]],3.8),
  ...line("pith",[[52,13],[62,21],[67,22],[71,19]],0.9),
  cut("leaf",[[74,18],[78,23],[91,25],[86,21]]),
  cut("leaf",[[44,12],[45,20],[53,26],[51,18]]),
  oval("rind",28.8,15,11.9,10.3,20),oval("pith",28.8,15,10.1,8.7,20),
  ...wedges,oval("pith",28.8,15,1.3,1.25)
];
const front = [oval("rind",50,15,34,12,16),oval("pith",50,15,28,10,16),
  cut("flesh",[[48,15],[29,21],[47,24]]),cut("rind",[[53,15],[57,24],[72,20]]),
  cut("flesh",[[53,13],[72,17],[70,10]]),cut("rind",[[49,12],[60,7],[34,7]])];
export default {id:"m4a4-citrus-peel",name:"Citrus Peel",palette,patches,front,
  surfaces:{metal:"#546854",bevel:"#a8a473",seam:"#333f38"}};
