// Original depot palette. Colour is sRGB; roughness and metalness are unitless.
const stone = (color) => ({ color, roughness: 0.96, metalness: 0 });
const enamel = (color) => ({ color, roughness: 0.48, metalness: 0.2 });
const iron = (color) => ({ color, roughness: 0.62, metalness: 0.76 });

export const depotMaterials = {
  mortar: stone("#77665a"),
  tuffRose: stone("#b98471"),
  tuffPeach: stone("#c7947e"),
  tuffDusk: stone("#a97969"),
  tuffGrey: stone("#b69a86"),
  tuffLight: stone("#cca18b"),
  basalt: stone("#454a49"),
  basaltLight: stone("#5f625b"),
  basaltDark: stone("#373c3c"),
  concrete: stone("#969184"),
  concreteShade: stone("#777669"),
  skylightFloor: stone("#b6a78b"),
  frameShadow: stone("#615f57"),
  oilyFloor: stone("#706c5d"),
  tar: stone("#454541"),
  steel: iron("#566465"),
  lattice: iron("#49595d"),
  railWeb: iron("#785e4b"),
  railHead: iron("#a7aaa0"),
  railTie: stone("#60584d"),
  millScale: iron("#364043"),
  zinc: iron("#98a29d"),
  glass: enamel("#82a6a7"),
  glassDark: enamel("#526e73"),
  glassSky: enamel("#b6cac3"),
  putty: stone("#b8af95"),
  pine: stone("#85715c"),
  brass: iron("#a48a55"),
  tramRed: enamel("#a64232"),
  tramShade: enamel("#833d32"),
  tramPatina: stone("#745647"),
  tramIvory: enamel("#e2cba4"),
  tramRoof: stone("#a89d88"),
  tramGlass: enamel("#4a6568"),
  tramReflection: enamel("#60777a"),
  rubber: stone("#343733"),
  lamp: enamel("#f4e6be")
};
