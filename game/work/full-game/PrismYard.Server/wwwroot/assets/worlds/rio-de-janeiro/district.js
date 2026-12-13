import {worldScene as seafront} from "./foreground.js";
import {withQuayDistrict} from "./district-art.js";
import {finishRepairHall} from "./repair-hall.js";

export const waterfrontDistrict = finishRepairHall(withQuayDistrict(seafront));
