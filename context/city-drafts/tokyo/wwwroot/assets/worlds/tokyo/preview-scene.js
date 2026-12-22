import {worldScene as saved} from "./saved-house.js";
import {umbrellaSpecimenMaterials} from "./umbrella-specimens.js";
import {withPostmark} from "./postmark.js";

// The print workshop shares ink and paper finishes with the mailroom.
const ink = withPostmark(saved).materials;
const dress = scene => ({
  ...scene, materials: {...ink, ...umbrellaSpecimenMaterials, ...scene.materials}
});
export const worldScene = dress(saved);
if (saved.prepareBackground) {
  worldScene.prepareBackground = async () => dress(await saved.prepareBackground());
}
