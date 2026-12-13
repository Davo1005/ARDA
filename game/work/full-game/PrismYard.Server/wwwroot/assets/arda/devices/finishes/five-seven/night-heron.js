import { cut, line, oval } from "./paper.js";

// A heron rises from a dark reed bed. Its back wing is blue and its near wing is ivory.
const palette={ground:"#173c50",water:"#286477",blue:"#61a9bb",white:"#f2e9cf",gold:"#f9a85d"};
const patches=[
  cut("water",[[0,0],[0,4],[32,7],[59,5],[81,8],[100,7],[100,0]]),
  ...line("blue",[[3,2],[17,9],[22,17]],0.9),...line("blue",[[12,1],[25,9],[31,11]],0.7),
  cut("gold",[[10,6],[9,15],[12,19],[13,12]]),cut("gold",[[22,13],[22,20],[25,24],[24.5,16]]),
  cut("blue",[[39,13],[31,26],[37,24],[41,27],[52,17],[60,15],[51,12]]),
  cut("white",[[32,8],[42,15],[46,29],[50,23],[56,26],[56,20],[62,21],[58,13],[48,10]]),
  cut("white",[[44,11],[56,16],[68,16.5],[74,22],[78,22],[76,17],[69,12],[56,10]]),
  cut("gold",[[75,21.5],[78,22],[87,19.4],[77,19.5]]),oval("ground",74.7,20.7,0.9,0.9,6),
  ...line("gold",[[45,10],[35,7],[27,8]],1),...line("gold",[[48,10],[41,6],[33,5]],0.75),
  ...line("blue",[[81,4],[93,7],[100,7]],0.8)
];
export default {id:"five-seven-night-heron",name:"Night Heron",palette,patches,
  surfaces:{metal:"#324d5e",bevel:"#809ca1",gripEdge:"#536566"},
  front:[cut("blue",[[8,5],[31,24],[52,15],[45,8]]),cut("white",[[30,6],[60,26],[70,21],[55,9]]),
    cut("gold",[[57,9],[72,14],[94,13],[67,10]])]};
