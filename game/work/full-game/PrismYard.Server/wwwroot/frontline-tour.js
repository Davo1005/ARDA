import {markPosition} from "./assets/crew-marks.js";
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

const localOutpostNotes={
  "cape-town":["Water point","Three water sacks wait beside the hose reel. The sailmakers stitched their mark on each."],
  melbourne:["Press van","The hand press still holds the last warning. Gold-edged sheets hang beside the rollers."],
  montreal:["Stamping press","An angular die has jammed the press open. Four empty chassis moulds wait below it."],
  "rio-de-janeiro":["Field radio","Five amber keys sit below five notes of different heights. The musicians play their call by hand."],
  lisbon:["Aid station","Three gold steps beneath a red cross mark the aid bundles. The porters took them up the clinic stairs."]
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
  gyumri:["From the east ramp, follow the gold bowl above the twin windows. The potters left a flame in the glaze.",
    "Face the three shuttered kilns. The blue lines break above the middle door where the AI took the power."],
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
  const [last,detail]=localOutpostNotes[world] ?? fieldNotes[initial ? profile.relief : profile.machine];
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
  "harbor": [-6.988, -5.662, 3, "Life ring locker", "The pilots hid a spare hourglass inside the life ring. Look for sand in the lower bulb."],
  "kiln-arcade": [8.0, 26.9, 5, "Casting trolley", "The foundry crew patched the cracked casing. The firing stacks still feed the assembly line."],
  "rain-gardens": [-2.943, 15.093, 2, "Nursery trays", "Nine seed trays survived the purge. The growers moved them behind the wall."],
  "salt-archive": [32.655, -9.758, 6, "Archive drawers", "A blue strip marks each scanned drawer. Look for the crew’s crystal on the one they skipped.", 30.4],
  "tideglass-works": [20.047, -10.208, 2, "Sluice wheel", "The crew kept the manual wheel. The small gauge beside it records the last safe water level."],
  "reedline-conservatory": [-9.479, 19.854, 2, "Seed freight", "A white sprout marks the crates the greenhouse crew saved from the sorting line."],
  "opal-viaduct": [-0.81, -20.955, 2, "Survey panels", "Compare the four panels. The inspectors marked a detour on foot. The blue line goes straight across."],
  "cinder-library": [1.443, -14.907, 3, "Book barricade", "The binders strapped the last volumes to a shelf below the damaged mast.", 4, -19],
  "saffron-tideworks": [10.72, -11.93, 4, "Clinic winch", "The clinic crew fitted a hand wheel over the hoist controls. The cable hangs loose."],
  "cloudbell-conservatory": [18.928, 6.783, 2, "Pressure cabinet", "The two gauges tell the growers which glasshouse line still holds pressure."],
  "kestrel-cableway": [8.943, -14.907, 3, "Rescue cases", "Find the wing marks on the rescue cases. The case with blue bars bears the lamp’s brass stamp."],
  "cape-town": [8.917, 2.471, 1, "Harbour receiver", "The crew can hear the lift motors on this band. The machines still operate the dock."],
  "gyumri": [16.091, 8.353, 1, "Street charger", "Under the brick balcony, five copper leads feed the blue cells. The three kiln switches are dark."],
  "lisbon": [-5.481, -26.231, 0, "Aid chest", "Look at the bundled dressings. Each bears the porters’ mark of three gold steps beneath a red cross."],
  "marrakesh": [9.755, -22.97, 2, "Dyed screens", "Nine diamonds hide the water route. The weavers repeated the cut beside the heron."],
  "melbourne": [1.173, -3.477, 4, "Printer’s wall", "Three warnings face the crossing. Look for the split quill above each winged diamond."],
  "montreal": [-6.23, -11.145, 0, "Market first aid", "The medics strapped bandages to the red chest. Its gold-spoked wheel marks the way back from the press."],
  "rio-de-janeiro": [2.13, 24.608, 6, "Speaker bank", "Three speaker cabinets face the square. Only the centre cabinet’s strip lights up when the relay answers."],
  "seoul": [-2.407, -21.057, 2, "Kiln vents", "The tile setters left two circular vents open. Orange light still leaks through the grilles."],
  "stockholm": [5.661, -4.914, 1, "Ferry receiver", "Three amber bars carry the ferry’s call. The crew pinned a green nursery tag beside the lever."],
  "tokyo": [6.557, -20.093, 2, "Courier lockers", "Two envelopes mark unopened compartments. Look above the market lockers for the mail gantry."],
  "yerevan": [0.862, 0.312, 6, "Platform relay", "The porters wired the relay by hand. The four petals on the radio key fit the opening in this dial."]
};

// The platform panels reuse the two approaches to the same cover detour.
// Aim at the server solid, so each face stays framed from the selected side.
export function platformViews(world,scene,relay,reverse){
  if(!relay)return [];
  if(world==="depot"){
    const stop=(name,x,z,yaw,clue)=>({
      name,action:name,x,z,yaw,lowPanel:true,arrivalClue:name+" · "+clue
    });
    const circuit=[
      stop("Hand switch",-10.47,0,Math.PI/2,
        "The drivers threw the points by hand. Two gold rails marked the route to the last tram."),
      stop("Ticket punch",-10.5,-.31,Math.PI,
        "One ticket for two riders. The red crank winds two loops of cord, one long and one short, above the child and adult."),
      stop("Fare scan",-10.5,.31,0,
        "The scanner counts the child separately. Steel jaws grip the bare pin. The cut loop hangs between two red stops."),
      stop("Flag locker",10.5,-.31,Math.PI,
        "Three stitches hold the upper tip of the red flag. The lamp and twin rails marked the last tram out."),
      stop("Track reader",10.47,0,-Math.PI/2,
        "The reader still shows two red stops. The crew joined the circuits with gold leads under its eye."),
      stop("Flag scan",10.5,.31,0,
        "The blue sweep splits the flag in two. The machine has crossed out the route beside it.")
    ];
    return [relay,...(reverse?circuit.reverse():circuit)];
  }
  if(world==="seoul"){
    const stop=(name,x,z,yaw,clue,lowPanel=true)=>({
      name,action:name,x,z,yaw,lowPanel,arrivalClue:name+" · "+clue
    });
    const circuit=[
      stop("Red jaws",-1.12,8.43,Math.PI/2,
        "A red X seals the sorter’s verdict. The crack below the chip forks toward the left blue diamond.",false),
      stop("Split rim",-.087,-10.11,0,
        "The kiln painters copied the bowl the arm rejected. Find the little branch that touches the blue diamond."),
      stop("Gold brush",2.087,-10.11,0,
        "The growers saved a pot of gold lacquer. One drop hangs over the same blue mark as the bowl."),
      stop("Seed bird",1.587,-7.84,Math.PI,
        "The growers sign their work with a white bird. Three seeds fall from its beak."),
      stop("Gold repair",-.587,-7.84,Math.PI,
        "Gold fills both branches of the break. Five leaves fan out over the chipped rim."),
      stop("First leaves",-10.82,-25.81,0,
        "Here is the rejected bowl in the growing rack. Follow the gold line from the left diamond to the seedling.")
    ];
    return [relay,...(reverse ? circuit.reverse() : circuit)];
  }
  if(world==="rio-de-janeiro"){
    const stop=(name,x,z,yaw,clue,lowPanel=true)=>({
      name,action:name,x,z,yaw,lowPanel,arrivalClue:name+" · "+clue
    });
    const circuit=[
      stop("Radio keys",-5,-.31,Math.PI,
        "Five amber keys carry the musicians’ call. Remember the short last note and the red splice between the reels."),
      stop("Five chimes",5,-14.72,0,
        "The red mallet rests on the fifth brass tube. Count the lights above it. The machine stops at four."),
      stop("Four pulses",6,1.8,0,
        "The receiver repeats four square pulses. Look for the same four lights above the tape clamp."),
      stop("Patch cord",-.125,15.72,0,
        "Follow the copper wire from the note to the aerial. The musicians send the fifth beat under the clamp."),
      stop("Boat plate",-3,19.35,Math.PI,
        "Five marks show in the wheelhouse below the four lights. Look for the red keel and the flags out on the water."),
      stop("Offshore",8.5,-20,Math.atan2(45,-5),
        "The trawler carries all five marks from the radio. The last one is short, just like the last brass tube.",false)
    ];
    return [relay,...(reverse ? circuit.reverse() : circuit)];
  }
  if(world==="montreal"){
    const stop=(name,x,z,yaw,clue)=>({
      name,action:name,x,z,yaw,arrivalClue:name+" · "+clue
    });
    const circuit=[
      stop("Wheel trail",-7.407,-13.4,0,
        "The gold wheel disappears behind the blankets as you leave the medics. Follow the three white crosses past the market."),
      stop("Medic bike",-6.44,-5.72,Math.PI/2,
        "The medics carried dressings on the back rack. Look across the doorway for what the machines made in the workshop."),
      stop("Press plate",-6.44,3.64,Math.PI/2,
        "The machine took over the wheel press. Four empty moulds wait below a crooked die."),
      stop("Gold treads",-8.32,9.7,Math.PI/2,
        "Ten steps lead to the yard. The tree marks the landing. Follow the gold edges back to the medics in the snow."),
      stop("Jammed die",8,18.8,Math.PI,
        "The press jammed above the four empty moulds. Compare the red stop light with the plate by the market door.")
    ];
    return [relay,...(reverse ? circuit.reverse() : circuit)];
  }
  if(world==="marrakesh"){
    const stop=(name,x,z,yaw,clue,detail={})=>({
      name,action:name,x,z,yaw,arrivalClue:name+" · "+clue,...detail
    });
    const circuit=[
      stop("Nine diamonds",7.4,-25.25,0,
        "Six diamonds flank the heron. Look for the three green ones at its feet on the other side of the cloth.",{lowPanel:true}),
      stop("Indigo knot",7.4,-14.02,Math.PI,
        "Three full jars, two blue seals. The dyers tied a strip of the heron cloth over the last seal.",{lowPanel:true}),
      stop("Wash line",-8.64,-27.54,.659,
        "Look up at 2×. The eye between the drying cloths can read only two seals. The hollow drop is the missing jar.",{detailHeight:4.55}),
      stop("Cut wire",8,-.5,0,
        "Follow the gold stitches onto the terrace. The copper line stops short of the third contact."),
      stop("Tank gauge",1,22,Math.PI,
        "One tank sits low, but the meter counts just two drops. The dyers got the third jar through.",{lowPanel:true})
    ];
    return [relay,...(reverse ? circuit.reverse() : circuit)];
  }
  if(world==="lisbon"){
    const stop=(name,x,z,yaw,clue)=>({
      name,action:name,x,z,yaw,arrivalClue:name+" · "+clue
    });
    const circuit=[
      stop("Porter tile",1.1,-24.95,0,
        "The porter has the same bag as the one on the aid chest. Three gold steps mark the route upstairs."),
      stop("Cable tile",3.9,-24.95,0,
        "A red shoe holds the cable wheel still. The machine has stopped the clinic car."),
      stop("Brake shoe",22.6,20.3,-2.38743,
        "The red shoe is still down. The porters carry the dressings past the locked car on foot."),
      stop("Gold steps",13,-4.6,0,
        "Walk up the blue tiles. Count the three gold marks on the way to the upper square."),
      stop("Upper square",13,20.5,Math.PI,
        "The porters made it above the stalled lift. Follow the tiles back downhill toward the river.")
    ];
    return [relay,...(reverse ? circuit.reverse() : circuit)];
  }
  if(world==="harbor"){
    // Read the two ends of the same loft from the water side and
    // from the charging station. Only the murals sit below the sill.
    const stop=(name,x,z,yaw,detail,lowPanel=false)=>({
      name,action:name,x,z,yaw,lowPanel,arrivalClue:name+" · "+detail
    });
    const circuit=[
      stop("Water run",-10,-8.48,0,
        "Two barrels ride under the white flag. The pilots fill them while the scanner watches the far channel.",true),
      stop("Brass key",-3.42,0,Math.atan2(-3.58,-1.228),
        "The tern carries the pump key. The crew painted its mark beside the pressure gauge."),
      stop("Patrol eye",-3.42,0,Math.atan2(-3.58,1.228),
        "The scanner beside the gauge follows a red signal. Look for the same eye beyond the loft."),
      stop("Paper boat",-10,8.48,Math.PI,
        "The pilots put the signal on a paper boat. The patrol follows its wake while the tug slips past.",true)
    ];
    return [relay,...(reverse ? circuit.reverse() : circuit)];
  }
  if(world==="tokyo"){
    // Both ends belong to the same return locker. Keep the player's
    // approach to the raised crossing when circling back to the rack.
    const locker=scene.frontline.cover[6];
    const panel=(name,x,z,detail)=>({
      name,action:name,x,z,yaw:Math.atan2(locker.x-x,locker.z-z),lowPanel:true,
      arrivalClue:name+" · "+detail
    });
    const crane=panel("Paper crane",.05,-17.55,
      "The bird carries a letter over three umbrellas. A courier drew the drop point on the lowest drawer.");
    const sorter=panel("Wing scan",.05,-25.45,
      "The scanner read the folds as a barcode. The machine sent the letter to an empty tray.");
    const wind=panel("Pinwheel",-3.78,-21.5,
      "A courier folded the rejected letter into four blades. The red seal above the grip marks the safe side.");
    const cut=panel("Missing blade",4.03,-21.5,
      "The sorter took one blade. Look for the gold triangle beside the barcode above the grip.");
    const stop=(name,x,z,yaw,detail)=>({
      name,action:name,x,z,yaw,lowPanel:true,arrivalClue:name+" · "+detail
    });
    const kite=stop("Kite doors",-5.5,8.5,0,
      "Six drawers make one kite. Follow the red bows down to the two spools that fed the couriers’ ribbon.");
    const ribbon=stop("Red ribbon",3.125,2.5,0,
      "Two brass wheels draw a red ribbon around the sealed envelope. The couriers could pull it out by hand.");
    const jaws=stop("Mail clamp",3.125,10.5,Math.PI,
      "Blue eyes replace the wheels. Red jaws close around the letter as a beam reads the fold.");
    const bars=stop("Kite scan",-5.5,16.5,Math.PI,
      "The sorter split the kite into four triangles. Two crossed codes take the place of the spools.");
    const canopy=stop("Paper umbrella",-1.375,-7.4,0,
      "The umbrella makers sheltered a letter beneath the red folds. Look for the gold seal above the curved handle.");
    const ribs=stop("Rib scan",-1.375,.4,Math.PI,
      "The sorter pulled out one gold panel. Follow the blue beam to the jaws holding the letter.");
    const circuit=[crane,wind,canopy,ribs,kite,ribbon,jaws,bars,sorter,cut];
    return [relay,...(reverse ? circuit.reverse() : circuit)];
  }
  if(world==="stockholm")return [
    relay,
    {name:"Frozen gate",x:0,z:-22.25,yaw:Math.PI,action:"Trace signal",
      arrivalClue:"Frozen gate · The red bolt holds both shutters shut. Beyond it, look for two green frames on either side of the ring buoy."},
    {name:"Waiting ferry",x:6,z:-27,yaw:Math.atan2(-6.35,-19),action:"Quay view",
      arrivalClue:"Waiting ferry · One white notch on the left, two on the right. The empty frames match the insulated trays across the canal."}
  ];
  if(world!=="yerevan")return [];
  const signs = [
    [1,[.0125,6.2],[1.6,14.2],"Departure board",reverse
      ?"The sorter crossed out the fourth pulse. The porters still use 04 and 17 as call signs."
      :"The brass clock reads four. Find the short fourth pulse beside the reels. The porters answer to 04 and 17."],
    [6,[-1,11],[-1,18],"Points levers",reverse
      ?"Striped clamps hold the levers. A blue reader fills each socket where the brass keys used to turn."
      :"The porters wired the points by hand. Find the twin peaks on the red keys. Their letters carry the same mark."],
    [2,[-5.1,5.5],[-5.1,13.5],"Left luggage",reverse
      ?"Teal jaws hold the bell still. Follow the cut wire to the two bare ends above the luggage."
      :"The porters hid a radio in the luggage. Trace the wire from the brass bell to the copper coil."],
    [0,[-7.7,0],[-6.1,8],"Platform 02",reverse
      ?"The sorter reads a barcode through the fold. Four holes in the ticket still show beneath the letter."
      :"The porters tucked a letter over the last ticket. The wax seal matches the peaks on the lever keys."],
    [3,[-1.4,-7.7],[-1.4,.3],"Ticket punch",reverse
      ?"The scanner crossed out the fourth hole. A blue line cuts through the ticket code."
      :"Look for the ridge stamp from the luggage desk. Light shines through the fourth hole in the ticket."],
    [5,[1.6,-15.5],[1.6,-7.5],"Optical gate",reverse
      ?"The reader sees a blue slit. The copper wire still carries the porters’ short fourth pulse."
      :"The porters slipped their ridge stamp over the lens. The fourth light above the wire is amber."]
  ];
  const board={x:-.5,z:reverse?23.8:2.2,yaw:reverse?Math.PI:0,name:"Station name",detailHeight:2.12,
    arrivalClue:"Rosevault · The porters hung the name on both sides so the last train could find its way back."};
  const panels=signs.map(([index,near,far,name,detail])=>{
    const [x,z]=reverse?far:near;
    const target=scene.frontline.cover[index+2];
    return {x,z,yaw:Math.atan2(target.x-x,target.z-z),name,arrivalClue:name+" · "+detail,lowPanel:true};
  });
  return [relay,board,...panels];
}

export function coverView(world,scene){
  const entry=coverViews[world];
  if(!entry || !scene?.frontline)return null;
  // A binding can widen cover without moving the labels at the centre of the picture.
  const [x,z,index,name,detail,focusX,focusZ]=entry;
  const action={depot:"Interlock",stockholm:"Receiver",yerevan:"Clock relay",tokyo:"Locker bank",harbor:"Life ring",lisbon:"Aid chest",marrakesh:"Dyed screens",montreal:"First aid","rio-de-janeiro":"Speakers",seoul:"Kiln vents"}[world];
  const target=scene.frontline.cover[index];
  if(!target)return null;
  return {x,z,yaw:Math.atan2((focusX??target.x)-x,(focusZ??target.z)-z),name,action,arrivalClue:name+" · "+detail};
}

// The crew plate belongs to the relief outpost, which can be the first
// or the last stop. Use a walkable view of one of the two marked sides.
const crewViews={
  "depot": [-3.264, -4.577, 1, "Last tram", "The drivers painted two gold rails on the cab. It took the last children out after the switches locked."],
  "observatory": [8.018, -9.245, -1, "Listening dish", "When the array sweeps past, the hill crew have time to send one short message."],
  "harbor": [-3.529, -7.99, -1, "Water tug", "The crew turn the hourglass at each patrol change. They have one glass of sand to pump water."],
  "kiln-arcade": [-7.737, -21.591, -1, "Night furnaces", "Two stacks and a spark. The medics still use the old shift signal to call the furnace crew home."],
  "rain-gardens": [-20.443, -7.677, -1, "Rain leaf", "The drop marks seeds that germinate in rainwater. The pumps now belong to the survey station."],
  "salt-archive": [14.661, -15.86, -1, "Salt peaks", "The crew pressed a salt crystal into the paper copy. Find its six points between the salt heaps."],
  "tideglass-works": [-1.221, -16.082, -1, "Half gate", "The crew lower three flasks of drinking water under the stuck gate. Find the rope loop beneath the middle flask."],
  "reedline-conservatory": [-19.737, -11.706, -1, "Reed cuttings", "Three seed heads mark the cuttings the crew saved when the glasshouse went dark."],
  "opal-viaduct": [-9.916, -16.105, -1, "Broken span", "The rail split between the bolts. Follow the bootprints on the van to the path under the arches."],
  "cinder-library": [-10.839, -16.337, -1, "Binders’ stamp", "The gold bookmark points to the page where the binders hid their radio schedule."],
  "saffron-tideworks": [0.279, -20.197, -1, "Clinic case", "The port medics left this mark on the cases they slipped off the automatic hoist."],
  "cloudbell-conservatory": [-22.114, -6.763, -1, "Glass dome", "The gold line marks the last safe fill level before the relay took over the pumps."],
  "kestrel-cableway": [-10.328, -17.177, -1, "Rescue gondola", "Find the brass shutter on the radio. Choose Rescue watch to see the passenger’s lamp."],
  "cape-town": [-4.839, -19.952, -1, "Twin sails", "The sailmakers stitched two triangles onto the fresh water sacks to fool the dock scanners."],
  "gyumri": [-24.982, -22.459, -1, "Mended jar", "Gold seams hold two jars together. Find the hoopoe on the cream jar. Three copper stitches hold its tail."],
  "lisbon": [-7.237, -25.591, -1, "Lift steps", "Three gold steps lead up to the red cross. The porters carry the marked bundles upstairs while the lift is locked."],
  "marrakesh": [-10.323, -22.443, -1, "Heron seal", "The dyers carved a feather for the water cart. Look for a notch along one edge."],
  "melbourne": [-5.872, -17.737, -1, "Last edition", "The printers stamped a split quill on the press. Look beside the handwheel for the same quill on the proof."],
  "montreal": [-6.918, -13.779, 1, "Market wheel", "The medics fixed a gold-spoked wheel to their chest. Workers coming down from the press could find it through the snow."],
  "rio-de-janeiro": [-4.737, -8.706, -1, "Five beats", "Five amber lines rise to different heights above the radio buttons. The musicians tap that rhythm before they speak."],
  "seoul": [-11.323, -25.351, -1, "Sprouting bowl", "The kiln crew plant food in chipped bowls. The sorting arms reject anything cracked."],
  "stockholm": [-22.337, -10.661, -1, "Winter ferry", "Look for the small green seals beside the handles. One notch marks the lower tray and two mark the upper one."],
  "tokyo": [-3.51, -17.829, -1, "Sealed letter", "A gold seal tells the couriers to deliver by hand. The sorting gantry opens every other letter."],
  "yerevan": [-3.386, -15.263, 1, "Station clock", "The station clock stopped at four. Find the same brass key on the radio and the red chest."]
};

const outpostViews={
  "yerevan":[
    {from:"Station clock",name:"Radio link",x:.86,y:0,z:-15,yaw:-Math.PI/2,lowPanel:true,
      clue:"The porters used copper wire to send their signal at four. Count the four petals on the key."},
    {from:"Clock echo",name:"Sorter pause",x:-25.45,y:0,z:13,yaw:Math.PI/2,lowPanel:true,
      clue:"The sorter holds a four o’clock token in its jaws, matching the radio clock. Find the loose petal."}
  ],
  "saffron-tideworks":[
    {from:"Clinic case",name:"Open latch",x:0,y:0,z:-10.15,yaw:Math.PI,lowPanel:true,
      clue:"The red latch is open. Match the scoop’s two ivory stripes to the winch and hoist."},
    {from:"Hoist hold",name:"Missing vane",x:15,y:0,z:-2,yaw:0,detailHeight:8.58,
      clue:"The crew took the striped paddle near the top to lower the clinic case by hand."}
  ],
  "reedline-conservatory":[
    {from:"Reed cuttings",name:"Nursery lamp",x:-20,y:0,z:-2.4,yaw:Math.PI,
      clue:"Three cuttings share the portable bed. Only the middle emergency lamp still glows amber."},
    {from:"Nursery feed",name:"Broken feed",x:-26,y:0,z:15,yaw:-Math.PI/2,detailHeight:2.98,
      clue:"Follow the broken cable to the last amber signal on the dark nursery shed."}
  ],
  "tideglass-works":[
    {from:"Half gate",name:"Sealed flasks",x:-1.5,y:0,z:-19.25,yaw:0,lowPanel:true,
      clue:"Three water flasks carry the crew’s gold drop seal. The pale cord binds them into one sling."},
    {from:"Gate fault",name:"Half-raised gate",x:3,y:0,z:-37,yaw:Math.PI+.146,detailHeight:4.55,
      clue:"Look below the half-raised gate for the same gold drop seal. The sling is riding the float."}
  ],
  "opal-viaduct":[
    {from:"Broken span",name:"Footpath chart",x:4.602,y:0,z:-20.26,yaw:0,
      clue:"Trace the red footpath under the arches. The inspectors walked it to reach the rescue cradle."},
    {from:"Span survey",name:"Stranded car",x:14.45,y:0,z:22,yaw:Math.PI+.095,detailHeight:11.5,
      clue:"Look below the last carriage for the rescue cradle. A cable hangs where the scanner drew a rail."}
  ],
  "salt-archive":[
    {from:"Salt peaks",name:"Paper drawer",x:30.4,y:0,z:-11.41,yaw:0,lowPanel:true,
      clue:"One of twelve drawers is dark. The folded paper corner by the latch bears a salt crystal."},
    {from:"Missing record",name:"Dish reader",x:35.5,y:0,z:12.5,yaw:-1.9391690133095505,detailHeight:7.19,
      clue:"The dish shows eleven blue returns and one hollow amber mark. The crew kept the last page on paper."}
  ],
  marrakesh:[
    {from:"Heron seal",name:"Hidden jars",x:7.4,y:0,z:-14.25,yaw:Math.PI,lowPanel:true,
      clue:"Three water jars stand behind the cloth. Find the feather beside the covered seal."},
    {from:"Water census",name:"Census lens",x:-8.64,y:0,z:-27.54,yaw:.659,detailHeight:4.55,
      clue:"The eye counts two blue drops. The hollow amber drop marks the jar it missed."}
  ],
  "cloudbell-conservatory":[
    {from:"Glass dome",name:"Twin gauges",x:20.05,y:0,z:4.875,yaw:-1.5,lowPanel:true,
      clue:"Compare the blue and red needles with the gold fill line."},
    {from:"Pressure spike",name:"Roof vent",x:33,y:0,z:32,yaw:-2.37314201999875,detailHeight:9.8,
      clue:"A gold strut holds one glass petal open beside the blower."}
  ],
  "rain-gardens":[
    {from:"Rain leaf",name:"Hidden tray",x:-1.32,y:0,z:8.86,yaw:-1.17,lowPanel:true,
      clue:"A blue drop marks the stitched canvas over the bottom middle tray."},
    {from:"Missing tray",name:"Rain gauge",x:-7.8,y:0,z:-34,yaw:.29,detailHeight:5.85,
      clue:"The roof bowl feeds a blue water gauge beside the seven-leaf collector."}
  ],
  "kiln-arcade":[
    {from:"Night furnaces",name:"Shift signal",x:-15.5,y:0,z:-34.5,yaw:.39,detailHeight:7.9,
      clue:"The night crew’s gold spark hangs between the two firing stacks."},
    {from:"Casting queue",name:"Trolley splint",x:3.55,y:0,z:18.7,yaw:.425,lowPanel:true,
      clue:"Gold straps hold a white splint against the trolley’s cracked casing."}
  ],
  observatory:[
    {from:"Listening dish",name:"Mirror lane",x:-4.4,y:0,z:-7.1,yaw:.42,
      clue:"Three gold triangles mark the mirror crates. Follow the gold line to the dome."},
    {from:"Blind interval",name:"Star dial",x:4.15,y:0,z:-10.25,yaw:.375,detailHeight:.56,
      clue:"The star chart and the radio dial share a gap at one o’clock."}
  ],
  "cape-town":[
    {from:"Twin sails",name:"Sail patches",x:-2.65,y:0,z:-13.8,yaw:-2.666,
      clue:"Amber stitches hold two cream sails on each water sack."},
    {from:"Dock carrier",name:"Crane sling",x:31,y:0,z:-23,yaw:2.495,detailHeight:7.8,
      clue:"The striped load beneath the crane carries the scanner’s twin sails."}
  ],
  "kestrel-cableway":[
    {from:"Rescue gondola",name:"Rescue watch",x:7,y:0,z:-30.5,yaw:.708,detailHeight:6.1,
      clue:"Find the brass lamp beside the passenger’s mitten. The marks below the window read short, long, short."},
    {from:"Stalled car",name:"Return flash",x:29.5,y:0,z:6.75,yaw:-2.791,detailHeight:6.1,
      clue:"Look left of the white cross. The marks read short, long, short. The AI recorded them on both sides of its lens."}
  ],
  "cinder-library":[
    {from:"Binders’ stamp",name:"Empty shelf",x:4,y:0,z:-26.4,yaw:0,
      clue:"Four teal spines with ivory labels fill the upper bay. The fifth slot is empty."},
    {from:"Index fault",name:"Patched window",x:-1.3,y:0,z:-17,yaw:.43,
      clue:"A gold ribbon marks the open book in the braced window. This is the copy missing from the index."}
  ],
  depot:[
    {from:"Last tram",name:"Taped lens",x:-5.8,y:0,z:-2.5,yaw:1.39,
      clue:"The cab with two gold rails passed this scanner. Torn yellow tape covers the lens."},
    {from:"Rail lock",name:"Raised signal",x:1.3,y:0,z:-13.75,yaw:-.17,detailHeight:2.85,
      clue:"The amber padlock holds the siding shut. Under the clock’s twin gold rails, the gold-tipped arm points toward the cab."}
  ],
  harbor:[
    {from:"Water tug",name:"Transfer hose",x:-9.1,y:0,z:-5,yaw:-2.95,
      clue:"Look past the gold stack and the red pump wheel. A second timer hangs in the stern window."},
    {from:"Tug reserve",name:"Battery feed",x:5,y:0,z:-10.1,yaw:-.80,detailHeight:2.1,
      clue:"One orange bar remains on the charge bank. Find the same tap on the roof tank."}
  ],
  stockholm:[
    {from:"Winter ferry",name:"Both banks",x:-22.5,z:-9,yaw:1.77092,
      clue:"Find the two leaves on the nursery hood. Look across the canal for the same mark by the receiver on the brick bank."},
    {from:"Sluice lock",name:"Hand release",x:12.1,y:0,z:-8.15,yaw:-1.1985654647482151,lowPanel:true,
      clue:"Both shutters are locked. The nursery crew marked the green tag beside the brass lever. Match its notches to the trays."}
  ],
  gyumri:[
    {from:"Power diversion",name:"Cold kilns",x:16.78,y:1.4,z:-23,yaw:1.577,
      clue:"The AI cut the kiln feed. Look between the two orange contacts above the centre door."},
    {from:"Mended jar",name:"Drying yard",x:-24.55,y:0,z:-18.39,yaw:4.023461,lowPanel:true,
      clue:"The AI cut kiln power. Pots drying beyond the fence bear gold seams like the two in the van."}
  ],
  melbourne:[
    {from:"Print embargo",name:"On air",x:3,y:0,z:17.65,yaw:0,
      clue:"Find the two brass horns. Below ON AIR, three bars repeat the signal from the receiver."},
    {from:"Last edition",name:"Delivery lane",x:-2.75,y:0,z:-23.75,yaw:-.25,
      clue:"Find the gold-edged sheet beside the handwheel. The relay beyond the arcade is still lit."}
  ],
  montreal:[
    {from:"Market wheel",name:"Market stoops",x:-13,y:0,z:-16.7,yaw:.77091,
      clue:"Find the wheel above the market roof. The smaller gold-spoked wheel below it marks the medics’ chest."},
    {from:"Press cycle",name:"Rescue steps",x:13,y:0,z:9.25,yaw:-1.06795,
      clue:"Beyond the jammed press, the brick steps lead back to the market. The medics carried the injured down those steps."}
  ],
  lisbon:[
    {from:"Lift steps",name:"Clinic pulleys",x:21.75,y:0,z:-30,yaw:-.76093,detailHeight:4.45,
      clue:"Two pulleys stand over the clinic’s tiled entrance."},
    {from:"Lift brake",name:"Brake drum",x:22.6,y:0,z:20.3,yaw:-2.38743,
      clue:"A red brake holds the drum below the tiled tram’s stop sign."}
  ],
  "rio-de-janeiro":[
    {from:"Five beats",name:"Radio lane",x:-7,y:0,z:-13.5,yaw:.22,
      clue:"The musicians’ field radio sits below the horn tower."},
    {from:"Carrier loop",name:"Centre strip",x:-.125,y:0,z:16.75,yaw:0,
      clue:"One cyan strip glows between two silent speakers."}
  ],
  seoul:[
    {from:"Sprouting bowl",name:"Seed tray",x:-10.82,y:0,z:-19.85,yaw:Math.PI,lowPanel:true,
      clue:"A gold seam runs down the ivory bowl from its chipped blue rim."},
    {from:"Reject lane",name:"Sorting belt",x:7.15,y:0,z:7.75,yaw:-1.36122,
      clue:"A red X marks the clamp above the cracked bowl on the belt."}
  ],
  tokyo:[
    {from:"Sealed letter",name:"Locker row",x:5,y:0,z:-24,yaw:-.255,
      clue:"Below gate 07, only one of the two locker letters has the van’s gold seal."},
    {from:"Parcel hold",name:"Sorting tray",x:6,y:0,z:21.1,yaw:Math.PI,
      clue:"Red clamps hold a paper letter between two cyan envelope signals."}
  ]
};
function withOutpostView(world,stop){
  const view=outpostViews[world]?.find(candidate=>candidate.from===stop.name);
  if(!view)return stop;
  return {...stop,action:stop.name,alternate:{...view,action:view.name,arrivalClue:view.name+" · "+view.clue}};
}

export function crewView(world,scene){
  const entry=crewViews[world], body=scene?.frontline?.cover[0];
  if(!entry||!body)return null;
  const [x,z,side,name,detail]=entry;
  const target=markPosition(world,body,side);
  const stop={x,z,yaw:Math.atan2(target.x-x,target.z-z),name,arrivalClue:name+" · "+detail,
    index:visits[world][0]===0 ? 0 : 2};
  // Keep the top of the ration tanks and the gold fill limits in the 2× view.
  if(world==="cloudbell-conservatory")stop.detailHeight=.22;
  // At the water sacks a crouched 2× view cuts the tips off the tall sails.
  if(world==="cape-town")stop.lowPanel=false;
  return withOutpostView(world,stop);
}

// The machine is the opposite stop from the crew. Each view is on clear
// ground, close enough to read the panel without standing on a ramp.
const machineLogs={
  "depot": [1.414, 4.202, "Rail lock", "The main line is live. The amber stop blocks the siding where the drivers hid the evacuation cab."],
  "observatory": [-0.392, 12.077, "Blind interval", "Three beams meet at the sensor. The hill crew send their messages through the gap between sweeps."],
  "harbor": [-4.274, 6.463, "Tug reserve", "The AI taps the timer. Instead of falling straight down, the sand runs sideways into the charger."],
  "kiln-arcade": [0.077, 7.155, "Casting queue", "Three moulds are full. The arm has stopped over a fourth where the night shift left a splint."],
  "rain-gardens": [11.202, 16.793, "Missing tray", "The camera found eight growing beds. One amber square marks the tray hidden under canvas."],
  "salt-archive": [13.108, 18.192, "Missing record", "The scanner caught two halves of the crystal. The empty space between them hides a missing record."],
  "tideglass-works": [18.445, -4.274, "Gate fault", "The AI gripper caught the rope. A brass flask tag hangs from the broken end. The water got through."],
  "reedline-conservatory": [-4.845, 23.038, "Nursery feed", "The main line is dark beyond the break. One amber pulse comes from a portable seed bed."],
  "opal-viaduct": [-1.701, 8.702, "Span survey", "The scanner drew a blue joint across the break. No bolts hold it. The white car is still stranded."],
  "cinder-library": [17.669, 7.108, "Index fault", "The relay counted four volumes. The binders kept the bookmarked copy off the shelf."],
  "saffron-tideworks": [17.226, 5.33, "Hoist hold", "The cable stopped above a clinic case. A medic has taken the controls at the hand wheel."],
  "cloudbell-conservatory": [22.446, -1.845, "Pressure spike", "A sharp peak follows each seal check. The growers prop one petal open to vent the glasshouse."],
  "kestrel-cableway": [15.322, 9.202, "Stalled car", "The AI survey lens faces the stalled car. Its copper iris has picked up the passenger’s signal."],
  "cape-town": [16.784, -1.392, "Dock carrier", "The lift is locked above the quay. The sailmakers can still hear its motor through the relay."],
  "gyumri": [12.726, 7.922, "Power diversion", "The AI feeds five cells from three cold kilns. Below them, a reel pulls the copper thread from a broken clay hoopoe."],
  "lisbon": [23.797, 14.585, "Lift brake", "The red brake locks the cable drum against the relay. The lift is stuck halfway up the hill."],
  "marrakesh": [0.202, 20.793, "Water census", "Two combs hold a copy of the seal. Trace the edge of the feather between them."],
  "melbourne": [3.108, 9.808, "Print embargo", "The AI receiver turned the quill into three bars. Follow the signal to the clock house."],
  "montreal": [7.226, 16.555, "Press cycle", "Look for the angular die wedged under the press head. The cycle stopped before it filled any of the four chassis moulds."],
  "rio-de-janeiro": [6.0, 2.381, "Carrier loop", "Four identical cyan pulses repeat on the AI relay. The musicians are listening for a fifth beat."],
  "seoul": [-0.701, 9.798, "Reject lane", "The middle furnace sent back a cracked bowl. The growers collect rejects before the next firing."],
  "stockholm": [13.507, -9.55, "Sluice lock", "The ferry keeps calling. The AI has bolted both shutters across the channel."],
  "tokyo": [5.226, 10.33, "Parcel hold", "The sorter flagged the middle letter. A courier replaced its address with a gold seal."],
  "yerevan": [-23.446, 12.155, "Clock echo", "The AI sorter has pulled the fourth petal away from the key. Look below the arm."]
};

export function machineLog(world,scene){
  const entry=machineLogs[world],body=scene?.frontline?.cover[1];
  if(!entry||!body)return null;
  const [x,z,name,detail]=entry;
  const yaw=Math.atan2(body.x-x,body.z-z);
  return withOutpostView(world,{x,z,yaw,name,arrivalClue:name+" · "+detail,index:visits[world][0]===1 ? 0 : 2});
}

// These short Explore stories link existing viewpoints. Keep the regular
// detour cameras, on-foot checkpoints and match state independent.
export function fieldStory(world,crew,cover,machine,panels=[]){
  if(!crew?.alternate || !machine?.alternate || !cover)return null;
  if(world==="yerevan"){
    // Read the human face first. The opposite face keeps the sorter's
    // version of the same signal. Each failed call can be sent again.
    const clock={name:"Station clock",x:.862,z:.312,yaw:cover.yaw,lowPanel:true};
    const rear={name:"Back of the relay",x:-7.25,z:2.6,yaw:Math.PI/2,lowPanel:true};
    const key={name:"Radio key",x:-3.386,z:-15.263,yaw:Math.atan2(-2.614,.401),lowPanel:false};
    const jaw={name:"Sorter jaw",x:-22.1,z:13,yaw:Math.PI/2,detailHeight:-.32};
    const punch={name:"Ticket punch",x:-3.16,z:-3.76,yaw:Math.PI/2,detailHeight:-.43};
    const dial={name:"Call box",x:-2.8,z:6.64,yaw:Math.PI,detailHeight:-.22};
    const answer={...dial,detailHeight:.055};
    const board={name:"Call signs",x:.0125,z:6.2,yaw:Math.atan2(-.64,4),lowPanel:true};
    const station={name:"Rosevault",x:-.5,z:2.2,yaw:0,detailHeight:2.12};
    const scenes={
      hour:[clock,"The AI struck the last train off the board. What hour did the porters leave on the clock?"],
      hands:[crew.alternate,"The long hand points up. Read the short hand on the red chest."],
      flower:[key,"At four the porters call the train. Count the petals on the brass radio key."],
      radio:[crew.alternate,"Three bars carry the voice. Look for the flower stamped beside the lower clock."],
      captive:[jaw,"The sorter caught one petal in its jaws. Which colour marks the loose piece?"],
      teeth:[machine.alternate,"Blue teeth grip the key. Look for the loose petal just below the arm."],
      ticket:[punch,"The porters punched a copy into this ticket. Take it to the call box or check the board."],
      list:[board,"04 calls from the platform. The lower number belongs to the last train."],
      socket:[dial,"The ticket fits. The AI sends three pulses. Will you send the missing fourth?"],
      cut:[answer,"Three lamps. No reply. The sorter keeps repeating our own number.","cut"],
      reverse:[rear,"This side belongs to the sorter. Turn back to the clock and find the short orange pulse."],
      beat:[clock,"The orange pulse is fourth from the left. Send it after the first three."],
      sent:[answer,"Four lamps. Watch the two reels. Which number answers?","send"],
      wait:[answer,"04 was our call. Read the number that took its place.","hold"],
      home:[station,"“17 to Rosevault. Keep the platform lit.” The last train is coming home."]
    };
    const keys=Object.keys(scenes);
    const go=(label,key)=>({label,step:keys.indexOf(key)});
    const choices={
      hour:[go("Twelve","hands"),go("Four","flower")],
      hands:[go("Clock","hour"),go("Four","flower")],
      flower:[go("Four","captive"),go("Three","radio")],
      radio:[go("Key","flower"),go("Four","captive")],
      captive:[go("Blue","teeth"),go("Orange","ticket")],
      teeth:[go("Look","captive"),go("Orange","ticket")],
      ticket:[go("Call box","socket"),go("Board","list")],
      list:[go("Call box","socket"),go("Ticket","ticket")],
      socket:[go("Send 3","cut"),go("Send 4","sent")],
      cut:[go("Turn","reverse"),go("Retry","socket")],
      reverse:[go("Turn","beat"),go("Retry","socket")],
      beat:[go("Send 4","sent"),go("Turn","reverse")],
      sent:[go("04","wait"),go("17","home")],
      wait:[go("Replay","sent"),go("17","home")],
      home:[go("Again","hour"),go("Reply","wait")]
    };
    const views=Object.values(scenes).map(([pose,text,bellflower])=>({
      ...pose,bellflower,arrivalClue:pose.name+" · "+text
    }));
    return {start:"Call train",views,choices:keys.map(key=>choices[key])};
  }
  if(world==="tokyo"){
    // The same slot has a human face and a machine face. Inspect either
    // side first. Only the hand slot accepts the sealed letter.
    const van={name:"Courier van",x:-3.51,z:-17.829,yaw:Math.atan2(-.49,2.829),overview:true};
    const letters={name:"Two letters",x:3.93,z:-19.25,yaw:0,lowPanel:true};
    const wing={name:"Hand slot",x:.125,z:-18.5,yaw:Math.PI,detailHeight:-.21};
    const eye={name:"Sorter",x:.125,z:-24.5,yaw:0,detailHeight:-.21};
    const stall={name:"Umbrella stall",x:-1.375,z:-5.85,yaw:0,detailHeight:-.14};
    const scenes={
      gate:[van,"The AI opens market mail. A courier needs your help. Which gate is above the van?"],
      sign:[{...cover,overview:true},"Read the two digits beside the envelope above the lockers."],
      stamp:[{...van,overview:false,yaw:Math.atan2(-1.146,2.152)},"Gate 07. Which way does the V on the gold seal point?"],
      mark:[crew,"Trace the dark V pressed into the gold wax."],
      pair:[letters,"Both letters are still here. Which one carries the van’s seal?"],
      square:[letters,"The blue square sends this letter to the AI. Look for the gold V."],
      route:[letters,"The sealed letter goes by hand. Which mark is above its drawer?"],
      scan:[eye,"Red jaws grip the paper under the blue eye. The other side faces the market."],
      safe:[wing,"The wings match. Slide the letter under them or check the other side.","offer"],
      sent:[wing,"Wait for the receipt. Which stall sent the reply?","send"],
      check:[wing,"Three red canopies with curved handles. Follow the umbrellas.","receipt"],
      kite:[{name:"Kite stall",x:-5.5,z:8.5,yaw:0,lowPanel:true},"One kite spans six drawers. Check the three stamps on your receipt."],
      delivered:[stall,"A gold seal under the umbrella. The makers got the letter before the AI could open it."],
    };
    const steps=Object.keys(scenes);
    const go=(label,key)=>({label,step:steps.indexOf(key)});
    const choices={
      gate:[go("07","stamp"),go("70","sign")],
      sign:[go("Retry","gate"),go("07","stamp")],
      stamp:[go("Up","mark"),go("Down","pair")],
      mark:[go("Retry","stamp"),go("Down","pair")],
      pair:[go("Left","route"),go("Right","square")],
      square:[go("Retry","pair"),go("Van","stamp")],
      route:[go("Eye","scan"),go("Wings","safe")],
      scan:[go("Turn","safe"),go("Lockers","route")],
      safe:[go("Post","sent"),go("Turn","scan")],
      sent:[go("Kites","kite"),go("Umbrellas","delivered")],
      kite:[go("Receipt","check"),go("Replay","sent")],
      check:[go("Umbrellas","delivered"),go("Replay","sent")],
      delivered:[go("Again","gate"),go("Receipt","check")],
    };
    const views=Object.values(scenes).map(([pose,text,waxwing])=>({
      ...pose,waxwing,arrivalClue:pose.name+" · "+text
    }));
    return {start:"Carry mail",views,choices:steps.map(key=>choices[key])};
  }
  if(world==="cape-town"){
    // Both paths circle the same timber ramp. Facing the other way flips
    // the seam arrows on screen, but both lead west to the water crew.
    const views=[],choices=[];
    const stop=(pose,text)=>views.push({...pose,arrivalClue:pose.name+" · "+text})-1;
    const go=(label,step)=>({label,step});
    const boat={name:"Painted skiff",x:21,y:0,z:-11.91,yaw:0,detailHeight:0.91};
    const jars={name:"Below the stripe",x:21,y:0,z:-8.42,yaw:0,detailHeight:0.05};
    const quay={name:"Timber span",x:19.75,y:0,z:-16.21,yaw:0,detailHeight:-0.04};
    const far={name:"North seam",x:19.75,y:0,z:1.59,yaw:Math.PI,detailHeight:-0.97};
    const near={name:"South seam",x:19.75,y:0,z:-12.79,yaw:0,detailHeight:-0.97};
    const northPin={name:"Gold seam",x:19.75,y:0,z:0.96,yaw:Math.PI,detailHeight:-0.97};
    const southPin={name:"Stitched hem",x:19.75,y:0,z:-10.84,yaw:0,detailHeight:-0.97};
    const wall={name:"Water crew",x:14.03,y:0,z:-4.15,yaw:-Math.PI/2,detailHeight:0.42};
    const cup={name:"First bowl",x:11.75,y:0,z:-3.356,yaw:-Math.PI/2,detailHeight:0.28};
    const load=stop(crew,
      "The AI rations every drop. What did the crew stitch onto the water sacks?");
    const wrongMark=stop(crew.alternate,
      "Look at the cream shapes above the gold line on each sack.");
    const label=stop(crew.alternate,
      "Twin sails on all three sacks. What cargo should the crew declare?");
    const denied=stop(machine,
      "The AI flags water for seizure. Give the scanner the name of a fabric.");
    const hoist=stop(machine.alternate,
      "The AI clears the fabric. Follow the twin sails or check the radio log.");
    const log=stop(machine,
      "The receiver shows two sails. The crew painted them on a yellow wall.");
    const hull=stop(boat,
      "The red eye scans the sails. How many blue jars hide inside the hull?");
    const wrongCount=stop(jars,
      "Two sails above. Count the blue jars under the white stripe.");
    const route=stop(quay,
      "Three jars for the market. Pick a side of the ramp and follow the drop.");
    const north=stop(far,
      "Facing the crane, which way do the gold arrows point?");
    const south=stop(near,
      "Facing the boat mural, which way do the gold arrows point?");
    const wrongNorth=stop(northPin,
      "The two gold tips point away from the crane. Check the right edge.");
    const wrongSouth=stop(southPin,
      "Follow the gold tips to the left, past the two sails.");
    const market=stop(wall,
      "A neighbour holds out a red bowl. What pours from the jug?");
    const stitch=stop(crew.alternate,
      "The sails fooled the AI. Look again at what the neighbour catches.");
    const bowl=stop(cup,
      "Water reaches the market. Three drops on the wall stand for three sacks.");
    choices[load]=[go("Sails",label),go("Drops",wrongMark)];
    choices[wrongMark]=[go("Retry",load),go("Label",label)];
    choices[label]=[go("Water",denied),go("Canvas",hoist)];
    choices[denied]=[go("Retry",label),go("Sacks",load)];
    choices[hoist]=[go("Boat",hull),go("Radio",log)];
    choices[log]=[go("Boat",hull),go("Crane",hoist)];
    choices[hull]=[go("Two",wrongCount),go("Three",route)];
    choices[wrongCount]=[go("Retry",hull),go("Radio",log)];
    choices[route]=[go("North",north),go("South",south)];
    choices[north]=[go("Left",wrongNorth),go("Right",market)];
    choices[south]=[go("Left",market),go("Right",wrongSouth)];
    choices[wrongNorth]=[go("Retry",north),go("South",south)];
    choices[wrongSouth]=[go("Retry",south),go("North",north)];
    choices[market]=[go("Cloth",stitch),go("Water",bowl)];
    choices[stitch]=[go("Bowl",market),go("Route",route)];
    choices[bowl]=[go("Again",load),go("Route",route)];
    return {start:"Pass the scan",views,choices};
  }
  if(world==="montreal"){
    // The die and the rescue can be read in either order. Keep the
    // completed clue on retries without adding state to the saved walk.
    const views=[],choices=[];
    const stop=(pose,text)=>views.push({...pose,arrivalClue:pose.name+" · "+text})-1;
    const go=(label,step)=>({label,step});
    const diePic={name:"Shift record",x:25.47,y:0,z:-6.86,yaw:-1.245310464,detailHeight:0.49};
    const plate={name:"Jammed die",x:-6.44,y:0,z:3.64,yaw:Math.PI/2,detailHeight:-.16};
    const rescue={name:"Bakery",x:22.92,y:0,z:6.43,yaw:-3.0498,detailHeight:1.17};
    const scarf={name:"Rear pole",x:22.81,y:0,z:-1.13,yaw:3.063,detailHeight:1.35};
    const blanket={name:"Brass clasp",x:21.5,y:0,z:-2.16,yaw:Math.PI,detailHeight:0.96};
    const signsPic={name:"Market windows",x:11.65,y:0,z:-14.23,yaw:0,detailHeight:1.69};
    const arrowPic={name:"Stone course",x:10.65,y:0,z:-12.31,yaw:0,detailHeight:-1.26};
    const shift=stop(machine,
      "Workers jammed the AI press to free a friend. Inspect the die or find the crew.");
    const die=stop(diePic,
      "How many empty moulds sit under the tilted die?");
    const double=stop(plate,
      "Look below the die. Count all the dark slots on the old enamel plate.");
    const steps=stop(machine.alternate,
      "Four empty moulds. The workers took their friend down these steps.");
    const carry=stop(rescue,
      "The crew painted their rescue here. Which coat leads the stretcher?");
    const rear=stop(scarf,
      "The red coat follows the stretcher. Look where both scarves blow.");
    const bundle=stop(blanket,
      "Blue leads. A brass wheel holds the blanket shut. Find its twin on the die.");
    const crewLast=stop(rescue,
      "The crew painted their rescue here. Which coat is in front?");
    const wrongRear=stop(scarf,
      "The red coat is at the back. Follow the workers’ gaze.");
    const dieLast=stop(diePic,
      "The painted die has a brass wheel too. How many moulds did the crew leave empty?");
    const wrongSlots=stop(plate,
      "Look at the old enamel plate. Count the dark slots along the bottom.");
    const join=stop(blanket,
      "Four moulds. Two rescuers. Find the blanket clasp on the market wall.");
    const stairs=stop(machine.alternate,
      "Follow the gold steps. Find the same wheel between the market windows.");
    const signs=stop(signsPic,
      "Which shape sits in the hub of each wheel?");
    const arrows=stop(arrowPic,
      "The arrows show which way to go. Look up between the windows for the medics’ mark.");
    const chest=stop(crew,
      "A white cross in a brass wheel. The medics got their friend out before the next shift.");
    choices[shift]=[go("Die",die),go("Crew",carry)];
    choices[die]=[go("Two",double),go("Four",steps)];
    choices[double]=[go("Retry",die),go("Press",shift)];
    choices[steps]=[go("Crew",crewLast),go("Die",die)];
    choices[carry]=[go("Red",rear),go("Blue",bundle)];
    choices[rear]=[go("Retry",carry),go("Press",shift)];
    choices[bundle]=[go("Die",dieLast),go("Crew",carry)];
    choices[crewLast]=[go("Red",wrongRear),go("Blue",join)];
    choices[wrongRear]=[go("Retry",crewLast),go("Steps",steps)];
    choices[dieLast]=[go("Two",wrongSlots),go("Four",join)];
    choices[wrongSlots]=[go("Retry",dieLast),go("Wheel",bundle)];
    choices[join]=[go("Signs",signs),go("Steps",stairs)];
    choices[stairs]=[go("Signs",signs),go("Clasp",join)];
    choices[signs]=[go("Cross",chest),go("Arrow",arrows)];
    choices[arrows]=[go("Back",signs),go("Clasp",join)];
    choices[chest]=[go("Again",shift),go("Signs",signs)];
    return {start:"Find the medics",views,choices};
  }
  if(world==="cloudbell-conservatory"){
    const views=[],choices=[];
    const stop=(pose,text)=>views.push({...pose,arrivalClue:pose.name+" · "+text})-1;
    const go=(label,step)=>({label,step});
    const spike=stop(machine,
      "The AI sealed the roof. Pressure is rising. Check the growers’ record on the north wall.");
    const trace=stop({name:"Seal test",x:10.98,y:0,z:13.25,yaw:Math.PI,detailHeight:0.07},
      "Count the peaks above the gold line. Carry that number to the hand over the gate.");
    const portal=stop({name:"East gate",x:19.8,y:0,z:3,yaw:-Math.PI/2,detailHeight:2.73},
      "The growers left their mark over the gate. How many peaks did the seal test show?");
    const one=stop({name:"Test record",x:19.98,y:0,z:-1,yaw:-Math.PI/2,detailHeight:-0.54},
      "Each check made one spike. The wall records both checks.");
    const gauges=stop(crew.alternate,
      "One needle kicks right. The other leans left. Match them to the painted dials.");
    const panel=stop({name:"Growers’ line",x:3.66,y:0,z:13.25,yaw:Math.PI,detailHeight:0.07},
      "Which needle carries the gold hand below it? The other dial bears a cross.");
    const red=stop({name:"Brass seal",x:15.875,y:0,z:8.47,yaw:Math.PI,detailHeight:-0.31},
      "The red dial bears a cross. Check the hand stamped above the cabinet vent.");
    const hand=stop({name:"Corner stone",x:-16.25,y:0,z:7.827,yaw:Math.PI/2,detailHeight:-1.113},
      "The blue line still holds pressure. Follow the hand round the corner to the wheel.");
    const wheel=stop({name:"Vent wheel",x:-3.66,y:0,z:13.25,yaw:Math.PI,detailHeight:0.07},
      "The growers drew the wheel that locks the vent open. Count its spokes.");
    const pair=stop(crew,
      "The tanks store water. Count the bars from the hub to the rim of the wheel.");
    const stay=stop(machine.alternate,
      "Three spokes on a brass stay. The growers wedged the petal up. Where did the warm air go?");
    const wing=stop({name:"First flight",x:-10.98,y:0,z:13.25,yaw:Math.PI,detailHeight:0.07},
      "A butterfly rode the first warm gust out of the greenhouse. The young ferns can breathe again.");
    choices[spike]=[go("Wall",trace),go("Gate",portal)];
    choices[trace]=[go("Gate",portal),go("Log",spike)];
    choices[portal]=[go("One",one),go("Two",gauges)];
    choices[one]=[go("Retry",portal),go("Wall",trace)];
    choices[gauges]=[go("Dials",panel),go("Gate",portal)];
    choices[panel]=[go("Blue",hand),go("Red",red)];
    choices[red]=[go("Back",panel),go("Check",gauges)];
    choices[hand]=[go("Wheel",wheel),go("Check",gauges)];
    choices[wheel]=[go("Two",pair),go("Three",stay)];
    choices[pair]=[go("Retry",wheel),go("Hand",hand)];
    choices[stay]=[go("Wind",wing),go("Wheel",wheel)];
    choices[wing]=[go("Again",spike),go("Vent",stay)];
    return {start:"Free the vent",views,choices};
  }
  if(world==="rain-gardens"){
    const views=[],choices=[];
    const stop=(pose,text)=>views.push({...pose,arrivalClue:pose.name+" · "+text})-1;
    const go=(label,step)=>({label,step});
    const leaf=stop(crew,"The growers saved nine trays before the AI shut the pumps. Remember the blue drop.");
    const lens=stop(machine,"Eight green cells. Check the wall for a larger copy of the scan.");
    const scan=stop({name:"The count",x:-11,y:0,z:16.18,yaw:Math.PI,detailHeight:1.07},
      "Which row has the hollow gold cell?");
    const roof=stop(machine.alternate,"Up here the bowl catches rain. Every tray on the top row is green.");
    const cloth=stop(crew.alternate,"The stitched cover fooled the lens. Look up from the drop.");
    const flight=stop({name:"Nursery",x:-5.5,y:0,z:19.4,yaw:Math.PI,detailHeight:.20},
      "Which sign hangs directly above the hidden tray?");
    const eye=stop({name:"Meter",x:-12,y:0,z:14.856,yaw:Math.PI,detailHeight:-.44},
      "The eye watches the water meter. Go back one case to the left.");
    const bird=stop({name:"West wall",x:-21.72,y:0,z:4.95,yaw:Math.PI/2,detailHeight:.366},
      "Follow the blue stones below the hummingbird to the drop on the last case.");
    const marks=stop({name:"Rain seal",x:-17.375,y:0,z:5.41,yaw:0,detailHeight:-.445},
      "Count the dark strokes in the gold seal. Which bed takes the seeds?");
    const blue=stop({name:"Cornflowers",x:28.94,y:0,z:15.29,yaw:1.217,detailHeight:-.81},
      "Two strokes belong to the blue bed. Count the strokes above the drop again.");
    const chart=stop({name:"Seed cloth",x:-9.94,y:0,z:-3.7,yaw:Math.PI/2,detailHeight:.402},
      "The growers sewed the answer into the cloth. Follow the bird to the pink petals.");
    const bed=stop({name:"Cosmos",x:28.94,y:0,z:19.34,yaw:1.217,detailHeight:-.81},
      "Three strokes on the stake. The ninth tray grew into a bed of pink cosmos.");
    choices[leaf]=[go("Lens",lens),go("Wall",scan)];
    choices[lens]=[go("Wall",scan),go("Drop",leaf)];
    choices[scan]=[go("Top",roof),go("Low",cloth)];
    choices[roof]=[go("Retry",scan),go("Lens",lens)];
    choices[cloth]=[go("Look",flight),go("Wall",scan)];
    choices[flight]=[go("Bird",bird),go("Eye",eye)];
    choices[eye]=[go("Back",flight),go("Tray",cloth)];
    choices[bird]=[go("Seal",marks),go("Tray",cloth)];
    choices[marks]=[go("Two",blue),go("Three",chart)];
    choices[blue]=[go("Retry",marks),go("Bird",bird)];
    choices[chart]=[go("Pink",bed),go("Seal",marks)];
    choices[bed]=[go("Again",leaf),go("Cloth",chart)];
    return {start:"Find tray nine",views,choices};
  }
  if(world==="opal-viaduct"){
    const views=[],choices=[];
    const stop=(pose,text)=>views.push({...pose,arrivalClue:pose.name+" · "+text})-1;
    const go=(label,step)=>({label,step});
    const van=stop(crew,"The AI cleared a broken rail. The crew left a route for the stranded passengers.");
    const chart=stop(crew.alternate,"The red line dips under the rails. Look above the chart for the crew’s signal.");
    const gate=stop({name:"South gate",x:4.37,y:0,z:-19.84,yaw:0,detailHeight:2.12},
      "Which signal flies over the arches?");
    const eye=stop({name:"North gate",x:0,y:0,z:20.5,yaw:Math.PI,detailHeight:2.63},
      "The eye belongs to the AI. Look for two bows on a string at the south gate.");
    const ticket=stop({name:"Kite ticket",x:.65,y:0,z:0,yaw:Math.PI/2,detailHeight:.11},
      "Count the holes in the ticket. Which post takes it?");
    const outer=stop({name:"Outer post",x:-.125,y:0,z:31.86,yaw:Math.PI,detailHeight:-.39},
      "One punch is for the train. The crew need a pair for the footpath.");
    const pair=stop({name:"Hall post",x:.9,y:0,z:-10.08,yaw:0,detailHeight:-.39},
      "Two punches open the footpath. Where does the kite pass the broken rail?");
    const scan=stop(machine,"The blue joint only exists in the scan. Read the crew’s drawing on the west wall.");
    const path=stop({name:"West wall",x:-.65,y:0,z:5.5,yaw:-Math.PI/2,detailHeight:.11},
      "Follow the gold arrow under the span. The crew can lead everyone across on foot.");
    const car=stop(machine.alternate,"The carriage stays on the rails. The passengers take the path below.");
    choices[van]=[go("Map",chart),go("Gate",gate)];
    choices[chart]=[go("Gate",gate),go("Van",van)];
    choices[gate]=[go("Eye",eye),go("Kite",ticket)];
    choices[eye]=[go("South",gate),go("Map",chart)];
    choices[ticket]=[go("One",outer),go("Two",pair)];
    choices[outer]=[go("Retry",ticket),go("Gate",gate)];
    choices[pair]=[go("Under",path),go("Over",scan)];
    choices[scan]=[go("Wall",path),go("Post",pair)];
    choices[path]=[go("Car",car),go("Post",pair)];
    choices[car]=[go("Again",van),go("Wall",path)];
    return {start:"Find the kite",views,choices};
  }
  if(world==="salt-archive"){
    const views=[],choices=[];
    const stop=(pose,text)=>views.push({...pose,arrivalClue:pose.name+" · "+text})-1;
    const go=(label,step)=>({label,step});
    const start=stop(machine.alternate,"The AI erased a well from the survey. One hollow signal marks the missing page.");
    const salt=stop(crew,"The crew kept a paper copy. Look for this six-point crystal on the wall.");
    const wall=stop({name:"Salt pans",x:18.91,y:0,z:0,yaw:-Math.PI/2,detailHeight:.14},
      "Who carries the stamped page past the beam?");
    const eye=stop({name:"Shutter",x:21.2,y:0,z:-7.5,yaw:Math.PI/2,detailHeight:-.98},
      "The blue eye reports to the AI. Look for folded ears on the wall.");
    const fox=stop({name:"Paper fox",x:35.73,y:0,z:-6.15,yaw:-Math.PI/2,detailHeight:-.668},
      "This is the crew’s mark. Look around the corner for their paper copy.");
    const drawer=stop(crew.alternate,"Count from the left. Which column has the dark drawer with a gold handle?");
    const rejected=stop(machine,"Two halves of the seal flank the gap. Count the columns again.");
    const band=stop({name:"Fox trail",x:30.447,y:0,z:1,yaw:Math.PI/2,detailHeight:-.807},
      "Match the stripe between the white arrows to a layer in the salt cores.");
    const falseBand=stop({name:"Cold trail",x:32.34,y:0,z:7.5,yaw:-Math.PI/2,detailHeight:-.67},
      "The blue beds are dry. Trace the stripe between the two arrows.");
    const core=stop({name:"Core Gallery",x:6.6,y:0,z:19.438,yaw:0,detailHeight:-.166},
      "The rust seam in the middle core leads to the well. The crew can draw water again.");
    choices[start]=[go("Salt",salt),go("Wall",wall)];
    choices[salt]=[go("Wall",wall),go("Dish",start)];
    choices[wall]=[go("Eye",eye),go("Fox",fox)];
    choices[eye]=[go("Wall",wall),go("Salt",salt)];
    choices[fox]=[go("Case",drawer),go("Wall",wall)];
    choices[drawer]=[go("Two",rejected),go("Three",band)];
    choices[rejected]=[go("Retry",drawer),go("Fox",fox)];
    choices[band]=[go("Rust",core),go("Blue",falseBand)];
    choices[falseBand]=[go("Band",band),go("Case",drawer)];
    choices[core]=[go("Again",start),go("Band",band)];
    return {start:"Find the well",views,choices};
  }
  if(world==="cinder-library"){
    const views=[],choices=[];
    const stop=(pose,text)=>views.push({...pose,arrivalClue:pose.name+" · "+text})-1;
    const go=(label,step)=>({label,step});
    const start=stop(machine,"The AI is hunting for the binders’ radio schedule. Check the shelf before it scans again.");
    const shelf=stop(crew.alternate,"How many teal books are still on the shelf?");
    const gap=stop(cover,"The middle slot is empty. Count only the teal spines.");
    const bird=stop({name:"Starling",x:17.12,y:0,z:-5.86,yaw:-Math.PI/2,detailHeight:1.07},
      "What shape is the key loop in the bird’s beak?");
    const trap=stop({name:"Decoy",x:11.15,y:0,z:-20.9,yaw:-Math.PI/2,detailHeight:-.418},
      "The diamond sends the AI to a decoy. Check the bird’s key again.");
    const key=stop({name:"Round key",x:2.63,y:0,z:-20.9,yaw:Math.PI/2,detailHeight:-.418},
      "The round key fits. Look around the corner for the binders’ paper signal.");
    const moth=stop({name:"Paper moth",x:6.9,y:0,z:-25.36,yaw:0,detailHeight:-.416},
      "The moth flies to the light. Look under the patched window.");
    const page=stop(machine.alternate,"Book five is open here. Send the schedule to the binders.");
    const safe=stop({...crew,detailYaw:-.012,lowPanel:false},
      "The binders have the next frequency. The AI still sees just four books.");
    choices[start]=[go("Shelf",shelf),go("Gap",gap)];
    choices[shelf]=[go("Four",bird),go("Five",gap)];
    choices[gap]=[go("Count",shelf),go("Index",start)];
    choices[bird]=[go("Ring",key),go("Kite",trap)];
    choices[trap]=[go("Bird",bird),go("Shelf",shelf)];
    choices[key]=[go("Signal",moth),go("Bird",bird)];
    choices[moth]=[go("Window",page),go("Key",key)];
    choices[page]=[go("Send",safe),go("Moth",moth)];
    choices[safe]=[go("Again",start),go("Book",page)];
    return {start:"Find book five",views,choices};
  }
  if(world==="reedline-conservatory"){
    const views=[],choices=[];
    const stop=(pose,text)=>views.push({...pose,arrivalClue:pose.name+" · "+text})-1;
    const go=(label,step)=>({label,step});
    const start=stop(machine,"The AI banned a moth. Find the flower that needs it before the nursery shuts.");
    const notice=stop({name:"Sorter",x:-6.5,y:0,z:23.45,yaw:Math.PI,detailHeight:1.46},
      "The red slash means pest. The gardeners left blue marks on the downpipe.");
    const pipe=stop({name:"Downpipe",x:-9.925,y:0,z:18.7,yaw:Math.PI,detailHeight:.815},
      "Blue dots lead around the corner. Match them to the moth’s wings.");
    const moth=stop({name:"Gold wings",x:-15.7,y:0,z:8.2,yaw:Math.PI/2,detailHeight:.31},
      "How many blue spots are on the wings?");
    const fault=stop(machine.alternate,"The AI counted both sides of each wing. Count the blue spots once.");
    const trail=stop({name:"Pollen",x:-27.85,y:0,z:-.9,yaw:0,overview:true},
      "Which plant is at the end of the gold trail?");
    const reeds=stop(crew,"These reeds travel by wind. Follow the pollen dots from the moth.");
    const bells=stop({name:"Moonbells",x:-36.5,y:0,z:11.48,yaw:Math.PI/2},
      "The moth feeds on moonbells after dark. Find the seed vault under the moon.");
    const vault=stop({name:"Seed vault",x:-29.72,y:0,z:20.55,yaw:Math.PI},
      "The gardeners saved the seeds. Light the nursery so the moth can find them.");
    const light=stop(crew.alternate,"The nursery is lit. The gardeners can grow moonbells again.");
    choices[start]=[go("Notice",notice),go("Pipe",pipe)];
    choices[notice]=[go("Pipe",pipe),go("Moth",moth)];
    choices[pipe]=[go("Wings",moth),go("Notice",notice)];
    choices[moth]=[go("Two",trail),go("Four",fault)];
    choices[fault]=[go("Retry",moth),go("Pipe",pipe)];
    choices[trail]=[go("Reeds",reeds),go("Bells",bells)];
    choices[reeds]=[go("Pollen",trail),go("Wings",moth)];
    choices[bells]=[go("Vault",vault),go("Trail",trail)];
    choices[vault]=[go("Light",light),go("Bells",bells)];
    choices[light]=[go("Replay",start),go("Vault",vault)];
    return {start:"Save a bloom",views,choices};
  }
  if(world==="saffron-tideworks"){
    const views=[],choices=[];
    const stop=(pose,text)=>views.push({...pose,arrivalClue:pose.name+" · "+text})-1;
    const go=(label,step)=>({label,step});
    const start=stop(crew,"The AI stopped a clinic delivery. Follow the medics’ white stripes to the locker.");
    const locker=stop({name:"Rescue sail",x:6,y:0,z:-20.5,yaw:0,overview:true},
      "Look to the right of the lighthouse. The medics left a sign above the green glass.");
    const trap=stop({name:"Drip trap",x:7.541,y:0,z:-19.5,yaw:0,detailHeight:.182},
      "How many white stripes are on the red badge above the glass?");
    const monitor=stop({name:"AI tracker",x:6,y:0,z:-13.5,yaw:Math.PI,overview:true},
      "The AI scanner has no white stripes. Check the badge on the other side.");
    const cargo=stop({name:"Cargo line",x:22.3,y:0,z:-14.75,yaw:-Math.PI/2,detailHeight:-.59},
      "Which case has the same two white stripes?");
    const held=stop(machine,"The AI still holds the clinic case. Check the marks under the red claw.");
    const wheel=stop(cover,"The crew fitted a hand wheel to the winch. Find the paddle they used.");
    const paddle=stop(machine.alternate,"One striped vane is missing. The medics used it to lower the case.");
    const finish=stop(crew.alternate,"The latch is open. The clinic can take the delivery off the automatic line.");
    choices[start]=[go("Locker",locker),go("Scan",monitor)];
    choices[locker]=[go("Badge",trap),go("Scan",monitor)];
    choices[trap]=[go("Two",cargo),go("Three",monitor)];
    choices[monitor]=[go("Badge",trap),go("Locker",locker)];
    choices[cargo]=[go("Left",held),go("Middle",wheel)];
    choices[held]=[go("Retry",cargo),go("Badge",trap)];
    choices[wheel]=[go("Vane",paddle),go("Cases",cargo)];
    choices[paddle]=[go("Unlatch",finish),go("Winch",wheel)];
    choices[finish]=[go("Replay",start),go("Vane",paddle)];
    return {start:"Free the case",views,choices};
  }
  if(world==="melbourne"){
    const views=[],choices=[];
    function stop(pose,text){
      return views.push({...pose,arrivalClue:pose.name+" · "+text})-1;
    }
    const go=(label,step)=>({label,step});
    const start=stop(crew,"The AI silenced the press. Find the warning hidden on a sunbird print.");
    const end={name:"Printer’s mark",x:4.35,y:0,z:12.25,yaw:-Math.PI/2,detailHeight:-.36};
    const code=stop(end,"Four colours meet above the latch. How many arrows point down below it?");
    const retry=stop(machine,"The relay sent the wrong count. Check the cabinet below the latch.");
    const dispatch=stop(crew.alternate,"Three arrows. The courier takes the sunbird print to the van.");
    const finish=stop(machine.alternate,"The AI still controls the relay. The warning is already on the street.");
    choices[code]=[go("Two",retry),go("Three",dispatch)];
    choices[retry]=[go("Count again",code),go("Start over",start)];
    choices[dispatch]=[go("On air",finish),go("See mark",code)];
    choices[finish]=[go("Replay",start),go("See the lane",dispatch)];
    choices[start]=[];
    for(const side of [-1,1]){
      const name=side<0?"South face":"North face";
      const pose={name,x:-.25,y:0,z:12.25+4*side,yaw:side<0?0:Math.PI,overview:true};
      const pick=stop(pose,"Find the white bird against the gold sun. Which sheet carries the warning?");
      // Both editions are pasted on the same bays. Stay clear of the west
      // brickwork and turn the lens towards the chosen sheet.
      const sheet=offset=>({name,x:-.25,y:0,z:12.25+2.9*side,
        yaw:Math.atan2(offset,-2.5375*side),detailHeight:-.26});
      const miss=stop(sheet(.523),"The red eye belongs to the AI. The printer left the warning on the other sheet.");
      const found=stop(sheet(-.523),"A sunbird above a four-colour mark. Look for that mark on the end of the cabinet.");
      choices[start].push(go(name,pick));
      choices[pick]=[go("Left sheet",side<0?found:miss),go("Right sheet",side<0?miss:found)];
      choices[miss]=[go("Retry",pick),go("Switch",start)];
      choices[found]=[go("See mark",code),go("Switch",start)];
    }
    // Keep both poster routes and their numbering. The courier brings the
    // portable press to the registration mark after the relay interruption.
    const proof=(name,imprint,text)=>stop({name,imprint,x:end.x,y:end.y,z:end.z,yaw:end.yaw},text);
    const choose=proof("Hand press","choose","The AI erased the sun. Which ink brings it back?");
    const mint=proof("Mint leaf","mint","The leaf is mint. Find the sun on the ink tray.");
    const red=proof("Red eye","red","Red is the relay’s eye. Look for the sun.");
    const ready=proof("Gold ink","ready","Pull the brass handle to print the sun.");
    const rolling=proof("Hand press","print","The roller lays down the gold ink.");
    const printed=proof("Sunbird print","proof","Save a postcard. Pass the warning on.");
    views[rolling].landing=printed;
    choices[finish].push(go("Hand press",choose));
    choices[choose]=[go("Mint",mint),go("Red",red),go("Gold",ready)];
    choices[mint]=choices[red]=[go("Retry",choose),go("Mark",code),go("On air",finish)];
    choices[ready]=[go("Pull",rolling),go("Ink",choose),go("On air",finish)];
    choices[rolling]=[go("Show",printed),go("Ink",choose),go("On air",finish)];
    choices[printed]=[go("Again",rolling),go("Ink",choose),go("On air",finish)];
    return {start:"Find the bird",views,choices};
  }
  if(world==="kiln-arcade"){
    const views=[],choices=[];
    const stop=(pose,text,slipmark)=>{
      const step=views.length;
      views.push({...pose,slipmark,arrivalClue:pose.name+" · "+text});
      return step;
    };
    const go=(label,step)=>({label,step});
    const start=stop({...crew,detailHeight:.31},"The AI held a splint meant for the clinic. Match the potters’ blue tiles to pass three red readers.");
    const doors=[
      ["Clay gate","A single gold diamond marks the first door. Which symbol is on the blue tile?","Clay bowl","Flame","The first seal is green. The crew carries the clay into the firing hall."],
      ["Firing gate","Two gold diamonds. Read the tile beside the sliding door.","Splint","Flame","Two green seals. The potters fire the brace and send it to cool."],
      ["Cooling gate","Three gold diamonds. Look for the shape with two straps.","Splint","Clay bowl","All three seals are green. The splint can leave on the casting trolley."]
    ];
    let next=start;
    for(const [step,[name,clue,left,right,reply]] of doors.entries()){
      // Use the full doorway for the choice and centre the reader for its reply.
      const z=12*step-18;
      const door={name,x:0,y:0,z,yaw:0,overview:true};
      const panel={name,x:2.38,y:0,z:z+2.6,yaw:0,detailHeight:.596};
      const ask=stop(door,clue);
      const miss=stop(panel,"Red cross. The reader kept the splint here. Check the blue tile once more.",{step,accepted:false});
      const pass=stop(panel,reply,{step,accepted:true});
      const read=go("Read tile",ask);
      choices[next]=[go(["First door","Next door","Last door"][step],ask)];
      if(step>0)choices[next].push(go("Start over",start));
      choices[ask]=[go(left,step===1?miss:pass),go(right,step===1?pass:miss)];
      choices[miss]=[read,go("Start over",start)];
      next=pass;
    }
    const cart=stop(machine.alternate,"Two gold straps. The clinic’s splint is safe on the trolley.");
    const signal=stop(crew.alternate,"The gold spark calls the crew home. The clinic has its brace.");
    choices[next]=[go("See trolley",cart),go("Start over",start)];
    choices[cart]=[go("See signal",signal),go("Last door",next)];
    choices[signal]=[go("Replay",start),go("See trolley",cart)];
    return {start:"Pass the splint",views,choices};
  }
  if(world==="stockholm"){
    const ship=panels.find(p=>p.name==="Waiting ferry");
    const gate=panels.find(p=>p.name==="Frozen gate");
    if(!ship || !gate)return null;
    const views=[],choices=[];
    const go=(label,step)=>({label,step});
    function stop(view,seed,text,load){
      const step=views.length;
      views.push({...view,seed,load,arrivalClue:view.name+" · "+text});
      return step;
    }
    const start=stop(crew,"nursery","The AI sealed the canal. Get the nursery’s last sunflowers and spruces onto the ferry.");
    const banks=stop(crew.alternate,"banks","One notch for sunflowers, two for spruces. Follow the green leaves to the brick bank.");
    const call=stop(cover,"call","Three amber bars. The ferry is waiting beyond the locked shutters.");
    const lock=stop(machine,"lock","The AI bolted both shutters. Find the brass lever to reach the loading crane.");
    const lever=stop(machine.alternate,"lever","The green tag frees the crane. Match the trays to the white notches on the ferry.");
    const deck=stop(ship,"deck","One notch on the left and two on the right. Choose the first tray to lift.");
    const crane={...gate,name:"Bow crane",detailHeight:.4,yaw:Math.atan2(-.35-gate.x,-41.84-gate.z)};
    const first=stop(crane,"first","Watch the white marks above the frames. Which tray goes aboard first?",{});
    const done=stop(crane,"done","Three green lamps. Both trays are secure. Send word to the nursery.",{sun:true,fir:true,reply:true});
    const home=stop(crew,"home","The ferry crew took both trays. The hill nursery will have seedlings for spring.");
    const finish=go("Signal crew",done);
    choices[start]=[go("Read seals",banks)];
    choices[banks]=[go("Find call",call),go("See trays",start)];
    choices[call]=[go("Trace call",lock),go("Read seals",banks)];
    choices[lock]=[go("Find lever",lever),go("Find call",call)];
    choices[lever]=[go("Check ferry",deck),go("See lock",lock)];
    choices[deck]=[go("Use crane",first),go("Read seals",banks)];
    choices[first]=[];
    for(const sun of [true,false]){
      const kind=sun?"sun":"fir",other=sun?"fir":"sun";
      const label=sun?"Sunflowers":"Spruces",next=sun?"Spruces":"Sunflowers";
      const select=(key,loaded)=>{
        const flower=key==="sun",name=flower?"Sunflowers":"Spruces";
        const clue=flower?"One notch on the sunflower tray.":"Two notches on the spruce tray.";
        const pick=stop(crane,key+(loaded?"Last":"Pick"),clue+" Choose the matching frame.",{...loaded,held:key});
        const miss=stop(crane,key+(loaded?"Full":"Miss"),
          loaded?"That frame is full. The first tray is safe. Try the empty side.":
          "The notches don’t match. The crane held the tray. Try the other side.",{...loaded,held:key,miss:true});
        const placed=stop(crane,key+(loaded?"Both":"Set"),
          loaded?"Both trays are aboard. Return the ferry’s three lights.":name+" secured. Bring the other tray across.",
          {...loaded,[key]:true,lower:key});
        const left=go("Left frame",flower?placed:miss),right=go("Right frame",flower?miss:placed);
        choices[pick]=[left,right];
        choices[miss]=[left,right];
        return {pick,placed};
      };
      const a=select(kind,null),b=select(other,{[kind]:true});
      choices[first].push(go(label,a.pick));
      choices[a.placed]=[go(next,b.pick),go("Unload",first)];
      choices[b.placed]=[finish,go("Unload",first)];
    }
    choices[done]=[go("See nursery",home),go("Replay lights",done)];
    choices[home]=[go("New cargo",start),go("Check ferry",done)];
    return {start:"Load ferry",views,choices};
  }
  if(world==="depot"){
    const views=[],choices=[];
    const go=(label,step)=>({label,step});
    function stop(view,tram,text,pulls){
      const step=views.length;
      views.push({...view,tram,pulls,arrivalClue:view.name+" · "+text});
      return step;
    }
    const cab=stop(crew,"cab","The drivers hid a tram from the AI patrol. Find the torn half of their ticket.");
    const lens=stop(crew.alternate,"lens","Yellow tape blinds the scanner. Follow the two gold rails on the ticket.");
    const points=stop(cover,"points","The ticket halves match. Which line reaches the hidden cab?");
    const press=stop(machine,"press","The press strips empty cars. Get back to the switch before it takes the tram.");
    const lock=stop(machine,"lock","The AI locked the siding. Look above the yard for the arm the drivers left raised.");
    const tower=machine.alternate;
    const arm=stop(tower,"arm","The arm with the gold tip points to the cab. Pull the cord once per ticket hole.");
    const ring={...crew,name:"Bell cord",lowPanel:true,yaw:Math.atan2(-6.05-crew.x,-5.24-crew.z)};
    const ready=stop(ring,"ready","Two holes in the ticket. Pull the brass ring, then check the signal.",0);
    const one=stop(ring,"one","One pull. A gold light marks the first hole.",1);
    const two=stop(ring,"two","Two pulls. Both holes are lit. Look for the driver’s reply.",2);
    const three=stop(ring,"three","Three pulls. The red light means stop. Check the arm or reset the cord.",3);
    const wait=stop(tower,"wait","One pull calls the yard crew. The driver is still waiting for the second.",1);
    const halt=stop(tower,"halt","The arm shows stop. Count the holes on the ticket and try again.",3);
    const answer=stop(tower,"answer","Two green lights travel up the arm. The driver has the all clear.",2);
    const safe=stop(crew,"safe","The tram has cleared the yard. The driver left a punched return ticket.",2);
    const check=step=>go("Check signal",step);
    const reset=go("Reset cord",ready);
    choices[cab]=[go("Find ticket",lens)];
    choices[lens]=[go("Join halves",points),go("See cab",cab)];
    choices[points]=[go("Twin rails",lock),go("Press line",press)];
    choices[press]=[go("Try again",points)];
    choices[lock]=[go("Look up",arm),go("See ticket",points)];
    choices[arm]=[go("Find cord",ready),go("See ticket",points)];
    choices[ready]=[go("Pull cord",one),go("Look up",arm)];
    choices[one]=[go("Pull again",two),check(wait)];
    choices[wait]=[go("Pull again",two),reset];
    choices[two]=[check(answer),go("Pull again",three)];
    choices[three]=[reset,check(halt)];
    choices[halt]=[reset,go("See ticket",points)];
    choices[answer]=[go("See cab",safe),go("Watch again",answer)];
    choices[safe]=[go("New trip",cab),check(answer)];
    return {start:"Call the tram",views,choices};
  }
  if(world==="observatory"){
    const views=[],choices=[];
    const go=(label,step)=>({label,step});
    function stop(view,sun,text,mirror){
      const step=views.length;
      views.push({...view,sun,mirror,arrivalClue:view.name+" · "+text});
      return step;
    }
    // Keep the dial and its one o'clock gap in view. The next stop restores the chosen zoom.
    const radio={...crew,overview:true};
    const dish=stop(radio,"letter","The hill crew must get a message past the AI sweep. Note the gap on the radio dial.");
    const lane=stop(crew.alternate,"lane","Follow the gold triangles through the snow to three salvaged mirrors.");
    const crates=stop(cover,"wax","The message has a wax seal. Which mirror carries it?");
    const loose=stop(cover,"loose","The outside mirrors only have alignment marks. Find the sealed letter.");
    const sensor=stop(machine,"sweep","The sensor joins three beams. Look for the missing sector on the star chart.");
    const dial=machine.alternate;
    const chart=stop(dial,"chart","Two ivory pins mark the opening at one o’clock. Set the mirror between them.");
    const mount={...dial,name:"Sun mirror",yaw:Math.atan2(5.5-dial.x,-3.86-dial.z)};
    const sent=stop(mount,"sent","The beam clears the rim. A green seal confirms the far station received your message.",1);
    const safe=stop(radio,"clear","The pass is open. The hill crew can bring the medicine through before dark.");
    const hours=Array.from({length:12},(_,i)=>i+1);
    const aim=hours.map(h=>stop(mount,"aim","Mirror at "+h+" o’clock. Aim the gold beam through the gap, then send.",h));
    const miss=hours.map(h=>h===1?sent:stop(mount,"blocked","The rim caught the beam at "+h+" o’clock. Turn towards the ivory pins.",h));
    const review=go("Read dial",chart);
    choices[dish]=[go("Follow trail",lane)];
    choices[lane]=[go("Find mirrors",crates),go("Check radio",dish)];
    choices[crates]=[go("Centre",sensor),go("Outside",loose)];
    choices[loose]=[go("Try again",crates)];
    choices[sensor]=[review,go("Check radio",dish)];
    choices[chart]=[go("Fit mirror",aim[9]),go("Check radio",dish)];
    for(const i of aim.keys()){
      const turn=go("Turn +1",aim[(i+1)%12]);
      choices[aim[i]]=[turn,go("Send",miss[i])];
      if(i!==0)choices[miss[i]]=[turn,review];
    }
    choices[sent]=[go("Check radio",safe),review];
    choices[safe]=[go("New letter",dish),go("View seal",sent)];
    return {start:"Send a letter",views,choices};
  }
  if(world==="kestrel-cableway"){
    // Build all eight replies. A mistake is revealed only when the third
    // shutter closes, so the visitor can read back exactly what they sent.
    const pattern="sls",words=code=>[...code].map(c=>c==="s"?"short":"long").join(", ");
    const views=[],choices=[];
    function stop(view,beacon,text,reply){
      const step=views.length;
      views.push({...view,beacon,reply,arrivalClue:view.name+" · "+text});
      return step;
    }
    const go=(label,step)=>({label,step});
    const radio=stop(crew,"radio","A car has stopped above the rescue yard. Find the passenger with a brass lamp.");
    const watch=stop(crew.alternate,"watch","The mitten rises beside the lamp. Read the three marks under the window.",pattern);
    const cases=stop(cover,"cases","Two peaks frame a star on the rescue case. The AI is listening. Check its lens.");
    const lens=stop(machine,"lens","The scanner sends three equal beats. Which sign belongs to the rescue crew?");
    const scanner=stop(machine,"miss","The eye feeds the AI scanner. Look for the brass mark on the cases.");
    const answer=machine.alternate;
    const sent=stop(crew.alternate,"safe","A steady light in the window. The passenger has heard the rescue team.",pattern);
    const listen=go("Watch again",watch);
    function reply(code){
      const done=code.length===3,match=code===pattern;
      const text=!code?"Answer the passenger. Choose the length of each of the three flashes.":
        !done?"Sent "+words(code)+". Choose flash "+(code.length+1)+" of 3.":
        match?"Short, long, short. A light comes back from the car. Check the passenger.":
        "You sent "+words(code)+". No answer. Read the marks below the window.";
      const step=stop(answer,done?(match?"reply":"miss"):"send",text,code);
      if(!done)choices[step]=[go("Short",reply(code+"s")),go("Long",reply(code+"l"))];
      return step;
    }
    const start=reply("");
    const retry=go("Try again",start);
    for(let i=start;i<views.length;i++){
      const code=views[i].reply;
      if(code.length===3)choices[i]=code===pattern?[go("Check car",sent),retry]:[retry,listen];
    }
    choices[radio]=[go("Read lamp",watch)];
    choices[watch]=[go("Find cases",cases),listen];
    choices[cases]=[go("Check lens",lens),listen];
    choices[lens]=[go("Twin peaks",start),go("Blue eye",scanner)];
    choices[scanner]=[go("Find cases",cases),listen];
    // The driver has to recognize the passenger's three beats a second
    // time at the winch. A wrong pulse trips the brake before the car moves.
    const lookout={x:-5,y:0,z:-36,yaw:.594,detailHeight:5.96};
    function winch(name,haulback,beacon,reply,text){
      return stop({...lookout,name,haulback},beacon,text,reply);
    }
    const ready=winch("Winch","ready","send","","Tap the car to read its code. Repeat it to blind the AI eye.");
    const first=winch("One pulse","ready","send","s","Short. Match the middle mark under the car window.");
    const second=winch("Two pulses","ready","send","sl","Short, long. Send the last beat.");
    const clear=winch("Eye closed","clear","reply",pattern,"The AI shutter is down. Tap the red winch or press Winch in.");
    const alarm=winch("Brake set","alarm","miss",pattern,"Wrong beat. The eye caught the signal. Try short, long, short.");
    const lamp=winch("Lamp code","ready","watch",pattern,"Two short flashes around a long one. Repeat them at the brake.");
    const run=winch("Rescue line","travel","safe",pattern,"The line tightens. Watch the car slow at the striped platform.");
    const home=winch("Safe landing","home","safe",pattern,"The passenger is safe. Both platform lights are green.");
    choices[sent]=[go("Send again",start),go("New watch",radio),go("Bring home",ready)];
    for(const [at,short,long] of [[ready,first,alarm],[first,alarm,second],[second,clear,alarm]]){
      choices[at]=[go("Short",short),go("Long",long),go("Read lamp",lamp)];
    }
    choices[lamp]=[go("Back to brake",ready),go("New watch",radio)];
    choices[alarm]=[go("Reset brake",ready),go("Read lamp",lamp)];
    choices[clear]=[go("Winch in",run),go("Reset brake",ready)];
    choices[run]=choices[home]=[go("Replay",run),go("Again",ready),go("New watch",radio)];
    views[run].landing=home;
    return {start:"Signal car",views,choices};
  }
  if(world==="tideglass-works"){
    const opening=machine.alternate;
    const leaf=(name,x)=>({...opening,name,detailHeight:1.21,yaw:Math.atan2(x-opening.x,-72-opening.z)});
    const float=leaf("Water carriers",1.32);
    const scenes={
      pump:[crew,"seal","Three flasks for the far bank. Find the loop that holds the crew’s drinking water."],
      cord:[crew.alternate,"rope","The middle flask has a loop of pale cord. Check the water level before you tie on."],
      wheel:[cover,"gauge","The brass pointer marks safe water. Remember the three drops above the wheel."],
      clamp:[machine,"cut","The AI gripper caught the brass tag. What can still carry the water?"],
      jam:[machine,"snag","The drive has seized. The loop on the middle flask is still intact."],
      gate:[opening,"gate","One flask is already across. Which gate has the crew’s mark above it?"],
      blocked:[leaf("Closed gate",-5.32),"snag","The mint stripes touch the water. Look for the three drops above the other gate."],
      ready:[float,"load","The middle flask anchors the line. The two outer flasks are ready to go."],
      sail:[float,"tow","The carriers haul on the pale cord. Follow the two wakes to the raised gate."],
      safe:[float,"safe","Three gold seals under the gate. The far bank has drinking water for the night."]
    };
    const names=Object.keys(scenes);
    const views=Object.values(scenes).map(([view,ferry,detail])=>({
      ...view,ferry,arrivalClue:view.name+" · "+detail
    }));
    const go=(label,name)=>({label,step:names.indexOf(name)});
    const again=go("New run","pump"),compare=go("Both gates","gate");
    const choices={
      pump:[go("Find loop","cord")],
      cord:[go("Read gauge","wheel")],
      wheel:[go("Track rope","clamp"),go("Check loop","cord")],
      clamp:[go("Tow line","gate"),go("Drive arm","jam")],
      jam:[go("Try again","clamp")],
      gate:[go("Three drops","ready"),go("Mint bars","blocked")],
      blocked:[compare],
      ready:[go("Send pair","sail"),compare],
      sail:[go("Check seals","safe"),go("Rewind","ready")],
      safe:[go("Replay","ready"),again]
    };
    return {start:"Send water",views,choices:names.map(name=>choices[name])};
  }
  if(world==="gyumri"){
    // The counterweight on the middle kiln still has a broken feed. Only
    // the potters' stamped door can be lit, and only during this inspection.
    const doors={...machine.alternate,overview:true};
    const sight=(name,z)=>({...machine.alternate,name,yaw:Math.atan2(42.7-doors.x,z-doors.z)});
    const right=sight("Feather kiln",-31.56);
    const tile=(name,glaze,text)=>[{name,x:-25.322,y:0,z:-19.025,yaw:4.023461,glaze},"fired",text];
    const scenes={
      jar:[crew,"jar","Three copper stitches hold the hoopoe’s tail. Find that mark on the drying rack."],
      rack:[crew.alternate,"key","The potters left a three-feather key here. Find where the AI took the power."],
      bank:[cover,"cut","Five blue cells draw power from the kilns. Follow the loose feather to the reel."],
      reel:[machine,"cut","The reel has caught the copper thread. Which piece matches the potters’ key?"],
      clamp:[cover,"snag","The steel jaws only cut the thread. Take the copper feather back to the reel."],
      doors:[doors,"key","The centre feed is broken. Which outer door bears the three feathers?"],
      left:[sight("Short chimney",-14.84),"cold","No feathers on this door. Compare the two outer kilns."],
      right:[right,"ready","The three feathers fit. Turn the key to light the kiln."],
      lit:[right,"fired","The firebox glows. The potters can fire the jars again."],
      yard:[doors,"fired","One warm kiln under the gantry. The other two stay dark."],
      cold:[right,"ready","The potters closed the vents. Turn the key to relight the kiln."],
      seal:tile("Fired tile","seal","The AI sealed the potters’ tile on the rack. Tap the red eye to open the shutters."),
      choose:tile("Lost feather","choose","The hoopoe needs a tail feather. Which one has the jar’s three stitches?"),
      one:tile("One stitch","one","One stitch leaves two holes. Look for three pale bars on a feather."),
      two:tile("Two stitches","two","Two stitches leave one hole. The potters used three on the jar."),
      whole:tile("Sunbird tile","whole","The three stitches fit. Save the hoopoe or look back at the drying rack.")
    };
    const names=Object.keys(scenes);
    const views=Object.values(scenes).map(([view,kiln,detail])=>({
      ...view,kiln,arrivalClue:view.name+" · "+detail
    }));
    const go=(label,name)=>({label,step:names.indexOf(name)});
    const compare=go("Compare","doors"),again=go("New firing","jar");
    const light=go("Turn key","lit"),close=go("Close vents","cold");
    const choices={
      jar:[go("Find key","rack")],
      rack:[go("Trace power","bank"),go("Check jar","jar")],
      bank:[go("Follow reel","reel")],
      reel:[go("Feather","doors"),go("Steel jaws","clamp")],
      clamp:[go("Try again","reel")],
      doors:[go("Left kiln","left"),go("Right kiln","right")],
      left:[compare],
      right:[light,compare],
      lit:[go("See all three","yard"),close,go("Tile","seal")],
      yard:[close,again],
      cold:[light,again],
      seal:[go("Open","choose"),go("Kiln","lit")],
      choose:[go("Left","one"),go("Middle","whole"),go("Right","two")],
      one:[go("Retry","choose"),go("Jar","jar")],
      two:[go("Retry","choose"),go("Jar","jar")],
      whole:[go("Replay","whole"),go("Rack","rack"),go("Kiln","lit")]
    };
    return {start:"Light a kiln",views,choices:names.map(name=>choices[name])};
  }
  if(world==="lisbon"){
    const stairs=panels.find(panel=>panel.name==="Gold steps");
    if(!stairs)return null;
    // The parcel travels on the porters' rope. Operating it does not move
    // the stalled car or change the visitor's saved camera or walk.
    const scenes={
      pack:[cover,"packed","Find the dressings in the teal sling. How will you reach the clinic?"],
      brake:[machine,"locked","The AI has locked the lift. Check the red jaws below the drum."],
      drum:[machine.alternate,"locked","The jaws grip the cable. Carry the parcel up the gold steps."],
      // The knot sits above the low badge shown on the standard detour.
      steps:[{...crew,lowPanel:false},"packed","Three gold steps mark the porters’ route. Follow the same mark uphill."],
      stairs:[stairs,"packed","The gold tiles lead to a rope the clinic staff can haul by hand."],
      hook:[crew.alternate,"low","The sling is hooked on. Pull the rope to raise the parcel."],
      half:[crew.alternate,"half","Halfway up. One more pull will bring it to the landing."],
      top:[crew.alternate,"top","The parcel is level with the landing. Pass it to the porter."],
      sent:[crew.alternate,"delivered","The clinic has the dressings. The lift is still locked."]
    };
    const names=Object.keys(scenes);
    const views=Object.values(scenes).map(([view,haul,clue])=>({
      ...view,haul,arrivalClue:view.name+" · "+clue
    }));
    const option=(label,to)=>({label,step:names.indexOf(to)});
    const climb=option("Take stairs","steps"),again=option("New parcel","pack");
    const choices={
      pack:[option("Use lift","brake"),climb],
      brake:[option("Check drum","drum"),climb],
      drum:[climb,option("Back to kit","pack")],
      steps:[option("Follow tiles","stairs")],
      stairs:[option("Hook sling","hook")],
      hook:[option("Pull rope","half")],
      half:[option("Pull rope","top"),option("Lower","hook")],
      top:[option("Hand over","sent"),option("Lower","half")],
      sent:[again,option("See brake","brake")]
    };
    return {start:"Carry supplies",views,choices:names.map(name=>choices[name])};
  }
  if(world==="seoul"){
    // Reuse the kiln circuit's brush. The two collection orders meet at
    // the same firing stamp and share a single finished bowl.
    const brush=panels.find(panel=>panel.name==="Gold brush");
    if(!brush)return null;
    const scenes={
      start:[machine,"empty","The sorter rejects cracked bowls. Find the jade shard and gold lacquer."],
      shard:[machine.alternate,"jade","One jade leaf saved from the clamp. Find the painters’ lacquer."],
      paint:[brush,"gold","Gold lacquer collected. Look for a jade leaf beside the red X."],
      supplies:[brush,"both","You have the leaf and the lacquer. Look for the kiln stamp."],
      pieces:[machine.alternate,"both","You have the lacquer and the leaf. Look for the kiln stamp."],
      stamp:[cover,"both","Two leaves meet above the vent. Fit the shard to its matching half."],
      repair:[crew.alternate,"joined","The gold seam holds. The bowl can carry soil again."],
      grow:[crew,"grown","The growers have a new seedling. Find both jade leaves under the gold seam."],
      before:[machine,"empty","The sorter kept the broken bowl. Compare its empty socket with the repair."]
    };
    const names=Object.keys(scenes);
    const views=Object.values(scenes).map(([view,repair,clue])=>({
      ...view,repair,arrivalClue:view.name+" · "+clue
    }));
    const option=(label,to)=>({label,step:names.indexOf(to)});
    const stamp=option("Check stamp","stamp");
    const choices={
      start:[option("Take shard","shard"),option("Find gold","paint")],
      shard:[option("Find gold","supplies")],
      paint:[option("Take shard","pieces")],
      supplies:[stamp],pieces:[stamp],
      stamp:[option("Fit leaves","repair")],
      repair:[option("Sow seeds","grow")],
      grow:[option("Before","before"),option("Start again","start")],
      before:[option("After","grow"),option("Start again","start")]
    };
    return {start:"Mend the bowl",views,choices:names.map(name=>choices[name])};
  }
  if(world==="harbor"){
    // The roof fills the last close-up. The standard view shows both banks.
    const tank={...machine.alternate,yaw:-1.01,detailHeight:3.13};
    // Keep both entrances to the flag puzzle separate from the five sand
    // stops. A wrong signal sends the visitor to its source for another look.
    const flag=(view,signal,hint)=>({...view,signal,arrivalClue:view.name+" · "+hint});
    const locker=flag(cover,"choose","The tug needs a safe passage. Which flag did the pilots leave on the locker?");
    const snare=flag(machine,"hook","The hook belongs to the AI charger. Check the pilots’ locker again.");
    const hoist=flag(crew.alternate,"fish","Fish pennant ready. Which timer gives the crew one full glass to pump?");
    const trap=flag(tank,"divert","The AI siphons sand into the battery. Find a glass that fills at the bottom.");
    const pump=flag(crew,"ready","Sand falls freely here. Raise the fish to start the pump.");
    const water=flag(crew.alternate,"water","The crew have filled the tank. Lower the flag before the patrol returns.");
    const clear=flag(cover,"clear","Flag stowed. The tug is clear and the pilots have fresh water.");
    const views=[crew,crew.alternate,cover,machine,tank,locker,snare,hoist,trap,pump,water,clear];
    const option=(label,view)=>({label,step:views.indexOf(view)});
    const signal=option("Signal tug",locker),timers=option("Check timers",hoist);
    return {
      start:"Follow the sand",views,
      choices:{
        [views.indexOf(crew)]:[option(crew.alternate.name,crew.alternate),signal],
        [views.indexOf(tank)]:[null,signal],
        [views.indexOf(locker)]:[option("Hook",snare),option("Fish",hoist)],
        [views.indexOf(snare)]:[option("Check locker",locker)],
        [views.indexOf(hoist)]:[option("Tug glass",pump),option("Tank glass",trap)],
        [views.indexOf(trap)]:[timers,option("Tug glass",pump)],
        [views.indexOf(pump)]:[option("Raise flag",water),timers],
        [views.indexOf(water)]:[option("Lower flag",clear)],
        [views.indexOf(clear)]:[option("Replay",locker),option("See timers",crew)]
      }
    };
  }
  if(world==="rio-de-janeiro"){
    // Keep the tune in the inspection route. Every answer selects a camera
    // and a new clue, so retries never start audio or alter a saved walk.
    const caption=(view,text)=>({...view,arrivalClue:view.name+" · "+text});
    // Centre the barrel on narrow displays. The normal crew stop still
    // points at the embossed radio badge to its left.
    const barrel={...crew,x:-3.896,yaw:0,detailHeight:-.50};
    const views=[
      caption(barrel,"Read the five pale pins from left to right. The red crank marks the end."),
      caption(crew.alternate,"The musicians use the radio below the horns to call the square."),
      caption(cover,"The AI has taken over the speakers. Count the blue teeth on the centre cabinet."),
      caption(machine,"Four teeth in a flat row. The fifth socket is empty."),
      caption(machine.alternate,"Break the loop. Send the musicians’ five notes back to the square.")
    ];
    const choices={};
    const option=(label,step)=>({label,step});
    const first=views.length;
    choices[first-1]=[option("Send call",first)];
    const notes=["low","high","middle","peak","low"];
    const finish=first+2*(notes.length-1);
    notes.slice(1).forEach((note,i)=>{
      const step=first+2*i;
      const phrase=notes.slice(0,i+1).join(" · ");
      views.push(caption(barrel,phrase+" · Pin "+(i+2)+" of 5. Higher or lower?"),
        caption(machine,"The relay caught the call. Check pin "+(i+2)+" against the one to its left."));
      const up=note==="high" || note==="peak";
      choices[step]=[option("Higher",step+(up?2:1)),option("Lower",step+(up?1:2))];
      choices[step+1]=[option("Retry pin",step),option("Read pins",0)];
    });
    views.push(caption(cover,"Low · high · middle · peak · low. The fifth note got through to the square."));
    choices[finish]=[option("Play again",first),option("See relay",3)];
    return {start:"Beat the loop",views,choices};
  }
  if(world==="marrakesh"){
    const caption=(view,text)=>({...view,arrivalClue:view.name+" · "+text});
    const lens=caption(machine.alternate,"The eye missed a jar. Which feather is the AI’s copy?");
    // Centre the 2× lens 57 cm above the ground at the belly of the jar.
    // The ground camera and saved stance stay at the doorway elevation.
    const jar={name:"Jar carving",x:8.233,y:0,z:-16.7,yaw:Math.PI,detailHeight:-.76};
    const die={name:"Machine copy",x:1,y:0,z:18.6,yaw:Math.PI,lowPanel:true};
    const original=caption(jar,"That notch is the dyers’ signature. It matches the feather on the water cart.");
    const copy=caption(die,"You found the copy. The AI missed the notch and let a third jar slip through.");
    const match=caption(jar,"A gap runs all the way to the stem. Compare it with the smooth edge in the comb.");
    const views=[crew,crew.alternate,cover,machine,lens,original,copy,match];
    const option=(label,view)=>({label,step:views.indexOf(view)});
    return {
      start:"Find the forgery",views,
      choices:{
        [views.indexOf(lens)]:[option("Notched",original),option("Smooth",copy)],
        [views.indexOf(original)]:[option("Try again",lens),option("Check seal",crew)],
        [views.indexOf(copy)]:[option("See original",match)],
        [views.indexOf(match)]:[option("Compare copy",copy)]
      }
    };
  }
  return null;
}

// Optional station trail. The train call, original panels and their
// saved camera indices remain independent of the porters' stitch marks.
export function waymarkStory(){
  const bench={x:-15.72,z:30.20,yaw:0,detailHeight:.51};
  const needle={name:"Blind eye",x:-.82,z:-.88,yaw:-Math.PI/2,detailHeight:-.436};
  const porter={name:"Porter",x:-8.46,z:3.06,yaw:Math.atan2(1.585,.94),detailHeight:-.436};
  const child={name:"Lost luggage",x:-1.78,z:9.26,yaw:Math.atan2(-1.72,.24),detailHeight:-.436};
  const arch={name:"Shelter",x:-3.37,z:14,yaw:Math.PI/2,detailHeight:-.436};
  const window={name:"Carriage",x:4.12,z:6.76,yaw:Math.atan2(2.48,-.12),detailHeight:.48};
  const scenes={
    thread:[needle,"The AI split a family at the gate. What colour is the thread across its eye?"],
    point:[needle,"A strand of gold runs through the eye of a sewing needle."],
    cap:[porter,"The porter stitched a message into her scarf. How many pale bands can you see?"],
    hem:[porter,"Look near the end of the red scarf. Count the two light bars together."],
    child:[child,"A child waits by the cases. Find the passenger wearing the same scarf."],
    rider:[window,"Watch the glass clear. How many pale bands are on her scarf?","wipe"],
    look:[window,"Two bands, just like the child’s. She points past the luggage.","still"],
    roof:[arch,"The porters hid the family route under an arch. Which sign is above it?"],
    scan:[needle,"The eye belongs to the AI. Go back to the shelter and look above the arch."],
    safe:[arch,"Two people, one star. The porters got mother and child through together."],
    clock:[{...bench,name:"Star key",pinion:"wind",level:0},"The AI locked the clockmaker’s bird. Tap the star key three times."],
    first:[{...bench,name:"First turn",pinion:"wind",level:1},"One turn. The brass wheels are moving. Wind twice more."],
    second:[{...bench,name:"Second turn",pinion:"wind",level:2},"Two turns. One more will close the eye."],
    ready:[{...bench,name:"Spring set",pinion:"wind",level:3},"The eye is shut. Tap the star to let the bird out."],
    flight:[{...bench,name:"Clockwork bird",pinion:"flight",level:3},"It points left. Find the blue tiles in the mirror or save the bird’s portrait."],
    tiles:[{name:"Four blue tiles",x:-35.3,z:33.97,yaw:-Math.PI/2,detailHeight:.39},"At the jug, turn right for the shutters. Look back from the lane for the clock."],
    homeClock:[{name:"Way home",x:-37.45,z:38.42,yaw:Math.atan2(-1.98,-3.016),detailHeight:.93},"Follow the clock arrow back to the station. Station walk keeps your place."]
  };
  const keys=Object.keys(scenes);
  const go=(label,key)=>({label,step:keys.indexOf(key)});
  const choices={
    thread:[go("Blue","point"),go("Gold","cap")],
    point:[go("Retry","thread"),go("Porter","cap")],
    cap:[go("Two","child"),go("One","hem")],
    hem:[go("Retry","cap"),go("Cases","child")],
    child:[go("Train","rider"),go("Porter","cap")],
    rider:[go("One","look"),go("Two","roof")],
    look:[go("Replay","rider"),go("Arch","roof")],
    roof:[go("Star","safe"),go("Eye","scan")],
    scan:[go("Arch","roof"),go("Train","rider")],
    safe:[go("Again","thread"),go("Window","rider"),go("Clock","clock")],
    clock:[go("Wind","first"),go("Arch","safe")],
    first:[go("Wind","second"),go("Reset","clock")],
    second:[go("Wind","ready"),go("Reset","clock")],
    ready:[go("Fly","flight"),go("Reset","clock")],
    flight:[go("Replay","flight"),go("Tiles","tiles"),go("Reset","clock")],
    tiles:[go("Look back","homeClock"),go("Bird","flight")],
    homeClock:[go("Tiles","tiles"),go("Arch","safe")]
  };
  const views=Object.values(scenes).map(([pose,text,scarf])=>({
    ...pose,scarf,arrivalClue:pose.name+" · "+text
  }));
  return {start:"Follow thread",views,choices:keys.map(k=>choices[k])};
}

// Optional harbour rescue. Revisit a clue without changing the route of
// the water crew, the state of a match or the original journal entries.
export function breaklineStory(){
  const quay={name:"West quay",x:-21.96,z:6,yaw:-Math.PI/2,detailHeight:.15};
  const ring={name:"Life ring",x:11.5,z:-4.09,yaw:0,detailHeight:-.446};
  const coil={name:"Cable reel",x:11.5,z:3.09,yaw:Math.PI,detailHeight:-.446};
  const scenes=[
    [quay,"The AI has the water tug in its sights. Check the radio or signal the pilot?","watch"],
    [ring,"The crew hid the radio code on a life ring. Count the pale bands."],
    [{...ring,z:-3.66},"One pale band at each compass point. Count them again."],
    [coil,"Four bands unlock the reel. Which colour runs from the coil to the hook?"],
    [{...coil,z:2.66},"The blue cable curves over the red latch. Follow it to the brass hook."],
    [quay,"The beam caught the pilot. Try the reel or inspect the hook.","lock"],
    [quay,"The blue line carries a false signal. Where should the AI look?","aim"],
    [quay,"Watch the crew raise their flag. How many sails appear on it?","free"],
    [quay,"One tall sail and one short sail. The pilot knows the crew saw her.","home"],
    [quay,"The eye follows the buoy. Fresh water is on its way to the loft.","home"]
  ];
  const choices=[
    [["Radio",1],["Signal",5]],
    [["Three",2],["Four",3]],
    [["Retry",1],["Four",3]],
    [["Blue",6],["Red",5]],
    [["Reel",3],["Blue",6]],
    [["Reel",3],["Hook",4]],
    [["Tug",5],["Buoy",7]],
    [["One",8],["Two",9]],
    [["Replay",7],["Two",9]],
    [["Again",0],["Replay",7]]
  ];
  return {start:"Guide tug",
    views:scenes.map(([pose,text,tug])=>({...pose,tug,arrivalClue:pose.name+" · "+text})),
    choices:choices.map(row=>row.map(([label,step])=>({label,step})))};
}

// The water crew left their signal on the shutters above the quay.
export function gullwingStory(){
  const hall={name:"Gull Hall",x:14.05,z:3,overview:true,detailHeight:1.20};
  const seal={name:"Seal",x:10.34,z:-.03,detailHeight:1.215};
  const jug={name:"Water jug",x:10.34,z:6.03,detailHeight:1.215};
  const crest={name:"Gull gate",x:13.17,z:3,detailHeight:2.644};
  const scenes=[
    [hall,"Which sign carries the two sails from the tug?",0,"Eye",1,"Jug",2],
    [seal,"The AI marked this door. Look for the crew’s flag on the jug.",0,"Back",0,"Jug",2],
    [jug,"You found both sails. How many drops fall from the spout?",0,"Two",3,"Three",4],
    [jug,"Start by the spout and count down to the ripples.",0,"Retry",2,"Three",4],
    [crest,"Three drops, three pairs of lamps. Turn the tap once for each drop.",0,"Turn",5,"Jug",2],
    [crest,"One pair lit. Water is flowing under the hall.",1,"Turn",6,"Undo",4],
    [crest,"Two pairs lit. The last tap feeds the loft.",2,"Turn",7,"Undo",5],
    [crest,"All six lamps are lit. The crew can fill the loft tanks again.",3,"Again",0,"Replay",4]
  ];
  return {start:"To hall",
    views:scenes.map(([pose,text,gull])=>({...pose,yaw:-Math.PI/2,gull,arrivalClue:pose.name+" · "+text})),
    choices:scenes.map(([,,,left,a,right,b])=>[{label:left,step:a},{label:right,step:b}])};
}

// A painted night route connects the porters' lamp to the clinic.
export function wickglassStory(){
  const corner={name:"Market corner",x:11.55,z:-25.1,yaw:-Math.PI/4,detailHeight:.62,overview:true};
  const base={name:"Porters’ mark",x:6.55,z:-22.65,yaw:0,detailHeight:-1.11};
  const eye={name:"Lockout",x:9.10,z:-20.1,yaw:-Math.PI/2,detailHeight:-1.11};
  const glass={name:"Night lamp",x:6.55,z:-22.65,yaw:0,detailHeight:2.14};
  const tiles={name:"Night line",x:10.95,z:-6.55,yaw:-Math.PI/2,detailHeight:1.72};
  const scenes=[
    [corner,"The AI cut power to the clinic stairs. Which mark belongs to the porters?",null,"Gold",2,"Red",1],
    [eye,"A red eye seals the switch. Check the gold side of the lamp.",null,"Gold",2,"Back",0],
    [base,"Count the arrows pointing up. Each one gives the lamp a spark.",null,"Two",3,"Three",4],
    [base,"One on each side and one in the middle. Try the switch again.",null,"Three",4,"Back",0],
    [glass,"The glass lights up. Which sign shines inside its blue circle?","spark","Sun",5,"Moon",6],
    [glass,"Look at the curve in the blue glass. The night shift uses a crescent.","spark","Moon",6,"Base",2],
    [tiles,"The moon wakes a model tram. Which way should it carry the spare cell?","wait","Pier",7,"Clinic",8],
    [tiles,"The AI still watches the pier. Send the cell up to the cross.","alarm","Retry",6,"Clinic",8],
    [tiles,"Watch the tram climb. What lights up along the stairs?","ride","Windows",9,"Stars",10],
    [tiles,"The windows stay dark. Watch the gold trail below the tram.","lit","Replay",8,"Stars",10],
    [corner,"The stairs are lit. The night porters can reach the clinic again.","home","Again",0,"Replay",8]
  ];
  return {start:"Light path",
    views:scenes.map(([pose,text,wick])=>({...pose,wick,arrivalClue:pose.name+" · "+text})),
    choices:scenes.map(([,,,left,a,right,b])=>[{label:left,step:a},{label:right,step:b}])};
}

// The inspectors' spare kite can carry a warning over the cut rail.
export function kitewireStory(){
  const reel={name:"Signal bench",x:-.85,z:-6.65,yaw:-Math.PI/2,detailHeight:.19};
  const single={name:"Rail stamp",x:-.125,z:30.55,yaw:Math.PI,detailHeight:.117};
  const twin={name:"Path stamp",x:.9,z:-3.25,yaw:Math.PI,detailHeight:.117};
  const dial={name:"Wind vane",x:-3.35,z:-5.9,yaw:-Math.PI/2,detailHeight:.19};
  const bridge={name:"South span",x:14.45,z:22,yaw:Math.PI+.095,detailHeight:11.5};
  const nodes=[
    [reel,"The AI still signals a safe crossing. Match the twin holes on the kite reel to a post.",null,"Teal",1,"Gold",2],
    [single,"One hole takes you back to the train. Look for a pair on a gold plate.",null,"Bench",0,"Gold",2],
    [twin,"Two holes unlock the line. Read the vane or try the kite now.",null,"Vane",3,"Fly",4],
    [dial,"The gold arrow shows which way the line should pull. Remember its tip.",null,"Fly",4,"Posts",0],
    [bridge,"The watch lens is closing in. Which way did the gold arrow point?","launch","Left",5,"Right",6],
    [bridge,"The line went slack. Check the vane or pull the other way.","stall","Vane",3,"Right",6],
    [bridge,"The kite caught the wind. Which emblem flashes on its sail?","soar","Moon",7,"Star",8],
    [bridge,"Trace the bright points on the red sail. The crew are waiting.","soar","Replay",6,"Star",8],
    [bridge,"The watch lens follows the kite. Two flags mark the safe path below.","safe","Again",0,"Replay",6]
  ];
  return {start:"Fly signal",
    views:nodes.map(([pose,text,kite])=>({...pose,y:0,kite,arrivalClue:pose.name+" · "+text})),
    choices:nodes.map(([,,,a,i,b,j])=>[{label:a,step:i},{label:b,step:j}])};
}

export function scallopStory(){
  const scan={name:"Rail survey",x:8,z:-7.6,yaw:Math.PI,detailHeight:-.17};
  const crew={name:"Crew cabinet",x:8,z:-13.4,yaw:0,detailHeight:-.17};
  const deck={name:"Lamp wire",x:6.6,z:-19,yaw:Math.PI,detailHeight:9,overview:true};
  const nodes=[
    [scan,"The AI shows a clear track. Check the other side of the cabinet.",null,"Turn",1,"Train",2],
    [crew,"The crew scratched out the drone. What hangs under the broken rail?",null,"Cradle",3,"Train",2],
    [scan,"The train never moved. Compare the rail on the back of this sign.",null,"Turn",1,"Restart",0],
    [deck,"The crew wired the lower path. Which way do the gold arrows point?","idle","Left",4,"Right",5],
    [deck,"The swallow hit the brake. Reverse the pull to carry the light.","catch","Retry",3,"Right",5],
    [deck,"The swallow trips each switch in turn. How many lanterns light up below?","pass","Two",6,"Three",7],
    [deck,"Count the lamps on the stone piers, including the one between the arches.","lit","Replay",5,"Three",7],
    [deck,"Three lamps guide the passengers below the AI scanner.","lit","Again",0,"Replay",5]
  ];
  return {start:"Light span",
    views:nodes.map(([pose,text,lantern])=>({...pose,y:0,lantern,arrivalClue:pose.name+" · "+text})),
    choices:nodes.map(([,,,a,i,b,j])=>[{label:a,step:i},{label:b,step:j}])};
}

export function bellowsStory(){
  const wheel={x:-3.66,y:0,z:14.9,yaw:Math.PI,detailHeight:.29};
  const views=[],choices=[];
  const stop=(bellows,level,name,text)=>views.push({...wheel,bellows,level,name,arrivalClue:name+" · "+text})-1;
  const start=stop("idle",0,"Air lock","Beat the AI clamp. Pump to the gold mark and lock. Tap or press 1–3.");
  const levels=[0,1,2,3,4,5];
  const reading=level=>level===3 ? "On the gold mark. Lock the wheel." :
    level<3 ? "Below the mark. Pump to raise the needle." : "Above the mark. Bleed air to lower it.";
  const stroke=(action,level)=>stop(action,level,"Pressure "+level+"/5",reading(level));
  const pump=levels.map(level=>level>0 ? stroke("pump",level) : null);
  const bleed=levels.map(level=>level<5 ? stroke("bleed",level) : null);
  const open=stop("bloom",3,"Fresh air","The wheel holds. Watch the new fern tips uncurl in the breeze.");
  const lock=levels.map(level=>level===3 ? open : level<3 ?
    stop("under",level,"Loose catch","The AI clamp snapped shut. Give the bellows more air.") :
    stop("over",level,"Too high","The clamp is jammed. Bleed air until the needle meets the mark."));
  for(const [step,{level}] of views.entries()){
    choices[step]=step===open ? [{label:"Replay",step:open},{label:"Again",step:start}] : [
      {label:"Pump",step:pump[Math.min(level+1,5)]},
      {label:"Lock",step:lock[level]},
      {label:"Bleed",step:bleed[Math.max(level-1,0)]}
    ];
  }
  return {start:"Pump air",views,choices};
}

export function moonwakeStory(){
  const bed={x:-20,y:0,z:-2.4,yaw:Math.PI,detailHeight:.9};
  const stop=(name,moonwake,text,slot=null)=>({...bed,name,moonwake,slot,arrivalClue:name+" · "+text});
  const up={label:"Up",step:1},down={label:"Down",step:3};
  const retry={label:"Retry",step:3},again={label:"Again",step:0};
  return {start:"Guide moth",views:[
    stop("Night shift","watch","Tilt the shutters. Keep the AI beam off the moth and the vault above."),
    stop("Vault alarm","glare","The beam hit the sensor. Tilt the shutters toward the soil."),
    stop("Spotted","caught","The scanner saw the wings. Turn the beam away before the moth flies.",2),
    stop("Safe passage","shade","Match the two blue spots on the wings. Tap a flower or press 1–3."),
    stop("One spot","wrong","This flower has only one blue spot. Look for a pair.",0),
    stop("Three spots","wrong","One too many. Count the spots in each flower.",1),
    stop("First pollen","bloom","The moonbell opens. The growers can share its seeds beyond the nursery.",2)
  ],choices:[
    [up,down,{label:"Fly",step:2}],
    [down,again],[up,down],
    [{label:"Left",step:4},{label:"Middle",step:5},{label:"Right",step:6}],
    [retry,again],[retry,again],
    [{label:"Replay",step:6},again]
  ]};
}

export function paperMothStory(){
  const book={x:16,y:0,z:4,yaw:0};
  const stop=(name,stage,slot,text,settled=false)=>({...book,name,paperMoth:stage,slot,settled,arrivalClue:name+" · "+text});
  const retry={label:"Retry",step:0},again={label:"Again",step:0};
  const tilt={label:"Tilt glass",step:5},fly={label:"Fly",step:6},replay={label:"Replay",step:6};
  return {start:"Fold moth",views:[
    stop("Book five","fold",null,"Fold the schedule into wings with two gold stars. Tap a pair or press 1–3."),
    stop("Moon seal","wrong",0,"The moons mark a decoy. Find two stars."),
    stop("Paper courier","ready",1,"The AI beam cuts across the arch. Use the violet patch to turn it aside."),
    stop("Diamond seal","wrong",2,"Diamonds mark the AI copy. Find the stars."),
    stop("Caught","caught",1,"The beam caught the moth. Turn the violet glass to bend the light."),
    stop("Open arch","shield",1,"The beam misses the arch. Send the moth to the rooftop receiver."),
    stop("Night watch","sent",1,"Watch the moth land. How many round gold lanterns light up on the roofs?"),
    stop("Count again","sent",1,"Count the gold circles from right to left. Ignore the square windows.",true),
    stop("Signal received","sent",1,"Three lights. The binders have the schedule for tonight’s broadcast.",true)
  ],choices:[
    [{label:"Left",step:1},{label:"Middle",step:2},{label:"Right",step:3}],
    [retry],[tilt,{label:"Fly",step:4}],[retry],
    [tilt,{label:"Retry",step:2}],[fly,again],
    [{label:"Two",step:7},{label:"Three",step:8},replay],
    [replay,{label:"Three",step:8}],[replay,again]
  ]};
}

export function skiffStory(){
  const coast={x:12,y:0,z:-12,yaw:0};
  const stop=(name,stage,slot,text)=>({...coast,name,skiff:stage,slot,arrivalClue:name+" · "+text});
  const back={label:"Again",step:0},retry={label:"Retry",step:0};
  const shutter={label:"Shutter",step:5},sail={label:"Sail",step:6};
  return {start:"Deliver case",views:[
    stop("Clinic run","cargo",null,"Find the case with two white stripes. Tap it or press 1–3."),
    stop("Wrong case","wrong",0,"One stripe. The clinic needs the case with two."),
    stop("On board","loaded",1,"The AI watches the channel. What will hide the boat?"),
    stop("Wrong case","wrong",2,"Three stripes. Look for two white bands."),
    stop("Spotted","caught",1,"The scanner shut the gate. Block its view first."),
    stop("Clear water","screen",1,"The shutter covers the eye. Take the case to the clinic."),
    stop("Clinic dock","delivered",1,"The medics have their supplies. Save a postcard or signal the skiff home."),
    stop("Night watch","signal",null,"Match the white bands on the clinic case. Tap a switch or press 1–3."),
    stop("No reply","missed",0,"One flash went unanswered. Count the white bands on the case."),
    stop("Beacon reply","answer",1,"Two flashes! The scanner is awake. Tap the bow lamp to go dark."),
    stop("No reply","missed",2,"Three flashes went unanswered. Count the white bands on the case."),
    stop("Light caught","exposed",1,"The scanner followed the bow lamp. Turn it off before crossing."),
    stop("Home port","home",1,"The skiff slipped past the scanner. Save a postcard of the homecoming.")
  ],choices:[
    [{label:"Left",step:1},{label:"Middle",step:2},{label:"Right",step:3}],
    [retry],[shutter,{label:"Sail",step:4}],[retry],
    [shutter,{label:"Retry",step:2}],[sail,back],[{label:"Replay",step:6},back,{label:"Signal",step:7}],
    [{label:"One",step:8},{label:"Two",step:9},{label:"Three",step:10}],
    [{label:"Retry",step:7}],[{label:"Go dark",step:12},{label:"Sail",step:11}],
    [{label:"Retry",step:7}],[{label:"Retry",step:9},{label:"Signal",step:7}],
    [{label:"Replay",step:12},{label:"Signal",step:7},back]
  ]};
}

// The paper survey can also be reached directly from the end of Find the well.
export function wellmarkStory(){
  const sheet={x:6.6,y:0,z:19.25,yaw:0};
  const stop=(name,stage,slot,text)=>({...sheet,name,survey:stage,slot,arrivalClue:name+" · "+text});
  const sites=[{label:"Left",step:1},{label:"Middle",step:2},{label:"Right",step:3}];
  const retry=[{label:"Retry",step:0}];
  const packets=[{label:"Pear",step:5},{label:"Cherry",step:6},{label:"Plum",step:7}];
  const vault=[{label:"Retry",step:4}];
  return {start:"Mark well",views:[
    stop("Lost well","map",null,"The AI erased the well. Follow the rust channel. Tap a ring or press 1–3."),
    stop("Dry ground","wrong",0,"The channel stops short. Try the hills beyond the fox."),
    stop("Dry ground","wrong",1,"The fox marks the path. Follow the rust line past it."),
    stop("Well restored","water",2,"Water reaches the village. Open Seeds to plant the orchard."),
    stop("Seed vault","packets",null,"The AI sealed the seeds. Match the dots on the fox’s key. Tap a packet or press 1–3."),
    stop("One dot","sealed",0,"The pear needs one pin. Count the gold dots on the key."),
    stop("Cherry stones","wheel",1,"The two pins fit. Tap the wheel to water the orchard."),
    stop("Three dots","sealed",2,"The plum needs three pins. The key has fewer."),
    stop("First harvest","harvest",1,"The village has fruit again. Save the orchard as a postcard.")
  ],choices:[sites,retry,retry,[{label:"Replay",step:3},{label:"Again",step:0},{label:"Seeds",step:4}],
    packets,vault,[{label:"Draw water",step:8},{label:"Seeds",step:4}],vault,
    [{label:"Replay",step:8},{label:"Again",step:4},{label:"Map",step:0}]]};
}

export function afterrainStory(){
  const lock={name:"Ninth outlet",x:-12,z:14.7,yaw:Math.PI,detailHeight:-.39};
  const pump={name:"Hand pump",x:-12,z:8.95,yaw:0,detailHeight:-.454,overview:true};
  const bed={name:"Nursery rail",x:-5.5,z:15.74,yaw:Math.PI,detailHeight:.993};
  const nodes=[
    [lock,"The AI cut water to one bed. Which mark seals its outlet?",null,"Bar",1,"Cross",2],
    [lock,"Green bars mark live lines. Find the amber mark in the bottom row.",null,"Cross",2,"Check",0],
    [pump,"The growers fitted a bypass. Turn the wheel the way the gold arrow points.","idle","Left",3,"Right",4],
    [pump,"The line lost pressure. Try the other direction.","vent","Retry",2,"Right",4],
    [pump,"Three blue lights. The line is full. Send rainwater to the nursery.","fill","Water",5,"Reset",2],
    [bed,"The pipe is running. Which colour is opening above the cloth?","water","Pink",7,"Blue",6],
    [bed,"Blue is the mark on the cloth. Look at the petals above it.","bloom","Pink",7,"Replay",5],
    [{...bed,pollinate:true},"Tap 3 flowers or press 1–5 to guide the butterfly. 0/3","bloom","Tray",8,"Replay",5],
    [{name:"Seed pocket",seedPocket:true,x:-5.5,z:15.2,yaw:Math.PI,detailHeight:-.778},
      "Lift the cloth. The AI still counts eight beds. The growers have nine.",null,"Again",0,"Replay",5],
    [{name:"Pollen lock",underleaf:"lock",x:-5.5,z:15.2,yaw:Math.PI},
      "Repeat the three tags from left to right. Tap the matching keys or press 1–5.",null,"Reset",9,"Flowers",7],
    [{name:"Ninth bed",underleaf:"open",x:-5.5,z:15.2,yaw:Math.PI},
      "The AI still sees eight lights. Your three flowers shelter two more. Save a postcard.",null,"Replay",10,"Flowers",7]
  ];
  return {start:"Divert rain",
    views:nodes.map(([pose,text,irrigation])=>({...pose,y:0,irrigation,arrivalClue:pose.name+" · "+text})),
    choices:nodes.map(([,,,a,i,b,j])=>[{label:a,step:i},{label:b,step:j}])};
}

export function storyOptions(story,progress){
  if(!story || (progress && progress.storyStep==null))return [];
  if(!progress)return [{label:story.start,step:0}];
  const choices=story.choices?.[progress.storyStep];
  const leg=progress.departure;
  if(leg?.destination?.seedPocket && leg.lifted)
    return [...choices,leg.order?.length===3?{label:"Bed 9",step:9}:{label:"Flowers",step:7}];
  if(choices)return choices;
  const step=progress.storyStep+1;
  return story.views[step] ? [{label:story.views[step].name,step}] : [];
}
