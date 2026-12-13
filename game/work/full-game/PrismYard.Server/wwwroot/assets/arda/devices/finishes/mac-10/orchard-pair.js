import { cut, line } from "./illustration.js";

const palette = { ground: "#edda9f", green: "#327055", leaf: "#74a46c", pear: "#d5a43a", red: "#b34e49", cream: "#fff2cd" };

function pear(x,y,s,fruit) {
  const contour=[[-2.9,0],[-3.3,1.8],[-2.8,3.5],[-1.4,6.1],[-.8,8.6],[.7,9.1],[1.5,7.2],[1.7,5.4],[3.4,3.3],[3.6,1.2],[2.5,-.25],[.3,-.85]];
  return [cut(fruit,contour.map(([u,v])=>[x+u*s,y+v*s])),
    ...line("green",[[x+.2*s,y+8.6*s],[x+1.4*s,y+10.8*s]],.54*s),
    ...line("cream",[[x-2.2*s,y+1.7*s],[x-2.2*s,y+3*s],[x-1.25*s,y+4.8*s]],.42*s)];
}
const subject=[
  ...pear(6.1,4,1.18,"pear"), ...pear(13.4,3.9,.85,"red"),
  cut("green",[[6.7,15.6],[3.4,16.9],[1.9,19.4],[5.8,18.8],[7.9,16.7]]),
  cut("leaf",[[14.3,12.4],[15.7,15],[18.4,15.6],[17.4,13.5]])
];

const border = [
...[4,13,80,90].map((x,i)=>cut("leaf",[[x,23-i%2*4],[x+2,25-i%2*4],[x+6,25-i%2*4],[x+4,23-i%2*4]]))
];

export default {
  id: "mac-10-orchard-pair", name: "Orchard Pair",
  placement: [-5, -0.25, 0.94], palette, subject, border,
  surfaces: { rubber: "#416353", metal: "#637570", bevel: "#c2bd9e" }
};
