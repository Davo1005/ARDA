import {withSkiff} from "./skiff.js";
import {withTideprint} from "./tideprint.js";
import {withBrinefall} from "./brinefall.js";
import {telltale} from "./telltale.js";
import {withHandHoist} from "./vane.js";
import {instance} from "../../depot/geometry.js";
import {buildSaltPanBridge,saltBridgeMaterials} from "./salt-pan-bridge.js";
import {buildSaltPanVista,saltPanVistaMaterials} from "./salt-pan-vista.js";
import {addSaltGradingShed} from "./salt-grading-shed.js";
import {addPanDial} from "./pan-view-dial.js";
import {withLandmark} from "./scenic-detail.js";
import plan from "../../maps/saffron-tideworks.json" with {type:"json"};
import {worldScene as hall} from "./art.js";
import {createThresholdFilm} from "./threshold-film.js";

const southDoor = plan.doors.find(door => door.id === "south-entry");
const film = createThresholdFilm(hall, southDoor);
let previous;

function viewFaces(camera, eye) {
  // The reflected aperture changes with eye position. Turning in place only changes projection.
  if (!previous || previous.x !== camera.x || previous.z !== camera.z || previous.eye !== eye) {
    previous = {x: camera.x, z: camera.z, eye, faces: film.reflectionFaces(camera, eye)};
  }
  return previous.faces;
}

const originalScene = {...film.scene, viewFaces};

const bridge=buildSaltPanBridge(plan), vista=buildSaltPanVista();
const saltPans={...originalScene,telltale,
  materials:{...originalScene.materials,...saltBridgeMaterials,...saltPanVistaMaterials},
  meshes:[...originalScene.meshes,bridge,vista],instances:[...originalScene.instances,instance(bridge.id,0,0,0),instance(vista.id,0,0,0)],
  explorePlace:{name:"Salt Pan Footbridge",x:-16.5,z:-12,yaw:-Math.PI/2,
    arrivalClue:"Cross the drying pans and look west from the deck for the sluice gates."}
};
const equipped=withHandHoist(addPanDial(withLandmark(addSaltGradingShed(saltPans,plan))));
export const worldScene=withSkiff(withTideprint(withBrinefall(equipped,plan),plan));
