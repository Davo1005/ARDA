// UX/UI 06. Cyan grid lines meet on the painted sides and sealed nose.
const patches = [];
for (const u of [0.16,0.37,0.58,0.79]) {
  patches.push({ ink: "detail", uv: [[u-0.015,0],[u+0.015,0],[u+0.015,1],[u-0.015,1]] });
}
for (const v of [0.30,0.68]) {
  patches.push({ ink: "stripe", uv: [[0,v-0.036],[1,v-0.036],[1,v+0.036],[0,v+0.036]] });
}

export default {
  palette: { ground: "#225375", stripe: "#ddf5f6", detail: "#8bc9dd" },
  surfaces: { light: "#a8e3ef" },
  patches,
  frontPatches: [0.29, 0.64].flatMap(u => [
    { ink: "stripe", uv: [[u,0],[u+0.10,0],[u+0.10,1],[u,1]] },
    { ink: "stripe", uv: [[0,u],[1,u],[1,u+0.10],[0,u+0.10]] }
  ])
};
