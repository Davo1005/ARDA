// UX/UI 06. Paired copper bands cross the main shell and its forward face.
const patches = [];
for (const u of [-0.08, 0.20, 0.48, 0.76]) {
  patches.push({ ink: "stripe", uv: [[u,0],[u+0.095,0],[u+0.26,1],[u+0.165,1]] });
  patches.push({ ink: "detail", uv: [[u+0.12,0],[u+0.15,0],[u+0.315,1],[u+0.285,1]] });
}

export default {
  palette: { ground: "#934836", stripe: "#ffd594", detail: "#623736" },
  surfaces: { light: "#ffd6a0" },
  patches,
  frontPatches: [0.06, 0.53].map(v => ({
    ink: "stripe", uv: [[0,v], [1,v+0.27], [1,v+0.46], [0,v+0.19]]
  }))
};
