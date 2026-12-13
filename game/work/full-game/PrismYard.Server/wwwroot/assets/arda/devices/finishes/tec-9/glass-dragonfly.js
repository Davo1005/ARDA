import { cut, line, oval } from "../five-seven/paper.js";

const palette = {
  ground: "#263e4b",
  lead: "#59717e",
  glass: "#7bc3bd",
  pearl: "#d6efcf",
  copper: "#eaa775"
};

const patches = [
  ...line("lead",[[0,8],[14,13],[28,13],[49,17],[74,18],[100,12]],1.4),
  cut("glass",[[44,16],[25,24],[13,24],[18,20],[30,17]]),
  cut("pearl",[[46,17],[53,24],[69,27],[64,22],[54,18]]),
  cut("glass",[[45,15],[32,14],[21,8],[28,7],[39,10]]),
  cut("pearl",[[47,15],[58,15],[72,9],[66,8],[54,11]]),
  ...[[[20,23],[31,20],[43,17]],[[53,20],[62,23]],[[28,9],[39,12]],[[53,13],[64,10]]].flatMap(p=>line("lead",p,.65)),
  ...line("copper",[[36,5],[42,11],[47,15],[51,21]],2.0),
  oval("copper",51.5,22,2.0,1.8),oval("glass",84,16,1.9,1.6)
];

const front = [
  cut("glass",[[11,21],[27,24],[49,15],[24,17]]),cut("pearl",[[52,16],[72,24],[90,23],[76,18]]),
  cut("glass",[[48,13],[34,8],[17,7],[29,12]]),cut("pearl",[[52,13],[71,13],[86,7],[69,8]]),
  ...line("copper",[[44,5],[51,15],[56,24]],2.3)
];

export default {
  id: "tec-9-glass-dragonfly",
  name: "Glass Dragonfly",
  palette, patches, front,
  surfaces: {metal: "#53666e", bevel: "#aab9a9", polymer: "#405960"}
};
