import { cut, line, oval } from "./paper.js";

// Nested irregular terraces descend from the orchard to a tiny white house.
const palette={ground:"#33695a",forest:"#174e4b",grass:"#7aa467",lime:"#b9d789",earth:"#e3ac64",house:"#faedc9"};
const patches=[
  cut("forest",[[0,0],[0,31],[23,31],[22,23],[14,18],[13,11],[4,7],[4,0]]),
  cut("grass",[[6,0],[6,5],[21,11],[23,17],[36,20],[39,26],[55,29],[69,31],[103,31],[103,-1]]),
  cut("lime",[[19,0],[20,4],[33,8],[36,14],[48,17],[52,23],[74,24],[87,30],[103,30],[103,-1]]),
  cut("grass",[[40,0],[41,5],[53,8],[58,15],[79,16],[90,21],[102,21],[102,-1]]),
  cut("forest",[[62,0],[68,5],[84,7],[94,13],[102,13],[102,-1]]),
  ...line("earth",[[7,5],[21,11],[23,17],[36,20],[39,26]],1.2),
  ...line("earth",[[41,5],[53,8],[58,15],[79,16],[90,21]],1.3),
  cut("house",[[54,17],[61,17],[61,21],[54,21]]),cut("earth",[[52.6,20.8],[57.5,25],[62.6,20.8]]),
  oval("forest",67.3,19.9,1.4,2.5,8),oval("forest",71.4,19.7,1.2,1.9,8)];
export default {id:"five-seven-terrace-steps",name:"Terrace Steps",palette,patches,
  surfaces:{metal:"#67765a",bevel:"#a8ae87",gripEdge:"#52604f"},
  front:[cut("lime",[[0,0],[0,10],[32,14],[41,23],[100,28],[100,0]]),
    cut("grass",[[10,0],[18,6],[53,11],[61,18],[100,20],[100,0]]),
    cut("forest",[[51,0],[62,6],[86,9],[100,14],[100,0]])]};
