import { casting, cheeks, exterior, flutes, grip, shape } from "./exterior.js";

// UX/UI 06. Broad wedged roof and low continuous cheek over a weighty heel.
const art=exterior("desert-eagle");
casting(art,[[-15,6,12,4],[-12,5,16,5.5],[-6,6,19,5.8],[3,7,17,5.7],
  [9,8,15.5,5.3],[28,10,13.5,4.1],[31,10.5,13,3.8]]);
casting(art,[[-13,4,9,4],[-5,3,10,5],[12,4,11,4.8],[26,6,11,3.9]],"polymer","inset");
grip(art,[[-17,-7,4,3,"rubber"],[-16,-7,5.8,4.8,"inset"],[-13,-6,5.5,5],[-5,-3,4.6,4.5],
  [1,-1,4.4,4.4],[6,-3,5.4,4.8]]);
shape(art,[[2,-4],[8,-4],[12,-1],[12,5],[10,5],[9,0],[7,-2],[2,-2]],4.8,"polymer");
cheeks(art,[[0,12],[5,11],[21,11.4],[23,12.4],[7,14.9]],5.3);
flutes(art,-12,9,3,2.3,4.3,5.65);
export default art;
