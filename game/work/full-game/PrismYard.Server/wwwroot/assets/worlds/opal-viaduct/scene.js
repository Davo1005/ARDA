import {instance} from "../../depot/geometry.js";
import plan from "../../maps/opal-viaduct.json" with {type:"json"};
import {worldScene as hall} from "./art.js";
import {buildObscuraPavilion,obscuraPavilionMaterials} from "./obscura-pavilion.js";
import {buildProjectionTable,projectionMaterials} from "./projection-table.js";
import {withArcadeFinder} from "./arcade-finder.js";
import {withLandmark} from "./scenic-detail.js";

const additions=[buildObscuraPavilion(plan),buildProjectionTable()];
const chamber={...hall,
  materials:{...hall.materials,...obscuraPavilionMaterials,...projectionMaterials},
  meshes:[...hall.meshes,...additions],instances:[...hall.instances,...additions.map(m=>instance(m.id,0,0,0))],
  explorePlace:{name:"Viaduct Camera Obscura",x:24,z:17.1,yaw:0,
    arrivalClue:"Turn left at the curtain to find the inverted arcade on the table. Compare the arches through the sighting rail outside the north door."}
};
export const worldScene=withArcadeFinder(withLandmark(chamber));
