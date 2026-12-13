import { cheeks, exterior, grip, shape } from "./exterior.js";

// UX/UI 06 · broad upright sail, clipped shoulder and asymmetric hand stop.
const art=exterior("chroma-sail");
grip(art,[[-14,-1,2.6,2.9],[-12,-1.1,3.1,3.4],[-6,-0.5,2.7,2.9],[2,0.8,3.2,3.1]]);
shape(art,[[-5,2],[4.7,1.8],[5,4],[1,5.6],[-5,4.2]],6.7,"polymer","inset");
shape(art,[[-4.1,4.2],[4.1,4.1],[4.3,18.5],[2.5,22.1],[0.7,24.7],[-0.5,24.7],[-3.8,19],[-4.1,13]],4.8,"skinPanel","skinTrim");
cheeks(art,[[-2.9,6],[0.1,5.6],[0.8,21.8],[-2.9,17.5]],2.44,"metal");
export default art;
