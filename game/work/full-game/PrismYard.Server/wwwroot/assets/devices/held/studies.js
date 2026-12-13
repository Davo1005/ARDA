// Pixel coordinates in the supplied 960-wide RGBA art. The Chime indicators
// are ordered from the holder outwards, matching the 3D beatOne/Two/Three.
export const heldStudies = {
  9: {
    name: "echo-prism",
    picture: "echo-prism-held.webp",
    mask: "echo-prism-panel.png",
    size: [960,540],
    gripPx: [666,322],
    panelQuadPx: [[62,46],[550,163],[526,295],[96,80]],
    indicators: [
      { material: "glassLight", centerPx: [616,164], trianglePx: [[597,151],[639,155],[612,186]] }
    ]
  },
  10: {
    name: "chime-loom",
    picture: "chime-loom-held.webp",
    mask: "chime-loom-panel.png",
    size: [960,540],
    gripPx: [611,310],
    panelQuadPx: [[166,154],[435,228],[443,293],[122,247]],
    indicators: [
      { material: "beatOne", centerPx: [503,156], radiiPx: [23,9], angle: -0.29 },
      { material: "beatTwo", centerPx: [390,95], radiiPx: [25,9], angle: -0.28 },
      { material: "beatThree", centerPx: [261,39], radiiPx: [29,9], angle: -0.26 }
    ]
  }
};
