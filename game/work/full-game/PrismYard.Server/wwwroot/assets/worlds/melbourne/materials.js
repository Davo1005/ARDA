// Local finishes for the Glasswing district. All meshwork and colour designs are original.
const stone = (color, metres = 1.6, cell) => ({color, surface: {kind: "limestone", metres, cell, strength: cell === undefined ? .16 : .66, roughness: .84, specular: .08}});
const enamel = color => ({color, surface: {kind: "brushed-metal", metres: .78, cell: 2, strength: .20, roughness: .48, specular: .32}});
const pane = color => ({color, surface: {kind: "glass", metres: 2.1, strength: .25, roughness: .26, specular: .37}});

export const materials = {
  sandstone: stone("#d8b79b", 1.5), cornice: stone("#af8974"), jambShade: stone("#775c56"),
  jambSun: stone("#d5a37f"), patina: enamel("#557f76"), verandaShade: enamel("#474d52"),
  blueTile: {color:"#477270",surface:{kind:"wet-tile",metres:.77,strength:.23,roughness:.32,specular:.29}},
  bluePane: pane("#45616a"), shopGlass: pane("#394f55"), skyPane: pane("#849d9c"),
  shadedFloor: stone("#a58f82", .85, 3), warmFloor: stone("#c5ad93", .85, 3),
  softFloor: stone("#b59e8a", .85, 3),
  basalt: stone("#676e74", 1.3, 1), paver: stone("#bdafa3", 2.5, 1), grout: stone("#8f8985"),
  bluestone: stone("#7d8690", 1.75, 1), border: stone("#e4d3af"), terrazzo: stone("#c3a991", .85, 3),
  shell: stone("#d9b18d"), brick: stone("#b7755e", 1.85, 0), umber: stone("#885a50", 1.85, 0),
  ecru: stone("#f5e2bd"), ink: enamel("#263f47"), green: enamel("#326760"),
  mint: enamel("#8cb8a3"), copper: enamel("#c17e52"), gold: enamel("#efb453"),
  frame: enamel("#50636a"), steel: enamel("#96a7a4"), pane: pane("#5d8990"),
  glint: pane("#b3d0c4"), skylight: pane("#c0ddd4"), shade: stone("#837875"),
  muralInk: {color: "#253f54"}, coral: {color: "#f4755d"}, plum: {color: "#755282"},
  pollen: {color: "#ffce64"}, jade: {color: "#59b6a7"}, chalk: {color: "#e9ddbf"},
  skyline: {color: "#94a3aa"}, far: {color: "#aab6ba"}
};
