import { cut, line } from "../five-seven/paper.js";

// Alternating light and dark lozenges link two separate woven borders along the tapered stock.
const palette = {
  ground: "#552e43",
  warp: "#e8c892",
  weft: "#c56b56",
  indigo: "#425777",
  mint: "#83a5a1",
};

function lozenge(ink, x, y, w, h) {
  return cut(ink,[[x-w,y],[x,y+h],[x+w,y],[x,y-h]]);
}

const patches = [
...line("warp",[[-2,5],[20,8],[39,13],[61,15],[83,18],[103,19]],1.25),
  ...line("weft",[[-2,17],[20,23],[39,22],[62,26],[82,25],[103,24]],1.1),
  ...[[8,12,5.9,4.8],[21,15,7.3,5.5],[36,17,7.1,4.8],[51,19,6.7,4.2],[65,20,6.8,4.3],[79,21,6,3.4],[92,21.2,4.8,2.5]].flatMap(([x,y,w,h],i)=>[
    lozenge(i%2?"weft":"warp",x,y,w,h),lozenge(i%2?"warp":"indigo",x,y,w*.61,h*.60),
    lozenge(i%2?"indigo":"mint",x,y,w*.24,h*.27)]),
];

const front = [
lozenge("warp",49,15,42,12), lozenge("indigo",49,15,30,8),
  lozenge("weft",49,15,17,5), lozenge("mint",49,15,7,2.4),
];

export default {
  id: "awp-jacquard-runner", name: "Jacquard Runner", palette, patches, front,
  surfaces: {metal: "#565461", bevel: "#a59894", seam: "#39303e"}
};
