import { cut, line, oval } from "../five-seven/paper.js";

// UX/UI 06. A cream cable car crosses a vermilion sky; the wide cheek carries the cabin.
const palette={ground:"#bc4f37",sun:"#ffcc72",cream:"#ffebbd",glass:"#365a68",ridge:"#743e55",pine:"#294c53"};
const patches=[
  oval("sun",57,21,5.8,6.4,16),
  cut("ridge",[[0,0],[0,11],[10,17],[23,9],[41,13],[50,9],[65,17],[78,11],[94,20],[100,16],[100,0]]),
  cut("pine",[[0,0],[0,5],[14,10],[23,6],[40,9],[58,3],[74,11],[82,8],[98,14],[100,12],[100,0]]),
  ...line("cream",[[-1,22],[33,25],[102,29.7]],1.3),
  ...line("glass",[[29,18],[31,24.9],[35,25.2]],1.6),
  cut("cream",[[16,14.5],[19,19],[37,19],[41,15.3],[40,7.3],[37.5,5.6],[19,5.6],[16,8.7]]),
  cut("glass",[[19,14.2],[21,16.8],[26.6,16.8],[26.6,12],[19,12]]),
  cut("glass",[[28.6,12],[28.6,16.8],[35.5,16.8],[38.1,14.8],[38.1,12]]),
  cut("sun",[[17.3,8.2],[39.5,8.2],[38,6.6],[19,6.6]]),
  ...line("cream",[[70,13],[79,22],[86,28]],0.85)
];
const front=[cut("cream",[[9,7],[13,20],[25,24],[74,24],[88,20],[91,7]]),
  cut("glass",[[20,15],[24,20],[44,20],[44,14],[20,14]]),
  cut("glass",[[52,14],[52,20],[72,20],[80,17],[80,14]])];
export default {id:"m4a4-cable-crossing",name:"Cable Crossing",palette,patches,front,
  surfaces:{metal:"#78574c",bevel:"#b28d72",seam:"#393e40"}};
