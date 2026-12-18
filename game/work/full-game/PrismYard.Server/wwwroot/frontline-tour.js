import {approaches} from "./assets/sector-profiles.js";

// The signed distance selects the ramp and the stand-off from its toe.
// X/Z are the second outpost's approach, chosen on unobstructed ground.
const visits={
  "depot": [0, 3.25, 10.547, 7.625],
  "observatory": [1, 3.25, 5.375, -11.047],
  "harbor": [0, 3.25, -1.704, 6.933],
  "kiln-arcade": [1, 3.25, -6.204, -14.067],
  "rain-gardens": [0, 3.25, 13.796, 16.933],
  "salt-archive": [1, 3.25, 16.296, -8.067],
  "tideglass-works": [0, 3.25, 27.933, -1.704],
  "reedline-conservatory": [1, -3.25, -18.204, -4.067],
  "opal-viaduct": [0, 3.25, -1.933, 11.296],
  "cinder-library": [1, 3.25, -12.796, -18.433],
  "saffron-tideworks": [0, 3.25, 19.796, 14.933],
  "cloudbell-conservatory": [1, 3.25, -14.567, -4.704],
  "kestrel-cableway": [0, 3.25, 24.933, 11.796],
  "cape-town": [1, 3.25, -3.204, -12.067],
  "gyumri": [0, 2.75, 10.875, 7.953],
  "lisbon": [1, 3.25, -9.296, -27.933],
  "marrakesh": [0, -3.25, 2.796, 11.067],
  "melbourne": [1, 3.25, -3.704, -19.933],
  "montreal": [0, 3.25, 10.625, 16.547],
  "rio-de-janeiro": [1, -3.25, -3.204, -1.067],
  "seoul": [0, 3.25, -0.933, 10.796],
  "stockholm": [1, 3.25, -24.433, -12.296],
  "tokyo": [0, 3.25, 7.796, 19.933],
  "yerevan": [1, -3.25, -1.067, -13.204]
};

const fieldNotes={
  van:["Evacuation van","The cracked windshield faces the old evacuation route. Look for the split chevron on the doors."],
  radio:["Field radio","The antenna is bent. The last three bands on the receiver are still lit."],
  aid:["Aid station","Three bundles of dressings sit under webbing beside the first-aid cabinet."],
  pump:["Water point","The hose is still wound on its reel. The crew left three cans ready for collection."],
  grow:["Seed nursery","The two trays at the edge of the shelter contain the last seedlings from the grow room."],
  forge:["Assembly arm","A spare joint sits under the arm. The old line is still assembling machine parts."],
  lens:["Survey array","The bright ring surrounds the survey lens. The panels below it mark the edge of cover."],
  relay:["Signal relay","Fourteen gaps split the carrier display. The unit is still broadcasting."],
  cell:["Charge bank","Five insulated cells feed the light strip above the armoured base."]
};

// A wider, walkable view of each district. Store a target rather than an
// angle so that the player and the comparison photographs face the same point.
const districtViews={
  "depot": [10, 14.45, -2, 0, "Transfer clock", "The clock stopped above the centre rails. One set of semaphore arms is still up."],
  "observatory": [5.8, -13.7, -13, -1.5, "Optical array", "The crew repaired the aerial opposite the receiver. Follow the wind sock."],
  "harbor": [-3, -11, -10, -17, "Water tug", "Look past the pilot landing. The hose on the tug’s stern climbs to the water tank."],
  "kiln-arcade": [2, -38, 0, -10, "Casting hall", "The metal hand marks the aid post below the twin firing stacks."],
  "rain-gardens": [5, -36, 1, -8, "Seed exchange", "A watching eye draws power from the seven leaves above the seed store."],
  "salt-archive": [33.5, 16.2, 8.42, 2.58, "Broken receiver", "The transmitter above the records lost part of its rim."],
  "tideglass-works": [20, -23, 18, -2, "Float cranes", "The hoist casts a round shadow beside the float hall."],
  "reedline-conservatory": [-31, -16, -8, -3, "Nursery gate", "The crew left a portable seed bed outside the propagation hall."],
  "opal-viaduct": [2, -37, 0, -14, "Survey arch", "An iris watches the scale above the bridge survey station."],
  "cinder-library": [-11, -31, -2, -10, "Reading hall", "Find the patched window below the receiver. The open book also marks the bindery."],
  "saffron-tideworks": [2, -31, 4.5, -6, "Scoop wheel", "A missing vane interrupts the wheel above the clinic."],
  "cloudbell-conservatory": [40, -20, 2.4, 0, "Glass crown", "The machine blower holds two of the glass petals open."],
  "kestrel-cableway": [1, -29, 21.38, -13.45, "Rescue line", "The cabin stalled above the marked rescue barriers."],
  "cape-town": [17, -17, 14, -46, "Patrol cutter", "A red stripe identifies the patrol boat beyond the quay."],
  "gyumri": [18, 9, 11, 12, "Kiln yard", "A charge bank blocks the lane beyond the potters’ tree."],
  "lisbon": [24, -34, 6, -13.75, "Market clinic", "Follow the tiled ramp to the clock above the emergency lane."],
  "marrakesh": [12, -27, 1, -13, "Drying line", "A sorter has taken the place of one strip of cloth above the gate."],
  "melbourne": [4, 10.25, 3.8, -32, "Broken relay", "Compare the signal on the wall with the relay above the brick lane."],
  "montreal": [-9, -24.4, 7, -4.7, "Wheel press", "The wheel above the covered market marks the old stamping hall."],
  "rio-de-janeiro": [7, -18, -3.62, 7.39, "Horn array", "The horns face the lane where musicians restored their shortwave link."],
  "seoul": [3.1, 12.7, 3.1, -17.3, "Firing plant", "The twin furnaces stand behind the reclaimed ceramic trays."],
  "stockholm": [11.5, 3, 9, -7, "Frozen sluice", "The channel leads past the insulated nursery toward the ferry."],
  "tokyo": [0, -16, 0, 0, "Dispatch gate", "Look for gate 07 beneath the rail line. The couriers used the lockers nearby."],
  "yerevan": [4, -9, -5, -16, "Station relay", "The crew patched the clock circuit into the field radio under the arches."]
};

export function districtView(world){
  const view=districtViews[world];
  if(!view)return null;
  const [x,z,tx,tz,name,note]=view;
  return {x,z,yaw:Math.atan2(tx-x,tz-z),name,arrivalClue:name+" · "+note};
}

// Distance from the ramp toe to the camera on the return approach.
// At these seven crossings a wall, cab or market building cuts across
// the longer run-up. The full segment to the ramp must stay clear.
const returnDistances={
  depot:1.25,observatory:1.75,"kestrel-cableway":1.875,gyumri:1.875,
  marrakesh:.75,"rio-de-janeiro":1.625,yerevan:1.5
};

// The landmarks are keyed to the actual view from each ramp toe. These
// are directions for Explore. They never appear over an active match.
const crossingClues={
  depot:["Keep the red carriage on your left. The signal box is straight ahead.",
    "The tram crew taped over the scanner on your right. Follow the ramp to the signal box."],
  observatory:["The patched aerial stands beyond the blue shelter. Keep the dish on your right.",
    "Follow the snow fence toward the split in the ridge."],
  harbor:["The tug feeds the tank past the mooring posts. Look for the hose over the water.",
    "The striped lighthouse marks the far side of the pilot landing."],
  "kiln-arcade":["Head toward the tall brick stack. The rescue screens are beside the red paving.",
    "Keep the casting shed on your left and follow the red paving back."],
  "rain-gardens":["Look for the three seed cases beside the nursery. The collector is above them.",
    "The row of pruned trees marks the outside of the wet garden."],
  "salt-archive":["Follow the sloping conveyor to the three salt bins. Watch the level strips.",
    "The middle collector has lost half its panels. The crew salvaged them for the radio."],
  "tideglass-works":["Look for the flag over the two sluice gates. One gate is jammed halfway up.",
    "Follow the rusted plates back past the pump shed."],
  "reedline-conservatory":["Keep the low growing shed on your right. The nursery carts are across the yard.",
    "Three glass fans mark the seed house beyond the reeds."],
  "opal-viaduct":["Find the stranded rail car above the arches. A cable hangs from the broken span.",
    "Use the tunnel mouth below the suspension cables to line up the return."],
  "cinder-library":["The patched mast leans over the copper dome of the manuscript vault.",
    "The wheel over the bindery door marks the other end of the court."],
  "saffron-tideworks":["Aim for the gap between the loading cranes. A cabin still hangs from the line.",
    "The brine wheel stands beside the clinic. The old channel still feeds it."],
  "cloudbell-conservatory":["Look above the ridge. One of the three wind turbines is missing a blade.",
    "Keep the long greenhouse on your right and head back toward the garden."],
  "kestrel-cableway":["Follow the overhead cable toward the station and its dark gate.",
    "The cable rises between the pines to the old rock face."],
  "cape-town":["The timber ramp faces the sail loft. The water crew left the passage open.",
    "The patrol hull is still in its repair cradle. Look for the red light on the mast."],
  gyumri:["The loading door at the end of the brick lane faces the truck yard.",
    "Three kilns are still hot beyond the lane. Follow the line of glowing doors."],
  lisbon:["The tiled edge of the market leads out toward the water.",
    "Follow the diamond pattern into the lane beneath the clock tower."],
  marrakesh:["The heron marks the dyers’ hidden water supply.",
    "The water meter faces the old pottery. Machines control both tanks."],
  melbourne:["Follow the brick cutting to the two amber chevrons.",
    "The clock above the brick wall marks the return to the tram stop."],
  montreal:["Keep the high brick wall on your left. The loading shed closes off the far end.",
    "The covered market and its wheel mark the end of the brick lane."],
  "rio-de-janeiro":["The charge bank stands between the palm trees. The clinic is beyond it.",
    "Follow the railing past the benches toward the machine tower."],
  seoul:["Look for the three tiers of glowing kiln windows beyond the end of the wall.",
    "Head back along the cream wall, with the dark hillside ahead."],
  stockholm:["Walk toward the striped post. The timber landing follows the water.",
    "Look for the gap between the two waterfront storehouses."],
  tokyo:["The vending machine stands beside the support for the overhead rail.",
    "Follow the underside of the track toward the two machines beside the market."],
  yerevan:["Walk under the clock. The luggage is stacked by the arches beside the ramp.",
    "The porter’s cart is beside the entrance. Keep the arches on your right."]
};

function crossingView(world,layout,stand,reverse){
  const [low,deck,high]=layout.walkSurfaces;
  const slope=stand<0 ? low : high, across=slope.axis==="x";
  const offset=stand+Math.sign(stand)*(across?slope.width:slope.depth)/2;
  const x=slope.x+(across?offset:0),z=slope.z+(across?0:offset);
  const clue=crossingClues[world][reverse?1:0];
  const arrivalClue="Walk straight over the "+deck.startY+" m deck. "+clue;
  return {x,z,yaw:Math.atan2(deck.x-x,deck.z-z),name:reverse?"Return crossing":"Raised crossing",
    action:"Visit crossing",arrivalClue};
}

export function returnCrossing(world,scene){
  if(!scene?.frontline || !visits[world])return null;
  const stand=-Math.sign(visits[world][1])*(returnDistances[world]??3.25);
  return crossingView(world,scene.frontline,stand,true);
}

export function frontlineStops(world,scene){
  const layout=scene?.frontline,profile=scene?.atmosphere;
  if(!layout || !profile || !visits[world])return [];
  const [initial,stand,x,z]=visits[world];
  const far=layout.cover[1-initial];
  const first=world==="tokyo" ? "Courier truck" : world==="opal-viaduct" ? "Survey van" :
    fieldNotes[initial ? profile.machine : profile.relief][0];
  const [last,detail]=fieldNotes[initial ? profile.relief : profile.machine];
  return [
    {...approaches[world],name:first,action:"Visit front line",arrivalClue:profile.name+" · "+profile.dispatch},
    crossingView(world,layout,stand,false),
    {x,z,yaw:Math.atan2(far.x-x,far.z-z),name:last,action:initial?"Visit outpost":"Visit machine",
      arrivalClue:last+" · "+detail}
  ];
}

// Each walkable viewpoint faces a specific solid in the sector layout.
// Entries contain camera X/Z, cover index, postcard title and a local clue.
const coverViews={
  "depot": [0.04, -4.94, 7, "Tram interlock", "The scanner still watches the rail. The crew taped over the lens on the ramp side."],
  "observatory": [0.862, -5.311, 4, "Mirror crates", "The crew salvaged three hexagonal mirrors. Line them up with the dome to find the service lane."],
  "harbor": [-6.988, -5.662, 3, "Life ring locker", "The pilots left one flotation ring here. The tug lies beyond the mooring posts."],
  "kiln-arcade": [8.0, 26.9, 5, "Casting trolley", "The foundry crew patched the cracked casing. The firing stacks still feed the assembly line."],
  "rain-gardens": [-2.943, 15.093, 2, "Nursery trays", "Nine seed trays survived the purge. The growers moved them behind the wall."],
  "salt-archive": [32.655, -9.758, 6, "Archive drawers", "The labels are handwritten. The blue strip shows which drawers the machines have scanned."],
  "tideglass-works": [20.047, -10.208, 2, "Sluice wheel", "The crew kept the manual wheel. The small gauge beside it records the last safe water level."],
  "reedline-conservatory": [-9.479, 19.854, 2, "Seed freight", "A white sprout marks the crates the greenhouse crew saved from the sorting line."],
  "opal-viaduct": [-0.81, -20.955, 2, "Survey panels", "Inspectors sealed the lane with four survey panels. The rail arches stand beyond them."],
  "cinder-library": [1.443, -14.907, 3, "Book barricade", "The binders strapped the last volumes to a shelf below the damaged mast."],
  "saffron-tideworks": [10.72, -11.93, 4, "Clinic winch", "The clinic crew fitted a hand wheel over the hoist controls. The cable hangs loose."],
  "cloudbell-conservatory": [18.928, 6.783, 2, "Pressure cabinet", "The two gauges tell the growers which glasshouse line still holds pressure."],
  "kestrel-cableway": [8.943, -14.907, 3, "Rescue cases", "The wing marks belong to the rescue crew. The blue bars show the one case still drawing power."],
  "cape-town": [8.917, 2.471, 1, "Harbour receiver", "The crew can hear the lift motors on this band. The machines still operate the dock."],
  "gyumri": [16.091, 8.353, 1, "Street charger", "The charger below the brick balcony is still live. Five columns of light mark its cells."],
  "lisbon": [-5.481, -26.231, 0, "Aid chest", "The market crew lashed the dressings to the chest and left the first-aid mark facing the lane."],
  "marrakesh": [9.755, -22.97, 2, "Dyed screens", "The dyers hid the water route behind nine woven diamonds. The alley opens behind the screens."],
  "melbourne": [1.173, -3.477, 4, "Printer’s wall", "The printers left the same emblem on all three shutters. The orange arrows above mark the junction."],
  "montreal": [-6.23, -11.145, 0, "Market first aid", "A pair of straps holds the bandages against the red chest. The stalls beyond it are empty."],
  "rio-de-janeiro": [2.13, 24.608, 6, "Speaker bank", "The three loudspeakers carry machine orders across the square. Only the middle strip still responds."],
  "seoul": [-2.407, -21.057, 2, "Kiln vents", "The tile setters left two circular vents open. Orange light still leaks through the grilles."],
  "stockholm": [5.661, -4.914, 1, "Ferry receiver", "The ferry crew made the receiver visible from the brick lane. Its amber bars still carry a signal."],
  "tokyo": [6.557, -20.093, 2, "Courier lockers", "Two envelopes mark unopened compartments. Look above the market lockers for the mail gantry."],
  "yerevan": [0.862, 0.312, 6, "Platform barrier", "The porters bolted the shutter to a concrete foot. A single amber lamp marks the end beside the tracks."]
};

export function coverView(world,scene){
  const entry=coverViews[world];
  if(!entry || !scene?.frontline)return null;
  const [x,z,index,name,detail]=entry;
  const target=scene.frontline.cover[index];
  if(!target)return null;
  return {x,z,yaw:Math.atan2(target.x-x,target.z-z),name,arrivalClue:name+" · "+detail};
}
