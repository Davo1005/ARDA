// The mask colors only the enamel. Each polygon traces the original
// photographed-looking inlay within the corresponding 960 × 540 image.
export const heldStudies = {
  13: {
    name: "chorus-knot", picture: "chorus-knot-held.webp", mask: "chorus-knot-panel.png",
    size: [960,540], gripPx: [558,344],
    panelQuadPx: [[69,181],[610,105],[649,260],[70,211]],
    panelSectionsPx: [[65,186,206],[125,182,209],[211,180,210],[238,165,210],
      [258,140,210],[325,130,208],[395,117,200],[468,109,210],[540,111,253],
      [556,114,273],[581,120,231],[615,139,210],[650,192,198]],
    indicators: [
      {material:"knotLead",centerPx:[457,84],
        polygonPx:[[401,104],[414,103],[425,98],[440,85],[454,73],[466,67],[478,65],
          [484,66],[472,69],[462,76],[446,92],[432,102],[420,106],[402,107]]},
      {material:"knotReply",centerPx:[519,87],
        polygonPx:[[480,72],[488,71],[499,75],[518,88],[536,96],[553,100],[560,100],
          [552,103],[535,101],[517,97],[504,89],[491,80]]}
    ]
  },
  14: {
    name: "lantern-fold", picture: "lantern-fold-held.webp", mask: "lantern-fold-panel.png",
    size: [960,540], gripPx: [649,327],
    panelQuadPx: [[109,67],[530,119],[480,487],[101,454]],
    indicators: [
      {material:"foldOne",centerPx:[422,122],polygonPx:[[427,103],[437,104],[417,140],[407,139]]},
      {material:"foldTwo",centerPx:[452,124],polygonPx:[[458,106],[468,107],[447,143],[437,142]]}
    ]
  }
};
