import {withCistern} from "./cistern.js";
import {box, instance, mesh} from "../../depot/geometry.js";
import {riadPortal} from "./architecture.js";
import {materials} from "./materials.js";
import {frameDoor} from "./route-art.js";

export function applyDistrict(scene, layout) {
  const portals = mesh("marrakesh-market-and-riad-portals");
  for (const door of layout.doors) {
    riadPortal(portals, door, door.wallHeight);
    frameDoor(portals,door);
    // The cedar tie runs behind the decorative arch and fixes its clear headroom.
    box(portals, "cedar", door.x, door.height+.085, door.z, door.width, .17, .16);
  }
  const hall=layout.hall;
  // The street end has a solid roof. Open cedar battens carry the last canopy
  // and admit raking light onto the brick approach and the court threshold.
  const roofBreak=-2.2;
  const centreX=(hall.minX+hall.maxX)/2;
  const width=hall.maxX-hall.minX;
  box(portals,"cedar",centreX,hall.height+.07,(hall.minZ+roofBreak)/2,width,.14,roofBreak-hall.minZ);
  for(let z=roofBreak+.15;z<hall.maxZ;z+=.61) {
    box(portals,"cedar",centreX,hall.height+.07,z,width,.16,.21);
  }
  return withCistern({...scene, materials:{...scene.materials,...materials}, meshes:[...scene.meshes,portals],
    instances:[...scene.instances,instance(portals.id,0,0,0)]});
}
