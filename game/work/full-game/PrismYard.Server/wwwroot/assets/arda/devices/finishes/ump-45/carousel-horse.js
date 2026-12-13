import { cut, oval, line } from "../five-seven/paper.js";

// A carved pony stretches diagonally between two painted carousel poles.
const palette = {
  ground: "#713b55",
  pony: "#f1cd9b",
  mane: "#c56c63",
  gold: "#eab658",
  mint: "#8ac3ad",
};

const patches = [
...[15,61,89].flatMap(x=>line("gold",[[x,0],[x,31]],1.35)),
  ...[5,12,19,26].flatMap(y=>line("mint",[[13.8,y],[16.2,y+1.8]],1.55)),
  cut("pony",[[12,13],[17,16],[25,15],[30,16],[34,21],[34,24],[37,23],[39,24],[39,21],[44,18],[43,16],[38,17],[34,13],[34,10],[39,8],[44,10],[42,7],[38,6],[31,9],[27,10],[23,9],[19,6],[13,6],[14,8],[18,8],[20,12],[16,13]]),
  cut("mane",[[30,16],[31,20],[34,23],[36,22],[34,21],[35,19],[33,19],[33,17]]),
  cut("mane",[[17,15],[12,18],[8,16],[6,12],[4,11],[8,10],[12,12],[11,14]]),
  cut("mint",[[21,16],[30,16],[28,12],[23,12]]), oval("gold",25.5,14.2,1.15,1.15,6),
  oval("ground",38.6,20.3,.6,.6,6),
  ...line("gold",[[49,23],[61,19],[74,22],[89,19],[100,22]],.72),
];

const front = [
...[28,50,72].flatMap(x=>line("gold",[[x,2],[x,28]],2)),
  ...[28,50,72].map(x=>cut("mint",[[x-5,15],[x,19],[x+5,15],[x,11]])),
];

export default {
  id: "ump-45-carousel-horse", name: "Carousel Horse", palette, patches, front,
  surfaces: {metal: "#715d61", bevel: "#b0a196", seam: "#403746"}
};
