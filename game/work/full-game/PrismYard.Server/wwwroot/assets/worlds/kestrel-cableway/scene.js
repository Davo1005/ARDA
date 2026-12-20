import {windbreak} from "./windbreak.js";
import {withLantern} from "./lantern.js";
import {withHighbeam} from "./highbeam.js";
import {haulbackView} from "./haulback.js";
import {rescueLight} from "./rescue-light.js";
import {instance} from "../../depot/geometry.js";
import plan from "../../maps/kestrel-cableway.json" with {type:"json"};
import {worldScene as hall} from "./art.js";
import {buildInspectionCarrier,inspectionCarrierMaterials} from "./inspection-carrier.js";
import {buildInspectionFittings,inspectionFittingsMaterials} from "./inspection-fittings.js";
import {withLandmark} from "./scenic-detail.js";
import {withDispatchOffice} from "./dispatch-office.js";
import {withYardWaymarks} from "./yard-waymarks.js";

const additions=[buildInspectionCarrier(plan),buildInspectionFittings()];
const carrierYard={...hall,windbreak,
  viewFaces:rescueLight,haulbackView,
  materials:{...hall.materials,...inspectionCarrierMaterials,...inspectionFittingsMaterials},
  meshes:[...hall.meshes,...additions],
  instances:[...hall.instances,...additions.map(model=>instance(model.id,0,0,0))],
  explorePlace:{name:"Parked Inspection Carrier",x:28.1,z:9.2,yaw:0,
    arrivalClue:"Walk up the boarding plate and look through the west window for the red drive sheave."}
};

const rescueYard=withHighbeam(withLantern(carrierYard));
export const worldScene=withDispatchOffice(withYardWaymarks(withLandmark(rescueYard)),plan);
