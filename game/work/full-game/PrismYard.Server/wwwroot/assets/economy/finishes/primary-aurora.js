// UX/UI 06. Two intersecting oblique ribbons form an open mint-and-lilac lattice.
const patches = [];
for (const u of [-0.4,-0.1,0.2,0.5,0.8,1.1]) {
  patches.push({ ink: "stripe", uv: [[u,0],[u+0.047,0],[u+0.36,1],[u+0.313,1]] });
  patches.push({ ink: "detail", uv: [[u,0],[u+0.035,0],[u-0.23,1],[u-0.265,1]] });
}

export default {
  palette: { ground: "#624571", stripe: "#b2f1cf", detail: "#dab5e6" },
  surfaces: { light: "#c5f4d1" },
  patches,
  frontPatches: [
    { ink: "stripe", uv: [[-0.12,0],[0.05,0],[0.94,1],[0.77,1]] },
    { ink: "detail", uv: [[0.89,0],[1.07,0],[0.19,1],[0.01,1]] }
  ]
};
