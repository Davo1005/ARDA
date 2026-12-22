import {worldScene as saved} from "./saved-house.js";
import {withCableClinic} from "./cable-clinic.js";

// The hillside now uses clinic colours. The decoded river background
// returns a separate scene, so both paths need the same palette.
const paints = withCableClinic(saved).materials;
const dress = scene => ({...scene, materials: {...paints, ...scene.materials}});
export const worldScene = {
  ...dress(saved),
  async prepareBackground() { return dress(await saved.prepareBackground()); }
};
