import {instance} from "../../depot/geometry.js";
import plan from "../../maps/cloudbell-conservatory.json" with {type:"json"};
import {worldScene as hall} from "./art.js";
import {buildRainChainCourt,rainCourtMaterials} from "./rain-chain-court.js";
import {buildRainChainVessels,rainVesselMaterials} from "./rain-chain-vessels.js";
import {withRainChainWater} from "./rain-chain-water.js";
import {withLandmark} from "./scenic-detail.js";

const additions=[buildRainChainCourt(plan),buildRainChainVessels()];
const garden={...hall,
  materials:{...hall.materials,...rainCourtMaterials,...rainVesselMaterials},
  meshes:[...hall.meshes,...additions],
  instances:[...hall.instances,...additions.map(model=>instance(model.id,0,0,0))],
  explorePlace:{name:"Rain Chain Court",x:21.8,z:13.5,yaw:Math.atan2(16.6-21.8,19.1-13.5),
    arrivalClue:"Follow the hanging copper cups down to their bowl, then trace the stone channels to the long trough."}
};
export const worldScene=withRainChainWater(withLandmark(garden));
