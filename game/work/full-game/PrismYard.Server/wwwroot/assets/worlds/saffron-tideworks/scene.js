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

export const worldScene=withLandmark(originalScene);
