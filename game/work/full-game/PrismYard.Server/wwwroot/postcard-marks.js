import {sectors} from "./assets/sector-profiles.js";

// A detail from the first stop on each crew's route. Keep the ink separate
// from the photo so the same PNG can be saved again from the journal.
const designs = {
  "depot": ["Torn ticket", "M3 8H29V13A3 3 0 0 0 29 19V24H3V19A3 3 0 0 0 3 13Z", "M19 8L17 12L20 15L16 18L18 21L16 24M8 13H13M8 18H11M23 12V20"],
  "observatory": ["Radio dial", "M3 22A13 13 0 0 1 29 22ZM7 18L9 19M10 13L12 15M16 11V14M25 18L23 19", "M14 21A2 2 0 1 1 18 21M17 19L23 10M8 26H24"],
  "harbor": ["Sand timer", "M7 4H25M7 28H25M9 4Q9 12 15 15V17Q9 20 9 28M23 4Q23 12 17 15V17Q23 20 23 28", "M13 9H19L16 12ZM12 25L16 22L20 25ZM16 18V19"],
  "kiln-arcade": ["Potter’s tiles", "M4 4H15V15H4ZM17 4H28V15H17ZM4 17H15V28H4Z", "M23 17L29 23L23 29L17 23ZM7 12L12 7M20 7L25 12M7 20L12 25"],
  "rain-gardens": ["Irrigation leaf", "M4 23C1 10 13 5 26 4Q25 12 21 16M4 23Q9 26 15 24M3 28L18 11M10 20L10 14", "M23 16Q14 27 23 29Q32 27 23 16ZM7 23L14 22"],
  "salt-archive": ["Missing page", "M6 3H20L26 9V29H6ZM20 3V9H26M10 10H15M10 14H21", "M10 22H12M21 22H23M20 22A3.5 3.5 0 1 1 13 22A3.5 3.5 0 1 1 20 22"],
  "tideglass-works": ["Water flask", "M12 8V4H20V8L24 12V26Q24 28 22 28H10Q8 28 8 26V12ZM12 8H20M10 3H22", "M11 17Q14 14 17 17T24 17M24 13Q31 15 26 20M12 21H20M12 24H17"],
  "reedline-conservatory": ["Night pollinator", "M15 14Q9 5 3 7Q3 16 11 17Q4 24 10 26L16 20L22 26Q28 24 21 17Q29 16 29 7Q23 5 17 14", "M16 12V22M16 12L13 5M16 12L19 5M7 11L10 13M25 11L22 13"],
  "opal-viaduct": ["Rail detour", "M3 11H11L14 14M18 14L21 11H29M3 17H11L13 12M19 12L21 17H29M6 11V27M26 11V27", "M3 7H11Q14 7 16 4Q18 7 21 7H29M9 22H21L18 19M21 22L18 25"],
  "cinder-library": ["Binders’ shelf", "M3 26H29M5 7H11V24H5ZM11 4H17V24H11ZM19 9L24 7L29 22L24 24Z", "M7 12H9M13 8H15M13 20H15M21 13L25 12M5 20H11"],
  "saffron-tideworks": ["Clinic locker", "M5 8H27V28H5ZM11 8V4H21V8M5 15H11M21 15H27M8 11V13M24 11V13", "M14 13H18V17H22V21H18V25H14V21H10V17H14Z"],
  "cloudbell-conservatory": ["Pressure chart", "M4 5H28V26H4ZM4 11H28M10 3V7M22 3V7", "M7 21H12L15 14L19 23L22 17H25"],
  "kestrel-cableway": ["Rescue lamp", "M7 27H25L22 12H10ZM6 29H26M8 12L12 8H20L24 12M12 8C12 1 20 1 20 8", "M16 15Q11 24 16 24T16 15ZM3 13L5 14M29 13L27 14M2 20H5M27 20H30"],
  "cape-town": ["Water sack", "M10 4H22L19 9Q27 16 26 24Q26 28 16 28T6 24Q5 16 13 9ZM11 9H21", "M16 12V22H10ZM19 14L23 22H19ZM11 25H22"],
  "gyumri": ["Copper stitches", "M10 4H22L20 8Q30 17 21 27H11Q2 17 12 8ZM12 8H20M10 28H22", "M10 15L16 13L22 17L15 17L19 23M11 18L10 21M14 19L13 22M17 20L16 23"],
  "lisbon": ["Dressing roll", "M5 17L17 6Q25 1 28 12L24 22L16 27H11M19 21A8 8 0 1 1 3 21A8 8 0 1 1 19 21", "M14 21A3 3 0 1 1 8 21A3 3 0 1 1 14 21M21 9L26 14M19 12L24 17"],
  "marrakesh": ["Notched feather", "M6 25C4 11 16 5 28 4L25 13L20 14L22 17L17 20L15 24Z", "M3 29L22 10M9 22L10 14M14 17L18 17"],
  "melbourne": ["Printer’s bird", "M3 7L14 14Q21 5 25 12L29 13L24 15Q22 21 15 21L6 27L9 19L4 17L9 16Z", "M21 12H21.5M11 14L16 17M16 21L15 25M12 25H26"],
  "montreal": ["Jammed die", "M4 4H28V10H4ZM9 10V14H23V10M5 23H27V28H5ZM12 23V20H20V23", "M3 21L28 14M16 5V8M7 15L4 13M24 19L28 21"],
  "rio-de-janeiro": ["Five beats", "M3 24H29M4 18V22M10 12V22M16 7V22M22 12V22M28 18V22", "M3 15H5M9 9H11M15 4H17M21 9H23M27 15H29M8 28H24"],
  "seoul": ["Gold seam", "M3 11H29Q27 23 19 24H13Q5 23 3 11ZM10 27H22M6 15H11M22 15H26", "M15 11L12 15L18 19L16 24M17 18L22 16M12 3L17 7L9 8Z"],
  "stockholm": ["Winter crossing", "M3 19H29L24 25H8ZM3 29Q6 26 10 29L16 27L22 29L29 27", "M11 4L6 11H9L4 16H18L13 11H16ZM11 16V19M23 6V19M20 10L23 7L26 10M19 15L23 12L27 15"],
  "tokyo": ["Courier seal", "M3 7H29V25H3ZM3 7L12 15M29 7L20 15M4 24L10 18M28 24L22 18", "M20 16A4 4 0 1 1 12 16A4 4 0 1 1 20 16M16 14V18M14 16H18"],
  "yerevan": ["Platform clock", "M3 5H29M16 5V9M26 19A10 10 0 1 1 6 19A10 10 0 1 1 26 19M6 5L11 10M26 5L21 10", "M16 12V19L21 21M9 19H10M22 19H23M16 25V26"]
};

export function postcardMark(world) {
  if (!Object.hasOwn(designs, world)) return null;
  const [name, outline, accent] = designs[world];
  const ink = sectors[world].glow;
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.classList.add("postcard-mark");
  svg.setAttribute("viewBox", "0 0 32 32");
  svg.setAttribute("fill", "none");
  svg.setAttribute("stroke-linecap", "round");
  svg.setAttribute("stroke-linejoin", "round");
  svg.setAttribute("stroke-width", "1.8");
  svg.setAttribute("aria-hidden", "true");
  svg.dataset.motif = name;
  for (const [path, color] of [[outline, "currentColor"], [accent, ink]]) {
    const layer = document.createElementNS(svg.namespaceURI, "path");
    layer.setAttribute("d", path);
    layer.setAttribute("stroke", color);
    svg.append(layer);
  }
  return svg;
}
