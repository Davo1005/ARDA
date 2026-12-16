import {withLandmark} from "./scenic-detail.js";
import {box, face, instance, mesh} from "../../depot/geometry.js";
import {kilnBuilding} from "./building.js";
import {kilnCourtyard} from "./courtyard.js";

import {buildGlazeYard, glazeYardMaterials} from "./glaze-yard.js";
import {buildGlazeSamples, glazeSampleMaterials} from "./glaze-samples.js";

const yard = mesh("kiln-yard-paving");
face(yard, "yardClay", [[-48,-.04,-48],[-48,-.04,48],[48,-.04,48],[48,-.04,-48]]);
for (const end of [-1, 1]) {
  box(yard, "yardPavers", 0, -.05, end*30, 16, .06, 36);
  for (let z=15; z<48; z+=3) {
    box(yard, "yardJoint", 0, -.024, end*z, 16, .016, .045);
  }
  box(yard, "yardEdge", 0, .12, end*48.17, 96.7, .24, .34);
  box(yard, "yardEdge", end*48.17, .12, 0, .34, .24, 96);
}

const originalScene = {
  materials: {
    ...kilnBuilding.materials,
    ...kilnCourtyard.materials,
    yardClay: {color:"#a78970"}, yardPavers: {color:"#bf9d82"},
    yardJoint: {color:"#9d816e"}, yardEdge: {color:"#79685f"}
  },
  meshes: [...kilnBuilding.meshes, yard, ...kilnCourtyard.meshes],
  instances: [...kilnBuilding.instances, instance(yard.id,0,0,0), ...kilnCourtyard.instances],
  lighting: {direction:[-.42,.83,-.36],color:"#ffead0",ambient:"#dcd7cf"}
};

const hall=withLandmark(originalScene);
const exhibits=[buildGlazeYard(),buildGlazeSamples()];
export const worldScene={
  ...hall,
  materials:{...hall.materials,...glazeYardMaterials,...glazeSampleMaterials},
  meshes:[...hall.meshes,...exhibits],
  instances:[...hall.instances,...exhibits.map(model=>instance(model.id,0,0,0))],
  explorePlace:{
    name:"Glaze Test Yard",x:12,z:18,yaw:Math.atan2(2,3.8),
    arrivalClue:"Compare the stamped clay with the fired tiles. Look closely at the green glaze for a network of fine cracks."
  }
};
