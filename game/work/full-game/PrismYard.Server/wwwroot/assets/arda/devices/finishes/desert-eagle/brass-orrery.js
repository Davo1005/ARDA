import { cut, line, oval } from "../five-seven/paper.js";

const palette = {
  ground: "#20374b",
  orbit: "#c0a674",
  planet: "#e9a46f",
  moon: "#e7dda7",
  blue: "#5e9fae"
};

const patches = [
  ...line("orbit",[[-4,9],[10,13],[30,16],[53,17],[75,15],[91,10]],0.7),
  ...line("blue",[[6,4],[18,11],[36,17],[60,21],[82,21],[101,18]],1.25),
  oval("orbit",29,17,12,9,20),oval("ground",29,17,10.9,8,20),
  oval("planet",31,16,6,5.4,18),cut("moon",[[26,16],[26,19],[29,21],[32,21],[29,19]]),
  ...line("moon",[[16,12],[24,12],[36,15],[44,19]],1),
  oval("moon",62,20.6,2.2,1.9),oval("blue",85,15,2.9,2.4)
];

const front = [
  oval("planet",48,15,17,8,16),
  ...line("moon",[[8,11],[28,10],[50,13],[76,20],[93,23]],1.7)
];

export default {
  id: "desert-eagle-brass-orrery",
  name: "Brass Orrery",
  palette, patches, front,
  surfaces: {metal: "#41515d", bevel: "#bda577", polymer: "#33444e"}
};
