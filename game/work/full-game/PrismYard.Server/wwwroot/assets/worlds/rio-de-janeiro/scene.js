import map from "../../maps/rio-de-janeiro.json" with {type:"json"};
import {withPulseLine} from "./pulse-line.js";
import {furnishLuthierWorkshop} from "./luthier-workshop.js";
import {withCityStreetDetail} from "../city-street-details.js";
import {worldScene as legacyBay} from "./art.js";
import {waterfrontDistrict as waterfront} from "./district.js";
import {loadBayBackground} from "./guanabara.js";

// The old granite and inhabited shore stand in for the photograph. Water,
// palms and the walkable promenade keep the same art in either lighting path.
const city = withPulseLine(furnishLuthierWorkshop(waterfront,map));
const modeledDistance = new Set(["rio-bay-granite", "rio-inhabited-bay"]);
const hasMooredLaunch = waterfront.instances.some(item => item.mesh === "rio-moored-launch");

function fallbackMesh(mesh) {
  if (mesh.id !== "rio-inhabited-bay" || !hasMooredLaunch) return mesh;
  // The legacy shore batches both boats into one mesh. Only the berth at
  // (19, 26.8) has a replacement in the foreground scene.
  const inReplacedBerth = ([x, y, z]) =>
    Math.abs(x - 19) <= 2.4 && Math.abs(z - 26.8) <= 1 && y >= -1.5 && y <= 1;
  return {...mesh, faces: mesh.faces.filter(face =>
    !face.indices.every(index => inReplacedBerth(mesh.vertices[index]))
  )};
}

const fallback = {
  ...city,
  skylineUrl: legacyBay.skylineUrl,
  materials: {...legacyBay.materials, ...city.materials},
  meshes: [
    ...city.meshes.filter(mesh => !modeledDistance.has(mesh.id)),
    ...legacyBay.meshes.filter(mesh => modeledDistance.has(mesh.id)).map(fallbackMesh)
  ],
  instances: [
    ...city.instances.filter(item => !modeledDistance.has(item.mesh)),
    ...legacyBay.instances.filter(item => modeledDistance.has(item.mesh))
  ]
};

let decodedBackground;
const cityWithoutStreetDetail = {
  ...fallback,
  async prepareBackground() {
    decodedBackground ??= loadBayBackground(waterfront.skylineUrl);
    const drawBackground = await decodedBackground;
    if (!drawBackground) {
      decodedBackground = undefined;
      return fallback;
    }
    return {...city, skylineUrl: legacyBay.skylineUrl, drawBackground};
  }
};
export const ambientUrl = new URL("./ambience.wav", import.meta.url).href;

export const worldScene = withCityStreetDetail(cityWithoutStreetDetail, "rio-de-janeiro");
