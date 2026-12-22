import {worldScene as saved} from "./saved-house.js";
import {gateReader, streetPress} from "./newsprint.js";
import {pressMaterials} from "./hand-press.js";
import {withRegister} from "./register.js";

// Retain the saved house and its geometry. The updated tram and barriers
// need the press colours and the two fittings used by dressSector.
const ink = withRegister(saved).materials;
export const worldScene = {
  ...saved, gateReader, streetPress,
  materials: {...ink, ...pressMaterials, ...saved.materials}
};
