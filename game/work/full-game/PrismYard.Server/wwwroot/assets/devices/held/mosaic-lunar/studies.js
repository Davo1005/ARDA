// Artwork coordinates in the 960 × 540 transparent images. The indicators
// follow the actual glass outlines and sit outside the independently dyed enamel.
export const heldStudies = {
  11: {
    name: "mosaic-halo",
    picture: "mosaic-halo-held.webp",
    mask: "mosaic-halo-panel.png",
    size: [960,540],
    gripPx: [555,340],
    panelQuadPx: [[408,118],[647,150],[647,220],[408,189]],
    indicators: [
      {material: "tileGlass", centerPx: [504,72],
        polygonPx: [[484,49],[557,58],[533,90],[446,84]]},
      {material: "tileGlass", centerPx: [601,83],
        polygonPx: [[569,59],[654,69],[636,103],[546,94]]},
      {material: "tileGlass", centerPx: [548,29],
        polygonPx: [[518,10],[592,19],[571,49],[493,42]]},
      {material: "tileGlass", centerPx: [631,41],
        polygonPx: [[607,20],[681,29],[665,60],[585,52]]}
    ]
  },
  12: {
    name: "lunar-shuttle",
    picture: "lunar-shuttle-held.webp",
    mask: "lunar-shuttle-panel.png",
    size: [960,540],
    gripPx: [636,299],
    panelQuadPx: [[40,68],[690,152],[690,219],[40,150]],
    // [x, upper edge, lower edge] along the swept cheek. This also lets
    // a renderer carry a longitudinal motif along the curved paint field.
    panelSectionsPx: [[41,69,71],[66,81,111],[101,97,142],[154,115,164],
      [216,129,182],[302,140,193],[394,148,198],[487,151,197],
      [550,157,197],[597,174,200],[655,183,202],[690,188,202]],
    indicators: [
      {material: "firstMoon", centerPx: [641,164],
        polygonPx: [[634,155],[638,155],[642,157],[645,161],[645,166],
          [643,170],[639,172],[634,172],[638,169],[641,165],[640,160],[638,157]]},
      {material: "secondMoon", centerPx: [612,161],
        polygonPx: [[606,153],[610,153],[614,155],[616,159],[616,163],
          [613,168],[609,169],[606,169],[610,167],[612,163],[612,158],[610,155]]}
    ]
  }
};
