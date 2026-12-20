import {withScallop} from "./scallop.js";
import {withRivetline} from "./rivetline.js";
import {withKitewire} from "./kitewire.js";
import {withWaypost} from "./waypost.js";
import {withTrestle} from "./trestle.js";
import {instance} from "../../depot/geometry.js";
import plan from "../../maps/opal-viaduct.json" with {type:"json"};
import {worldScene as hall} from "./art.js";
import {buildObscuraPavilion,obscuraPavilionMaterials} from "./obscura-pavilion.js";
import {buildProjectionTable,projectionMaterials} from "./projection-table.js";
import {withArcadeFinder} from "./arcade-finder.js";
import {withTracingYard} from "./tracing-yard.js";
import {withLandmark} from "./scenic-detail.js";

function withChamber(base) {
  const room=plan.rooms.some(r=>r.id==="viaduct-camera-obscura");
  const rail=plan.blocks.some(b=>b.id==="camera-viewing-rail");
  if(!room || !rail)return withLandmark(base);
  const additions=[buildObscuraPavilion(plan),buildProjectionTable()];
  const chamber={...base,
    materials:{...base.materials,...obscuraPavilionMaterials,...projectionMaterials},
    meshes:[...base.meshes,...additions],instances:[...base.instances,...additions.map(m=>instance(m.id,0,0,0))],
    explorePlace:{name:"Viaduct Camera Obscura",x:24,z:17.1,yaw:0,
      arrivalClue:"Turn left at the curtain to find the inverted arcade on the table. Compare the arches through the sighting rail outside the north door."}
  };
  return withArcadeFinder(withLandmark(chamber));
}
export const worldScene=withScallop(withRivetline(withKitewire(withWaypost(withTrestle(withTracingYard(withChamber(hall),plan)),plan))));
