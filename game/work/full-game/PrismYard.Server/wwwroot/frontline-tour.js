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

export function frontlineStops(world,scene){
  const layout=scene?.frontline,profile=scene?.atmosphere;
  if(!layout || !profile || !visits[world])return [];
  const [initial,stand,x,z]=visits[world];
  const [low,deck,high]=layout.walkSurfaces;
  const far=layout.cover[1-initial];
  const slope=stand<0 ? low : high, across=slope.axis==="x";
  const offset=stand+Math.sign(stand)*(across?slope.width:slope.depth)/2;
  const sx=slope.x+(across?offset:0),sz=slope.z+(across?0:offset);
  const first=world==="tokyo" ? "Courier truck" : world==="opal-viaduct" ? "Survey van" :
    fieldNotes[initial ? profile.machine : profile.relief][0];
  const [last,detail]=fieldNotes[initial ? profile.relief : profile.machine];
  return [
    {...approaches[world],name:first,action:"Visit front line",arrivalClue:profile.name+" · "+profile.dispatch},
    {x:sx,z:sz,yaw:Math.atan2(deck.x-sx,deck.z-sz),name:"Raised crossing",action:"Visit crossing",
      arrivalClue:"Walk straight up the ramp to the "+deck.startY+" m deck. Continue down the other side or circle it at ground level."},
    {x,z,yaw:Math.atan2(far.x-x,far.z-z),name:last,action:initial?"Visit outpost":"Visit machine",
      arrivalClue:last+" · "+detail}
  ];
}
