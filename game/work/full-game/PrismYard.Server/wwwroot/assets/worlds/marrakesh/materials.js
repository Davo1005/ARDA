// Original finishes for the dyers' souk and its adjoining riad.
function stone(color, metres, strength) {
  return {color, surface: {kind: "limestone", cell:0, metres, strength, roughness: .85, specular: .07}};
}

function glaze(color) {
  return {color, surface: {kind: "wet-tile", cell:3, metres: .82, strength: .32, roughness: .39, specular: .29}};
}

function cloth(color) {
  return {color,surface:{kind:"limestone",tileUrl:new URL("./woven-cloth.png",import.meta.url).href,
    metres:.29,strength:.40,roughness:.98,specular:.015}};
}

export const materials = {
  ochre: stone("#dc9870", 1.9, .57), rose: stone("#c77763", 2.1, .67),
  clay: stone("#ad6451", 1.5, .61), chalk: stone("#efcfaa", 1.2, .42),
  lime: stone("#f0d6a9", 2.63, .51), sand: stone("#d9aa80", 2.15, .39),
  brick: stone("#a86f56", .65, .69), paving: stone("#c59070", .8, .55),
  cedar: {color:"#704737",surface:{kind:"limestone",cell:2,metres:1.38,strength:.66,roughness:.74,specular:.11}},
  archShade: stone("#ac846d", 1, .5), umber: {color:"#463b3a"},
  jade: glaze("#327a70"), ivory: glaze("#f4d9a7"), ink: glaze("#304c68"),
  water: {color:"#55988c", surface:{kind:"glass", metres:.82, strength:.44, specular:.58}},
  madder: cloth("#b64e4a"), saffron: cloth("#daa746"), linen: cloth("#e8cc9b"),
  indigo: cloth("#4c556c"), copper: {color:"#b57b4c", surface:{kind:"brushed-metal", metres:.66, strength:.34}},
  brass: {color:"#edbf76"}, apricot: {color:"#f3ad59"}, plum: {color:"#784c5a"},
  horizon: {color:"#b89c9e"}, farRidge: {color:"#c7b2af"},
  marketBrick: {color:"#b48368",surface:{kind:"limestone",cell:1,metres:1.92,strength:.81,roughness:.87,specular:.07}},
  squareEarth: {color:"#c59a7b",surface:{kind:"limestone",cell:1,metres:2.91,strength:.46,roughness:.94,specular:.04}},
  courtStone: {color:"#e0c6a2",surface:{kind:"limestone",cell:3,metres:2.24,strength:.81,roughness:.72,specular:.14}},
  sunEarth:stone("#bd7959",2.8,.49), deepGlaze:glaze("#26535a"),
  seaGlaze:glaze("#448579"), warmWhite:glaze("#f2ddb4"), honeyGlaze:glaze("#c9934a")
};
