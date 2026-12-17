import {endpaperCourtOutline} from "./assets/worlds/cinder-library/endpaper-court-outline.js";
import {glazeYardOutline} from "./assets/worlds/kiln-arcade/glaze-yard-outline.js";
import {rainCourtOutline} from "./assets/worlds/cloudbell-conservatory/rain-court-outline.js";
import {seedExchangeOutline} from "./assets/worlds/rain-gardens/exchange-yard-outline.js";
import {coreGalleryOutline} from "./assets/worlds/salt-archive/core-gallery-outline.js";
import {floatChannelOutline} from "./assets/worlds/tideglass-works/float-channel-outline.js";
import {karasYardBounds} from "./assets/worlds/yerevan/karas-yard-bounds.js";
import {walkSurfaceHeight} from "./solo-camera.js";
import {journalPlaceForWorld} from "./field-journal.js";

// The first four coordinates follow the doorway planes and the walls (or the
// line of posts at an open pavilion). Public ramps, landings and eaves outside
// these planes belong to the street. Heights are player feet in world metres.
function enclosure(west, east, south, north, floor, eaves) {
  return {west, east, south, north, floor, eaves};
}

const courts = {
  "cinder-library": {id:"marbled-endpaper-court", name:"Marbled Endpaper Court", outline:endpaperCourtOutline},
  "rain-gardens": {id:"seed-exchange", name:"Seed Exchange", outline:seedExchangeOutline},
  "salt-archive": {id:"core-gallery", name:"Core Gallery", outline:coreGalleryOutline},
  "tideglass-works": {id:"float-gauging-channel", name:"Float Gauging Channel", outline:floatChannelOutline, walkSurfaces:true},
  "kiln-arcade": {id:"glaze-test-yard", name:"Glaze Test Yard", outline:glazeYardOutline},
  "cloudbell-conservatory": {id:"rain-chain-court", name:"Rain Chain Court", outline:rainCourtOutline}
};

function insideCourt(outline, x, z) {
  // The convex paving perimeter runs clockwise in (x,z). Exclude the edge
  // itself so the approaching paths keep their ordinary world caption.
  return outline.every(([ax,az],i) => {
    const [bx,bz] = outline[(i+1) % outline.length];
    return (bx-ax)*(z-az) - (bz-az)*(x-ax) < -1e-8;
  });
}

const rooms = {
  "mosaic-setters-workshop": enclosure(22.45, 29.73, 16.82, 23.78, 0, 3.10),
  "fern-nursery": enclosure(6.48, 13.40, 22.40, 28.77, 0, .025),
  "rush-weavers-shelter": enclosure(-18.90, -11.30, 25.60, 31.20, 0, .025),
  "cableway-dispatch-office": enclosure(23.90, 31.10, 22.50, 28.50, 0, .025),
  "wheelwrights-yard": enclosure(-3.55, 3.45, 3.90, 8.68, 0, .025),
  "calcada-pavers-yard": enclosure(3.32, 7.98, 22.64, 28.01, 3.6, 3.625),
  "salt-grading-shed": enclosure(-19.75, -12.05, -8.64, -1.27, 0, .025),
  "stockholm-chart-print-room": enclosure(-8.81, -5.01, -3.58, 2.03, 0, .025),
  "instrument-makers-bench": enclosure(-25.30, -19.80, 2.55, 7.53, 0, .025),
  "karas-jar-yard": {...karasYardBounds, floor:0, eaves:.025},
  "umbrella-repair-yard": enclosure(45.45, 52.05, -13.72, -9.95, 0, .025),
  "destination-blind-workshop": enclosure(-27.70, -23.40, -25.75, -18.60, 0, 3.00),
  "plate-cabinet-aisle": enclosure(-9.45, -3.05, 2.55, 5.915, 0, .025),
  "net-mending-shed": enclosure(8.25, 13.45, -3.60, 3.60, 0, 2.80),
  "gyumri-coppersmith": enclosure(-8.50, -4.70, -18.15, -11.95, 0, 3.55),
  "gyumri-pottery": enclosure(5, 15, -4, 5, 0, 3.18),
  "arch-tracing-yard": enclosure(18.20, 25.65, 6.90, 12.40, 0, .025),
  "viaduct-camera-obscura": enclosure(18.10, 26.90, 19, 26, 0, 3.35),
  "sedge-mounting-house": enclosure(-31.80, -23.90, 5.40, 12.90, 0, 2.70),
  "sedge-pool-bird-hide": enclosure(4.79, 10.81, 35, 41.40, 0, 2.85),
  "lantern-court": enclosure(45.38, 52.10, -9.85, -.65, 0, 2.96),
  "patio-do-choro": enclosure(-25.34, -19.46, -5.39, 2.49, 0, 3.08),
  "chartmakers-pavilion": enclosure(-8.72, -5, -10.48, -3.68, 0, 2.94),
  "stockholm-ferry-office": enclosure(-18.20, -12.65, -20.50, -15.20, 0, 2.94),
  "moon-jar-studio": enclosure(-21.30, -14, 1, 11.05, 0, 3.32),
  "feather-letterpress-floor": enclosure(17.07, 21, -3.93, 12, 0, 3.25),
  "quay-ice-house": enclosure(-19.86, -14.14, 11.14, 18.86, 0, 4.22),
  "harbour-sail-repair-loft": enclosure(-21.36, -14.74, -18, -10, 1.6, 5.45),
  "transom-studio": enclosure(5.5, 11.5, 20.75, 25.25, 0, 3.08),
  "atelier-du-velo": enclosure(19.23, 25.07, 7.50, 16.50, 0, 3.26),
  "indigo-dye-court": enclosure(19.20, 26.30, -12.20, -2.80, 0, 3.26),
  "souk-weaving-room": enclosure(-16.86, -10.14, -3.66, 2.46, 0, 3.36),
  "station-clockmakers-room": enclosure(-20, -12, 29.45, 35.05, 0, 3.65),
  "station-waiting-room": enclosure(-9.25, 1.55, 31, 39, 0, 3.65),
  "miradouro-do-ascensor": enclosure(-20.35, -15.65, 18.60, 24.50, 3.6, 6.79),
  "oficina-do-azulejo": enclosure(-2.77, 4.97, -1.77, 4.17, 0, 3.07),
  "padaria-do-mercado": enclosure(23.9, 30.1, -12.4, -3.8, 0, 3.05),
  "colour-mixing-room": enclosure(17.10, 20.90, -14.40, -5.60, 0, 3.48),
  "book-exchange": enclosure(-24, -20.90, -2.45, 5.48, 0, 2.92)
};

// The player can turn the blind from its floor space in front of the case or beside its crank.
export function atDestinationBlind({x,y,z}) {
  return Math.abs(y) <= .025 && x >= -26.35 && x <= -23.95 && z >= -23.75 && z <= -19.12;
}

export function locatePostcardPlaces(layout, landmark) {
  const available = [];
  function add(roomId, name, bounds = rooms[roomId], solids) {
    const room = layout.rooms?.find(item => item.id === roomId);
    if (!room || !bounds) return;
    if (room.x > bounds.west && room.x < bounds.east && room.z > bounds.south && room.z < bounds.north) {
      available.push({name, bounds, solids});
    }
  }
  const featured = journalPlaceForWorld(layout.world);
  if (featured && landmark?.name) add(featured.room, landmark.name);
  if (layout.world === "kiln-arcade" && hasFurnishing(26.35, 23.1, 4.32, 1.08)) {
    addFurnishedRoom("mosaic-setters-workshop", "Mosaic Setter’s Workshop");
  }
  if (layout.world === "cloudbell-conservatory" && hasFurnishing(10, 27.97, 3.64, .94)) {
    addFurnishedRoom("fern-nursery", "Fern Propagation Nursery");
  }
  if (layout.world === "cape-town") add("quay-ice-house", "Quay Ice House");
  if (layout.world === "gyumri") {
    add("gyumri-coppersmith", "Gyumri Coppersmith");
    addFurnishedRoom("wheelwrights-yard", "Wheelwright’s Yard");
  }
  if (layout.world === "montreal" && hasFurnishing(8.5, 24.63, 3.98, .84)) {
    addFurnishedRoom("transom-studio", "Maple Transom Studio");
  }
  if (layout.world === "marrakesh") add("souk-weaving-room", "Souk Weaving Room");
  if (layout.world === "melbourne") {
    add("book-exchange", "Tram Lane Book Exchange");
    add("colour-mixing-room", "Colour Works Ink Room");
    const hasRoller = layout.blocks?.some(b => Math.abs(b.x+27.20)<.001 && Math.abs(b.z+22)<.001 &&
      Math.abs(b.w-.80)<.001 && Math.abs(b.d-4)<.001);
    if (hasRoller) addFurnishedRoom("destination-blind-workshop", "Destination Blind Workshop");
  }
  function hasFurnishing(x, z, w, d) {
    return layout.blocks?.some(b => Math.abs(b.x-x)<.001 && Math.abs(b.z-z)<.001 &&
      Math.abs(b.w-w)<.001 && Math.abs(b.d-d)<.001);
  }
  function addFurnishedRoom(id, name, bounds = rooms[id]) {
    const solids = layout.blocks?.filter(b => b.x+b.w/2 >= bounds.west && b.x-b.w/2 <= bounds.east &&
      b.z+b.d/2 >= bounds.south && b.z-b.d/2 <= bounds.north);
    add(id, name, bounds, solids);
  }
  if (layout.world === "observatory" && landmark?.name === "Photographic Plate Cabinet") {
    const aisle = rooms["plate-cabinet-aisle"];
    // The cabinet front bounds the north end of its reading apron.
    const cabinet = layout.blocks?.find(b => Math.abs(b.z-b.d/2-aisle.north)<.001 &&
      b.x-b.w/2 > aisle.west && b.x+b.w/2 < aisle.east);
    if (cabinet) addFurnishedRoom("plate-cabinet-aisle", landmark.name);
  }
  if (layout.world === "tokyo") {
    const haveBothStands = [47.15,50.28].every(x => layout.blocks?.some(b =>
      Math.abs(b.x-x)<.001 && Math.abs(b.z+13.05)<.001 && Math.abs(b.w-2.08)<.001 && Math.abs(b.d-1.20)<.001));
    if (haveBothStands) addFurnishedRoom("umbrella-repair-yard", "Paper Umbrella Repair Yard");
  }
  if (layout.world === "rio-de-janeiro") addFurnishedRoom("instrument-makers-bench", "Instrument Maker’s Bench");
  if (layout.world === "saffron-tideworks") addFurnishedRoom("salt-grading-shed", "Salt Grading Shed");
  if (layout.world === "harbor") {
    addFurnishedRoom("net-mending-shed", "Net Mending Shed");
    const landing = layout.rooms?.find(room => room.id === "pilot-landing");
    const floor = landing && layout.walkSurfaces?.find(s => s.startY > 0 && s.startY === s.endY &&
      Math.abs(landing.x-s.x) < s.width/2 && Math.abs(landing.z-s.z) < s.depth/2);
    if (floor && hasFurnishing(1.63, -14.01, .60, .60)) addFurnishedRoom("pilot-landing", "Pilot Landing",
      enclosure(floor.x-floor.width/2, floor.x+floor.width/2, floor.z-floor.depth/2, floor.z+floor.depth/2,
        floor.startY, floor.startY+.025));
  }
  if (layout.world === "opal-viaduct") {
    addFurnishedRoom("viaduct-camera-obscura", "Viaduct Camera Obscura");
    if (hasFurnishing(22, 7.82, 5.06, 1.03)) addFurnishedRoom("arch-tracing-yard", "Arch Tracing Yard");
  }
  if (layout.world === "reedline-conservatory") {
    add("sedge-pool-bird-hide", "Sedge Pool Bird Hide");
    addFurnishedRoom("sedge-mounting-house", "Sedge Mounting House");
    if (hasFurnishing(-14.95, 30.38, 5.04, 1.14)) addFurnishedRoom("rush-weavers-shelter", "Rush Weaver’s Shelter");
  }
  if (layout.world === "stockholm") {
    add("stockholm-ferry-office", "Stockholm Ferry Office");
    addFurnishedRoom("stockholm-chart-print-room", "Chart Print Room");
  }
  if (layout.world === "lisbon") {
    addFurnishedRoom("calcada-pavers-yard", "Calçada Paver’s Yard");
    add("padaria-do-mercado", "Padaria do Mercado");
    add("oficina-do-azulejo", "Oficina do Azulejo");
  }
  if (layout.world === "yerevan") {
    add("station-waiting-room", "Station Waiting Room");
    addFurnishedRoom("karas-jar-yard", "Karas Pottery Yard");
  }
  // The level surface and the room share a center. Each ramp meets the deck
  // at its endpoint, so use the level span and the player's standing height.
  function raisedFloor(roomId) {
    const room = layout.rooms?.find(item => item.id === roomId);
    return room && layout.walkSurfaces?.find(surface => surface.x === room.x && surface.z === room.z &&
      surface.startY === surface.endY && surface.startY > 0);
  }
  const deck = layout.world === "saffron-tideworks" && raisedFloor("salt-pan-footbridge");
  if (layout.world === "kestrel-cableway") {
    if (hasFurnishing(27.1, 27.65, 4.8, 1.08)) addFurnishedRoom("cableway-dispatch-office", "Cableway Dispatch Office");
    const floor = raisedFloor("parked-inspection-carrier");
    if (floor) add("parked-inspection-carrier", "Parked Inspection Carrier",
      enclosure(26.30, 29.90, 11.90, 16.50, floor.startY, floor.startY + .025));
  }
  const court = courts[layout.world];
  const hasCourt = court && layout.rooms?.some(r => r.id === court.id && insideCourt(court.outline,r.x,r.z));
  const courtSolids = hasCourt && (layout.blocks ?? []).filter(b => insideCourt(court.outline,b.x,b.z));
  function withinBlock(pose, b) {
    return pose.y < b.h && Math.abs(pose.x-b.x) <= b.w/2 && Math.abs(pose.z-b.z) <= b.d/2;
  }
  return pose => {
    if (courtSolids && insideCourt(court.outline,pose.x,pose.z) && !courtSolids.some(b => withinBlock(pose,b))) {
      const floor = court.walkSurfaces ? (walkSurfaceHeight(layout.walkSurfaces ?? [],pose.x,pose.z) ?? 0) : 0;
      if (Math.abs(pose.y-floor) <= .025) return court.name;
    }
    if (deck && Math.abs(pose.x - deck.x) <= deck.width / 2 && Math.abs(pose.z - deck.z) <= deck.depth / 2 &&
        Math.abs(pose.y - deck.startY) <= .025) return "Salt Pan Footbridge";
    return available.find(({bounds:b,solids}) => pose.x > b.west && pose.x < b.east &&
      pose.z > b.south && pose.z < b.north && pose.y >= b.floor - .025 && pose.y < b.eaves &&
      !solids?.some(block => withinBlock(pose,block)))?.name;
  };
}
