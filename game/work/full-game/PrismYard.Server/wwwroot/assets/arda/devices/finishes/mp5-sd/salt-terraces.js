import { cut, line } from "../five-seven/paper.js";

const palette = {
  ground: "#bb795f",
  ridge: "#e9ba86",
  brine: "#63a9ab",
  chalk: "#ece0bb",
  shade: "#526f79"
};

const patches = [
  cut("shade",[[-1,-1],[-1,8],[11,10],[24,18],[41,19],[65,28],[100,30],[100,-1]]),
  cut("ridge",[[-1,-1],[-1,6],[11,8],[25,16],[41,17],[66,25],[100,27],[100,-1]]),
  cut("brine",[[3,6],[13,8],[26,15],[39,16],[31,12],[20,9],[15,5]]),
  cut("chalk",[[19,4],[29,10],[47,14],[61,21],[79,23],[70,18],[48,11],[33,7],[27,3]]),
  cut("brine",[[44,5],[51,9],[68,14],[60,8],[54,5]]),
  ...line("chalk",[[1,18],[11,20],[23,26],[35,26]],0.8)
];

const front = [
  cut("shade",[[0,2],[27,17],[47,17],[70,26],[100,25],[100,1]]),
  cut("chalk",[[8,3],[31,15],[50,15],[74,23],[91,23],[73,18],[51,11],[26,9]]),
  cut("brine",[[36,4],[53,10],[68,13],[61,7]])
];

export default {
  id: "mp5-sd-salt-terraces",
  name: "Salt Terraces",
  palette, patches, front,
  surfaces: {metal: "#746d68", bevel: "#c1ae94", polymer: "#706860"}
};
