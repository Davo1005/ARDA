import {worldScene as saved} from "./saved-house.js";
import {recoveryMaterials} from "./press-recovery.js";

// The shared roof beacon uses the workshop's brass.
export const worldScene = {...saved, materials: {...recoveryMaterials, ...saved.materials}};
