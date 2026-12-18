// Original Yerevan Station architecture and lettering · UX/UI 02, December 2026.
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import {carriage, carriageMaterials, paintedWindow} from "./carriage.js";
import {platformDetails} from "./platform-details.js";
import {arcadeMaterials, stationArcade} from "./station-arcade.js";
export {stationEffects, windUrl, knockUrl} from "./opening.js";

const stone = (color, cell = 0) => ({
  color, surface: {kind: "limestone", cell, metres:1.37, strength:.57, roughness:.91, specular:.07}
});
const steel = color => ({
  color, surface: {kind: "brushed-metal", cell:2, metres: 1.35, strength: .29, roughness: .47, specular: .29}
});
const materials = {
  ...carriageMaterials, ...arcadeMaterials,
  clockFace:{color:"#eee3c9"}, woodSeat:stone("#86614d",3), caseLeather:stone("#955e43",1),
  balconyRail:steel("#657173"),
  tuff: stone("#c99079"), rose: stone("#b67d6a"), apricot: stone("#d5ab90"),
  dusk: stone("#926e65"), archShade: stone("#594c50"), mortarBed: stone("#977c72"),
  sill: stone("#baada0",1), pavement: stone("#9a9693",1), slabWarm: stone("#a6a09b",1),
  slabShade: stone("#777a7c",1), joint: stone("#656669",1), ballast: stone("#655e60",1),
  sleeper: stone("#705f59"), safety: stone("#dac998"), lampGlass: {color:"#fff2c8"},
  bracket: steel("#3f5151"), postEdge: steel("#73817a"), brass: steel("#ba9560"),
  fascia: steel("#536466"), soffit: {color:"#586265"}, underRoof: {color:"#41474b"},
  enamel: steel("#284e52"), ivory: {color:"#fff3ce"}, mountain: {color:"#8c8693"},
  farHill: {color:"#a49cab"}, snow: {color:"#e2d9d4"}, farCity: {color:"#ad9291"}
};

function terrace() {
  const model = mesh("station-platform");
  box(model, "ballast", 0, -.80, 0, 128, .36, 128);
  box(model, "joint", -1.5, -.34, 0, 15, .66, 50);
  for (let row = 0; row < 25; row++) {
    const z = -24 + row * 2;
    for (let col = 0; col < 6; col++) {
      const x = -7.75 + col * 2.5;
      const finish = (row * 11 + col * 7) % 6 ? "pavement" : "slabWarm";
      box(model, finish, x, -.012, z, 2.483, .024, 1.984);
    }
    box(model, "sill", 5.73, .018, z, .51, .036, 1.978);
    box(model, "safety", 5.04, .008, z, .105, .016, 1.97);
  }
  for (let z = -38; z <= 38; z += 1.05) {
    for (const x of [7.92, 13.2]) box(model, "sleeper", x, -.55, z, 2.17, .13, .23);
  }
  for (const x of [7.22, 8.62, 12.5, 13.9]) {
    box(model, "bracket", x, -.41, 0, .073, .22, 78);
    box(model, "postEdge", x, -.282, 0, .105, .04, 78);
  }
  return model;
}

function canopy() {
  const model = mesh("rose-stone-arcade");
  box(model, "apricot", -9.0, 5.32, 0, .70, .19, 51);
  // The open slot between canopy sections brings the sign out of the shaded entry.
  for (const [near,far] of [[-25,-8],[-4,20]]) {
    const length = far-near, center = (near+far)/2;
    box(model, "soffit", -2.0, 4.91, center, 13.1, .18, length);
    box(model, "fascia", 4.55, 4.88, center, .17, .43, length+.08);
    for (let z = near+.7; z < far; z += 2.7) {
      box(model, "underRoof", -1.93, 4.74, z, 13, .16, .095);
    }
    for (const x of [-7.46,-.65,3.73]) box(model, "bracket", x, 4.63, center, .16, .21, length);
  }
  for (const z of [-22,-15,-9,-3,4,11,18]) {
    for (const x of [-7.58,4.1]) {
      box(model, "sill", x, .17, z, .48, .34, .52);
      box(model, "bracket", x, 2.43, z, .17, 4.25, .22);
      box(model, "brass", x, .67, z, .20, .08, .25);
      for (const direction of [-1,1]) {
        strut(model, "postEdge", [x,3.50,z], [x,4.62,z+direction*.95], .085);
      }
    }
    box(model, "bracket", -1.75, 4.48, z, 11.91, .19, .15);
    for (const x of [-5.2,.9]) {
      box(model, "brass", x, 4.24, z, .035, .46, .035);
      box(model, "bracket", x, 4.02, z, .54, .09, .43);
      box(model, "lampGlass", x, 3.96, z, .39, .055, .32);
    }
  }
  return model;
}

// The sign painter works in centimetres on a 54 × 73 grid. Each pair is
// the left and right edge of a stroke at a corner. Joined strips produce
// clean mitres and a continuous counter without overlapping enamel layers.
const stationLetters = {
  R: [
    [[3,0,12,0],[3,73,12,64],[40,73,36,64],[52,61,43,57],
     [52,39,43,43],[40,27,36,36],[12,27,12,36]],
    [[24,27,35,27],[43,0,54,0]]
  ],
  O: [
    [[15,73,19,64],[39,73,35,64],[52,60,43,56],[52,13,43,17],
     [39,0,35,9],[15,0,19,9],[2,13,11,17],[2,60,11,56],[15,73,19,64]]
  ],
  S: [
    [[51,61,42,57],[39,73,35,64],[15,73,19,64],[2,60,11,56],
     [2,45,11,49],[14,33,18,42],[36,30,40,39],[43,23,52,27],
     [43,17,52,13],[35,9,39,0],[18,9,14,0],[10,17,1,13]]
  ],
  E: [
    [[51,73,51,64],[3,73,12,64],[3,0,12,9],[51,0,51,9]],
    [[12,42,12,33],[44,42,44,33]]
  ],
  V: [[[0,73,10,73],[22,0,27,17],[32,0,27,17],[54,73,44,73]]],
  A: [
    [[0,0,10,0],[22,73,27,56],[32,73,27,56],[54,0,44,0]],
    [[17,24,14,15],[37,24,40,15]]
  ],
  U: [[[2,73,11,73],[2,13,11,17],[15,0,19,9],[39,0,35,9],[52,13,43,17],[52,73,43,73]]],
  L: [[[5,73,14,73],[5,0,14,9],[51,0,51,9]]],
  T: [[[0,73,0,64],[54,73,54,64]],[[22.5,64,31.5,64],[22.5,0,31.5,0]]]
};

function stationName(model, side) {
  // Mirror the local frame, including depth, so the return train sees the
  // same reading order. Reverse winding only where a stroke turns clockwise.
  const at = (u,v) => [-.5 - side*u*.01, 3.085 + v*.01, 13 + side*.154];
  function paint(material, points) {
    const [a,b,c] = points;
    const normal = (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0]);
    face(model, material, normal*side < 0 ? points.reverse() : points);
  }
  [..."ROSEVAULT"].forEach((letter,index) => {
    const left = (index-4)*66-27;
    for (const path of stationLetters[letter]) {
      let last;
      for (const [x,y,u,v] of path) {
        const edge = [at(left+x,y),at(left+u,v)];
        if (last) {
          // The point of A or V has one shared inner corner.
          const poly = [last[0],edge[0],edge[1]];
          if (last[1][0] !== edge[1][0] || last[1][1] !== edge[1][1]) poly.push(last[1]);
          paint("ivory", poly);
        }
        last = edge;
      }
    }
  });
  for (const x of [-309,309]) {
    paint("brass", [at(x-8,36.5),at(x,48),at(x+8,36.5),at(x,25)]);
    for (const y of [-8,81]) {
      paint("brass", [at(x-2,y-2),at(x+2,y-2),at(x+2,y+2),at(x-2,y+2)]);
    }
  }
}

function sign() {
  const model = mesh("yerevan-enamel-sign");
  box(model, "brass", -.5, 3.45, 13, 6.68, 1.21, .17);
  for (const side of [-1,1]) {
    box(model, "enamel", -.5, 3.45, 13+side*.10, 6.56, 1.10, .07);
    stationName(model, side);
  }
  for (const x of [-3.36,2.36]) box(model, "brass", x, 4.19, 13, .047, .68, .047);
  return model;
}

function distantRidge() {
  const model = mesh("yerevan-distant-ridge");
  // Each continuous slope runs below the horizon. The nearer foothill overlaps
  // the mountain shoulder, leaving the opening through the concourse visible.
  const ridge=(x)=>1.65+11*Math.exp(-((x+32)**2)/189)+5*Math.exp(-((x-26)**2)/89)
    +.39*Math.cos(x*.32)+.17*Math.sin(x*.59);
  const foothill=(x)=>1.45+2.6*Math.sin(.052*x-.84)+.42*Math.cos(.23*x);
  for (let i = 0; i < 35; i++) {
    const x = -75 + i*4.4;
    const next=x+4.4, left=ridge(x), right=ridge(next);
    face(model,"farHill",[[x,-1,68],[x,left,84],[next,right,84],[next,-1,68]]);
    face(model,"mountain",[[x,-1,56],[x,foothill(x),65],[next,foothill(next),65],[next,-1,56]]);
    if(left>8 && right>8)face(model,"snow",[[x,left,83.98],[next,right,83.98],
      [next,right-.36,82.95],[x,left-.36,82.95]]);
  }
  return model;
}

function stationStreet() {
  const model = mesh("yerevan-station-street");
  for (let i = 0; i < 35; i++) {
    const x = -75 + i*4.4;
    if(i%3!==0 && Math.abs(x+1)>6) {
      // The dining room and loom now occupy this part of the old skyline row.
      // Place its silhouettes beyond the north edge of the walkable district.
      const overlapsCourtyardHouse = x + 1.94 > -33.63 && x - 1.94 < -11.56;
      const rowZ = overlapsCourtyardHouse ? 70 : 49;
      const z=rowZ+(i%4)*.78, top=2.25+(i%3)*.69;
      box(model,"farCity",x,top/2,z,3.65,top,3.0);
      box(model,"dusk",x,top,z,3.87,.16,3.21);
      for(const off of [-.99,0,.99])box(model,"archShade",x+off,top-.69,z-1.52,.43,.63,.045);
    }
  }
  // Layer a low station street beyond the three portal ribs. Side walls and
  // balconies reveal their depth as the player walks away from the ticket.
  for(const [x,z,w,h] of [[-5.8,44.4,4.7,3.8],[3.25,48.3,3.2,3.0],[-1.55,55.1,3.5,3.25]]) {
    box(model,"farCity",x,h/2-.04,z,w,h,2.7);
    box(model,"tuff",x,h-.07,z,w+.18,.17,2.89);
    box(model,"sill",x,h+.05,z,w+.27,.08,2.96);
    for(const offset of [-.30,0,.30]) {
      box(model,"archShade",x+w*offset,h-.94,z-1.37,.47,.94,.06);
      box(model,"apricot",x+w*offset,h-1.46,z-1.43,.58,.09,.19);
    }
    box(model,"dusk",x-.59,.84,z-1.38,.72,1.70,.08);
    box(model,"balconyRail",x+.65,1.73,z-1.64,1.46,.055,.40);
    box(model,"balconyRail",x+.65,2.13,z-1.84,1.46,.04,.035);
    for(const dx of [-.68,-.37,0,.37,.68])box(model,"balconyRail",x+.65+dx,1.92,z-1.84,.03,.39,.03);
  }
  return model;
}

const meshes = [terrace(), canopy(), stationArcade(), sign(), distantRidge(), stationStreet(), carriage(), platformDetails()];
export const materialWindowScene = {
  materials, meshes, instances: meshes.map(model => instance(model.id, 0, 0, 0)),
  skylineUrl:new URL("./yerevan-foothills.webp",import.meta.url).href,
  skylineFallbackMeshIds:["yerevan-distant-ridge"],
  surfaceAtlas:{url:new URL("./surfaces.webp",import.meta.url).href},
  lighting: {direction:[.58,.66,-.477], color:"#ffe3bd", ambient:"#d8dce5"}
};
const fallbackPane=paintedWindow();
export const worldScene = {
  ...materialWindowScene,
  meshes:[...meshes,fallbackPane],
  instances:[...materialWindowScene.instances,instance(fallbackPane.id,0,0,0)]
};
