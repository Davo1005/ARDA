import { cut, line } from "../five-seven/paper.js";

const palette = {
  ground: "#dda79b",
  paper: "#fae4ca",
  fold: "#b0bfcb",
  ink: "#46516e",
  tail: "#b95f68"
};

const patches = [
  cut("tail",[[0,3],[16,10],[27,11],[17,7]]),
  cut("fold",[[9,6],[26,16],[37,12],[29,8]]),
  cut("paper",[[24,14],[14,28],[34,20],[39,13]]),
  cut("fold",[[14,28],[37,17],[34,20]]),
  cut("paper",[[25,13],[44,18],[57,24],[47,15],[38,10]]),
  cut("ink",[[38,10],[47,15],[56,16],[62,21],[67,21],[72,18],[65,19],[59,13],[45,11]]),
  ...line("paper",[[66,13],[74,14],[86,17],[99,17]],0.9)
];

const front = [
  cut("fold",[[10,7],[23,23],[54,16]]),
  cut("paper",[[23,23],[75,24],[50,12]]),
  cut("ink",[[51,12],[72,17],[87,16],[73,13]])
];

export default {
  id: "desert-eagle-folded-crane",
  name: "Folded Crane",
  palette, patches, front,
  surfaces: {metal: "#79646c", bevel: "#c8b3ab", polymer: "#695760"}
};
