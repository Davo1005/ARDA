import { line, oval } from "../five-seven/paper.js";

const palette = {
  ground: "#e5dab9",
  rail: "#cc7054",
  blue: "#426c89",
  green: "#598578",
  stop: "#fcf1d9"
};

const patches = [
  ...line("rail",[[-4,6],[15,6],[27,17],[48,17],[62,9],[78,9],[88,17],[105,17]],2.8),
  ...line("blue",[[-2,23],[16,23],[29,12],[52,12],[70,23],[99,23]],2.4),
  ...line("green",[[32,-1],[32,6],[42,17],[59,17],[74,27]],1.8),
  ...[[10,6],[16,23],[32,12],[42,17],[60,10],[78,9],[87,23]].flatMap(([x,y])=>[
  oval("blue",x,y,2.1,2.1),oval("stop",x,y,1.3,1.3)]),
  ...line("blue",[[52,5],[59,5]],0.65)
];

const front = [
  ...line("blue",[[0,20],[32,20],[50,11],[98,11]],3),
  ...line("rail",[[1,7],[36,7],[59,21],[100,21]],3),
  oval("blue",48,14,5,3.9),oval("stop",48,14,2.9,2.1)
];

export default {
  id: "tec-9-amber-transit",
  name: "Amber Transit",
  palette, patches, front,
  surfaces: {metal: "#646967", bevel: "#b0ae93", polymer: "#526461"}
};
