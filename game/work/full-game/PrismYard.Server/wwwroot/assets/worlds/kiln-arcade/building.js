import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

// PM 06 / UX 02 plan. Coordinates are world metres, with Y up and the floor at 0.
// Two exterior doors and one interior passage share the same clear section.
const plan = Object.freeze({
  halfWidth: 8, halfLength: 12, wallThickness: 0.4, wallHeight: 4,
  openingWidth: 3, openingHeight: 2.8, portalZ: [-12, 0, 12]
});

const materials = {
  kilnBrick:   {color:"#ad7c60", roughness:.87, metalness:0},
  kilnFlint:   {color:"#615953", roughness:.9, metalness:0},
  kilnFireclay:{color:"#cfab84", roughness:.9, metalness:0},
  kilnOxide:   {color:"#884c36", roughness:.76, metalness:0},
  kilnPlaster: {color:"#c0c9b9", roughness:.84, metalness:0},
  kilnCeramic: {color:"#8faeaa", roughness:.57, metalness:0},
  kilnIron:    {color:"#46514f", roughness:.65, metalness:.55},
  kilnPewter:  {color:"#839393", roughness:.51, metalness:.55},
  kilnCopper:  {color:"#b07855", roughness:.61, metalness:.44},
  kilnOchre:   {color:"#dfbb78", roughness:.65, metalness:.2},
  kilnGlass:   {color:"#abc8c6", roughness:.29, metalness:.16},
  kilnRecess:  {color:"#414a47", roughness:.9, metalness:0},
  kilnScreed:  {color:"#ad9d87", roughness:.85, metalness:0},
  kilnFloor:   {color:"#a1aba4", roughness:.75, metalness:0},
  kilnSoffit:  {color:"#cfcbbb", roughness:.81, metalness:0}
};

const shell = mesh("kiln-arcade-masonry");
const doors = mesh("kiln-arcade-open-doors");
const hearths = mesh("kiln-arcade-firing-hall");
const racks = mesh("kiln-arcade-cooling-hall");
const roof = mesh("kiln-arcade-roof");
const floor = mesh("kiln-arcade-floor");

function crossWall(z, material) {
  const wallEndX = plan.halfWidth;
  const jambX = plan.openingWidth / 2;
  const wingWidth = wallEndX - jambX;
  for (const side of [-1, 1]) {
    const x = side * (jambX + wingWidth / 2);
    box(shell,material,x,2,z,wingWidth,plan.wallHeight,plan.wallThickness);
  }
  const height = plan.wallHeight - plan.openingHeight;
  box(shell,material,0,plan.openingHeight+height/2,z,plan.openingWidth,height,plan.wallThickness);
}

function openDoors(z, facing, cooling, exterior) {
  const jamb = plan.openingWidth / 2;
  const width = plan.openingWidth / 2;
  const finish = cooling ? "kilnCeramic" : "kilnOxide";
  const inset = cooling ? "kilnPlaster" : "kilnBrick";
  const surface = depth => z + facing * depth;
  const hasLeaves = exterior || (z===0 && facing===-1);
  for (const side of [-1,1]) {
    // The two sliding leaves are parked past their jambs, with clearance on both sides.
    const x = side * (jamb + .13 + width/2);
    box(doors,"kilnIron",side*(jamb+.045),1.40,surface(.214),.09,2.8,.045);
    if (!hasLeaves) continue;
    box(doors,finish,x,1.34,surface(.254),width,2.62,.092);
    box(doors,inset,x,1.32,surface(.307),width-.17,2.35,.022);
    box(doors,"kilnIron",x,1.32,surface(.331),width-.12,.05,.036);
    for (const offset of [-.52,.52]) {
      box(doors,finish,x+offset,1.33,surface(.331),.046,2.34,.03);
      box(doors,"kilnPewter",x+offset,2.71,surface(.259),.08,.16,.072);
    }
    box(doors,"kilnIron",x-side*.55,1.14,surface(.363),.045,.26,.055);
  }
  box(doors,"kilnIron",0,2.86,surface(.245),6.52,.12,.13);
  box(doors,"kilnOchre",0,2.835,surface(.32),3.16,.046,.026);
  // A warm, projecting lintel marks the firing entrance; a row of vertical
  // glazing bars gives the cooling exit a different profile from either room.
  box(doors,"kilnIron",0,3.25,surface(.213),3.24,.56,.04);
  box(doors,cooling ? "kilnGlass" : "kilnOchre",0,3.25,surface(.24),3.04,.41,.022);
  for (const x of [-1,-.5,0,.5,1]) {
    if (cooling) box(doors,"kilnPewter",x,3.25,surface(.262),.055,.42,.026);
    else strut(doors,"kilnCopper",[x-.1,3.045,surface(.26)],[x+.1,3.455,surface(.26)],.048,.045);
  }
  if (exterior) {
    box(doors,"kilnIron",0,3.64,surface(.47),4.23,.10,.94);
    for (const side of [-1,1]) {
      strut(doors,"kilnIron",[side*1.88,3.18,surface(.22)],[side*1.88,3.59,surface(.83)],.06);
      const x = side*5.68;
      box(shell,"kilnFlint",x,.26,surface(.207),4.16,.52,.029);
      box(shell,"kilnIron",x,2.85,surface(.209),2.95,.92,.042);
      box(shell,"kilnGlass",x,2.85,surface(.236),2.79,.77,.025);
      for (const mullion of [-.92,0,.92]) {
        box(shell,"kilnPewter",x+mullion,2.85,surface(.254),.051,.80,.026);
      }
      box(shell,finish,x,2.34,surface(.249),3.05,.09,.09);
    }
  }
}

function sideWall(side, z, cooling) {
  const paint = cooling ? "kilnPlaster" : "kilnFireclay";
  // The outer wythe continues behind the recessed exhibits. Their nearest
  // edges coincide with the collider face at |X| = 7.8 m.
  const inner = plan.halfWidth - plan.wallThickness/2;
  box(shell,paint,side*8.04,2,z,.32,4,12);
  box(shell,"kilnFlint",side*(inner+.05),.23,z,.10,.46,12);
  box(shell,cooling ? "kilnCeramic" : "kilnBrick",side*7.84,2.8,z,.08,.10,12);
  for (const offset of [-5.64,-2.82,0,2.82,5.64]) {
    box(shell,paint,side*7.84,1.65,z+offset,.08,2.40,.17);
  }
  for (const offset of [-3.9,0,3.9]) {
    const windowZ = z+offset;
    box(shell,"kilnIron",side*7.849,3.35,windowZ,.045,.68,3.1);
    box(shell,"kilnGlass",side*7.822,3.35,windowZ,.018,.54,2.94);
    for (const division of [-.74,0,.74]) {
      box(shell,"kilnPewter",side*7.807,3.35,windowZ+division,.014,.55,.045);
    }
  }
}

function kilnMouth(side, centerZ) {
  const outer = 1.07;
  const inner = .83;
  const spring = 1.25;
  // A refractory arch is set into the wall. Every stone is a convex wedge.
  const archPoint = (radius,angle) => [centerZ+radius*Math.cos(angle), spring+radius*Math.sin(angle)];
  const point = ([z,y],x) => [side*x,y,z];
  const facade = (id, corners) => face(hearths,id,side>0 ? corners : corners.reverse());
  const opening = [[centerZ-inner,.47],[centerZ+inner,.47]];
  for (let i=0;i<=12;i++) opening.push(archPoint(inner,Math.PI*i/12));
  facade("kilnRecess",opening.map(p=>point(p,7.865)));
  for (let i=0;i<12;i++) {
    const start = i*Math.PI/12+.012;
    const end = (i+1)*Math.PI/12-.012;
    const ring = [archPoint(inner,start),archPoint(outer,start),archPoint(outer,end),archPoint(inner,end)];
    facade(i%3===0 ? "kilnCopper" : "kilnBrick",ring.map(p=>point(p,7.813)));
  }
  for (const sign of [-1,1]) {
    box(hearths,"kilnBrick",side*7.835,.86,centerZ+sign*(inner+outer)/2,.07,.78,outer-inner);
  }
  for (const offset of [-.52,-.26,0,.26,.52]) {
    box(hearths,"kilnIron",side*7.844,1.02,centerZ+offset,.026,.85,.038);
  }
}

function glassRack(side, centerZ) {
  const x = side*7.846;
  box(racks,"kilnRecess",x,1.58,centerZ,.055,1.89,2.48);
  for (let i=0;i<5;i++) {
    const height = 1.12+i*.10;
    const z = centerZ-.90+i*.45;
    box(racks,i%2===0 ? "kilnGlass" : "kilnCeramic",side*7.817,.74+height/2,z,.018,height,.32);
    box(racks,"kilnPewter",side*7.806,.74+height,z,.012,.036,.34);
  }
  box(racks,"kilnIron",side*7.827,.71,centerZ,.05,.11,2.52);
}

for (const [i,z] of plan.portalZ.entries()) {
  crossWall(z,i===2 ? "kilnPlaster" : "kilnFireclay");
  openDoors(z,-1,i===2,i===0);
  openDoors(z,1,i!==0,i===2);
}
for (const side of [-1,1]) {
  for (const end of [-1,1]) {
    box(shell,"kilnFlint",side*plan.halfWidth,2,end*plan.halfLength,.4,4,.4);
  }
  sideWall(side,-6,false);
  sideWall(side,6,true);
  kilnMouth(side,-8.5);
  kilnMouth(side,-3.5);
  glassRack(side,3.8);
  glassRack(side,8.2);
}

for (const [z,material] of [[-6,"kilnScreed"],[6,"kilnFloor"]]) {
  box(floor,material,0,-.036,z,15.6,.072,12);
}

// The roof has narrow north-light slots. Beams and glazing sit above the clear doors.
for (const side of [-1,1]) {
  box(roof,"kilnSoffit",side*4.99,3.91,0,5.62,.16,24);
  box(roof,"kilnIron",side*2.20,3.84,0,.10,.18,24);
  box(roof,"kilnPewter",side*.62,3.94,0,.05,.12,24);
}
box(roof,"kilnSoffit",0,3.94,0,1.16,.12,24);
for (const z of [-10,-6,-2,2,6,10]) {
  box(roof,"kilnIron",0,3.71,z,15.6,.19,.104);
  for (const side of [-1,1]) {
    strut(roof,"kilnPewter",[side*7.78,3.12,z],[side*6.52,3.66,z],.075);
  }
}

const meshes = [shell,doors,hearths,racks,roof,floor];
export const kilnBuilding = {materials,meshes,instances:meshes.map(part=>instance(part.id,0,0,0))};
