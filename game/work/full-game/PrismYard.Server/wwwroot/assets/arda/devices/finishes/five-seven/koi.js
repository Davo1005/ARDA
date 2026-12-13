import { cut, line, oval } from "./paper.js";

// A white-and-vermilion koi turns across the current, its forked tail trailing a blue wake.
const palette={ground:"#183b82",wave:"#518dcc",foam:"#a0d4e0",fish:"#fff3cf",red:"#ec623d",eye:"#3a2344"};
const patches=[
  ...line("wave",[[-3,19],[9,23],[22,23],[29,20]],1.2),
  ...line("wave",[[0,13],[13,17],[25,17]],1.0),...line("foam",[[76,7],[86,4],[101,6]],1.1),
  cut("fish",[[18,22],[23,12],[33,12],[38,14],[26,18]]),
  cut("red",[[19,6],[23,13],[33,12],[37,14],[29,8]]),
  cut("fish",[[30,12],[39,17],[52,21],[65,21],[74,17],[78,13],[75,10],[63,8],[50,8],[40,10]]),
  cut("red",[[40,11],[43,16],[51,20],[56,19],[52,15],[50,10],[45,9]]),
  cut("red",[[62,20.7],[68,19.5],[72,17],[69,14],[63,14],[60,16]]),
  cut("fish",[[49,18],[48,24],[54,26],[59,20]]),cut("red",[[52,19],[53,24],[57,21]]),
  cut("fish",[[56,10],[63,6],[70,4],[68,9]]),oval("eye",72.5,14,1.3,1.3,8),
  oval("foam",82,18,1.7,1.5,8),oval("foam",87,22,2.1,1.9,8),oval("ground",87.2,22.1,1,0.85,8)
];
export default {id:"five-seven-koi",name:"Koi Current",palette,patches,
  surfaces:{metal:"#394e7b",bevel:"#7ca8bc",gripEdge:"#525773"},
  front:[oval("fish",48,15,32,9),cut("red",[[28,9],[43,7],[58,21],[43,24]]),
    oval("eye",68,16,3,1.3,8),cut("fish",[[19,16],[3,23],[7,10]])]};
