import { cut, line, oval } from "../five-seven/paper.js";

const palette = {ground:"#e8a598", mint:"#90c5b4", wax:"#333444", groove:"#686478", label:"#f19166", paper:"#f9e6be"};
const patches = [
  cut("mint",[[0,0],[0,24],[16,22],[34,0]]),
  cut("paper",[[45,0],[53,0],[74,30],[66,30]]),
  ...[3,6.5,9,5.5,8,4,6.6].map((h,i)=>cut(i%2?"wax":"groove",[[63+i*5.6,14],[65+i*5.6,14],[65+i*5.6,14+h],[63+i*5.6,14+h]])),
  oval("wax",29.5,15,13,11.6,20),
  oval("groove",29.5,15,10.8,9.6,18),oval("wax",29.5,15,10.1,8.9,18),
  oval("groove",29.5,15,7.8,6.9,16),oval("wax",29.5,15,7.1,6.2,16),
  oval("label",29.5,15,4.8,4.25,14),oval("paper",29.5,15,1.15,1.05,8),
  ...line("paper",[[18,18.6],[20,21],[22.3,22.5]],0.65),
  ...line("wax",[[49,21.5],[44,21],[42,17.5],[38,15.5]],1.25),
  cut("paper",[[36.4,15.3],[39.3,17],[40.2,15.7],[37.3,14]])
];
const front = [oval("wax",50,15,34,11,16),oval("groove",50,15,25,8.3,16),
  oval("wax",50,15,22.5,7.6,16),oval("label",50,15,11,4),oval("paper",50,15,2.1,1.15)];
export default {id:"m4a4-wax-groove",name:"Wax Groove",palette,patches,front,
  surfaces:{metal:"#6c6570",bevel:"#a99a9c",seam:"#35343f"}};
